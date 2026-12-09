# Retrospective memory

> **Status: IMPLEMENTED.**

> **Execution:** `superpowers:executing-plans` inline. One task. Review runs on a different vendor from Execution.

**Goal:** Add an opt-in rule that makes each IMPLEMENTED plan end with a short `## Retrospective` and makes new plans read a few earlier ones.

**Architecture:** The plans are the memory. A rule in `SKILL.md` carries the marker `<!-- rskills:superpowers-retrospectives -->`; the validator's `R-retrospective` WARN reuses the changed-docs logic of `R-sequence-diagram` and `R-design-doc`. No script, dependency, or tool is added.

**Spec:** The request that started this branch (no spec file; the conversation settled the design).

## Global Constraints

- Marker: `<!-- rskills:superpowers-retrospectives -->`. Check level: WARN. Active only when the marker is a line of `AGENTS.md`.
- Retrospective: `## Retrospective`, under 150 words, sections what worked, what didn't work (required), gotchas. System facts only, never secrets.
- Recall: read at most 3, none if none match; order is same folder, co-changed folders, then `libs/` or `infra/`; note each one's date.
- In Orca the coordinator writes the retrospective once, after all tasks pass review.
- Verify with `python3 -m unittest discover -s tests` and `git diff --check`.

## Review Focus

- A heading inside a code fence or HTML comment must not count; the check must not flag specs, unchanged plans, or plans not IMPLEMENTED.
- The check must honour `--diff-base` and still run when only the retrospective marker is present (no diagram or design-doc rule).
- A repo without the marker sees no `R-retrospective` line at all.
- `SKILL.md` and README must state the same rule as the marker text.

### Task 1: Rule, check, tests, docs

**Files:**
- Modify: `skills/rskills-standardize-agent-behavior/scripts/validate.py` (`check_retrospectives`, `repo_checks`)
- Modify: `tests/test_validate.py`
- Modify: `skills/rskills-standardize-agent-behavior/SKILL.md` (section "Opt-in retrospective memory rule")
- Modify: `README.md` (section "Retrospective memory (opt-in)")
- Create: `.gitignore` (`__pycache__/`)

**Interfaces:**
- Produces: `check_retrospectives(r, docs, repo)` emitting `R-retrospective` WARN, one problem per changed IMPLEMENTED plan lacking a live `## Retrospective` heading.

- [ ] **Step 1: Tests.** `test_retrospective_check_is_opt_in` (no marker, IMPLEMENTED plan without retro: exit 0, no `R-retrospective` in output). `test_retrospective_checks_changed_implemented_plans_only`: no-retro warns, with-retro passes, fenced heading warns, IN PROGRESS, spec, and unchanged plan ignored.
- [ ] **Step 2: Watch them fail.** Disable the check (stub `check_retrospectives` to a no-op) and run the two tests; the second must fail.
- [ ] **Step 3: Restore the check; run `python3 -m unittest discover -s tests`.** Expected: all pass.
- [ ] **Step 4: Docs.** Verify `SKILL.md` and README line by line against Global Constraints.
- [ ] **Step 5: Audit.** Run the validator on this repo; expect no findings beyond the missing AGENTS.md/CLAUDE.md.
- [ ] **Step 6: Review** on a different vendor than Execution; fix findings; set Status to IMPLEMENTED and append `## Retrospective`.

## Retrospective

**Worked:** the draft matched the spec almost line for line; the shared `changed_docs_or_fail` and `live_markdown` made the check 11 lines. Stubbing the check proved the behavior test fails without it.

**Didn't work:** the Codex review hit its usage limit, so the review ran on a fresh Claude Opus agent, same vendor as Execution, by the user's choice. The review found no Critical or Important issues.

**Gotchas:** the repo had no `.gitignore`, so `tests/__pycache__/` reappears after every test run. The opt-in test passes with the check stubbed, by design. No test covers an HTML-comment heading or `--diff-base` for this check; both ride on shared code.
