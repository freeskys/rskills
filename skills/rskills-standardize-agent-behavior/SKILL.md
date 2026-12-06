---
name: rskills-standardize-agent-behavior
description: Use when the user selects rskills-standardize-agent-behavior or asks for a general Superpowers and repository workflow audit. Use rskills-standardize-agent-behavior-with-orca for an audit that includes Orca orchestration.
---

# Standardize agent behavior

Run the bundled validator from the current workspace. Use the directory containing this skill's `SKILL.md` to locate the script, even when the workspace is in another repository.

```sh
python3 "<skill-directory>/scripts/validate.py" --repo .
```

Both variants run the same Git repository checks from Claude Code, Codex, OpenCode, Antigravity, Pi, and Kilo Code. Automated global routing and skill setup checks cover Claude Code and Codex. The audit also checks RTK on the audit shell's `PATH`. Report what the validator checked and any additional skill availability confirmed in the affected agent.

If the user names a repository, pass its path with `--repo`. Use `--global-only` or `--repo-only` when the user requests that scope.

The base audit leaves the choice of multi-task execution workflow to the user.

## Workflow defaults

- Follow the owner named in the routing table. If ownership is unclear, choose the applicable Superpowers skill first. Apply this fallback when proposing routing guidance.
- Use the required core Ponytail skill to keep changes small while honoring the assigned workflow, required tests, and review. Keep Ponytail's review and audit skills available on request.
- Use the required RTK tool for routine shell output. Use `rtk bypass <command>` when exact output or full diagnostics are needed. Follow the repository's CodeGraph instructions for code exploration.

### Model selection

Before planning or delegating workflow work, apply any explicit per-run model choices, then the repository's `Workflow models` rows in `AGENTS.md`, then the workflow defaults for roles without an override. Use the Planning choice for the coordinator, Execution for implementation, and Review for task and final review.

Use `rskills-changes-model` when the user asks to change those choices. The selector works independently of the audit and is available for the base and Orca workflows. Find it in the active agent's skill list or use the [setup instructions](https://github.com/freeskys/rskills#install-rskills-from-the-cli).

Report the repository, the pass/fail/warning counts, and each finding with its file location. A warning can appear even when the exit code is zero. If repository checks were skipped, say so. Use the validator's diagnostics for global settings and keep raw configuration values out of the report.

When a check finds drift, explain the smallest proposed edit and request approval for it. Apply only the edits the user approves, then rerun the same check. A request to run the validator authorizes the audit only. For an untagged plan or spec, verify implementation in the repository before proposing a status.

## Opt-in sequence diagram rule

Offer this optional addition to the repository's `AGENTS.md` when its `Plans and Specs` guidance does not already include it. Show the proposed text and ask for approval before editing. Insert it under the existing heading whose title begins `Plans and Specs` (including a qualified title such as `## Plans and Specs — Status Tags`), or create `## Plans and Specs` if no such heading exists. Do not create a duplicate heading or rule; the standalone marker is the installed check.

````markdown
<!-- rskills:superpowers-sequence-diagrams -->
For every written spec and plan, include a `## Sequence diagram` section. In specs, show the relevant runtime interactions; `brainstorming` prepares this sequence before presenting the spec for approval. In plans, show execution dependencies or handoffs; `writing-plans` prepares these sequences before plan self-review. Orca plans derive handoffs from each task's `Consumes` and `Produces` interfaces and include applicable review gates. Use an inline Mermaid fenced block that starts with `sequenceDiagram`. When the pertinent sequence would add no information, keep the section and put a specific one-line `Omitted: <reason>` beneath it (for example, `Omitted: documentation-only change; no runtime interactions to show.` or `Omitted: single-task plan; no execution dependency or handoff to show.`). Keep diagrams scoped to the changed behavior and use no renderer or extra skill invocation.

Example spec:
```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Store
    Client->>API: request
    API->>Store: read
    Store-->>API: result
    API-->>Client: response
```

Example Orca plan:
```mermaid
sequenceDiagram
    participant A as Task A
    participant Review as Review gate
    participant B as Task B
    A->>Review: produces interface A
    Review->>B: approved handoff
```
````
```

The rule is opt-in and applies only after the user approves adding it to the repository instructions. It preserves the existing choice of when to write a document and the approval handoffs owned by `brainstorming` and `writing-plans`.

## Install missing workflow skills

Use these installation and verification steps for all six supported agents. Check the affected agent's plugin or skill list when available. A session's list only confirms availability for that agent. If you cannot inspect that list, report session discovery as unverified and offer installation if the user confirms the dependency is missing. The automated global audit requires an `rtk` executable on the current `PATH` and a configured Ponytail plugin or global skill file for both Claude Code and Codex. Report missing required setup as a failure in the checks that cover it. These checks are skipped for repository-only audits.

Offer to enable, repair, or install each missing prerequisite the selected workflow or repository requires, including RTK, Ponytail, and any required skills surfaced by the active agent. Resolve each item for the affected agent only. Use the repository's canonical source for repo-specific skills and agents. For example, offer `gen-test` or `security-reviewer` when the repository explicitly requires them and they are unavailable. If the source is unclear, ask the user to identify it.

| Finding | Proposed remedy |
|---|---|
| `G-claude-superpowers` or `G-codex-superpowers` | Use the agent's plugin manager. Enable the approved existing Superpowers installation if it is disabled. Install a single upstream Superpowers plugin if none is installed. If several are enabled, propose which one to keep based on the user's routing and existing provider choice. |
| `G-rtk` | Check the active agent's shell with `rtk --version` and `rtk gain`. If RTK is missing, offer the official install and the supported integration for that agent. [RTK installation](https://www.rtk-ai.app/docs/getting-started/installation/) · [Agent integrations](https://www.rtk-ai.app/docs/getting-started/supported-agents/) |
| `G-ponytail` | Check for the core `ponytail` skill in the affected agent. If unavailable, offer to enable an existing copy or install it through the upstream method for that agent. [Ponytail installation](https://github.com/DietrichGebert/ponytail#install) |
| Repository skill is missing or mislinked | Restore the repository's canonical copy from its tracked files or maintainer-approved source. Follow its local layout for harness links. `gen-test` applies where the repository uses it. |

For a new Superpowers installation, **Claude Code** uses `/plugin install superpowers@claude-plugins-official` from the official marketplace. **Codex** uses Plugins in the app or `/plugins` in the CLI. For **OpenCode, Antigravity, Pi, and Kilo Code**, check the upstream instructions for the affected agent and offer a supported installation if available. [Superpowers installation](https://github.com/obra/superpowers#installation)

Before making changes, show the dependency name, source, target agent, and installation scope. Ask which fixes the user wants to apply. After approval, use the supported installer or the approved local fix and rerun the same audit. Confirm discovery in a fresh agent session when possible. If the installer requires the user's interaction, give the exact menu or command and report that installation is pending.
