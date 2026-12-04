# rskills

Personal agent skills maintained in this repository.

## Standardize agent behavior

Run `/rskills-standardize-agent-behavior` from a Claude Code session in the repository you want to check. It audits global Claude Code and Codex instructions, model tiers, plugin settings, and the current repo's agent guides, skill links, and plan status tags. It also checks that Superpowers is enabled and that the Orca workflow skills are available to both agents. When a dependency is missing, the skill identifies the affected agent and helps install it from the supported source after you approve. See the [skill instructions](skills/rskills-standardize-agent-behavior/SKILL.md).

From this checkout, install the skill for Claude Code and explicitly invoke it in Codex as `$rskills-standardize-agent-behavior` in a new session.

```sh
mkdir -p ~/.claude/skills ~/.agents/skills
ln -s "$PWD/skills/rskills-standardize-agent-behavior" ~/.claude/skills/rskills-standardize-agent-behavior
ln -s "$PWD/skills/rskills-standardize-agent-behavior" ~/.agents/skills/rskills-standardize-agent-behavior
```

You can also run the read-only validator directly with Python 3 and Git.

```sh
python3 skills/rskills-standardize-agent-behavior/scripts/validate.py --repo /path/to/repo
python3 -B -m unittest discover -s tests
```
