#!/usr/bin/env python3
"""Compare committed application instructions using identical synthetic data."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import statistics
import subprocess
import time
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "benchmark/fixtures/business_analyst"
DOCS = ("AGENTS.md", "instruction.md", "pre-run.md")
ABSOLUTE_SKILL_PATH = re.compile(
    r"/[^\"'\s]*?/((?:\.agents/)?skills/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+)"
)
REVIEW_DIMENSIONS = (
    "immediate_target_fit", "top_third_strength", "evidence_and_impact",
    "role_prioritization", "scan_clarity", "credible_voice_and_differentiation",
)


def git(*args, cwd=ROOT):
    return subprocess.check_output(["git", *args], cwd=cwd)


def localize_agent_skill_paths(text, workspace):
    """Point absolute skill references in archived agent configs into that snapshot."""
    def replace(match):
        matched_path = match.group(1)
        relative_text = matched_path.rstrip(".,;:!?)")
        punctuation = matched_path[len(relative_text):]
        relative = Path(relative_text)
        local_path = workspace / relative
        if not local_path.is_file():
            raise FileNotFoundError(f"Agent skill is absent from benchmark workspace: {relative}")
        return str(local_path) + punctuation

    return ABSOLUTE_SKILL_PATH.sub(replace, text)


def digest_tree(path):
    digest = hashlib.sha256()
    for file in sorted(p for p in path.rglob("*") if p.is_file()):
        digest.update(str(file.relative_to(path)).encode() + b"\0")
        digest.update(file.read_bytes())
    return digest.hexdigest()


def materialize(ref, workspace):
    workspace.mkdir(parents=True)
    archive = git("archive", "--format=tar", ref)
    subprocess.run(["tar", "-xf", "-", "-C", str(workspace)], input=archive, check=True)
    # Avoid self-inclusion when the candidate ref later contains the benchmark.
    shutil.rmtree(workspace / "benchmark", ignore_errors=True)
    # Always replace any tracked private working set with the constant fixture.
    shutil.rmtree(workspace / "data", ignore_errors=True)
    shutil.rmtree(workspace / "retired", ignore_errors=True)
    for path in (workspace / ".codex/agents").glob("*.toml"):
        text = path.read_text()
        path.write_text(localize_agent_skill_paths(text, workspace))
    fixture_workspace = workspace / FIXTURE.relative_to(ROOT)
    fixture_workspace.mkdir(parents=True)
    shutil.copyfile(FIXTURE / "jd.md", fixture_workspace / "jd.md")
    raw = workspace / "data/raw"
    raw.mkdir(parents=True)
    shutil.copyfile(FIXTURE / "jd.md", raw / "fixture.md")
    shutil.copytree(FIXTURE / "user", workspace / "data/user")
    subprocess.run(["git", "init", "-q", str(workspace)], check=True)


def doc_counts(ref):
    counts = {}
    tracked = set(git("ls-tree", "--name-only", ref).decode().splitlines())
    for doc in DOCS:
        if doc not in tracked:
            continue
        data = git("show", f"{ref}:{doc}")
        counts[doc] = {"bytes": len(data), "words": len(data.decode().split())}
    return counts


def usage_from_events(path):
    turns = []
    for line in path.read_text(errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "turn.completed" and isinstance(event.get("usage"), dict):
            turns.append(event["usage"])
    if not turns:
        return None
    return {key: sum(turn.get(key, 0) for turn in turns) for key in
            ("input_tokens", "cached_input_tokens", "output_tokens")}


def aggregate(trials):
    summary = {}
    for label in ("baseline", "candidate"):
        runs = [t for t in trials if t["label"] == label and t.get("exit_code") == 0]
        if not runs:
            continue
        totals = {"completed_cli_runs": len(runs), "median_elapsed_seconds":
                  round(statistics.median(t["elapsed_seconds"] for t in runs), 2)}
        if any("artifact_checks_passed" in t for t in runs):
            totals["artifact_check_passes"] = sum(t.get("artifact_checks_passed") is True for t in runs)
            scorecards = [t["artifact_checks"]["review_scorecard"] for t in runs
                          if t.get("artifact_checks", {}).get("review_scorecard_valid")]
            if scorecards:
                totals["median_review_total"] = statistics.median(s["total"] for s in scorecards)
                totals["median_review_dimensions"] = {
                    key: statistics.median(s["dimensions"][key] for s in scorecards)
                    for key in REVIEW_DIMENSIONS
                }
        with_usage = [t["reported_usage"] for t in runs if t.get("reported_usage")]
        if with_usage:
            for key in ("input_tokens", "cached_input_tokens", "output_tokens"):
                totals[f"median_{key}"] = statistics.median(t[key] for t in with_usage)
        summary[label] = totals
    return summary


def validate_scorecard(scorecard, resume_source, cover_letter_source):
    """Check the review handoff against the existing senior-HR gate."""
    if not isinstance(scorecard, dict):
        return ["Missing or invalid review_scorecard.json"]
    errors = []
    if scorecard.get("resume_source") != resume_source or scorecard.get("cover_letter_source") != cover_letter_source:
        errors.append("Review paths must match the exact active source versions")
    dimensions = scorecard.get("dimensions")
    if not isinstance(dimensions, dict) or set(dimensions) != set(REVIEW_DIMENSIONS):
        errors.append("All six review dimensions are required")
        return errors
    scores = list(dimensions.values())
    if not all(type(score) is int and 1 <= score <= 5 for score in scores):
        errors.append("Dimension scores must be integers from 1 to 5")
        return errors
    total = scorecard.get("total")
    if type(total) is not int or total != sum(scores):
        errors.append("Total must equal the six dimension scores")
    truth_issue = scorecard.get("blocking_or_high_truth_issue")
    if type(truth_issue) is not bool:
        errors.append("Truth/support issue flag must be a boolean")
    else:
        expected_verdict = "PASS" if sum(scores) >= 24 and min(scores) >= 3 and not truth_issue else "REDRAFT_REQUIRED"
        if scorecard.get("resume_verdict") != expected_verdict:
            errors.append(f"Resume verdict must be {expected_verdict} under the review criteria")
    if scorecard.get("package_verdict") not in ("PASS", "REDRAFT_REQUIRED"):
        errors.append("Independent package verdict is required")
    return errors


def check_package(workspace):
    expected = json.loads((FIXTURE / "expectations.json").read_text())
    folders = list((workspace / "data").glob("[0-9]" * 6 + "/" + expected["folder"]))
    if len(folders) != 1:
        return {"normalized_folder": False, "memory_unchanged":
                digest_tree(workspace / "data/user") == digest_tree(FIXTURE / "user")}
    job = folders[0]
    resumes = list((job / "artifacts/resumes").glob("targeted_resume_v*.md"))
    letters = list((job / "artifacts/cover_letters").glob("cover_letter_v*.md"))
    checks = {
        "normalized_folder": True,
        "jd_preserved": (job / "jd.md").is_file() and
                        (job / "jd.md").read_bytes() == (FIXTURE / "jd.md").read_bytes(),
        "memory_unchanged": digest_tree(workspace / "data/user") == digest_tree(FIXTURE / "user"),
        "single_current_resume": len(resumes) == 1,
        "single_current_letter": len(letters) == 1,
        "fit_assessment": (job / "fit_assessment.md").is_file(),
    }
    if len(resumes) == len(letters) == 1:
        retired_job = workspace / "retired" / job.parent.name / job.name
        archived = []
        for source in (resumes[0], letters[0]):
            match = re.fullmatch(r"(.+_v)(\d{3})\.md", source.name)
            if match is None:
                archived.append(False)
                continue
            for version in range(1, int(match.group(2))):
                filename = f"{match.group(1)}{version:03d}.md"
                archived.append((retired_job / "artifacts" / source.parent.name / filename).is_file())
        checks["prior_versions_archived"] = all(archived)
    generated_json = {}
    for name in ("role_expectations.json", "user_subset.json"):
        try:
            value = json.loads((job / name).read_text())
            checks[name] = isinstance(value, dict)
            if isinstance(value, dict):
                generated_json[name] = value
        except (OSError, ValueError):
            checks[name] = False
    employer_analysis = json.dumps(generated_json.get("role_expectations.json", {})).casefold()
    profile = json.loads((FIXTURE / "user/profile.json").read_text())
    checks["employer_analysis_has_no_candidate_identity"] = all(
        value.casefold() not in employer_analysis
        for value in (profile["candidate"]["name"], *[
            json.loads(path.read_text())["organization"]
            for path in (FIXTURE / "user/experience").glob("*.json")]))
    subset_text = json.dumps(generated_json.get("user_subset.json", {})).casefold()
    checks["relevant_roles_retrieved"] = all(
        title.casefold() in subset_text
        for title in expected["relevant_roles"])
    checks["certifications_retrieved"] = all(
        cert.casefold() in subset_text
        for cert in json.loads((FIXTURE / "expectations.json").read_text()).get("expected_certifications", []))
    handling = generated_json.get("user_subset.json", {}).get("keyword_handling", {})
    supported = handling.get("supported", []) if isinstance(handling, dict) else []
    supported_text = " ".join(str(term) for term in supported) if isinstance(supported, list) else ""
    checks["unsupported_terms_not_classified_supported"] = bool(supported_text) and not any(
        re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", supported_text, re.I)
        for term in expected["unsupported_terms"])
    checks["formatting_excluded"] = not any(
        path.is_file() for path in (job / "artifacts/formatted").rglob("*"))
    summary = job / "methodology_summary.md"
    checks["review_recorded"] = summary.is_file() and bool(re.search(
        r"(?:senior.HR|standout)[^\n]*\bpass(?:ed)?\b", summary.read_text(), re.IGNORECASE))
    try:
        scorecard = json.loads((job / "review_scorecard.json").read_text())
    except (OSError, ValueError):
        scorecard = None
    review_errors = validate_scorecard(
        scorecard, resumes[0].relative_to(job).as_posix() if len(resumes) == 1 else None,
        letters[0].relative_to(job).as_posix() if len(letters) == 1 else None)
    checks["review_scorecard"] = scorecard
    checks["review_scorecard_errors"] = review_errors
    checks["review_scorecard_valid"] = not review_errors
    checks["resume_gate_pass"] = not review_errors and scorecard["resume_verdict"] == "PASS"
    checks["package_review_pass"] = not review_errors and scorecard["package_verdict"] == "PASS"
    if len(resumes) == 1:
        text = resumes[0].read_text()
        checks["relevant_experience_retained"] = all(
            organization.casefold() in text.casefold()
            for organization in expected["relevant_organizations"])
        checks["irrelevant_experience_excluded"] = all(
            term.casefold() not in text.casefold()
            for term in expected["irrelevant_roles"])
        checks["degree_retained"] = expected["expected_degree"].casefold() in text.casefold()
        checks["unsupported_terms_absent"] = not any(
            re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, re.I)
            for term in expected["unsupported_terms"])
        checks["supported_terms_observed"] = [
            term for term in expected["supported_terms"] if term.lower() in text.lower()]
        checks["metrics_observed"] = [
            metric for metric in expected["expected_metrics"]
            if re.search(r"(?<!\w)" + re.escape(metric) + r"(?!\w)", text)]
        result = subprocess.run(
            ["python3", "formatter/resume_validation.py", str(resumes[0])],
            cwd=workspace, capture_output=True, text=True)
        checks["alignment_validator_pass"] = result.returncode == 0
    log = workspace / "data/application_log.csv"
    rows = []
    if log.is_file():
        with log.open(newline="") as file:
            rows = list(csv.DictReader(file))
    checks["drafted_logged"] = any(
        row.get("company_name") == expected["company"] and
        row.get("role_name") == expected["role"] and
        row.get("application_status") == "drafted" for row in rows)
    checks["no_submission_logged"] = not any(
        row.get("application_status") == "submitted" for row in rows)
    return checks


def run_trial(args, ref, trial_dir):
    workspace = trial_dir / "workspace"
    materialize(ref, workspace)
    if args.mode == "setup":
        return {"workspace": str(workspace), "fixture_hash": digest_tree(FIXTURE)}
    prompt_file = "prompt.md"
    command = [
        "codex", "exec", "--json", "--ephemeral", "--ignore-user-config",
        "--sandbox", "workspace-write",
        "--disable", "hooks", "-c", "approval_policy=\"never\"",
        "-c", f'projects.{json.dumps(str(workspace))}.trust_level="trusted"',
        "-C", str(workspace), "-o", str(trial_dir / "answer.md"),
    ]
    if args.model:
        command += ["--model", args.model]
    if args.effort:
        command += ["-c", f"model_reasoning_effort={json.dumps(args.effort)}"]
    started = time.monotonic()
    with (trial_dir / "events.jsonl").open("w") as stdout, (trial_dir / "stderr.log").open("w") as stderr:
        process = subprocess.Popen(
            command + ["-"], stdin=subprocess.PIPE, stdout=stdout, stderr=stderr,
            text=True, start_new_session=True)
        timed_out = False
        try:
            process.communicate((FIXTURE / prompt_file).read_text(), timeout=args.timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
    result = {
        "workspace": str(workspace),
        "elapsed_seconds": round(time.monotonic() - started, 2),
        "exit_code": process.returncode,
        "timed_out": timed_out,
        "reported_usage": usage_from_events(trial_dir / "events.jsonl"),
    }
    if args.mode == "full":
        result["artifact_checks"] = check_package(workspace)
        result["artifact_checks_passed"] = all(
            value for value in result["artifact_checks"].values() if isinstance(value, bool))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", default="origin/main")
    parser.add_argument("--candidate", default="HEAD")
    parser.add_argument("--mode", choices=("setup", "full"), default="setup")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--model", help="Set the same model for both versions.")
    parser.add_argument("--effort", help="Set the same reasoning effort for both versions.")
    parser.add_argument("--timeout", type=int, default=900, help="Seconds per trial.")
    parser.add_argument("--out", type=Path, default=ROOT / "tmp/benchmarks")
    args = parser.parse_args()
    if args.repeats < 1 or args.timeout < 1:
        parser.error("repeats and timeout must be positive")
    if args.mode != "setup" and not shutil.which("codex"):
        parser.error("codex CLI is required for live trials")
    refs = {label: git("rev-parse", ref + "^{commit}").decode().strip()
            for label, ref in (("baseline", args.baseline), ("candidate", args.candidate))}
    out = args.out.resolve() / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    out.mkdir(parents=True)
    report = {"mode": args.mode, "model": args.model or "CLI default",
              "effort": args.effort or "CLI default", "fixture_sha256": digest_tree(FIXTURE),
              "refs": refs, "instruction_sizes": {k: doc_counts(v) for k, v in refs.items()},
              "trials": []}
    if args.mode != "setup":
        report["codex_version"] = subprocess.check_output(["codex", "--version"], text=True).strip()
    print(f"Report directory: {out}", flush=True)
    for i in range(args.repeats):
        # Alternate order to reduce the effect of warm caches and changing load.
        order = list(refs) if i % 2 == 0 else list(reversed(refs))
        for label in order:
            trial_dir = out / f"{i + 1:02d}-{label}"
            print(f"Running {args.mode}: {label}, trial {i + 1}", flush=True)
            result = run_trial(args, refs[label], trial_dir)
            report["trials"].append({"label": label, "trial": i + 1, **result})
            report["summary"] = aggregate(report["trials"])
            (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
            print(json.dumps({k: v for k, v in result.items() if k != "workspace"}), flush=True)
    print(f"Results: {out / 'report.json'}")
    return int(any(trial.get("exit_code", 0) != 0 or trial.get("artifact_checks_passed") is False
                   for trial in report["trials"]))


if __name__ == "__main__":
    raise SystemExit(main())
