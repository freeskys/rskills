"""Tests for skills/rskills-standardize-agent-behavior/scripts/validate.py.

Each test builds a home and a repo that follow the approach, breaks one
thing, and checks that exactly the expected check fails.
Run: python3 -m unittest discover -s tests
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/rskills-standardize-agent-behavior/scripts/validate.py"

PLAN_ROW = "| Plan, review | `claude-opus-5-5` | `gpt-6.2-sol` | `high` |"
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
DIAGRAM_RULE = "<!-- rskills:superpowers-sequence-diagrams -->"
DIAGRAM = "## Sequence diagram\n\n```mermaid\nsequenceDiagram\n    A->>B: Request\n```\n"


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
        "enabledPlugins": {"superpowers@claude-plugins-official": True, "ponytail@ponytail": True},
        "extraKnownMarketplaces": {},
    }))
    write(home / ".codex/config.toml",
          '[plugins."superpowers@claude-plugins-official"]\nenabled = true\n\n'
          '[plugins."superpowers@openai-curated"]\nenabled = false\n')
    write(home / ".agents/skills/ponytail/SKILL.md", "---\nname: ponytail\n---\n")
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
        self.bin = root / "bin"
        write(self.bin / "rtk", "#!/bin/sh\n")
        (self.bin / "rtk").chmod(0o755)
        (self.bin / "git").symlink_to(shutil.which("git"))
        good_home(self.home)
        good_repo(self.repo)

    def tearDown(self):
        self.tmp.cleanup()

    def run_validate(self, *args):
        env = dict(os.environ, HOME=str(self.home), PATH=str(self.bin))
        r = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(self.repo), *args],
                           env=env, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def assert_fails(self, check_id, *args):
        code, out = self.run_validate(*args)
        self.assertEqual(code, 1, out)
        failed = {line.split()[1] for line in out.splitlines() if line.startswith("FAIL")}
        self.assertEqual(failed, {check_id}, out)

    def test_good_setup_passes(self):
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)
        self.assertNotIn("FAIL", out)
        self.assertNotIn("WARN", out)
        self.assertIn("PASS  G-rtk", out)
        self.assertIn("PASS  G-ponytail", out)

    def test_single_agent_audit_accepts_codex_without_claude(self):
        shutil.rmtree(self.home / ".claude")
        code, out = self.run_validate("--agent", "codex", "--global-only")
        self.assertEqual(code, 0, out)
        self.assertIn("PASS  G-codex-superpowers", out)
        self.assertIn("PASS  G-rtk", out)
        self.assertIn("PASS  G-ponytail", out)
        self.assertNotIn(".claude", out)
        self.assertNotIn("R-agents", out)
        (self.home / ".codex/config.toml").unlink()
        self.assert_fails("G-codex-superpowers", "--agent", "codex", "--global-only")

    def test_single_agent_audit_accepts_claude_without_codex(self):
        shutil.rmtree(self.home / ".codex")
        shutil.rmtree(self.home / ".agents/skills/ponytail")
        code, out = self.run_validate("--agent", "claude-code", "--global-only")
        self.assertEqual(code, 0, out)
        self.assertIn("PASS  G-claude-superpowers", out)
        self.assertIn("PASS  G-skill-overrides", out)
        self.assertIn("PASS  G-ponytail", out)
        self.assertNotIn(".codex", out)
        (self.bin / "rtk").unlink()
        self.assert_fails("G-rtk", "--agent", "claude-code", "--global-only")

    def test_single_agent_audit_reports_unverified_plugin_discovery(self):
        shutil.rmtree(self.home / ".claude")
        shutil.rmtree(self.home / ".codex")
        for agent in ("opencode", "antigravity", "pi", "kilo"):
            with self.subTest(agent=agent):
                code, out = self.run_validate("--agent", agent, "--global-only")
                self.assertEqual(code, 0, out)
                self.assertIn("PASS  G-rtk", out)
                self.assertIn(f"WARN  G-agent-coverage  {agent}:", out)
                self.assertNotIn("G-ponytail", out)
                self.assertNotIn("G-codex-superpowers", out)
                self.assertNotIn("G-claude-superpowers", out)

    def test_single_agent_orca_audit_skips_pair_comparison(self):
        shutil.rmtree(self.home / ".claude")
        flags = ("--agent", "codex", "--with-orca", "--global-only")
        code, out = self.run_validate(*flags)
        self.assertEqual(code, 0, out)
        self.assertIn("PASS  G-orca-skills", out)
        self.assertNotIn("G-model-sync", out)
        (self.home / ".agents/skills/orchestration/SKILL.md").unlink()
        self.assert_fails("G-orca-skills", *flags)

    def test_missing_tools_fail_global_checks_in_both_variants(self):
        (self.bin / "rtk").unlink()
        (self.home / ".agents/skills/ponytail/SKILL.md").unlink()
        for flags in ((), ("--with-orca",)):
            with self.subTest(flags=flags):
                code, out = self.run_validate(*flags)
                self.assertEqual(code, 1, out)
                failed = {line.split()[1] for line in out.splitlines() if line.startswith("FAIL")}
                self.assertEqual(failed, {"G-rtk", "G-ponytail"}, out)
                self.assertIn("FAIL  G-ponytail  Codex", out)
                self.assertNotIn("FAIL  G-ponytail  Claude Code", out)

        code, out = self.run_validate("--repo-only")
        self.assertEqual(code, 0, out)
        self.assertNotIn("G-rtk", out)
        self.assertNotIn("G-ponytail", out)

    def test_ponytail_plugin_is_recognized_in_codex(self):
        (self.home / ".agents/skills/ponytail/SKILL.md").unlink()
        config = self.home / ".codex/config.toml"
        original = config.read_text()
        for header in ('[plugins."ponytail@ponytail"]', "  [ plugins . 'ponytail@ponytail' ]"):
            with self.subTest(header=header):
                write(config, original + f"\n{header}\nenabled = true\n")
                code, out = self.run_validate()
                self.assertEqual(code, 0, out)
                self.assertIn("PASS  G-ponytail", out)

    def test_base_setup_passes_without_orca(self):
        routing = "## Skill routing\n\n" + OWNERS.replace("Orca orchestration (see Plan execution)", "Local execution")
        write(self.home / ".claude/CLAUDE.md", routing)
        write(self.home / ".codex/AGENTS.md", routing)
        (self.home / ".agents/skills/orca-cli/SKILL.md").unlink()
        (self.home / ".agents/skills/orchestration/SKILL.md").unlink()
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)
        self.assertIn("PASS  G-claude-routing", out)
        self.assertIn("PASS  R-agents", out)
        self.assertNotIn("Orca", out)
        self.assertNotIn("G-orca-skills", out)
        self.assertNotIn("G-model-sync", out)

    def test_orca_setup_passes_with_original_checks(self):
        code, out = self.run_validate("--with-orca")
        self.assertEqual(code, 0, out)
        self.assertIn("PASS  G-model-sync", out)
        self.assertIn("PASS  G-orca-skills", out)
        self.assertIn("PASS  R-agents", out)

    def test_orca_section_required_in_orca_mode(self):
        write(self.home / ".codex/AGENTS.md", ROUTING.split("## Plan execution (Orca)")[0])
        self.assert_fails("G-codex-routing", "--with-orca")

    def test_missing_claude_routing(self):
        write(self.home / ".claude/CLAUDE.md", "# me\n")
        self.assert_fails("G-claude-routing")

    def test_missing_codex_routing(self):
        write(self.home / ".codex/AGENTS.md", "@RTK.md\n")
        self.assert_fails("G-codex-routing")

    def test_model_ids_out_of_sync(self):
        write(self.home / ".codex/AGENTS.md", "@RTK.md\n\n" + ROUTING.replace("gpt-6-luna", "gpt-6-old"))
        self.assert_fails("G-model-sync", "--with-orca")
        _, out = self.run_validate("--with-orca")
        self.assertIn("model tier row 'Execute' differs", out)
        self.assertNotIn("missing, incomplete", out)

    def test_model_tier_row_missing(self):
        write(self.home / ".codex/AGENTS.md", ROUTING.rsplit("| Execute |", 1)[0])
        self.assert_fails("G-codex-routing", "--with-orca")

    def test_orca_model_table_is_validated_per_agent(self):
        header = ROUTING.split("| Plan, review |")[0]
        no_table = "model tier table with a 'Role | Claude | Codex | Effort' header and delimiter row is missing"
        rows = lambda *names: tuple(f"model tier row '{name}' is missing or malformed" for name in names)
        broken = {
            "empty section": (ROUTING.split("| Role |")[0], (no_table,)),
            "missing header": (ROUTING.replace("| Role | Claude | Codex | Effort |\n", ""), (no_table,)),
            "missing delimiter": (ROUTING.replace("|---|---|---|---|\n", ""), (no_table,)),
            "three-cell delimiter": (ROUTING.replace("|---|---|---|---|", "|---|---|---|"), (no_table,)),
            "swapped Claude and Codex": (ROUTING.replace("| Claude | Codex |", "| Codex | Claude |"), (no_table,)),
            "missing Effort column": (ROUTING.replace("| Effort |", "|"), (no_table,)),
            "swapped table before fenced example": (
                ROUTING.replace("| Claude | Codex |", "| Codex | Claude |") + "\n```markdown\n" + TIERS + "```\n", (no_table,)),
            "fenced example only": (ROUTING.replace(TIERS, "~~~~\n" + TIERS + "```\n~~~~\n"), (no_table,)),
            "table split by fence": (ROUTING.replace(PLAN_ROW, "```\n" + PLAN_ROW + "\n```"), rows("Plan, review")),
            "empty table": (header, rows("Plan, review", "Execute")),
            "incomplete row": (ROUTING.replace(" `gpt-6.2-sol` |", " |"), rows("Plan, review")),
            **{case: (ROUTING.replace(PLAN_ROW, "| Plan, review |" + cells), rows("Plan, review")) for case, cells in {
                "misplaced spans": " `claude-opus-5-5` `gpt-6.2-sol` `high` | | |",
                "whitespace-only value": " `claude-opus-5-5` | `  ` | `high` |",
                "whitespace-only cell": " `claude-opus-5-5` |   | `high` |",
                "two values in a cell": " `claude-opus-5-5` `extra` | `gpt-6.2-sol` | `high` |",
                "unquoted text": " `claude-opus-5-5` | `gpt-6.2-sol` or other | `high` |",
                "extra cell": " `claude-opus-5-5` | `gpt-6.2-sol` | `high` | `extra` |",
                "empty trailing cell": " `claude-opus-5-5` | `gpt-6.2-sol` | `high` ||",
            }.items()},
            "duplicate row": (ROUTING.replace(PLAN_ROW, PLAN_ROW + "\n" + PLAN_ROW), rows("Plan, review")),
        }
        for agent, check, name in (("claude-code", "G-claude-routing", ".claude/CLAUDE.md"),
                                   ("codex", "G-codex-routing", ".codex/AGENTS.md")):
            path = self.home / name
            for case, (text, messages) in broken.items():
                write(path, text)
                for selection in (("--agent", agent), ()):
                    with self.subTest(agent=agent, case=case, selection=selection):
                        flags = ("--with-orca", "--global-only", *selection)
                        code, out = self.run_validate(*flags)
                        failed = {line.split()[1] for line in out.splitlines() if line.startswith("FAIL")}
                        self.assertEqual(code, 1, out)
                        self.assertEqual(failed, {check}, out)
                        self.assertNotIn("G-model-sync", out)
                        for message in messages:
                            self.assertIn(f"{path}: {message}", out)
            write(path, ROUTING)

    def test_model_tier_table_accepts_gfm_variants(self):
        variants = {
            "no trailing pipes": "\n".join(line.rstrip("|") for line in TIERS.splitlines()) + "\n",
            "no outer pipes": "\n".join(line.strip("|") for line in TIERS.splitlines()) + "\n",
            "loose whitespace and aligned delimiter": TIERS
                .replace("| Role | Claude |", "|  Role|Claude  |")
                .replace("|---|---|---|---|", "| :--- |:-:| ---: | - |")
                .replace("| Execute | `claude-sonnet-5-5` |", "|Execute|  `claude-sonnet-5-5`|  ") + "\n\nText after.\n",
            "fenced example after live table": TIERS + "\n```\n" + TIERS.replace("gpt-6-luna", "gpt-old") + "```\n",
            "fenced level-two heading before table": "```markdown\n## Example\n```\n\n" + TIERS,
            "commented level-two heading before table": "<!--\n## Draft\n-->\n\n" + TIERS,
            "three leading spaces": "".join("   " + line for line in TIERS.splitlines(True)),
        }
        for case, tiers in variants.items():
            write(self.home / ".codex/AGENTS.md", ROUTING.replace(TIERS, tiers))
            with self.subTest(case=case):
                code, out = self.run_validate("--with-orca", "--global-only")
                self.assertEqual(code, 0, out)
                self.assertIn("PASS  G-codex-routing", out)
                self.assertIn("PASS  G-model-sync", out)

    def test_orca_section_ignores_fenced_commented_and_indented_copies(self):
        path = self.home / ".codex/AGENTS.md"
        routing, orca = ROUTING.split("## Plan execution (Orca)")
        no_table = (f"{path}: model tier table with a 'Role | Claude | Codex | Effort' "
                    "header and delimiter row is missing")
        broken = {
            "fenced-only section": (routing + "```markdown\n## Plan execution (Orca)" + orca + "```\n",
                                    f"{path} has no '## Plan execution (Orca)' section"),
            "comment-only section": (routing + "<!--\n## Plan execution (Orca)" + orca + "-->\n",
                                     f"{path} has no '## Plan execution (Orca)' section"),
            "comment-only table": (ROUTING.replace(TIERS, "<!--\n" + TIERS + "-->\n"), no_table),
            "indented-code-only table": (ROUTING.replace(TIERS, "".join("    " + line for line in TIERS.splitlines(True))),
                                         no_table),
            "tab-indented table": (ROUTING.replace(TIERS, "".join("\t" + line for line in TIERS.splitlines(True))),
                                   no_table),
        }
        for case, (text, message) in broken.items():
            write(path, text)
            with self.subTest(case=case):
                code, out = self.run_validate("--with-orca", "--global-only")
                failed = {line.split()[1] for line in out.splitlines() if line.startswith("FAIL")}
                self.assertEqual(code, 1, out)
                self.assertEqual(failed, {"G-codex-routing"}, out)
                self.assertIn(message, out)
                self.assertNotIn("G-model-sync", out)

    def test_model_table_is_not_checked_without_orca_or_for_other_agents(self):
        for name in (".claude/CLAUDE.md", ".codex/AGENTS.md"):
            write(self.home / name, ROUTING.split("| Role |")[0])
        for flags in (("--agent", "codex"), ("--agent", "claude-code"), (),
                      ("--agent", "opencode", "--with-orca")):
            with self.subTest(flags=flags):
                _, out = self.run_validate("--global-only", *flags)
                self.assertNotIn("model tier", out)

    def test_orca_owner_drift(self):
        write(self.home / ".codex/AGENTS.md", ROUTING.replace("Orca orchestration", "Local execution"))
        self.assert_fails("G-codex-routing", "--with-orca")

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
        (self.home / ".claude/skills/ponytail").symlink_to("../../.agents/skills/ponytail")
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
        del settings["enabledPlugins"]["superpowers@claude-plugins-official"]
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
        self.assert_fails("G-orca-skills", "--with-orca")
        _, out = self.run_validate("--with-orca")
        self.assertIn("Claude Code: missing orchestration", out)
        self.assertNotIn("Codex: missing orchestration", out)

    def test_orca_skill_broken_in_both_agents(self):
        (self.home / ".agents/skills/orca-cli/SKILL.md").unlink()
        self.assert_fails("G-orca-skills", "--with-orca")
        _, out = self.run_validate("--with-orca")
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
        code, out = self.run_validate()
        self.assertEqual(code, 0, out)

    def test_gitignored_link_dir_passes_when_copies_are_tracked(self):
        os.unlink(self.repo / ".claude/skills/gen-test")
        (self.repo / ".agents/skills/gen-test").rename(self.repo / ".claude/skills/gen-test")
        os.symlink("../../.claude/skills/gen-test", self.repo / ".agents/skills/gen-test")
        write(self.repo / ".gitignore", ".agents/skills\n")
        code, out = self.run_validate("--repo-only")
        self.assertEqual(code, 0, out)
        self.assertIn("PASS  R-skills-tracked", out)

    def test_gitignored_claude_links_pass_when_agents_copies_are_tracked(self):
        write(self.repo / ".gitignore", ".claude/skills\n")
        code, out = self.run_validate("--repo-only")
        self.assertEqual(code, 0, out)
        self.assertIn("PASS  R-skills-tracked", out)

    def test_gitignored_canonical_skills_warn(self):
        write(self.repo / ".gitignore", ".agents/skills\n")
        code, out = self.run_validate("--repo-only")
        self.assertEqual(code, 0, out)
        self.assertIn("WARN  R-skills-tracked", out)
        self.assertIn(".agents/skills is ignored", out)
        self.assertNotIn(".claude/skills is ignored", out)

    def test_gitignored_links_outside_the_repo_still_warn(self):
        outside = self.repo.parent / "outside-skill"
        write(outside / "SKILL.md", "---\nname: gen-test\n---\n")
        os.unlink(self.repo / ".claude/skills/gen-test")
        (self.repo / ".claude/skills").rmdir()
        shutil.rmtree(self.repo / ".agents/skills/gen-test")
        os.symlink(outside, self.repo / ".agents/skills/gen-test")
        write(self.repo / ".gitignore", ".agents/skills\n")
        code, out = self.run_validate("--repo-only")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL  R-skill-links", out)
        self.assertIn("WARN  R-skills-tracked", out)

    def test_skill_link_to_other_target_fails(self):
        os.unlink(self.repo / ".claude/skills/gen-test")
        os.symlink("../../CLAUDE.md", self.repo / ".claude/skills/gen-test")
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

    def enable_sequence_diagrams(self):
        write(self.repo / "AGENTS.md", f"# AGENTS.md\n\n{STATUS_RULE}\n{DIAGRAM_RULE}\n")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-C", str(self.repo), "-c", "user.name=Fixture",
             "-c", "user.email=fixture@example.com", *args], text=True).strip()

    def test_sequence_diagram_check_is_opt_in(self):
        code, out = self.run_validate("--repo-only")
        self.assertEqual(code, 0, out)
        self.assertNotIn("R-sequence-diagram", out)

    def test_sequence_diagram_checks_changed_documents(self):
        self.enable_sequence_diagrams()
        self.git("add", ".")
        self.git("commit", "-qm", "Baseline")
        doc = "# Design\n> **Status: NOT IMPLEMENTED.**\n\n"
        good = {
            "specs/sequence.md": DIAGRAM,
            "plans/omission.md": "## Sequence diagram\n\nOmitted: Single task with no handoff.\n",
        }
        bad = {
            "plans/missing.md": "No sequence yet.\n",
            "specs/empty.md": "## Sequence diagram\n```mermaid\nsequenceDiagram\n```\n",
            "specs/empty-reason.md": "## Sequence diagram\nOmitted: \n",
            "specs/example.md": f"````markdown\n{DIAGRAM}````\n",
            "specs/unclosed.md": DIAGRAM.removesuffix("```\n"),
            "specs/both.md": DIAGRAM + "\nOmitted: Example.\n",
            "specs/omission-unclosed.md": "## Sequence diagram\nOmitted: Example.\n```mermaid\n",
        }
        for rel, body in (good | bad).items():
            write(self.repo / "docs/superpowers" / rel, doc + body)

        for flags in (("--repo-only",), ("--repo-only", "--with-orca")):
            with self.subTest(flags=flags):
                code, out = self.run_validate(*flags)
                self.assertEqual(code, 0, out)
                warnings = {line.split()[2] for line in out.splitlines()
                            if line.startswith("WARN  R-sequence-diagram")}
                self.assertEqual(warnings, {f"docs/superpowers/{rel}" for rel in bad}, out)

    def test_sequence_diagram_changed_paths_and_explicit_base(self):
        self.enable_sequence_diagrams()
        docs = self.repo / "docs/superpowers/plans"
        for name in ("staged", "unstaged", "deleted"):
            write(docs / f"{name}.md", f"# {name}\n> **Status: NOT IMPLEMENTED.**\n")
        self.git("add", ".")
        self.git("commit", "-qm", "Baseline")
        base = self.git("rev-parse", "HEAD")
        self.git("mv", "docs/superpowers/plans/p.md", "docs/superpowers/plans/renamed.md")
        (docs / "deleted.md").unlink()
        for name in ("staged", "unstaged", "renamed"):
            p = docs / f"{name}.md"
            write(p, p.read_text() + "\nChanged.\n")
        self.git("add", "docs/superpowers/plans/staged.md")

        def sequence_warnings(*flags):
            code, out = self.run_validate("--repo-only", *flags)
            self.assertEqual(code, 0, out)
            return {line.split()[2] for line in out.splitlines()
                    if line.startswith("WARN  R-sequence-diagram")}

        changed = {f"docs/superpowers/plans/{name}.md" for name in ("staged", "unstaged", "renamed")}
        self.assertEqual(sequence_warnings(), changed)
        self.git("add", "-A")
        self.git("commit", "-qm", "Change plans")
        self.assertEqual(sequence_warnings(), set())
        self.assertEqual(sequence_warnings("--diff-base", base), changed)

    def test_sequence_diagram_checks_staged_and_untracked_documents_without_head(self):
        self.enable_sequence_diagrams()
        self.git("add", "docs/superpowers/plans/p.md")
        write(self.repo / "docs/superpowers/specs/s.md", "# Spec\n> **Status: NOT IMPLEMENTED.**\n")
        code, out = self.run_validate("--repo-only")
        self.assertEqual(code, 0, out)
        self.assertIn("WARN  R-sequence-diagram  docs/superpowers/plans/p.md", out)
        self.assertIn("WARN  R-sequence-diagram  docs/superpowers/specs/s.md", out)

    def test_sequence_diagram_invalid_diff_base_fails(self):
        self.enable_sequence_diagrams()
        code, out = self.run_validate("--repo-only", "--diff-base", "missing-revision")
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL  R-sequence-diagram", out)
        self.assertIn("missing-revision", out)


if __name__ == "__main__":
    unittest.main()
