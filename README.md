# rskills

An opinionated collection of agent skills, straight from my own setup.

## Quick start

Paste this into Claude Code, Codex, OpenCode, Antigravity, Pi, or Kilo Code. Choose `base` for the current agent or `orca` to set up the agents that will run Orca's planning, execution, and review roles.

```text
Set up rskills in this agent. Workflow: base.

I authorize you to install and enable the missing skills below at user scope
for the current agent in base mode, or the selected Orca agents in orca mode.
Reuse existing installations and complete the steps you can.

1. In orca mode, resolve the effective workflow model choices and their hosts
   before installing anything. Run rtk --version on the audit shell and each Orca role host.
   If RTK is missing, show the official installation option and ask before installing it.
2. Use the Skills CLI to install rskills-standardize-agent-behavior and
   rskills-changes-model from https://github.com/freeskys/rskills. For orca, also install
   rskills-standardize-agent-behavior-with-orca from that repository.
3. Install Superpowers from https://github.com/obra/superpowers and core
   Ponytail from https://github.com/DietrichGebert/ponytail. Follow their
   instructions for each selected agent, or use the Skills CLI for the skills directly
   if the agent has no dedicated installer.
4. For orca, install orca-cli and orchestration from
   https://github.com/stablyai/orca via the Skills CLI or Orca skills registry.
5. Verify skill discovery. In base mode, run the global-only audit for the current agent.
   In orca mode, check the selected roles and hosts using the Orca preflight in the skill.
   Report anything you cannot verify. If a permission, plugin dialog, or restart
   blocks setup, tell me the exact next step. Ask before changing repository instructions.
```

The setup prompt checks user-level setup. Run a repository audit separately when you want to check project conventions. Some agents require you to confirm a plugin install or start a fresh session before the skills appear. [RTK installation](https://www.rtk-ai.app/docs/getting-started/installation/)

## Install rskills from the CLI

With Node.js 22.20 or later, run this command to install every skill in this repository for Claude Code, Codex, OpenCode, Antigravity, Pi, and Kilo Code. The `--global` flag makes the skills available across projects. See the [Skills CLI installation guide](https://github.com/vercel-labs/skills#install-a-skill).

```sh
npx skills@latest add freeskys/rskills --global --skill '*' \
  --agent claude-code codex opencode antigravity pi kilo
```

To install only the model selector, replace `--skill '*'` with `--skill rskills-changes-model`. For only the base audit, use `--skill rskills-standardize-agent-behavior`. The Orca audit uses the validator bundled with the base audit, so install or update those two skills together.

## Standardize agent behavior

After setup, open the repository you want to check and run the audit for your workflow.

- **Base** audits Superpowers, supported global agent settings, and repository conventions. It leaves the choice of multi-task execution workflow to you. [Base skill instructions](skills/rskills-standardize-agent-behavior/SKILL.md)
- **With Orca** adds checks for the Orca execution owner, workflow sections, matching model tiers, and installed Orca skills. [Orca skill instructions](skills/rskills-standardize-agent-behavior-with-orca/SKILL.md)

| Agent | Base audit | Orca audit | Change models |
| --- | --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/rskills-standardize-agent-behavior` | `/rskills-standardize-agent-behavior-with-orca` | `/rskills-changes-model` |
| [Codex](https://learn.chatgpt.com/docs/build-skills#how-chatgpt-and-codex-use-skills) | Ask for the base skill | Ask for the Orca skill | Ask for `rskills-changes-model` |
| [OpenCode](https://opencode.ai/docs/skills/) | Ask for the base skill | Ask for the Orca skill | Ask for `rskills-changes-model` |
| [Antigravity](https://antigravity.google/docs/skills) | Ask for the base skill | Ask for the Orca skill | Ask for `rskills-changes-model` |
| [Pi](https://docs.pi.dev/latest/skills#understand-how-skills-load) | `/skill:rskills-standardize-agent-behavior` | `/skill:rskills-standardize-agent-behavior-with-orca` | `/skill:rskills-changes-model` |
| [Kilo Code](https://kilo.ai/docs/customize/skills) | `/rskills-standardize-agent-behavior` or ask for the base skill | `/rskills-standardize-agent-behavior-with-orca` or ask for the Orca skill | `/rskills-changes-model` or ask for the selector |

In chat, ask the agent to audit the repository with `rskills-standardize-agent-behavior` or `rskills-standardize-agent-behavior-with-orca`.

## Choose models for each role

Open the target repository and invoke `rskills-changes-model` as shown above. Choose a harness, a model from its catalog, and a reasoning effort for each role you want to change. Keep the current choice for any other role. The skill works with either workflow and checks the worker host and launch support for roles run through Orca. [Model selection skill](skills/rskills-changes-model/SKILL.md)

The skill uses the defaults from your workflow instructions when available and owns the fallback pairing for unconfigured workflows. [Fallback defaults](skills/rskills-changes-model/SKILL.md#resolve-current-choices)

Saved choices go in `## Workflow models` in the repository's `AGENTS.md`. Ask for session-only choices if you want to try a model for the current conversation. To restore an inherited default, choose the workflow default for that role. If the active planning session cannot switch to the chosen harness, start the next planning session with that choice.

## What the skills standardize

### Audit coverage by agent

You can run either variant from Claude Code, Codex, OpenCode, Antigravity, Pi, or Kilo Code. The same repository checks apply in all six. Global check coverage depends on the settings the validator can inspect, regardless of which agent launches the audit.

Use `--agent codex --global-only`, for example, to verify just Codex setup without requiring Claude Code or project files. Valid agent IDs are `claude-code`, `codex`, `opencode`, `antigravity`, `pi`, and `kilo`. With no `--agent`, the validator runs its existing full audit. For Orca on a host using both Claude Code and Codex, `--with-orca --global-only` checks the pair and compares the saved model tiers. Use scoped audits on the actual role hosts when the pairing differs.

| Scope | Global checks |
| --- | --- |
| Claude Code and Codex | Saved `Skill routing` tables, plugin and skill settings, and the additional Orca checks when selected |
| OpenCode, Antigravity, Pi, and Kilo Code | Shared audit entry points. Automated global routing and skill setup checks cover Claude Code and Codex. |
| Audit shell | RTK availability on `PATH` |

### Workflow routing

The routing guidance applies in every agent that runs the skill. Explicit assignments take priority. When ownership is unclear, choose the applicable Superpowers skill first.

| Stage | Owner |
| --- | --- |
| New feature or behavior change | Superpowers `brainstorming`, then `writing-plans` |
| Execute a single-task plan | Superpowers `executing-plans`, inline |
| Debug a bug, failing test, or unexpected behavior | Superpowers `systematic-debugging` |
| Write new code | Superpowers `test-driven-development` |
| Add tests for existing code | The repository's `gen-test` skill, where provided |
| Request or respond to a review | Superpowers `requesting-code-review` and `receiving-code-review` |
| Verify work before claiming completion | Superpowers `verification-before-completion` |
| Finish a branch | Superpowers `finishing-a-development-branch` |
| Write or edit a skill | Superpowers `writing-skills` |
| Security review | The repository's `security-reviewer` agent, where provided |
| Explore an indexed repository | CodeGraph |

### Required tools and global settings

The workflow guidance applies to Claude Code, Codex, OpenCode, Antigravity, Pi, and Kilo Code. For setup beyond the automated coverage above, confirm the required skills in the affected agent and report their availability separately.

- **Superpowers** is the default workflow toolkit across all six agents. The automated global audit expects one enabled Superpowers plugin in each of Claude Code and Codex. Use the supported installation method for the affected agent.
- **RTK** must be available on the audit shell's `PATH`. Use it for routine shell output and use `rtk bypass <command>` for exact output or full diagnostics.
- **Ponytail** is required across all six agents. Use the core skill to keep changes small while honoring required tests, reviews, and workflow steps. Its review and audit skills are available on request. The automated global audit checks for an enabled plugin or a global skill file in Claude Code and Codex.
- **Claude Code skill overrides** disable `_gstack-command`, `office-hours`, `autoplan`, and `gstack-ship`. They limit `plan-eng-review`, `plan-ceo-review`, and `review` to explicit invocation.

Missing RTK on `PATH` fails any global audit. Missing Ponytail setup fails for each audited Claude Code or Codex installation. Use live skill discovery for settings the validator cannot inspect.

### Repository conventions

- **Shared instructions** live in `AGENTS.md`, including a `Plans and Specs` section. `CLAUDE.md` is required and starts with `@AGENTS.md` on its first nonblank line. `GEMINI.md` and `QWEN.md` follow the same rule when present. Each of those agent pointer files is limited to 20 lines. A `.cursorrules` file, when present, points to `AGENTS.md` and is limited to five lines.
- **Repository skills** have canonical copies in `.agents/skills/`. Claude Code uses links from `.claude/skills/`, either for each skill or for the entire directory. The audit warns when Git ignores a skill directory and flags known conflicts such as duplicate workflow skills and `caveman` or `cavecrew` skills.
- **Plans and specs** in `docs/superpowers/plans/` and `docs/superpowers/specs/` carry a status line directly below the title. The accepted tags are `> **Status: NOT IMPLEMENTED.**`, `> **Status: IN PROGRESS.**`, and `> **Status: IMPLEMENTED.**`. A missing or invalid tag produces a warning.

### Sequence diagrams (opt-in)

With either audit variant, ask the agent to add the sequence diagram rule to the target repo’s `AGENTS.md`. The agent proposes the snippet under `Plans and Specs` and checks for the existing rule before it edits the file. Installing the skill makes the option available. Adding the rule enables it in that repository.

Once enabled, the Superpowers `brainstorming` skill diagrams runtime interactions in written specs. The `writing-plans` skill diagrams task dependencies and handoffs, including relevant review gates in Orca plans. Both use inline Mermaid under `## Sequence diagram` or give a specific one-line `Omitted: <reason>` when a diagram would add no information.

The validator reports `R-sequence-diagram` warnings for new or modified docs in opted-in repos. It checks local changes against `HEAD` by default. Pass `--diff-base REV` to include committed changes against a chosen base, such as `origin/main`. Reviewers check whether the diagram or omission matches the document.

### Additional checks with Orca

You can choose the Orca variant from any of the six supported agents. It applies the same Orca routing guidance and checks the saved Claude Code and Codex setup.

- Orca orchestration owns plans with two or more tasks.
- The global Claude Code and Codex instructions both include `Plan execution (Orca)`. The audit compares their `Plan, review` and `Execute` defaults. Repository `Workflow models` entries are used at launch for the roles they override.
- The `orca-cli` and `orchestration` skills are available in the known global skill locations for both agents.

### Audit results and fixes

Both variants report pass, fail, and warning counts with findings. Ask in the agent chat for a global-only or repository-only audit when you want a narrower scope. A repository-only audit skips the global requirements above.

If a required tool, plugin, or skill is missing, the agent offers to enable, repair, or install it for the affected agent. It identifies the source and scope, asks for approval before making changes, and reruns the audit after applying approved fixes.

## License

MIT License - see the [LICENSE](LICENSE) file for details.
