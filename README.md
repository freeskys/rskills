# rskills

An opinionated collection of agent skills, straight from my own setup.

## Quick start

Paste this into Claude Code, Codex, OpenCode, Antigravity, Pi, or Kilo Code. The default is `base`. Change it to `orca` to add Orca orchestration.

```text
Set up rskills in this agent. Workflow: base.

I authorize you to install and enable the missing skills below at user scope
for this agent. Reuse existing installations and complete the steps you can.

1. Use the Skills CLI to install rskills-standardize-agent-behavior and
   rskills-changes-model from https://github.com/freeskys/rskills. For orca, also install
   rskills-standardize-agent-behavior-with-orca from that repository.
2. Install Superpowers from https://github.com/obra/superpowers and core
   Ponytail from https://github.com/DietrichGebert/ponytail. Follow their
   instructions for this agent, or use the Skills CLI for the skills directly
   if the agent has no dedicated installer.
3. For orca, install orca-cli and orchestration from
   https://github.com/stablyai/orca via the Skills CLI or Orca skills registry.
4. Verify discovery of the model-selection skill and run the selected rskills audit. If a permission,
   plugin dialog, or restart blocks setup, tell me the exact next step.
   Report remaining repository or tool setup and ask before changing it.
```

The setup prompt installs skills for your current agent. Some agents require you to confirm a plugin install or start a fresh session before the skills appear.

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

The skill uses the defaults from your workflow instructions when available. If your workflow has no model defaults, it starts with these choices.

| Role | Harness | Model | Effort |
| --- | --- | --- | --- |
| Planning | Codex | `gpt-6.2-sol` | `high` |
| Execution | Claude Code | `claude-sonnet-5-5` | `medium` |
| Review | Codex | `gpt-6.2-sol` | `high` |

Saved choices go in `## Workflow models` in the repository's `AGENTS.md`. Ask for session-only choices if you want to try a model for the current conversation. To restore an inherited default, choose the workflow default for that role. If the active planning session cannot switch to the chosen harness, start the next planning session with that choice.

## What the skills standardize

### Audit coverage by agent

You can run either variant from Claude Code, Codex, OpenCode, Antigravity, Pi, or Kilo Code. The same repository checks apply in all six. Global check coverage depends on the settings the validator can inspect, regardless of which agent launches the audit.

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

Missing RTK on `PATH` or missing Ponytail setup in Claude Code or Codex fails the automated global audit in either variant. Confirm live skill discovery in the affected agent when possible.

### Repository conventions

- **Shared instructions** live in `AGENTS.md`, including a `Plans and Specs` section. `CLAUDE.md` is required and starts with `@AGENTS.md` on its first nonblank line. `GEMINI.md` and `QWEN.md` follow the same rule when present. Each of those agent pointer files is limited to 20 lines. A `.cursorrules` file, when present, points to `AGENTS.md` and is limited to five lines.
- **Repository skills** have canonical copies in `.agents/skills/`. Claude Code uses links from `.claude/skills/`, either for each skill or for the entire directory. The audit warns when Git ignores a skill directory and flags known conflicts such as duplicate workflow skills and `caveman` or `cavecrew` skills.
- **Plans and specs** in `docs/superpowers/plans/` and `docs/superpowers/specs/` carry a status line directly below the title. The accepted tags are `> **Status: NOT IMPLEMENTED.**`, `> **Status: IN PROGRESS.**`, and `> **Status: IMPLEMENTED.**`. A missing or invalid tag produces a warning.

### Sequence diagrams (opt-in)

During the base audit, you can ask the agent to add the optional sequence diagram rule to `AGENTS.md`. The agent offers a snippet under the existing heading whose title begins `Plans and Specs` (including qualified titles such as `## Plans and Specs — Status Tags`), or creates `## Plans and Specs` if absent. It checks for `<!-- rskills:superpowers-sequence-diagrams -->` and avoids duplicate headings or rules; it asks before applying the change.

When enabled, every written spec and plan includes a `## Sequence diagram` section with an inline Mermaid fenced block starting with `sequenceDiagram`. `brainstorming` prepares specs showing runtime interactions before presenting them for approval; `writing-plans` prepares plans showing execution dependencies or handoffs before self-review. Orca plans derive handoffs from each task's `Consumes` and `Produces` and include applicable review gates. Keep the section and use a specific one-line `Omitted: <reason>` only when the pertinent sequence adds no information, such as a documentation-only spec with no runtime interactions or a single-task plan with no execution dependency or handoff. No renderer or extra skill invocation is needed.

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
