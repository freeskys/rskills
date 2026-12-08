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
| OpenCode | Any ID from `opencode models` | `default` | Any role |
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

For direct launches use the native catalogs above.

### Orca launch check

Keep a workflow-pinned Orca executable. Otherwise use `ORCA_CLI_COMMAND`, then `orca-dev` in a dev checkout (`ORCA_DEV_REPO_ROOT`), then `orca-ide` on Linux outside an Orca terminal, then `orca`. If it cannot run, report the error and do not try another. `ORCA` below stands for that executable. Load `ORCA skills get orca-cli` and `ORCA skills get orchestration`, then require a ready, reachable runtime from `ORCA status --environment <target> --json`. Add the same `--environment <target>` to both catalog commands: `local` for this machine, or a paired server's `<id>`. To start a worker on that server, the Run home uses `worker-start --on <id>` instead, where `--worktree current` is invalid.

For each role launched through Orca, check the saved combination as a whole. These checks are read-only and start no worker.

| Input | Check |
| --- | --- |
| Harness | Listed by `ORCA agent installed --environment <target> --json` for the execution host |
| Model | Listed by `ORCA agent models --agent <id> --environment <target> --json` there, and `ORCA orchestration worker-start --help` accepts `--model` for that agent |
| Effort | That help accepts `--effort` for the agent, and the model supports the level. `--effort` also requires `--model` |
| Execution host | The one that will run the worker. Add `--worktree <selector>` to both catalog commands for an existing workspace |
| Launch preferences | `result.runtime.capabilities` from `ORCA status --environment <target> --json` lists `orchestration.worker-launch-preferences.v1` on the Run home and on any paired execution server. Without it, Orca 1.4.294 refuses `--model` and `--effort` with `incompatible_runtime`. If a release's help and status cannot confirm this, report the override as unverified. This is a launch check, separate from live readiness |
| Worktree mode | The mode the workflow will launch with, `new-child` by default |

A catalog entry alone, from Orca or the standalone CLI, does not show that the launch works. [Orca orchestration](https://orca.dev/docs/cli/orchestration)

- OpenCode accepts an explicit model only in an existing worktree on an execution host that verifies the CLI version and model. It accepts no effort, so save `default`. An explicit OpenCode model is therefore incompatible with a `new-child` launch.
- An agent that `worker-start` gives no model override launches with the model from its own config.
- When an override is unsupported, unlisted, or cannot be verified, report the role and the reason, then ask the user to choose: another combination, no override, or a different worktree mode if the workflow allows it. Do not apply any of these without that choice. An approved no-override launch is a fresh dispatch that omits both `--model` and `--effort`. `worker-start --retry-of` can inherit the retried Dispatch's model and effort.
- After a launch, compare `launch.requested` with `launch.effective` in the `worker-start --full --json` receipt. Report a missing or different value.

Distinguish missing harnesses, failed discovery, and successful listings. Mark saved selections you cannot verify. When a catalog is only available interactively, ask the user to confirm the exact picker entry. A successful listing establishes that the harness advertises a model. A short successful turn establishes live access with those credentials. Neither shows that an Orca launch will apply the choice.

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
