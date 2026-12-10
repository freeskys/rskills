# Orca audit fixes

> **Status: IMPLEMENTED.**

> **Execution:** Orca orchestration runs the independent tasks in child worktrees with cross-vendor review.

**Goal:** Fix the four findings from the Orca documentation audit.

**Architecture:** Keep the Python validator offline. Verify live readiness and worker options in the Orca skill. Keep review gates and commit handoff in the coordinator workflow.

## Global Constraints

- Preserve base-mode behavior and supported harnesses. Add no dependencies.
- Executors edit only their assigned files. The coordinator owns both global instruction files and this plan.
- Verify with `python3 -m unittest discover -s tests` and `git diff --check`.

## Review Focus

- A single-agent audit rejects a missing or malformed local model table and still skips cross-host pairing.
- Model rows can omit outer Markdown pipes. A missing or reordered header must still be reported.
- The static validator remains useful offline. Preflight makes missing runtime or skill guide visible.
- Catalog availability does not imply OpenCode can use an explicit model in a new child worktree, or apply an effort override.
- Explicit launch overrides require runtime support. An Orca retry can inherit the previous override.
- A successful executor or reviewer dispatch alone cannot release a dependent. Reviewed prerequisite commits must be available to the dependent checkout.

## Sequence diagram

```mermaid
sequenceDiagram
    participant C as Coordinator
    participant O as Orca
    participant E as Executor
    participant R as Reviewer
    C->>O: Create tasks and gate dependents
    O->>E: Start prerequisite
    E->>C: Report result and commit
    C->>R: Request review of exact commit
    R->>C: Report explicit verdict
    C->>C: Integrate the approved commit
    C->>O: Resolve gate and launch from integrated ref
```

## Task 1: Validate each selected model table

**Files:** `skills/rstack-standardize-agent-behavior/scripts/validate.py`, `tests/test_validate.py`.

**Interfaces:** Consumes the existing routing file model tables. Produces local rows validated per selected agent before comparing both tables.

- [x] Add regressions for an empty table and an incomplete row in a single-agent Orca audit. Keep the cross-agent mismatch and valid single-agent cases.
- [x] Run those tests before the change and confirm the malformed inputs currently pass the validator.
- [x] Validate the required rows for each selected agent when Orca mode is on. Report the affected file and row. Compare matching tables only when both are valid and in scope. Preserve base and other agent behavior.
- [x] Run verification and report the worker commit.

## Task 2: Document runtime and launch compatibility

**Files:** `README.md`, `skills/rstack-standardize-agent-behavior-with-orca/SKILL.md`, `skills/rstack-changes-model/SKILL.md`.

**Interfaces:** Consumes the official Orca skill-loading and launch contract. Produces copy-ready preflight and model-selection instructions.

- [x] Check the existing text against the missing-runtime fixture and OpenCode new-child and effort examples from the audit.
- [x] Require the version-matched Orca guide and a successful `status --json` against the intended runtime before declaring live readiness. Keep static validation available offline.
- [x] Require compatibility for the actual agent, model, effort, host, and worktree mode before saving a role override. Cover the documented OpenCode limits and compare requested and effective launch settings using the Orca receipt. Align the README promises and avoid an implicit model fallback.
- [x] Verify the instructions against Orca CLI help and official documentation, run repo checks, and report the worker commit.

## Coordinator integration

- [x] Update the matching Orca coordinator sections in `~/.codex/AGENTS.md` and `~/.claude/CLAUDE.md` to gate dependents before prerequisites start, require an explicit review pass, integrate the reviewed commit, and use a checkout containing it before releasing the dependent. Keep the user’s existing routing and pairing.
- [x] Integrate reviewed changes, run the full suite, and arrange whole-change review. Leave the user's branch changes uncommitted.

## Retrospective

**Worked:** splitting the validator and docs fixes into separate tasks let them run in parallel; the full suite (58 tests) and the repo audit passed before integration.

**Didn't work:** the first validator change compared Orca model tables before checking that each table was well formed, so it needed a follow-up fix (6a2c206, "check each Orca model table before comparing them").

**Gotchas:** model tables may omit outer pipes, so a missing or reordered header must still be reported. Written retroactively on 2026-12-10 from the plan and git history.
