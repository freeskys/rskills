"""Locks the model-selector trigger and the Grok harness entry."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / "skills/rskills-changes-model/SKILL.md").read_text()
README = (ROOT / "README.md").read_text()
BASE = (ROOT / "skills/rskills-standardize-agent-behavior/SKILL.md").read_text()
ORCA = (ROOT / "skills/rskills-standardize-agent-behavior-with-orca/SKILL.md").read_text()


class ChangesModelSkillTest(unittest.TestCase):
    def test_description_triggers_on_setup_and_named_models(self):
        description = SKILL.split("---", 2)[1]
        self.assertIn("Use when", description)
        for phrase in ("set up", "Grok", "Neon", "Carbon", "Hydrogen", "Argon"):
            self.assertIn(phrase, description)

    def test_grok_is_a_saved_harness_with_a_catalog(self):
        self.assertIn("| Grok Build | `grok` | `grok models`", SKILL)
        saved = SKILL.split("as the saved harness IDs", 1)[0].rsplit("Use ", 1)[-1]
        for harness_id in ("claude", "codex", "antigravity", "opencode", "pi", "kilo", "grok"):
            self.assertIn(f"`{harness_id}`", saved)

    def test_readme_installs_and_triggers_model_setup_from_grok(self):
        self.assertIn("--agent claude-code codex opencode antigravity pi kilo grok", README)
        section = README.split("## Standardize agent behavior", 1)[1].split("## ", 1)[0]
        self.assertIn("set up, add, or change", section)
        self.assertIn("Grok Build", section)
        self.assertIn("/rskills-changes-model", section)
        self.assertNotIn("## Choose models for each role", README)

    def test_audit_skill_routes_setup_requests_to_the_selector(self):
        self.assertIn("set up, add, or change", BASE)
        self.assertIn("rskills-changes-model", BASE)

    def test_preflight_launch_and_review_stay_distinct(self):
        self.assertIn("live runtime readiness separately", README)
        self.assertIn("does not show that the Orca runtime is ready", README)
        self.assertIn("Before the first dispatch", README)
        self.assertIn("compared only when both are valid and in scope", ORCA)
        self.assertIn("does not check that any model can launch", ORCA)
        self.assertIn("there is no requested value to match", ORCA)
        self.assertIn("a succeeded review Task is not one", ORCA)
        self.assertIn("--base-branch", ORCA)
        self.assertIn("`ORCA skills get orca-cli` and `ORCA skills get orchestration`", SKILL)
        self.assertIn("| OpenCode | Any ID from `opencode models` | `default` | Any role. OpenCode accepts no effort |", SKILL)
        self.assertIn("| Planning | Codex | `gpt-6.2-sol` | `medium` |", SKILL)
        self.assertIn("| Execution | Claude Code | `claude-sonnet-5-5` | `medium` |", SKILL)
        self.assertIn("| Review | Codex | `gpt-6.2-sol` | `medium` |", SKILL)
        self.assertIn("The default effort is `medium`", SKILL)
        self.assertIn("all at `medium`", README)

    def test_catalog_loads_once_and_caches_the_next_run(self):
        self.assertIn("scripts/catalog.py", SKILL)
        self.assertIn("~/.cache/rskills/harness-catalog.json", SKILL)
        self.assertIn("Do not query a catalog again while the user is choosing", SKILL)
        self.assertIn("--refresh", SKILL)
        self.assertIn("in parallel", SKILL)
        self.assertIn("one question-tool call", SKILL)
        self.assertIn("Change Planning (existing:", SKILL)
        self.assertIn("Change Execution (existing:", SKILL)
        self.assertIn("Change Review (existing:", SKILL)
        self.assertIn("Cancel", SKILL)
        self.assertIn("A selection runs no command", SKILL)
        self.assertIn("Ask once which fixes to apply", BASE)
        self.assertIn("A selection runs no install", BASE)
        self.assertIn("Do not re-check a role while the user is still choosing", ORCA)
        self.assertIn("one question for the whole set", ORCA)


if __name__ == "__main__":
    unittest.main()
