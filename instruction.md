# Targeted Application Workflow

Follow the assigned specialist skill at each stage. See [pre-run.md](pre-run.md) for tool dependencies and commands.

## Intake and inputs

Normalize each new posting from `data/raw/*.md` before drafting:

1. Infer the company and role from the posting, then create `data/YYYYMM/company_role_title/` using the current month and concise lowercase snake case. Use the raw filename only if it clearly matches the company and role.
2. Preserve the original posting as `jd.md`. Copy or move the raw file into the normalized folder.
3. Create `methodology_summary.md` with the source, company, role, normalized path, and job-specific notes as work progresses.

Reuse existing job folders (`jd.md` or `job_description.md`), active artifacts, and relevant role analyses.

Candidate facts and display/voice preferences come from the registered files in `data/user/index.json`. Follow `.agents/skills/user-json-memory/SKILL.md`.

## Artifact lifecycle

```text
data/YYYYMM/company_role_title/
  jd.md
  role_expectations.json
  fit_assessment.md
  user_subset.json
  methodology_summary.md
  artifacts/
    resumes/
      targeted_resume_v001.md
      chronological_resume_v001.md
    cover_letters/
      cover_letter_v001.md
    formatted/
      resume_<user_name>.docx
      resume_<user_name>.pdf
      cover_letter_<user_name>.docx
      cover_letter_<user_name>.pdf
```

- Keep one active Markdown source per artifact family. For revisions, rewrites, or format changes, inspect the current source and use it with the user's comments unless a fresh rewrite is requested. Move it to the matching `retired/YYYYMM/company_role_title/artifacts/{resumes,cover_letters}/` path, preserving its filename, before writing the next zero-padded version. Never overwrite versions.
- Retire only superseded resume and letter sources. Preserve analysis, JD, notes, formatted deliverables, and memory. Use `retired/` only for explicitly requested historical comparison or recovery.
- Keep source directories Markdown-only and `artifacts/formatted/` limited to current, stable DOCX/PDF files. Remove obsolete formatted copies and record revision reasons.

## Delegated workflow

The parent dispatches stages sequentially using the named agents. Reuse the same writer for revisions and assign each artifact to one writer. Require paths, facts, assumptions, validation results, and blockers at each handoff.

Retry an agent startup failure once. The parent may complete a non-review stage directly, preserving its boundaries and recording the fallback. If reviewer startup fails again, try an isolated reviewer session. If independent review remains unavailable, stop at the gate and record the blocker.

### 1. Evaluate the JD

`job_description_evaluator` — `.agents/skills/job-description-evaluation/SKILL.md`

Create employer-only `role_expectations.json` per the skill, including posting metadata, expectations, marked inferences, and concise JD-only keywords.

### 2. Match candidate evidence

`candidate_evidence_librarian` — `.agents/skills/candidate-evidence-retrieval/SKILL.md`

Use the JD, role expectations, and memory to produce `user_subset.json`. The parent records `fit_assessment.md` from the handoffs, explaining direct matches, adjacent matches, and gaps. Score fit against requirements when useful.

Retain direct and materially relevant adjacent roles, including different job titles. Omit unrelated roles unless the user requests all jobs. Preserve factual anchors and keyword classifications per the skill. Ask targeted questions for material gaps.

### 3. Draft and independently review the resume

- `resume_writer` — `.agents/skills/resume-writer/SKILL.md`
- `application_reviewer` — `.agents/skills/application-review/SKILL.md`

Build `resume_plan` and `voice_brief` from `user_subset.json` before drafting. Write experience and projects first, retaining selected roles with distinct relevant evidence. Derive the profile and skills from that evidence.

Run the alignment validator on every draft (see pre-run.md). Fix actionable failures and rerun until it passes before review. Justify keyword variants, omissions, and coverage changes per the writer skill. If blocked by missing evidence, ask the user.

Require independent senior-HR `PASS` for the exact active version. On `REDRAFT_REQUIRED`, return prioritized findings to the same writer for a substantive, evidence-safe revision and repeat validation and review. Limit to two reviewer-led redrafts (three drafts total). Ask for specific missing evidence if it prevents a pass.

### 4. Draft and review the cover letter when requested or needed

`cover_letter_writer` — `.agents/skills/cover-letter-writer/SKILL.md`

Draft only after resume `PASS`, using that exact version, role expectations, and candidate subset. Follow the letter skill for consistent, supported claims.

For a complete package, require `application_reviewer` to approve both current sources for accuracy and alignment. Resolve findings and repeat review as needed. Resume-only requests require only the resume gate.

### 5. Finalize the requested artifacts

`application_finisher` — `.agents/skills/application-finalization/SKILL.md`

Apply only parent-approved corrections. Resume wording/content changes after `PASS` require another independent standout review before formatting or delivery. Formatting-only changes are exempt.

Format in the same workflow pass with alignment validation enabled (see pre-run.md). Use `--force` only with explicit user approval. Resolve PDF conversion failures via the existing tool or repo-native fallback unless the user accepts incomplete formats. Verify current DOCX/PDF outputs and visually check PDFs for layout issues, including stranded section or role headings.

### 6. Prepare the live application when requested

- Follow Browser Control in pre-run.md. Confirm company, role, required fields, questions, and upload slots. Attach approved current deliverables and ask for missing personal or eligibility answers.
- **The user reviews and submits by default.** Leave the completed form ready for review. Submit only with explicit authorization for that application. Review the filled form first and verify the live site's submission confirmation.
- If browser interaction is blocked, finish the materials and report what remains.

### 7. Record outcomes, including blocked runs

- Record source, company/role, normalized and artifact paths, revision reasons, fit, positioning, gaps, assumptions, review verdict/attempts, blockers, and form outcome in `methodology_summary.md`.
- Use `.agents/skills/application-log/SKILL.md` for new applications and status changes in `data/application_log.csv`. Record `drafted` once a draft exists, including offline or incomplete-review work. Log `submitted` only with live-site or user confirmation.
- Update durable, application-neutral memory only on request, using the memory skill and its validation commands. Keep targeting in the job folder.
- Confirm generated JSON parses and requested artifacts have completed their applicable review and validation before delivery.

## Private Git policy

Keep reusable tooling, instructions, formatters, and skills in the public repo. Personal data and application artifacts (including raw JDs, analyses, resumes, letters, methodology notes, and application history) belong in private storage. Keep `data/` as a separate private Git working set and `retired/`, `config.json`, `user.json`, `jobs/`, `drafts/`, `accepted/`, `inputs/`, and `private-applications/` out of public Git history. If private files were already tracked publicly, remove them from the public index before publishing while preserving local copies.

In the private data repo, organize history by job folder, ignore raw JDs and analysis JSON, and track generated resume/CV and letter sources, fit assessments, methodology notes, and application history.
