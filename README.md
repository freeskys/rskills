# rskills

An opinionated collection of agent skills, straight from my own setup.

## Quick start

Paste this into Claude Code, Codex, OpenCode, Antigravity, Pi, Kilo Code, or Grok Build. Choose `base` for the current agent or `orca` to set up the agents that will run Orca's planning, execution, and review roles.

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

Or install the skills yourself with Node.js 22.20 or later. The `--global` flag makes them available across projects. See the [Skills CLI installation guide](https://github.com/vercel-labs/skills#install-a-skill).

```sh
npx skills@latest add freeskys/rskills --global --skill '*' \
  --agent claude-code codex opencode antigravity pi kilo grok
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
| [Grok Build](https://docs.grok.com/build/cli/reference) | Ask for the base skill. Do not pass `--agent grok`. | Ask for the Orca skill. Do not pass `--agent grok`. | `/rskills-changes-model` or ask to set up, add, or change workflow models |

In chat, ask the agent to audit the repository with `rskills-standardize-agent-behavior` or `rskills-standardize-agent-behavior-with-orca`.

To choose models, use the Change models command in the table, or ask the agent to set up, add, or change the harness, model, or effort for planning, execution, or review. Naming Grok or an Antigravity model such as Gemini 4 Neon, Carbon, Hydrogen, or Argon is the same request. In Grok Build, `/rskills-changes-model` starts it. Pick a harness, a catalog model, and an effort for each role you want to change, and keep the current choice for the others. The selector follows the workflow defaults when they exist and supplies the fallback pairing when they do not. [Model selection skill](skills/rskills-changes-model/SKILL.md) · [Fallback defaults](skills/rskills-changes-model/SKILL.md#resolve-current-choices)

Saved choices go in `## Workflow models` in the repository's `AGENTS.md`. Ask for session-only choices to try a model in the current conversation. Choosing a role's workflow default removes its override. If this session cannot switch to the planning harness, start the next planning session with that choice. For an Orca role, the selector checks the worker host and launch support.

The same repository checks run from every agent in the table. Pass `--agent <id> --global-only` to check one agent without project files. The ids are `claude-code`, `codex`, `opencode`, `antigravity`, `pi`, and `kilo`. Grok Build can run the audit, and it has no `--agent` id. With no `--agent`, the validator checks the whole machine. On a host that has both Claude Code and Codex, `--with-orca --global-only` also compares their saved model tiers. When the roles sit on different hosts, run that scoped audit on each host.

Claude Code and Codex are the installs with automated global checks: the saved `Skill routing` table, one enabled Superpowers plugin, Ponytail as a plugin or a global skill file, and the Orca items when that variant is selected. Claude Code also keeps `_gstack-command`, `office-hours`, `autoplan`, and `gstack-ship` off, and runs `plan-eng-review`, `plan-ceo-review`, and `review` only when you invoke them. OpenCode, Antigravity, Pi, and Kilo Code use the same audit entry points, so confirm their skills in the running agent. Every global audit requires `rtk` on `PATH`. Use `rtk` for routine shell output and `rtk bypass <command>` when you need the exact output. Missing RTK fails the audit. Missing Ponytail fails each audited Claude Code or Codex install.

Superpowers owns the workflow. An explicit assignment in the repository wins. Otherwise the stage owner is the matching Superpowers skill: `brainstorming` then `writing-plans` for a new feature, `executing-plans` for a single-task plan, `systematic-debugging` for a bug, `test-driven-development` for new code, `requesting-code-review` and `receiving-code-review` for review, `verification-before-completion` before claiming the work passes, `finishing-a-development-branch` to finish a branch, and `writing-skills` to write or edit a skill. Tests for existing code use the repository's `gen-test` skill when it has one. Security review uses its `security-reviewer` agent when it has one. An indexed repository is explored with CodeGraph. Ponytail's core skill keeps each change small while those steps still run. Its review and audit skills stay available on request.

With Orca, plans of two or more tasks belong to Orca. Claude Code and Codex both need a `Plan execution (Orca)` section, and the audit compares their `Plan, review` and `Execute` rows. A repository `Workflow models` row overrides the matching role at launch. `orca-cli` and `orchestration` must be present in the known global skill locations for both agents.

Shared instructions live in `AGENTS.md`, including a `Plans and Specs` section. `CLAUDE.md` is required, and its first nonblank line is `@AGENTS.md`. `GEMINI.md` and `QWEN.md` follow that rule when they exist. Each of those pointer files stays within 20 lines. A `.cursorrules` file, when present, points at `AGENTS.md` and stays within five lines. Canonical skills live in `.agents/skills/`, and Claude Code links them from `.claude/skills/`. The audit warns when Git ignores a skill directory, when a workflow skill is duplicated, and when `caveman` or `cavecrew` is present. Each plan and spec under `docs/superpowers/plans/` and `docs/superpowers/specs/` carries one status line directly under the title: `> **Status: NOT IMPLEMENTED.**`, `> **Status: IN PROGRESS.**`, or `> **Status: IMPLEMENTED.**`.

## Sequence diagrams (opt-in)

With either audit variant, ask the agent to add the sequence diagram rule to the target repo’s `AGENTS.md`. The agent proposes the snippet under `Plans and Specs` and checks for the existing rule before it edits the file. Installing the skill makes the option available. Adding the rule enables it in that repository.

Once enabled, the Superpowers `brainstorming` skill diagrams runtime interactions in written specs. The `writing-plans` skill diagrams task dependencies and handoffs, including relevant review gates in Orca plans. Both use inline Mermaid under `## Sequence diagram` or give a specific one-line `Omitted: <reason>` when a diagram would add no information.

The validator reports `R-sequence-diagram` warnings for new or modified docs in opted-in repos. It checks local changes against `HEAD` by default. Pass `--diff-base REV` to include committed changes against a chosen base, such as `origin/main`. Reviewers check whether the diagram or omission matches the document.

## License

MIT License - see the [LICENSE](LICENSE) file for details.
