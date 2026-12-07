"""Locks the model-selector trigger and the Grok harness entry."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / "skills/rskills-changes-model/SKILL.md").read_text()
README = (ROOT / "README.md").read_text()
BASE = (ROOT / "skills/rskills-standardize-agent-behavior/SKILL.md").read_text()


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


if __name__ == "__main__":
    unittest.main()
