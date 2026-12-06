# Superpowers sequence diagrams
> **Status: IMPLEMENTED.**

## Goal

When Obra Superpowers writes a spec or implementation plan in an adopting repository, the document should include an inline Mermaid sequence diagram that the user can review before approving it. A one-line explanation is sufficient when a sequence would add no useful information.

## Approaches

- **Install a project instruction through the existing rskills setup.** This is the agreed approach. It gives both Superpowers skills the same authoring rule and works with the project instructions that adopting repos already maintain.
- **Ship a standalone companion skill.** This keeps the diagram instructions reusable, but automatic generation would still depend on the agent choosing the skill at the right point.
- **Inject the instruction through a plugin hook.** This could activate the rule at session start, with additional integration and verification for each agent.

## Activation and authoring

Build and ship the feature in this `rskills` repository. Keep development and testing inside this checkout, using temporary repositories to exercise adoption. Applying the rule to a real target repository is a separate action initiated from that repository.

The base `rskills-standardize-agent-behavior` skill offers to add the rule to the target repository’s `AGENTS.md` under `Plans and Specs` during setup. The Orca variant inherits the same rule. Preserve existing project instructions and make repeated setup safe. Installing the skill makes this setup available. Applying the rule activates it in that repository.

- **Specs.** `brainstorming` includes a `## Sequence diagram` section before handing the written spec to the user for approval. Show the proposed runtime interactions, including an important failure or retry path when relevant.
- **Plans.** `writing-plans` includes the same section before self-review and handoff. Show implementation task dependencies and handoffs. For Orca plans, derive those dependencies from `Consumes` and `Produces`, and show review gates where the workflow requires them.
- **Exceptions.** The section contains either a fenced `mermaid` block starting with `sequenceDiagram` or `Omitted: <specific reason>`. Examples include a docs-only spec with no runtime interaction and a single-task plan with no meaningful handoff.

Obra retains ownership of the two authoring stages. Apply the rule when those skills write Markdown documents, while preserving their existing choices about when a conversation needs a written spec or plan. This uses project instructions and inline Mermaid with no additional skill invocation or rendering dependency.

## Sequence diagram

```mermaid
sequenceDiagram
    actor User
    participant Setup as rskills setup
    participant Rules as Project AGENTS.md
    participant SP as Obra Superpowers
    participant Audit as rskills validator
    User->>Setup: Apply the diagram rule in this repo
    Setup->>Rules: Save the authoring rule
    User->>SP: Start a design
    SP->>Rules: Read the project rule
    SP-->>User: Present spec with runtime sequence
    User->>SP: Approve spec
    SP-->>User: Present plan with task sequence
    Audit->>Rules: Check whether the rule is enabled
    Audit->>Audit: Check new or updated specs and plans
```

## Verification

During authoring, the agent checks that the required section is present before it hands a document to the user. The existing repository audit reports a missing section, an empty diagram block, or an empty exception for new or updated documents in a repo that enabled the rule. Existing docs need no backfill. The validator checks structure. Design and plan review check whether the diagram matches the document and whether an exception is justified.

Verify that setup preserves existing instructions, works on a second run, and enables the audit. Exercise generation and handoff in a separate adopting repository with the base and Orca workflows. The implementation plan will specify how the validator identifies opted-in repos and selects new or updated documents.
