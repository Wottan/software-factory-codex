"""Regression checks for CI failures; no third-party dependencies."""

from pathlib import Path
import os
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

    def assert_modified_config_fails(self, old, new, expected):
        path = self.root / ".codex/config.toml"
        original = path.read_text(encoding="utf-8")
        self.assertIn(old, original)
        path.write_text(original.replace(old, new, 1), encoding="utf-8")
        try:
            self.assertTrue(any(expected in error for error in validate(self.root)))
        finally:
            path.write_text(original, encoding="utf-8")

    def test_legacy_config(self):
        for old, new, expected in (
            ("[features.multi_agent_v2]", "[features]\nmulti_agent = true\n[features.multi_agent_v2]", "legacy"),
            ("[agents]", "[agents]\nmax_concurrent_threads_per_session = 2", "legacy agents"),
            ("[agents]", "[agents]\nmax_threads = 2", "legacy agents"),
            ("[agents]", "[agents]\nmax_depth = 2", "legacy agents"),
        ):
            with self.subTest(new=new):
                self.assert_modified_config_fails(old, new, expected)

    def test_invalid_v2_concurrency(self):
        for value in ("0", "1", "2", "4", "true", '"3"'):
            with self.subTest(value=value):
                self.assert_modified_config_fails(
                    "session = 3", f"session = {value}", "Expected V2 concurrency",
                )

    def test_disabled_agents_and_v2(self):
        self.assert_modified_config_fails("[agents]\nenabled = true", "[agents]\nenabled = false", "agents.enabled")
        self.assert_modified_config_fails(
            "[features.multi_agent_v2]\nenabled = true",
            "[features.multi_agent_v2]\nenabled = false", "multi_agent_v2.enabled",
        )

    def test_invalid_config_toml(self):
        self.assert_modified_config_fails("[agents]", "[agents", "Invalid TOML .codex/config.toml")

    def test_missing_and_duplicate_agent(self):
        path = self.root / ".codex/agents/backend.toml"
        path.unlink()
        self.assertTrue(any("roles missing" in error for error in validate(self.root)))
        shutil.copyfile(self.root / ".codex/agents/frontend.toml", path)
        self.assertTrue(any("duplicated" in error for error in validate(self.root)))

    def test_missing_v2_files(self):
        for relative in (
            "factory/VERSION", "factory/policies/agent-orchestration.md",
            "factory/templates/story/checkpoint.md", "factory/templates/story/quality-gates.md",
        ):
            with self.subTest(path=relative):
                (self.root / relative).unlink()
                self.assertIn(f"Missing/empty file: {relative}", validate(self.root))

    def test_missing_workflow_approval(self):
        path = self.root / "factory/workflows/enhance-product.md"
        path.write_text(path.read_text(encoding="utf-8").replace("STOP for MVP approval", "continue"), encoding="utf-8")
        self.assertTrue(any("missing approval gate" in error for error in validate(self.root)))

    def test_missing_skill(self):
        (self.root / ".agents/skills/quality-gates/SKILL.md").unlink()
        self.assertTrue(any("Cannot read" in error for error in validate(self.root)))

    def test_missing_structure(self):
        (self.root / "factory/policies/security.md").unlink()
        self.assertTrue(any("Missing/empty file" in error for error in validate(self.root)))

    def test_unsafe_read_only_roles(self):
        for role in ("reviewer", "security"):
            with self.subTest(role=role):
                path = self.root / f".codex/agents/{role}.toml"
                content = path.read_text(encoding="utf-8").replace('"read-only"', '"workspace-write"')
                path.write_text(content, encoding="utf-8")
                self.assertIn(f"{role}.toml: expected read-only", validate(self.root))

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
        shell = shutil.which("pwsh") or shutil.which("powershell.exe")
        self.assertIsNotNone(shell, "PowerShell is required for generator regression checks")
        env = os.environ.copy()
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
                    "GIT_OBJECT_DIRECTORY", "GIT_NAMESPACE"):
            env.pop(key, None)
        parent = Path(self.temp.name).resolve() / "products"
        command = [
            shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
            str(self.root / "scripts/new-product.ps1"), "-Name", "v2-smoke",
        ]
        def generate(root):
            return subprocess.run(
                [*command, "-ProductsRoot", str(root)], cwd=self.root, env=env,
                capture_output=True, text=True, errors="replace", timeout=30,
            )

        refused = generate(self.root / "products")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("outside the software-factory repository", refused.stderr)
        env["GIT_DIR"] = str(self.root / "foreign.git")
        redirected = generate(parent)
        del env["GIT_DIR"]
        self.assertNotEqual(redirected.returncode, 0)
        self.assertIn("Unset GIT_DIR", redirected.stderr)
        self.assertFalse(parent.exists())

        result = generate(parent)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        product = parent / "v2-smoke"
        def git(*args):
            return subprocess.run(
                ["git", "-C", str(product), *args], env=env,
                capture_output=True, text=True, timeout=15,
            )

        top = git("rev-parse", "--show-toplevel")
        self.assertEqual(top.returncode, 0, top.stderr)
        self.assertEqual(Path(top.stdout.strip()).resolve(), product)
        self.assertEqual(git("symbolic-ref", "--short", "HEAD").stdout.strip(), "main")
        self.assertNotEqual(git("rev-parse", "--verify", "HEAD").returncode, 0)
        self.assertEqual(git("remote").stdout.strip(), "")
        for relative in (
            "factory/VERSION", "factory/policies/agent-orchestration.md",
            "factory/templates/story/checkpoint.md", "factory/templates/story/quality-gates.md",
            ".codex/config.toml",
        ):
            self.assertEqual((product / relative).read_bytes(), (self.root / relative).read_bytes())
        self.assertNotEqual(generate(parent).returncode, 0)
        nested = generate(product / "children")
        self.assertNotEqual(nested.returncode, 0)
        self.assertIn("inside an existing Git repository", nested.stderr)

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
