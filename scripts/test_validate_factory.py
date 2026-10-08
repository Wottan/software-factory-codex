"""Regression checks for CI failures; no third-party dependencies."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from validate_factory import validate


class FactoryValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "factory"
        source = Path(__file__).resolve().parent.parent
        self.root.mkdir()
        for name in (".codex", ".agents", ".github", "factory", "scripts"):
            shutil.copytree(source / name, self.root / name, ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("AGENTS.md", "README.md", ".gitignore", ".gitattributes"):
            shutil.copyfile(source / name, self.root / name)
        (self.root / "products").mkdir()

    def test_valid_repository(self):
        self.assertEqual(validate(self.root), [])

    def test_invalid_toml(self):
        (self.root / ".codex/agents/backend.toml").write_text('name = [', encoding="utf-8")
        self.assertTrue(any("Invalid TOML" in error for error in validate(self.root)))

    def test_missing_skill(self):
        (self.root / ".agents/skills/quality-gates/SKILL.md").unlink()
        self.assertTrue(any("Cannot read" in error for error in validate(self.root)))

    def test_missing_structure(self):
        (self.root / "factory/policies/security.md").unlink()
        self.assertTrue(any("Missing/empty file" in error for error in validate(self.root)))

    def test_unsafe_reviewer(self):
        path = self.root / ".codex/agents/reviewer.toml"
        path.write_text(path.read_text(encoding="utf-8").replace('"read-only"', '"workspace-write"'), encoding="utf-8")
        self.assertTrue(any("expected read-only" in error for error in validate(self.root)))

    def test_malformed_config_table(self):
        (self.root / ".codex/config.toml").write_text('agents = "invalid"', encoding="utf-8")
        self.assertTrue(any("agents.enabled" in error for error in validate(self.root)))

    def test_invalid_skill_scalar(self):
        path = self.root / ".agents/skills/quality-gates/SKILL.md"
        for scalar in ("# comment", "hello: world"):
            with self.subTest(scalar=scalar):
                path.write_text(f"---\nname: quality-gates\ndescription: {scalar}\n---\nInstructions\n", encoding="utf-8")
                self.assertTrue(any("plain YAML scalar" in error for error in validate(self.root)))

    def test_product_generator_uses_independent_git_repo(self):
        source = Path(__file__).resolve().parent.parent
        script = (source / "scripts/new-product.ps1").read_text(encoding="utf-8-sig")
        self.assertIn("Split-Path $factoryRoot -Parent", script)
        self.assertIn("git -C $dst init -b main", script)
        self.assertIn("if ($Publish)", script)
        self.assertIn("gh repo create", script)
        self.assertIn("--private", script)
        self.assertIn("Product already exists", script)
        self.assertIn("outside the software-factory repository", script)

    def test_create_product_requires_separate_repo_and_approval(self):
        source = Path(__file__).resolve().parent.parent
        workflow = (source / "factory/workflows/create-product.md").read_text(encoding="utf-8")
        self.assertIn("outside the factory tree", workflow)
        self.assertIn("STOP for MVP approval", workflow)
        self.assertIn("STOP for technical-plan approval", workflow)
        self.assertIn("explicit", workflow)

    def test_cli_failure_exit_code(self):
        (self.root / "factory/policies/security.md").unlink()
        result = subprocess.run(
            [sys.executable, "-B", str(self.root / "scripts/validate_factory.py"), "--root", str(self.root)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Missing/empty file: factory/policies/security.md", result.stdout)


if __name__ == "__main__":
    unittest.main()
