---
name: rskills-standardize-agent-behavior-with-orca
description: Use when the user selects rskills-standardize-agent-behavior-with-orca or explicitly asks to include Orca orchestration in their Superpowers and repository workflow audit.
---

# Standardize agent behavior with Orca

From the directory containing this skill, look for `../rskills-standardize-agent-behavior/SKILL.md`. If the two skills are installed in different locations, find `rskills-standardize-agent-behavior` in the agent's skill list. Follow the base skill's workflow defaults, reporting, and installation guidance. If the base skill is missing, offer to install both variants from the rskills repository for the affected agent and wait for approval before installing.

From the current workspace, run the base skill's bundled validator with `--with-orca`.

```sh
python3 "<base-skill-directory>/scripts/validate.py" --repo . --with-orca
```

If the validator rejects `--with-orca`, ask the user to update both skills from the rskills repository and retry.

Run this command once for both sets of checks. The Orca workflow guidance applies when invoked from Claude Code, Codex, OpenCode, Antigravity, Pi, or Kilo Code. The automated Orca checks inspect the saved Claude Code and Codex setup for the multi-task plan execution owner, Orca plan execution sections, matching model tiers, and the `orca-cli` and `orchestration` skills. In OpenCode, Antigravity, Pi, and Kilo Code, confirm the skills through the affected agent's discovery when available and report that separately. Keep `--with-orca` when applying the base skill's scope options or rerunning after approved fixes.

## Apply model choices in Orca

The audit checks that the global Claude Code and Codex model tiers match. The coordinator applies repository model overrides from `## Workflow models` in `AGENTS.md` when resolving the three roles. To set up, add, or change an override, invoke `rskills-changes-model` in the target repository.

Use the resolved Planning model for the interactive coordinator. For implementation and review, pass each role's harness and model to the Orca worker launch, including the selected effort when explicit and supported. Check catalog and launch support on the worker's execution host. Apply the Review choice to both per-task and whole-branch review, following any independent-vendor rule in the active workflow.

## Preflight paired Orca setup

Resolve the effective Planning, Execution, and Review choices first. On each host used by those roles, run `rtk --version` and verify that the selected agents can discover the required skills. Run the bundled validator with `--with-orca --global-only` on a host that uses both Claude Code and Codex. For other pairings, or roles split across hosts, run `--with-orca --global-only --agent <id>` for the selected agents on their hosts. Single-agent audits skip the comparison of the two saved model tables. Report coverage gaps and check live skill discovery for any agent whose settings the validator cannot inspect.

Use the host-aware Orca agent and model catalogs in `rskills-changes-model` to check each worker role's configured harness, model, and effort before its first dispatch. Recheck when those choices or the execution host change. Report catalog availability separately from a successful launch.

## Brief reviewers

Use a fresh reviewer thread for each initial task review. Dispatch the acceptance criteria and relevant constraints, base and head SHAs, changed paths, and a short test summary. Give the reviewer enough repository access to inspect the diff and trace callers. Keep planning and executor transcripts and full passing logs out of the initial brief. For re-review, include the previous findings and the new diff. Preserve the review gates and vendor pairing required by the active workflow.

## Resolve missing Orca skills

For `G-orca-skills`, repair a missing or broken link if a trusted local copy is already available. Otherwise, propose installing each missing skill from the Orca registry for the affected agent. Follow the base skill's approval instructions before applying either fix.

Use the version-matched Orca executable specified by the workspace, such as `"$ORCA_CLI_BIN_DIR/orca"`. Preview the installation with its `skills install --skill <missing-name> --agent <claude-code-or-codex> --dry-run` command. Substitute the reported skill and agent. Add `--skill` again when both skills are missing for that agent. If the CLI is unavailable, use Orca's Skills page or the registry fallback. [Orca skills registry](https://orca.dev/docs/cli/skills)
