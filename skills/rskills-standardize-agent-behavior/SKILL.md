---
name: rskills-standardize-agent-behavior
description: Use when the user invokes /rskills-standardize-agent-behavior, checks Superpowers and Orca workflow alignment, or needs the skills required by that workflow.
---

# Standardize agent behavior

Run the bundled validator from the current workspace. Use the directory containing this skill's `SKILL.md` to locate the script, even when the workspace is in another repository.

```sh
python3 "<skill-directory>/scripts/validate.py" --repo .
```

This checks the global settings and the Git repository containing the current directory. If the user names a repository, pass its path with `--repo`. Use `--global-only` or `--repo-only` when the user requests that scope.

Report the repository, the pass/fail/warning counts, and each finding with its file location. A warning can appear even when the exit code is zero. If repository checks were skipped, say so. Use the validator's diagnostics for global settings and keep raw configuration values out of the report.

When a check finds drift, explain the smallest proposed edit and request approval for it. Apply only the edits the user approves, then rerun the same check. A request to run the validator authorizes the audit only. For an untagged plan or spec, verify implementation in the repository before proposing a status.

## Install missing workflow skills

Resolve each finding for the affected agent only. Check the active session's plugin or skill list when available. The validator checks saved plugin settings and global skill paths. A passing check cannot confirm that an existing session loaded the skills.

| Finding | Proposed remedy |
|---|---|
| `G-claude-superpowers` or `G-codex-superpowers` | Use the agent's plugin manager. Enable the approved existing Superpowers installation if it is disabled. Install a single upstream Superpowers plugin if none is installed. If several are enabled, propose which one to keep based on the user's routing and existing provider choice. |
| `G-orca-skills` | If a trusted local Orca skill is already present, repair the missing or broken installation link. Otherwise, install only the named missing skills from Orca's registry for the affected agent. |
| Repository skill is missing or mislinked | Restore the repository's canonical copy from its tracked files or maintainer-approved source. Follow its local layout for harness links. `gen-test` applies where the repository uses it. |

- **Claude Code** uses `/plugin install superpowers@claude-plugins-official` for a new installation from the official marketplace. **Codex** uses Plugins in the app or `/plugins` in the CLI. Select Superpowers from the approved marketplace. [Superpowers installation](https://github.com/obra/superpowers#installation)
- **Orca** uses the version-matched executable chosen by the workspace instructions, such as `"$ORCA_CLI_BIN_DIR/orca"` when available. Preview with `skills install --skill <missing-name> --agent <claude-code-or-codex> --dry-run`. Substitute the reported skill and agent. Add `--skill` again when both skills are missing for that agent. If the CLI is unavailable, use Orca's Skills page or its documented registry fallback. [Orca skills registry](https://orca.dev/docs/cli/skills)

Before making changes, show the skill or plugin name, source, target agent, and installation scope. After approval, use the supported installer or the approved local fix and rerun the validator. Confirm discovery in a fresh agent session when possible. If the installer requires the user's interaction, give the exact menu or command and report that installation is pending.
