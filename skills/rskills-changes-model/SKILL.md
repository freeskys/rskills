---
name: rskills-changes-model
description: Use when the user invokes /rskills-changes-model or asks to set up, add, or change the harness, model, or reasoning effort for planning, execution, or review, including Grok or Antigravity Gemini 4 Neon, Carbon, Hydrogen, or Argon.
---

# Change workflow models

Let the user choose the planning, execution, and review models independently. Run discovery from the target repository on the machine that will run each role.

## Resolve current choices

Read the repository's `AGENTS.md` and the applicable workflow instructions. Resolve each role from its saved `Workflow models` row, then the applicable workflow default. Honor explicit per-run choices. If no defaults are configured, use the existing rskills setup as the starting point:

| Role | Harness | Model | Effort |
| --- | --- | --- | --- |
| Planning | Codex | `gpt-6.2-sol` | `high` |
| Execution | Claude Code | `claude-sonnet-5-5` | `medium` |
| Review | Codex | `gpt-6.2-sol` | `high` |

The existing alternate pairing is Codex `gpt-6-luna` at `medium` for execution and Claude Code `claude-opus-5-5` at `high` for review. Offer it when both choices are available. A pairing is a suggestion that the user can accept or change.

## Models this skill can assign

A role is not locked to a vendor. These are the models the skill names itself. Every other ID comes from that harness's live catalog, and an Orca launch must also accept it.

| Harness | Model | Effort | Role this skill assigns it |
| --- | --- | --- | --- |
| Codex | `gpt-6.2-sol` | `high` | Fallback for planning and review |
| Codex | `gpt-6-luna` | `medium` | Alternate execution |
| Claude Code | `claude-sonnet-5-5` | `medium` | Fallback execution |
| Claude Code | `claude-opus-5-5` | `high` | Alternate review |
| Antigravity | Gemini 4 Neon, Carbon, Hydrogen, or Argon | Keep the effort suffix on the listed ID | Any role. Exact ID comes from `agy models` |
| OpenCode | Any ID from `opencode models` | Harness default unless the user sets one | Any role |
| Pi | Any ID from `pi --list-models` | Harness default unless the user sets one | Any role |
| Kilo Code | Any ID from `kilo models` | Harness default unless the user sets one | Any role |
| Grok Build | Any ID from `grok models` | `default` omits `--effort` | Any role |

## Discover models

Check each executable with `command -v` or the host shell's equivalent. Query the available harnesses using the account, provider settings, and project directory for the eventual launch.

| Harness | Executable | Catalog |
| --- | --- | --- |
| Claude Code | `claude` | Claude Agent SDK `supportedModels()` against the detected CLI. Use the interactive `/model` picker when SDK discovery is unavailable. [SDK reference](https://code.claude.com/docs/en/agent-sdk/typescript) |
| Codex | `codex` | `codex app-server` JSON-RPC `model/list` after initialization. The interactive `/model` picker is the manual fallback. [App-server reference](https://learn.chatgpt.com/docs/app-server) |
| Antigravity | `agy` | `agy models`. Preserve the listed ID, including any effort suffix. [CLI reference](https://antigravity.google/docs/cli/reference) |
| OpenCode | `opencode` | `opencode models`. Use the full `provider/model` ID. [Model selection](https://opencode.ai/docs/models/) |
| Pi | `pi` | `pi --list-models`. Keep both the provider and exact model ID. [CLI reference](https://docs.pi.dev/latest/cli) |
| Kilo Code | `kilo` | `kilo models`. Use the full `provider/model` ID. [CLI reference](https://github.com/Kilo-Org/kilocode/blob/main/packages/kilo-docs/pages/code-with-ai/platforms/cli-reference.md) |
| Grok Build | `grok` | `grok models`. Keep the listed ID. Launch with `grok --model <id>` and `--effort` when Effort is not `default`. [CLI reference](https://docs.grok.com/build/cli/reference) |

For a role launched through Orca, check the corresponding execution host or worktree using its version-matched `orca agent installed --json` and `orca agent models --agent <id> --json`. Check that the worker launch path accepts the selected model and effort for that harness. A catalog entry from the standalone CLI can still be unavailable for an Orca launch. For direct launches use the native catalogs above.

Distinguish missing harnesses, failed discovery, and successful listings. Mark saved selections you cannot verify. When a catalog is only available interactively, ask the user to confirm the exact picker entry. A successful listing establishes that the harness advertises a model. A short successful turn establishes live access with those credentials.

## Present and save choices

1. Show the current harness, model, effort, and availability for all three roles. Ask the user which roles to change, using the host's question tool when available or a numbered chat menu. Include a keep-current choice. For a long catalog, ask for the harness first, then show model choices with their exact IDs. Offer explicit effort values when the harness exposes them and use its default otherwise.
2. Confirm ambiguous names against the catalog before saving. If the active workflow requires independent-vendor review, validate the resulting execution and review pair. Compare the underlying model vendors, including models reached through aggregators. Ask the user to choose a different pair if both models come from the same vendor or to clarify an unknown vendor. Check launch compatibility for each changed role. Save the selections only after they satisfy the active workflow and its launch paths. If a choice fails either check, identify the affected role and offer a compatible choice.
3. After an explicit selection, save only the requested overrides in a `## Workflow models` section of the repository root's `AGENTS.md`. If the file does not exist, create it there. Keep other instructions intact. Respect a session-only request by keeping the choices in the current conversation. Remove a role's override when the user selects its workflow default. Leave the files untouched if the user cancels or keeps every role.

Use this table shape. A row's absence means it inherits the workflow default. Use `claude`, `codex`, `antigravity`, `opencode`, `pi`, `kilo`, and `grok` as the saved harness IDs. Use `agy` to launch Antigravity directly and `grok` to launch Grok Build directly. Keep the provider qualifier for OpenCode, Pi, and Kilo Code. `default` in the Effort column means the launch should omit an explicit effort override.

```markdown
## Workflow models

Use these repository model overrides for the corresponding roles. Roles without a row inherit the workflow defaults. Resolve them before starting or delegating work.

| Role | Harness | Model | Effort |
| --- | --- | --- | --- |
| Review | codex | `gpt-6.2-sol` | `high` |
```

Read back the saved section and report the effective three roles. If the current coordinator cannot switch to the chosen planning harness or model, state what to select when starting the next planning session. Use the execution choice for implementation workers and the review choice for per-task and final review. Keep the workflow's existing dispatch, dependency, and review rules. Model selection itself does not start a plan or dispatch workers.
