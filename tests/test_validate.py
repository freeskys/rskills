"""Tests for skills/rskills-standardize-agent-behavior/scripts/validate.py.

Each test builds a home and a repo that follow the approach, breaks one
thing, and checks that exactly the expected check fails.
Run: python3 -m unittest discover -s tests
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/rskills-standardize-agent-behavior/scripts/validate.py"

TIERS = """| Role | Claude | Codex | Effort |
|---|---|---|---|
| Plan, review | `claude-opus-5-5` | `gpt-6.2-sol` | `high` |
| Execute | `claude-sonnet-5-5` | `gpt-6-luna` | `medium` |
"""
OWNERS = """| Stage | Owner |
|---|---|
| New feature or behavior change | `superpowers:brainstorming`, then `superpowers:writing-plans` |
| Execute a plan with 2+ tasks | Orca orchestration (see Plan execution) |
| Execute a single-task plan | `superpowers:executing-plans`, inline |
| Bug, failing test, unexpected behavior | `superpowers:systematic-debugging` |
| New code | `superpowers:test-driven-development` |
| Tests for existing code | `gen-test` |
| Review | `superpowers:requesting-code-review`; `superpowers:receiving-code-review` on feedback |
| Claim work is done or passing | `superpowers:verification-before-completion` |
| Finish a branch | `superpowers:finishing-a-development-branch` |
| Write or edit a skill | `superpowers:writing-skills` |
| Security review | `security-reviewer` |
| Explore code | CodeGraph |
"""
ROUTING = "## Skill routing\n\n" + OWNERS + "\n## Plan execution (Orca)\n\n" + TIERS
STATUS_RULE = "## Plans and Specs — Status Tags\n\nrules\n"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def good_home(home):
    write(home / ".claude/CLAUDE.md", "# me\n\n" + ROUTING)
    write(home / ".codex/AGENTS.md", "@RTK.md\n\n" + ROUTING)
    write(home / ".claude/settings.json", json.dumps({
        "skillOverrides": {
            "_gstack-command": "off", "office-hours": "off", "autoplan": "off", "gstack-ship": "off",
            "plan-eng-review": "user-invocable-only", "plan-ceo-review": "user-invocable-only",
            "review": "user-invocable-only",
        },
        "enabledPlugins": {"superpowers@claude-plugins-official": True},
        "extraKnownMarketplaces": {},
    }))
    write(home / ".codex/config.toml",
          '[plugins."superpowers@claude-plugins-official"]\nenabled = true\n\n'
          '[plugins."superpowers@openai-curated"]\nenabled = false\n')
    for skill in ("orca-cli", "orchestration"):
        write(home / ".agents/skills" / skill / "SKILL.md", f"---\nname: {skill}\n---\n")
        link = home / ".claude/skills" / skill
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(Path("../../.agents/skills") / skill)


def good_repo(repo):
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    write(repo / "AGENTS.md", "# AGENTS.md\n\n" + STATUS_RULE)
    write(repo / "CLAUDE.md", "@AGENTS.md\n\n## Claude Code\n\nnote\n")
    write(repo / ".agents/skills/gen-test/SKILL.md", "---\nname: gen-test\n---\n")
    (repo / ".claude/skills").mkdir(parents=True)
    os.symlink("../../.agents/skills/gen-test", repo / ".claude/skills/gen-test")
    write(repo / "docs/superpowers/plans/p.md", "# P\n\n> **Status: NOT IMPLEMENTED.** new\n")


class ValidateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.home, self.repo = root / "home", root / "repo"
        good_home(self.home)
        good_repo(self.repo)

    def tearDown(self):
        self.tmp.cleanup()

    def run_validate(self):
        env = dict(os.environ, HOME=str(self.home))
        r = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(self.repo)],
                           env=env, capture_output=True, text=True)
        return r.returncode, r.stdout

    def assert_fails(self, check_id):
        code, out = self.run_validate()
        self.assertEqual(code, 1, out)
        failed = {line.split()[1] for line in out.splitlines() if line.startswith("FAIL")}
        self.assertEqual(failed, {check_id}, out)

    def test_good_setup_passes(self):
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)
        self.assertNotIn("FAIL", out)
        self.assertNotIn("WARN", out)

    def test_missing_claude_routing(self):
        write(self.home / ".claude/CLAUDE.md", "# me\n")
        self.assert_fails("G-claude-routing")

    def test_missing_codex_routing(self):
        write(self.home / ".codex/AGENTS.md", "@RTK.md\n")
        self.assert_fails("G-codex-routing")

    def test_model_ids_out_of_sync(self):
        write(self.home / ".codex/AGENTS.md", "@RTK.md\n\n" + ROUTING.replace("gpt-6-luna", "gpt-6-old"))
        self.assert_fails("G-model-sync")

    def test_model_tier_row_missing(self):
        write(self.home / ".codex/AGENTS.md", ROUTING.rsplit("| Execute |", 1)[0])
        self.assert_fails("G-model-sync")

    def test_orca_owner_drift(self):
        write(self.home / ".codex/AGENTS.md", ROUTING.replace("Orca orchestration", "Local execution"))
        self.assert_fails("G-codex-routing")

    def test_skill_override_missing(self):
        p = self.home / ".claude/settings.json"
        d = json.loads(p.read_text())
        d["skillOverrides"]["review"] = "on"
        write(p, json.dumps(d))
        self.assert_fails("G-skill-overrides")

    def test_skill_override_reports_key_without_value(self):
        p = self.home / ".claude/settings.json"
        d = json.loads(p.read_text())
        d["skillOverrides"]["review"] = "SECRET123"
        write(p, json.dumps(d))
        code, out = self.run_validate()
        self.assertEqual(code, 1, out)
        self.assertIn("skillOverrides.review", out)
        self.assertNotIn("SECRET123", out)

    def test_invalid_settings_shape(self):
        write(self.home / ".claude/settings.json", "[]")
        self.assert_fails("G-skill-overrides")

    def test_ecc_enabled_in_claude(self):
        p = self.home / ".claude/settings.json"
        d = json.loads(p.read_text())
        d["enabledPlugins"]["ecc@ecc"] = True
        write(p, json.dumps(d))
        self.assert_fails("G-no-ecc")

    def test_ecc_in_codex(self):
        with open(self.home / ".codex/config.toml", "a") as f:
            f.write('\n[plugins."ecc@ecc"]\nenabled = true\n')
        self.assert_fails("G-no-ecc")

    def test_ecc_in_opencode_reports_location_not_content(self):
        write(self.home / ".config/opencode/opencode.jsonc", '{\n  "token": "SECRET123",\n  "plugin": ["ecc-universal"]\n}\n')
        code, out = self.run_validate()
        self.assertIn("opencode.jsonc:3", out)
        self.assertNotIn("SECRET123", out)
        self.assert_fails("G-no-ecc")

    def test_duplicate_codex_superpowers(self):
        p = self.home / ".codex/config.toml"
        write(p, p.read_text().replace("enabled = false", "enabled = true"))
        self.assert_fails("G-codex-superpowers")

    def test_missing_claude_superpowers(self):
        path = self.home / ".claude/settings.json"
        settings = json.loads(path.read_text())
        settings["enabledPlugins"].clear()
        write(path, json.dumps(settings))
        self.assert_fails("G-claude-superpowers")

    def test_missing_codex_superpowers(self):
        path = self.home / ".codex/config.toml"
        write(path, path.read_text().replace("enabled = true", "enabled = false"))
        self.assert_fails("G-codex-superpowers")

    def test_curated_codex_superpowers_alone_passes(self):
        write(self.home / ".codex/config.toml",
              '[plugins."superpowers@openai-curated"]\n# marketplace install\nenabled = true\n')
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)

    def test_orca_skill_missing_in_claude(self):
        (self.home / ".claude/skills/orchestration").unlink()
        self.assert_fails("G-orca-skills")
        _, out = self.run_validate()
        self.assertIn("Claude Code: missing orchestration", out)
        self.assertNotIn("Codex: missing orchestration", out)

    def test_orca_skill_broken_in_both_agents(self):
        (self.home / ".agents/skills/orca-cli/SKILL.md").unlink()
        self.assert_fails("G-orca-skills")
        _, out = self.run_validate()
        self.assertIn("Claude Code: missing orca-cli", out)
        self.assertIn("Codex: missing orca-cli", out)

    def test_missing_agents_md(self):
        (self.repo / "AGENTS.md").unlink()
        self.assert_fails("R-agents")

    def test_missing_status_rule(self):
        write(self.repo / "AGENTS.md", "# AGENTS.md\n")
        self.assert_fails("R-status-rule")

    def test_standalone_claude_md(self):
        write(self.repo / "CLAUDE.md", "# CLAUDE.md\n\nall the rules\n")
        self.assert_fails("R-pointers")

    def test_missing_claude_md(self):
        (self.repo / "CLAUDE.md").unlink()
        self.assert_fails("R-pointers")

    def test_long_cursorrules(self):
        write(self.repo / ".cursorrules", "rules\n" * 20)
        self.assert_fails("R-pointers")

    def test_cursorrules_pointer_passes(self):
        write(self.repo / ".cursorrules", "Follow AGENTS.md in the repository root.\n")
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)

    def test_skill_copy_instead_of_link(self):
        os.unlink(self.repo / ".claude/skills/gen-test")
        write(self.repo / ".claude/skills/gen-test/SKILL.md", "copy\n")
        self.assert_fails("R-skill-links")

    def test_skill_without_claude_link(self):
        write(self.repo / ".agents/skills/new-service/SKILL.md", "x\n")
        self.assert_fails("R-skill-links")

    def test_reversed_skill_layout(self):
        os.unlink(self.repo / ".claude/skills/gen-test")
        (self.repo / ".agents/skills/gen-test").rename(self.repo / ".claude/skills/gen-test")
        os.symlink("../../.claude/skills/gen-test", self.repo / ".agents/skills/gen-test")
        self.assert_fails("R-skill-links")

    def test_whole_dir_symlink_passes(self):
        os.unlink(self.repo / ".claude/skills/gen-test")
        (self.repo / ".claude/skills").rmdir()
        os.symlink("../.agents/skills", self.repo / ".claude/skills")
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)

    def test_clashing_skill(self):
        write(self.repo / ".agents/skills/tdd-workflow/SKILL.md", "x\n")
        os.symlink("../../.agents/skills/tdd-workflow", self.repo / ".claude/skills/tdd-workflow")
        self.assert_fails("R-clashing-skills")

    def test_untagged_plan_warns(self):
        write(self.repo / "docs/superpowers/specs/s.md", "# S\n\nno tag\n")
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)
        self.assertIn("WARN  R-plan-status", out)
        self.assertIn("docs/superpowers/specs/s.md", out)

    def test_status_after_body_warns(self):
        write(self.repo / "docs/superpowers/plans/p.md",
              "# P\n\nBody text\n\n> **Status: NOT IMPLEMENTED.** new\n")
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)
        self.assertIn("WARN  R-plan-status", out)


if __name__ == "__main__":
    unittest.main()
