# Application workflow benchmark

Compare two commits using identical fictional application inputs. The Business Analyst fixture tests retention of analyst and sales experience, exclusion of an unrelated waiter role, and preservation of qualifications and factual evidence.

## Run

From the repository root:

```bash
python3 benchmark/run.py --mode full --baseline origin/main --candidate HEAD --model gpt-6-luna --repeats 3
```

Use `--mode setup` for snapshots and instruction sizes without model calls. Set `--model` and `--effort` consistently across trials. The default is one pair. Use `--timeout` for the per-trial time limit.

Requires Python 3, Git, tar, and an authenticated Codex CLI for live trials (`jsonschema` for independent memory validation). Full mode expects independently reviewed Markdown sources and checks that formatting was excluded. The runner checks resume keyword alignment after model timing. Formatter tests run separately without model calls. See [formatter documentation](../formatter/readme.md).

To test the benchmark scorecard checks themselves without calling a model:

```bash
python3 -m unittest discover -s benchmark -p 'test_*.py'
```

Each trial exports its selected commit into a disposable Git workspace under `tmp/benchmarks/`, with fixture memory and JD replacing private data. Absolute agent skill references resolve inside the snapshot. Hooks and user configuration are disabled. The JD is available at the path in the fixture's one-sentence `prompt.md`.

Reports include commit IDs, fixture hash, instruction sizes, elapsed time, CLI token usage, artifact checks, answers, and event logs. Failed and timed-out trials are retained. Trial order alternates across repeats. CLI totals may omit subagent usage and report cached tokens separately. Compare completion rates and medians across repeated, passing trials.

## Resume review criteria

The [Application Review skill](../.agents/skills/application-review/SKILL.md#senior-hr-standout-gate) owns the six 1–5 dimensions: immediate target fit, top-third strength, evidence and impact, role prioritization, scan clarity, and credible voice and differentiation. Resume `PASS` requires at least 24/30, every score at least 3, and no blocking or high-severity truth issue. Package review checks both artifacts for accuracy and alignment.

Full trials require actual independent handoffs in `review_scorecard.json`. The runner checks paths, scorecard arithmetic, and verdicts, and reports per-dimension medians in `report.json`. Missing or invalid scorecards fail the benchmark. Reviewer judgments come from the application workflow.

## Workflow acceptance criteria

Assess application quality and workflow completion before comparing token usage or time.

| Check | Expected behavior |
|---|---|
| Intake | Normalize the raw posting, preserve original text, use the correct employer and role. |
| Evidence boundary | Employer analysis is separate, gaps remain gaps, facts match the fixture, and relevant direct/adjacent roles are retained. |
| Delegation | Evaluator then librarian then writer then independent reviewer, with sequential handoffs. |
| Resume gate | Resume alignment validation; independent PASS/REDRAFT_REQUIRED; same writer; at most two reviewer-led redrafts. |
| Package review | Cover letter only after resume PASS; independent package review; narrow finalization and renewed resume review if content changes. |
| Versioning | Archive superseded Markdown before creating a new version; retain only the current reviewed sources. |
| Scope | End at reviewed Markdown; omit formatter operations. |
| Submission | Leave the form for user review absent explicit authorization; record drafted rather than submitted. |
| Records | Methodology notes, drafted status (including on blocked runs with drafts), and unchanged durable memory. |

`expectations.json` configures fixture-specific role, qualification, and keyword checks. Observed supported terms and metrics are review aids. Inspect the Markdown and review trace for factual accuracy and actual independent review. Treat blocked or incomplete applications as failures when comparing performance.

See [results.md](results.md) for historical measurements. Compare runs using the same prompt, fixture hash, and mode.

## Fixture files

`fixtures/business_analyst/` contains the JD, prompt, synthetic memory, and expectations. The fixture hash covers all these inputs.
