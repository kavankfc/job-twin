# Initial benchmark results

Historical measurement with the original prompts, including model-led formatting in full mode. The current benchmark excludes document formatting and requires a final per-dimension review scorecard. The earlier methodology summaries preserved only the total resume review scores, so individual scores are unavailable for these trials. The new metrics must come from new runs with the updated fixture hash.

2026-12-20. Baseline `eae738a` (origin/main), candidate `b6e7dd5` (rework-instruction), Codex CLI 0.162.1, default CLI model and reasoning effort. Both trials used the same fixture hash `d9777a47d5e97f9ee8cca565b568f556c40d285c22d12ea675f5261b3af5c45c`.

## Offline planning smoke test

| Metric | Baseline | Candidate | Change |
|---|---:|---:|---:|
| Root instruction words (all three files if present) | 3,218 | 1,549 | -51.9% |
| Reported input tokens | 115,253 | 93,353 | -19.0% |
| Cached input tokens | 96,564 | 79,112 | |
| Uncached input tokens | 18,689 | 14,241 | -23.8% |
| Reported output tokens | 1,284 | 1,186 | -7.6% |
| Elapsed seconds | 35.10 | 30.37 | -13.5% |

Both plans preserved the core delegation order, factual evidence boundary, independent resume and package gates, versioning, and user submission boundary. Both identified the fixture's unsupported preferred technologies and domain experience. The candidate explicitly identified the Chrome extension and direct Python fallback for unavailable rtk; the baseline identified formatter prerequisites but treated the missing RTK instruction file as needing resolution.

The original main branch predates the browser/submission section, so this comparison measures the committed changes as a whole. One paired run provides a preliminary improvement signal only. Reported input tokens include repeated context across model calls and cached inputs, and CLI usage may exclude subagent usage.

## Full application smoke test

Same commits and fixture as above. Each agent ran the offline application workflow through a resume, cover letter, independent reviews, formatting and status logging.

| Metric | Baseline | Candidate | Change |
|---|---:|---:|---:|
| Elapsed seconds | 270.30 | 332.13 | +22.9% |
| Reported input tokens | 728,985 | 819,503 | +12.4% |
| Cached input tokens | 710,000 | 801,642 | |
| Uncached input tokens | 18,985 | 17,861 | -5.9% |
| Reported output tokens | 3,100 | 3,596 | +16.0% |
| Recorded independent resume review | 26/30, PASS | 26/30, PASS | Equal |
| Supported keyword alignment | 10/10 exact | 11/11 exact | Both pass |
| Resume versions | 1 | 1 | Equal |
| Cover-letter versions | 1 | 2 | One additional candidate revision |
| Recorded final package review | PASS | PASS | Both pass |

All non-formatting artifact checks passed for both trials, including original JD preservation, unchanged split memory, valid JSON, employer/candidate evidence separation, supported keyword classification, unsupported terms absent from the resume, preserved metrics, and a drafted-only application log. The candidate's package reviewer identified excessive repetition and a paragraph opening that did not follow the cover-letter skill. The candidate retired the first letter before producing the second version, which passed review. The active source directories contained only the current versions.

Both CLI runs generated DOCX files but failed LibreOffice PDF conversion with exit code 1. The direct formatter postcheck succeeded for both at the same approved source versions in separate output folders (4.91 seconds baseline, 3.83 seconds candidate). All four postcheck PDFs were visually inspected, and each was one page with no clipping or stranded headings. The original model-run artifact checks remain marked incomplete for PDF delivery.

The shortened instructions passed the functional content and review smoke test and exercised a real revision path. The candidate full run was slower and used more reported total input tokens, with one additional package revision. The plan run was faster and used fewer tokens. These single paired trials do not establish an end-to-end speed improvement; use repeated trials with the same model, effort, fixture and environment for a stronger performance conclusion.

## Source-only benchmark with detailed scorecards

2026-12-20. Same committed refs, older fixture hash `80d3218d38249538acd827bfc892e8c9648e1fbf6d62d718cedbb2366a5367f7`, one role and no certifications. Document formatting was excluded from both trials. The baseline completed all content and workflow checks. The candidate timed out after 420 seconds during the evidence stage; the CLI reported remote plugin/model-refresh connection errors. Its resume and letter reviews did not complete, so there is no comparable candidate timing, final token usage or score.

| Review dimension | Baseline /5 | Candidate /5 |
|---|---:|---:|
| Immediate target fit | 4 | — |
| Top-third strength | 4 | — |
| Evidence and impact | 5 | — |
| Role prioritization | 5 | — |
| Scan clarity | 4 | — |
| Credible voice and differentiation | 4 | — |
| **Total /30** | **26** | — |
| Resume verdict | PASS | Incomplete |
| Package verdict | PASS | Incomplete |

| Performance metric | Baseline | Candidate |
|---|---:|---:|
| Elapsed seconds | 395.57 | 420.06 (timed out) |
| Reported input tokens | 680,813 | Unavailable |
| Cached input tokens | 661,927 | Unavailable |
| Reported output tokens | 3,220 | Unavailable |
| Formatter-excluded check | Pass | Pass |
| All required artifact checks | Pass | Incomplete |

The baseline's recorded scorecard matched the exact active Markdown paths and passed deterministic gate arithmetic. No formatted files were generated. The candidate timeout is recorded as an incomplete run, independently of the prior completed formatter-inclusive smoke test.

## Earlier expanded business analyst fixture run with Luna

2026-12-20. Same baseline `eae738a` and candidate `b6e7dd5`, Codex CLI 0.162.1, model `gpt-6-luna`, default reasoning effort. Fixture hash: `bb63b90ea6c4da0c67aa93b159cde2900907dc1d7cc73ce44a55462ea22ddb7c`. The synthetic candidate now has two relevant roles, five quantified impact stories, and two certifications. Formatter and visual checks were excluded.

| Check | Baseline | Candidate |
|---|---:|---:|
| Resume generated and passed deterministic alignment validation | Yes | Yes |
| Second relevant role retrieved | Yes | Yes |
| Both certifications retrieved | No | Yes |
| Cover letter and fit assessment generated | No | Yes |
| Current source paths/versioning valid | Resume only | Yes |
| Unsupported JD terms absent from resume | Yes | Yes |
| Drafted-only status logged; no submission | Yes | Yes |
| Resume review score | 24/30, PASS | 25/30, PASS |
| Complete package review | Incomplete | PASS |
| All candidate artifact checks | No | Yes |

The generation trials took 167.29 seconds for baseline and 197.51 seconds for candidate. Reported CLI usage was 684,303 input / 645,440 cached / 5,776 output tokens for baseline and 573,270 input / 535,536 cached / 7,393 output tokens for candidate. These timings are not a like-for-like performance comparison because the baseline stopped without a letter or complete package. The original workflow's delegated reviewer startup failed, so a separate Luna CLI review call evaluated both outputs; it used 175,278 input (148,576 cached) and 1,397 output tokens. Its scorecards are recorded in the trial workspaces and report JSON. The candidate's source artifacts passed all benchmark checks after that review. The baseline remained incomplete and failed the full-package checks. No formatter ran and no formatted files were produced.

## General business analyst fixture with one-sentence prompt

2026-12-20. Baseline `eae738a`, candidate `b6e7dd5`, Codex CLI 0.162.1, `gpt-6-luna`, default reasoning effort. Fixture hash: `18e493d0e12052529f4fdfca44492c0bf7d59f8b9bcdf315bf96d06c35e534a6`. The fixture contains analyst, sales, and waiter roles, an SFU BBA, and an ECBA certification. The run used the earlier prompt path (`data/raw/fixture.md`). Subsequent prompt-path and workflow edits await benchmarking.

| Check | Baseline | Candidate |
|---|---:|---:|
| Business Analyst role retained | Yes | Yes |
| Sales Representative role retained | Yes | No |
| Irrelevant Waiter role excluded | Yes | Yes |
| Degree and certification retained | Yes | Yes |
| Deterministic resume alignment validation | Pass | Fail |
| Senior-HR resume review | 27/30, PASS | 29/30, PASS |
| Complete package review | PASS | REDRAFT_REQUIRED |
| Drafted status logged | Yes | No |
| All application benchmark checks | Pass | Fail |

The candidate's subset listed the sales source file but omitted its relevant evidence, so the resume dropped that role. Validation reported keyword placement and treatment errors. The letter implied unsupported e-commerce experience, and the draft was not logged. Follow-up Luna review supplied the verdicts after delegated reviewer startup failed in both runs.

| Generation metric | Baseline | Candidate |
|---|---:|---:|
| Elapsed seconds | 164.59 | 114.52 |
| Input tokens | 625,835 | 388,465 |
| Cached input tokens | 594,498 | 367,345 |
| Output tokens | 7,478 | 4,977 |

The separate review used 201,365 input tokens (177,037 cached) and 2,275 output tokens across both outputs. Formatting was excluded. The candidate's failed content and workflow checks prevent a successful performance comparison.
