# rskills

An opinionated collection of agent skills, straight from my own setup.

## Install all skills

With Node.js 22.20 or later, run this command to install every skill in this repository for Claude Code, Codex, OpenCode, Antigravity, Pi, and Kilo Code. The `--global` flag makes the skills available across projects. See the [Skills CLI installation guide](https://github.com/vercel-labs/skills#install-a-skill).

```sh
npx skills@latest add freeskys/rskills --global --skill '*' \
  --agent claude-code codex opencode antigravity pi kilo
```

To install only the base skill, replace `--skill '*'` with `--skill rskills-standardize-agent-behavior`. The Orca variant uses the validator bundled with the base skill, so install or update both together before using the Orca variant.

## Standardize agent behavior

Choose a skill, then open the repository you want to check in a new agent session.

- **Base** audits Superpowers, supported global agent settings, and repository conventions. It leaves the choice of multi-task execution workflow to you. [Base skill instructions](skills/rskills-standardize-agent-behavior/SKILL.md)
- **With Orca** adds checks for the Orca execution owner, workflow sections, matching model tiers, and installed Orca skills. [Orca skill instructions](skills/rskills-standardize-agent-behavior-with-orca/SKILL.md)

| Agent | Base | With Orca |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/rskills-standardize-agent-behavior` | `/rskills-standardize-agent-behavior-with-orca` |
| [Codex](https://learn.chatgpt.com/docs/build-skills#how-chatgpt-and-codex-use-skills) | Base chat prompt | Orca chat prompt |
| [OpenCode](https://opencode.ai/docs/skills/) | Base chat prompt | Orca chat prompt |
| [Antigravity](https://antigravity.google/docs/skills) | Base chat prompt | Orca chat prompt |
| [Pi](https://docs.pi.dev/latest/skills#understand-how-skills-load) | `/skill:rskills-standardize-agent-behavior` | `/skill:rskills-standardize-agent-behavior-with-orca` |
| [Kilo Code](https://kilo.ai/docs/customize/skills) | `/rskills-standardize-agent-behavior` or the base chat prompt | `/rskills-standardize-agent-behavior-with-orca` or the Orca chat prompt |

**Base chat prompt**

```text
Use the rskills-standardize-agent-behavior skill to audit this repository.
```

**Orca chat prompt**

```text
Use the rskills-standardize-agent-behavior-with-orca skill to audit this repository.
```

## What the skills standardize

### Audit coverage by agent

You can run either variant from Claude Code, Codex, OpenCode, Antigravity, Pi, or Kilo Code. The same repository checks apply in all six. Global check coverage depends on the settings the validator can inspect, regardless of which agent launches the audit.

| Scope | Global checks |
| --- | --- |
| Claude Code and Codex | Saved `Skill routing` tables, plugin and skill settings, and the additional Orca checks when selected |
| OpenCode | ECC references in saved configuration only |
| Antigravity, Pi, and Kilo Code | Shared audit entry points. Their own global settings are outside the audit scope. |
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
- **ECC** is flagged in saved Claude Code and Codex plugin or marketplace configuration and in OpenCode configuration.

Missing RTK on `PATH` or missing Ponytail setup in Claude Code or Codex fails the automated global audit in either variant. Confirm live skill discovery in the affected agent when possible.

### Repository conventions

- **Shared instructions** live in `AGENTS.md`, including a `Plans and Specs` section. `CLAUDE.md` is required and starts with `@AGENTS.md` on its first nonblank line. `GEMINI.md` and `QWEN.md` follow the same rule when present. Each of those agent pointer files is limited to 20 lines. A `.cursorrules` file, when present, points to `AGENTS.md` and is limited to five lines.
- **Repository skills** have canonical copies in `.agents/skills/`. Claude Code uses links from `.claude/skills/`, either for each skill or for the entire directory. The audit warns when Git ignores a skill directory and flags known conflicts such as duplicate workflow skills and `caveman` or `cavecrew` skills.
- **Plans and specs** in `docs/superpowers/plans/` and `docs/superpowers/specs/` carry a status line directly below the title. The accepted tags are `> **Status: NOT IMPLEMENTED.**`, `> **Status: IN PROGRESS.**`, and `> **Status: IMPLEMENTED.**`. A missing or invalid tag produces a warning.

### Additional checks with Orca

You can choose the Orca variant from any of the six supported agents. It applies the same Orca routing guidance and checks the saved Claude Code and Codex setup.

- Orca orchestration owns plans with two or more tasks.
- The global Claude Code and Codex instructions both include `Plan execution (Orca)`. Their `Plan, review` and `Execute` rows have matching Claude and Codex model IDs and effort values.
- The `orca-cli` and `orchestration` skills are available in the known global skill locations for both agents.

### Audit results and fixes

Both variants report pass, fail, and warning counts with findings. Ask in the agent chat for a global-only or repository-only audit when you want a narrower scope. A repository-only audit skips the global requirements above.

If a required tool, plugin, or skill is missing, the agent offers to enable, repair, or install it for the affected agent. It identifies the source and scope, asks for approval before making changes, and reruns the audit after applying approved fixes.
