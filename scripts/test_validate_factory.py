"""Regression checks for CI failures; no third-party dependencies."""

from hashlib import sha256
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from validate_factory import preflight, validate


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

    def test_adaptive_structure_reports_missing_entries(self):
        cases = (
            ("factory/policies/agent-orchestration.md", "| `UNKNOWN_FAILURE` |",
             "missing table row UNKNOWN_FAILURE"),
            ("factory/policies/agent-orchestration.md", "| `BLOCKED` |",
             "missing table row BLOCKED"),
            ("factory/policies/agent-orchestration.md",
             "The checkpoint is a record and cannot independently authorize",
             "missing safeguard for approval source"),
            ("factory/policies/definition-of-done.md", "| L3 |", "missing table row L3"),
            ("factory/templates/story/checkpoint.md", "- Active incident IDs and incident ledger link",
             "missing template field"),
            ("factory/templates/story/quality-gates.md", "- Story budget and source",
             "missing template field"),
        )
        for relative, marker, diagnostic in cases:
            with self.subTest(relative=relative, marker=marker):
                path = self.root / relative
                original = path.read_text(encoding="utf-8")
                self.assertIn(marker, original)
                path.write_text(original.replace(marker, "omitted", 1), encoding="utf-8")
                try:
                    self.assertTrue(any(relative in error and diagnostic in error
                                        for error in validate(self.root)))
                finally:
                    path.write_text(original, encoding="utf-8")

    def test_preflight_reports_missing_git_or_unusable_powershell(self):
        with patch("validate_factory.shutil.which", return_value=None), \
             patch("validate_factory.subprocess.run") as run:
            self.assertIn("Git not found", preflight()[0])
            run.assert_not_called()
        with patch("validate_factory.shutil.which", side_effect=lambda name: name), \
             patch("validate_factory.subprocess.run",
                   side_effect=[None, subprocess.TimeoutExpired("pwsh", 10)]):
            self.assertIn("PowerShell could not be invoked", preflight()[0])

    def test_preflight_checks_temporary_storage(self):
        with patch("validate_factory.shutil.which", side_effect=lambda name: name), \
             patch("validate_factory.subprocess.run"):
            self.assertEqual(preflight(), [])
            with patch("validate_factory.tempfile.TemporaryDirectory", side_effect=PermissionError):
                self.assertIn("temporary fixture directory is unusable", preflight()[0])

    def test_verify_stops_before_suite_when_git_is_missing(self):
        shell = shutil.which("pwsh") or shutil.which("powershell.exe")
        # The absolute shell and a temporary Python shim keep PATH independent of the host.
        shim_dir = Path(self.temp.name) / "preflight-bin"
        shim_dir.mkdir()
        if os.name == "nt":
            shim = shim_dir / "python.cmd"
            shim.write_text(f'@"{sys.executable}" %*\n', encoding="utf-8")
        else:
            import shlex
            shim = shim_dir / "python"
            shim.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} "$@"\n', encoding="utf-8")
            shim.chmod(0o755)
        suite = self.root / "scripts/test_validate_factory.py"
        marker = suite.with_suffix(".started")
        suite.write_text("from pathlib import Path\nPath(__file__).with_suffix('.started').touch()\n",
                         encoding="utf-8")
        result = subprocess.run(
            [shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
             str(self.root / "scripts/verify.ps1"), "-CI"],
            env={**os.environ, "PATH": str(shim_dir)}, capture_output=True, text=True,
            errors="replace", timeout=30,
        )
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("Regression preflight: Git not found", result.stdout + result.stderr)
        self.assertFalse(marker.exists())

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
        temp = Path(self.temp.name).resolve()
        source = Path(__file__).resolve().parent.parent

        def setup_git(*args, cwd):
            result = subprocess.run(["git", *args], cwd=cwd, env=env,
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        clone = temp / "clone"
        setup_git("init", str(clone), cwd=temp)

        def factory_git(*args):
            return subprocess.check_output(["git", *args], cwd=source, env=env, text=True).strip()

        # Borrow the existing objects read-only, including on shallow detached CI checkouts.
        objects = factory_git("rev-parse", "--path-format=absolute", "--git-path", "objects")
        (clone / ".git/objects/info/alternates").write_bytes((objects + "\n").encode("utf-8"))
        baseline = factory_git("rev-parse", "HEAD")
        (clone / ".git/shallow").write_bytes((baseline + "\n").encode("ascii"))
        linked = temp / "linked"
        setup_git("worktree", "add", "--detach", str(linked), baseline, cwd=clone)
        self.assertTrue((linked / ".git").is_file())
        self.assertEqual(
            subprocess.check_output(["git", "rev-parse", "--is-shallow-repository"],
                                    cwd=linked, env=env, text=True).strip(), "true",
        )
        for name in (".codex", ".agents", "factory", "scripts"):
            shutil.copytree(self.root / name, linked / name, dirs_exist_ok=True)
        agents_bytes = (self.root / "AGENTS.md").read_bytes() + b"\n<!-- fixture edit -->\n"
        (linked / "AGENTS.md").write_bytes(agents_bytes)
        (linked / ".codex/agents/unapproved.toml").write_text("local only", encoding="utf-8")
        setup_git("add", ".codex/agents/unapproved.toml", cwd=linked)
        (linked / ".agents/local-secret.md").write_text("fixture", encoding="utf-8")
        parent = temp / "products"
        command = [
            shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
            str(linked / "scripts/new-product.ps1"), "-Name", "v2-smoke",
        ]
        def generate(root):
            return subprocess.run(
                [*command, "-ProductsRoot", str(root)], cwd=linked, env=env,
                capture_output=True, text=True, errors="replace", timeout=30,
            )

        refused = generate(linked / "products")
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
        provenance = (product / "factory/SNAPSHOT.md").read_text(encoding="utf-8-sig")
        self.assertIn("Origin: development", provenance)
        self.assertIn("Release tag: none", provenance)
        self.assertIn(f"{sha256(agents_bytes).hexdigest()}  AGENTS.md", provenance)
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=linked, text=True).strip()
        self.assertIn(f"Factory HEAD: {head}", provenance)
        self.assertFalse((product / ".codex/agents/unapproved.toml").exists())
        self.assertFalse((product / ".agents/local-secret.md").exists())
        instructions = (product / "AGENTS.md").read_text(encoding="utf-8-sig")
        self.assertTrue(instructions.startswith((self.root / "AGENTS.md").read_text(encoding="utf-8")))
        self.assertIn("enhance-product.md for a new story in this existing product", instructions)
        self.assertNotEqual(generate(parent).returncode, 0)
        nested = generate(product / "children")
        self.assertNotEqual(nested.returncode, 0)
        self.assertIn("inside an existing Git repository", nested.stderr)

        policies = linked / "factory/policies"
        outside = temp / "outside"
        policies.rename(outside)
        if os.name == "nt":
            link = subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(policies), str(outside)],
                                  capture_output=True, text=True, timeout=15)
            self.assertEqual(link.returncode, 0, link.stdout + link.stderr)
            self.addCleanup(lambda: policies.rmdir() if policies.exists() else None)
        else:
            policies.symlink_to(outside, target_is_directory=True)
        destination = temp / "link-test"
        blocked = generate(destination)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("cannot traverse a symbolic link or junction", blocked.stderr)
        self.assertFalse(destination.exists())

    def test_create_product_requires_separate_repo_and_approval(self):
        source = Path(__file__).resolve().parent.parent
        workflow = (source / "factory/workflows/create-product.md").read_text(encoding="utf-8")
        self.assertIn("outside the factory tree", workflow)
        self.assertIn("STOP for MVP approval", workflow)
        self.assertIn("STOP for technical-plan approval", workflow)
        self.assertIn("explicit", workflow)

    def test_release_tag_provenance_in_temporary_worktree(self):
        self.assert_snapshot_provenance("2.1.0-rc.1")

    def test_stable_release_tag_provenance_in_temporary_worktree(self):
        self.assert_snapshot_provenance("2.1.0")

    def test_adaptive_release_tag_provenance_in_temporary_worktree(self):
        self.assert_snapshot_provenance("2.2.0", check_local_variants=False)

    def assert_snapshot_provenance(self, version, *, check_local_variants=True):
        shell = shutil.which("pwsh") or shutil.which("powershell.exe")
        self.assertIsNotNone(shell)
        temp = Path(self.temp.name).resolve()
        hooks = temp / "empty-hooks"
        hooks.mkdir()
        env = os.environ.copy()
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
                    "GIT_OBJECT_DIRECTORY", "GIT_NAMESPACE"):
            env.pop(key, None)

        def git(*args, cwd=None):
            return subprocess.check_output([
                "git", "-c", f"core.hooksPath={hooks}", "-c", "user.name=Factory Fixture",
                "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgSign=false",
                "-c", "tag.gpgSign=false", *args,
            ], cwd=cwd or self.root, env=env, stderr=subprocess.PIPE, text=True, timeout=30).strip()

        # Fixture commits, tag and linked worktree exist only in TemporaryDirectory.
        tag = f"v{version}"
        (self.root / "factory/VERSION").write_bytes(f"{version}\n".encode("ascii"))
        git("init")
        git("add", "--all")
        git("commit", "-m", "Tagged snapshot fixture")
        tagged = git("rev-parse", "HEAD")
        git("tag", tag, tagged)
        (self.root / "README.md").write_bytes(b"# Later fixture commit\n")
        git("add", "README.md")
        git("commit", "-m", "Different snapshot fixture")
        later = git("rev-parse", "HEAD")
        self.assertNotEqual(later, tagged)
        linked = temp / "release-worktree"
        git("worktree", "add", "--detach", str(linked), tagged)
        self.assertTrue((linked / ".git").is_file())

        def generate(source, name, origin, base, expected_tag):
            products = temp / "generated"
            result = subprocess.run([
                shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                str(source / "scripts/new-product.ps1"), "-Name", name, "-ProductsRoot", str(products),
            ], cwd=source, env=env, capture_output=True, text=True, errors="replace", timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            product = products / name
            snapshot = (product / "factory/SNAPSHOT.md").read_text(encoding="utf-8-sig")
            for field in (f"Origin: {origin}", f"Factory HEAD: {base}",
                          f"Release tag: {expected_tag}", f"Version declared by Factory source: {version}"):
                self.assertIn(f"- {field}\n", snapshot)
            manifest = dict(line.strip().split("  ", 1)[::-1]
                            for line in snapshot.splitlines() if line.startswith("    "))
            expected = git("ls-tree", "-r", "--name-only", "HEAD", "--",
                           "AGENTS.md", ".gitignore", ".gitattributes", ".codex/config.toml",
                           ".codex/agents", ".agents/skills", "factory", cwd=source)
            self.assertEqual(set(manifest), set(expected.splitlines()))
            for relative, digest in manifest.items():
                source_bytes = (source / relative).read_bytes()
                self.assertEqual(digest, sha256(source_bytes).hexdigest(), relative)
                product_bytes = (product / relative).read_bytes()
                if relative == "AGENTS.md":
                    self.assertTrue(product_bytes.startswith(source_bytes))
                    self.assertIn(b"enhance-product.md for a new story", product_bytes)
                else:
                    self.assertEqual(digest, sha256(product_bytes).hexdigest(), relative)
            self.assertEqual(Path(git("rev-parse", "--show-toplevel", cwd=product)).resolve(), product)
            self.assertEqual(git("remote", cwd=product), "")
            self.assertEqual(git("symbolic-ref", "--short", "HEAD", cwd=product), "main")
            self.assertEqual(git("rev-list", "--all", cwd=product), "")
            self.assertEqual((product / "factory/VERSION").read_text(encoding="ascii").strip(), version)
            readme = (product / "README.md").read_text(encoding="utf-8-sig")
            self.assertIn("create-product.md for initial bootstrap", readme)
            self.assertIn("enhance-product.md for later stories", readme)
            return product

        generate(linked, "tagged-snapshot", "release-tag", tagged, tag)
        generate(self.root, "mismatched-tag", "development", later, "none")
        if not check_local_variants:
            return
        (linked / ".agents/local-note.md").write_bytes(b"untracked fixture")
        staged = ".codex/agents/local-only.toml"
        (linked / staged).write_bytes(b"staged fixture")
        git("add", staged, cwd=linked)
        product = generate(linked, "tag-with-local-extras", "release-tag", tagged, tag)
        self.assertFalse((product / staged).exists())
        self.assertFalse((product / ".agents/local-note.md").exists())

        agents = linked / "AGENTS.md"
        agents.write_bytes(agents.read_bytes() + b"\n<!-- tracked change -->\n")
        generate(linked, "modified-content", "development", tagged, "none")
        git("restore", "AGENTS.md", cwd=linked)
        generator = linked / "scripts/new-product.ps1"
        generator.write_bytes(generator.read_bytes() + b"\n# local generator edit\n")
        generate(linked, "modified-generator", "development", tagged, "none")

    def test_factory_version_supports_stable_and_release_candidates(self):
        version_file = self.root / "factory/VERSION"
        for version, valid in (("2.0.0", True), ("2.1.0-rc.1", True), ("2.1.0-rc.12", True),
                               ("2.1.0-rc.0", False), ("2.1.0-rc.01", False), ("v2.1.0", False)):
            with self.subTest(version=version):
                version_file.write_text(version, encoding="utf-8")
                errors = validate(self.root)
                self.assertEqual(not errors, valid, errors)

    def test_factory_routes_and_preserves_approval_policy(self):
        instructions = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        policy = (self.root / "factory/policies/agent-orchestration.md").read_text(encoding="utf-8")
        workflow = (self.root / "factory/workflows/create-product.md").read_text(encoding="utf-8")
        for routing in ("create-product` for a new product",
                        "enhance-product` for a new story in an existing product",
                        "maintain-factory` for Factory tooling"):
            self.assertIn(routing, instructions)
        for protected in ("functional scope", "technical design", "implementation",
                          "commit", "publication", "pull request", "merge", "deployment",
                          "destructive action"):
            self.assertIn(protected, policy)
        self.assertIn("the checkpoint is a record and cannot independently authorize",
                      policy.lower())
        self.assertIn("commit, private remote creation and push", workflow)

    def test_policy_protects_persistent_data_and_other_products(self):
        policy = (self.root / "factory/policies/security.md").read_text(encoding="utf-8")
        for control in ("Never delete persistent data automatically", "Deleting persistent records",
                        "truncating tables", "dropping databases", "deleting volumes",
                        "applying destructive migrations", "specific prior human authorization",
                        "Resources belonging to other products are off limits",
                        "adintar-local", "Never run docker system prune"):
            self.assertIn(control, policy)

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
