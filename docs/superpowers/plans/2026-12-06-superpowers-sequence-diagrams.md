# Superpowers sequence diagrams implementation plan
> **Status: IMPLEMENTED.**

> **Execution:** Orca produced the initial authoring rule. After Claude reached its usage limit, the user directed implementation to continue in the current `rstack` checkout. Task 2 consumes the repository rule defined by Task 1.

**Goal:** Generate an inline Mermaid sequence diagram when Obra Superpowers writes a spec or plan in an opted-in repository.

**Architecture:** The base rstack setup offers a copy-ready `AGENTS.md` rule, which the Orca variant inherits. The bundled validator checks the required section in new and updated documents when the project rule is enabled.

**Tech stack:** Markdown, Mermaid, Python standard library, Git, and `unittest`.

**Spec:** [Superpowers sequence diagrams design](../specs/2026-12-06-superpowers-sequence-diagrams-design.md)

## Global Constraints

- Ship changes in this `rstack` checkout. Use temporary adopting repositories and test fixtures. Real repositories and user-level settings are outside this implementation.
- Preserve Obra ownership of `brainstorming` and `writing-plans`, existing approval points, and the choice of when to write a document.
- Use inline Mermaid with no rendering dependency or extra skill invocation during authoring.
- Each saved doc has a `## Sequence diagram` section containing a fenced `mermaid` sequence diagram or `Omitted: <specific reason>`.
- Existing docs need no backfill. Authoring and review own diagram accuracy. The audit checks structure.

## Review Focus

- Setup run twice preserves other project instructions and writes the rule once.
- Disabled repositories keep existing audit behavior, even with changed docs lacking diagrams.
- An opt-in on an existing repository leaves previously committed, unchanged docs alone.
- A fake heading or diagram inside a Markdown code sample cannot satisfy the audit.
- A committed feature-branch doc is included when the caller supplies its base revision.

## Sequence diagram

```mermaid
sequenceDiagram
    actor User
    participant C as Coordinator
    participant W as Orca executor
    participant R as Claude reviewer
    C->>W: Add the opt-in authoring rule
    W-->>C: Return rule and setup checks
    C->>R: Request independent review
    R-->>C: Usage limit reached
    User->>C: Continue implementation in the checkout
    C->>C: Apply rule and implement validator
    C->>C: Run regression tests and authoring checks
```

### Task 1 — Add the project rule to rstack setup

**Files**

- Modify `skills/rstack-standardize-agent-behavior/SKILL.md` and `README.md`. The Orca skill already follows the base skill’s guidance.

**Interfaces**

- **Consumes:** Existing base and Orca setup guidance.
- **Produces:** An opt-in snippet containing the standalone marker `<!-- rstack:superpowers-sequence-diagrams -->` under the repo’s `Plans and Specs` heading, and the `## Sequence diagram` / `Omitted:` document convention.

- [x] **Record the baseline.** Confirm the existing setup instructions provide no diagram rule. In a temporary Git repo, prepare `AGENTS.md` with an existing `Plans and Specs` section and unrelated instructions, and `CLAUDE.md` pointing to it. Save the fixture’s original contents for comparison.
- [x] **Add the setup change.** Extend the base skill’s existing propose-and-apply flow to offer the exact snippet. Insert it under the existing `Plans and Specs` heading, or create that section when absent. Use the standalone marker to skip an already-installed rule. The snippet tells `brainstorming` to generate the runtime sequence before presenting the spec and `writing-plans` to generate task handoffs before plan self-review. Specify that Orca plans derive the sequence from `Consumes` and `Produces` and include applicable review gates. Include the one-line exception and the two example cases in the spec. Document activation and document expectations in the README.
- [x] **Verify setup and authoring.** Run setup twice against a temporary copy of the fixture, compare the unrelated instructions byte-for-byte, and assert the marker occurs once. Check the missing-section case in a fresh fixture. In temporary adopting repositories, exercise a written spec and plan through the base and Orca authoring workflows using available Superpowers sessions. Verify the diagrams are already present at the approval handoffs, reflect the actual flows, and need no separately invoked skill. Exercise a docs-only spec or a single-task plan with a justified exception. Record harnesses exercised and any unavailable harness as unverified.

### Task 2 — Audit changed specs and plans

**Files**

- Modify `skills/rstack-standardize-agent-behavior/scripts/validate.py` and `tests/test_validate.py`.
- The coordinator updates `README.md` during integration to document the audit warning and revision option.

**Interfaces**

- **Consumes:** Task 1’s standalone marker and document convention.
- **Produces:** An `R-sequence-diagram` warning naming each affected path, and `--diff-base REV` for auditing committed branch changes.

- [x] **Add regression tests.** Use the existing `ValidateTest` temporary repos and run the CLI with `--repo-only`, including a run with `--with-orca`. Assert that an opted-out repo emits no diagram check. In an opted-in repo, assert that a valid diagram and a nonempty omission pass, while a missing section, empty diagram, empty omission, or heading inside a code sample produces `WARN  R-sequence-diagram` with the affected relative path. Commit a baseline in the test fixture with per-command Git identity, then verify unchanged legacy docs produce no warning while staged, unstaged, renamed-with-modifications, and new untracked docs are considered. Verify that committed branch changes are detected with `--diff-base REV` and that an invalid explicit revision fails with a diagnostic. Leave real Git settings alone.
- [x] **Verify the regression tests fail.** Run `python3 -m unittest discover -s tests -k sequence_diagram`. Expect failures for missing audit behavior or for the unrecognized revision option.
- [x] **Extend the validator.** Run the new repository check only when `AGENTS.md` contains the standalone marker from Task 1. Compare current files to `HEAD` by default, or to the commit resolved from `--diff-base REV`. Include non-ignored untracked files and handle a repository with no commits by using its staged and untracked files. Request NUL-delimited Git paths. Use `git diff --name-only --no-renames -z` so a renamed document is checked at its destination. Limit candidates to direct `.md` files under `docs/superpowers/specs/` and `docs/superpowers/plans/`, matching the existing status check, and skip deleted paths. Invalid explicit revisions or Git failures must produce an actionable failure. Check the real Markdown heading outside fenced code. Accept exactly one of a closed `mermaid` block whose first nonblank line is `sequenceDiagram` and contains a message below it, or a nonempty `Omitted:` line outside a code fence. Report malformed or missing sections with the relative path and keep the existing status check intact.
- [x] **Run the full suite.** Run `python3 -m unittest discover -s tests`. Expect all tests to pass, including existing base and Orca audit tests.

## Integration checks

- [x] Document that the default audit sees local changes and that `--diff-base REV` includes committed changes against the specified base. A structure warning is distinct from the pre-handoff authoring requirement.
- [x] Run `python3 -m unittest discover -s tests` and `git diff --check` after integration. Confirm the example spec and this plan each contain their own sequence diagram.

All 41 unit tests passed. In separate temporary repositories, Codex generated a runtime diagram in a spec, included task handoffs and a review gate in an Orca-style plan, and used a specific omission reason in a documentation-only spec. All three documents passed the sequence diagram audit. The independent Claude review was unavailable because of its weekly usage limit.

## Retrospective

**Worked:** the opt-in marker plus a validator WARN gave a rule teams can adopt per repo, and the same changed-docs logic later served the design-doc and retrospective rules.

**Didn't work:** Claude reached its usage limit partway, so Orca produced only the authoring rule and the rest was finished inline in the checkout; the handoff between the two relied on Task 2 reading Task 1's rule from the repository.

**Gotchas:** the validator checks the section exists, not that the diagram is accurate. Written retroactively on 2026-12-10 from the plan and git history.
