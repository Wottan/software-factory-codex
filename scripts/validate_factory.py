"""Validate factory metadata using only Python 3.11+ standard libraries."""

import argparse
from pathlib import Path
import re
import sys
import tomllib


ROLES = {
    "architect", "backend", "database", "devops", "frontend",
    "product_analyst", "qa", "reviewer", "security",
}
SKILLS = {
    "architecture-design", "idea-to-prd", "implement-feature",
    "quality-gates", "release-candidate",
}
REQUIRED_FILES = (
    "factory/VERSION", "factory/policies/agent-orchestration.md",
    "factory/templates/story/checkpoint.md", "factory/templates/story/quality-gates.md",
    "factory/workflows/maintain-factory.md", "AGENTS.md", "README.md", ".gitignore", ".gitattributes",
    ".codex/config.toml", "scripts/verify.ps1", "scripts/new-product.ps1",
    "scripts/validate_factory.py", "scripts/test_validate_factory.py",
    ".github/workflows/factory-ci.yml",
    "factory/workflows/create-product.md", "factory/workflows/enhance-product.md",
    "factory/policies/coding-standards.md", "factory/policies/definition-of-done.md",
    "factory/policies/security.md", "factory/templates/adr/0000-template.md",
    "factory/templates/product-spec/requirements-template.md",
    "factory/templates/spring-react/README.md",
    "factory/templates/spring-react/infra/docker-compose.yml",
    "factory/templates/spring-react/infra/.env.example",
)


def validate(root: Path) -> list[str]:
    errors = []

    def check(condition, message):
        if not condition:
            errors.append(message)

    for relative in REQUIRED_FILES:
        path = root / relative
        check(path.is_file() and path.stat().st_size > 0, f"Missing/empty file: {relative}")
    check((root / "products").is_dir(), "Missing directory: products")
    version_file = root / "factory/VERSION"
    if version_file.is_file():
        try:
            version = version_file.read_text(encoding="utf-8").strip()
            number = r"(?:0|[1-9][0-9]*)"
            check(re.fullmatch(rf"{number}\.{number}\.{number}(?:-rc\.[1-9][0-9]*)?", version),
                  "Invalid factory/VERSION: expected MAJOR.MINOR.PATCH or MAJOR.MINOR.PATCH-rc.N")
        except (OSError, UnicodeError) as exc:
            errors.append(f"Cannot read factory/VERSION: {exc}")

    def read_toml(path):
        try:
            return tomllib.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"Invalid TOML {path.relative_to(root).as_posix()}: {exc}")
            return {}

    config = read_toml(root / ".codex/config.toml")
    check(config.get("approval_policy") == "on-request", "Expected approval_policy=on-request")
    check(config.get("sandbox_mode") == "workspace-write", "Expected sandbox_mode=workspace-write")
    features = config.get("features", {})
    agents_config = config.get("agents", {})
    check(isinstance(agents_config, dict) and agents_config.get("enabled") is True,
          "Expected agents.enabled=true")
    if isinstance(agents_config, dict):
        check(set(agents_config) <= {"enabled"}, "Unexpected or legacy agents configuration")
    check(isinstance(features, dict) and set(features) == {"multi_agent_v2"},
          "Expected only features.multi_agent_v2; legacy or unexpected feature keys are invalid")
    v2 = features.get("multi_agent_v2") if isinstance(features, dict) else None
    check(isinstance(v2, dict) and v2.get("enabled") is True,
          "Expected features.multi_agent_v2.enabled=true")
    if isinstance(v2, dict):
        check(set(v2) <= {"enabled", "max_concurrent_threads_per_session"},
              "Unexpected multi_agent_v2 configuration")
        limit = v2.get("max_concurrent_threads_per_session")
        check(type(limit) is int and limit == 3,
              "Expected V2 concurrency of 3 total threads including the principal")

    for workflow in ("create-product.md", "enhance-product.md"):
        path = root / "factory/workflows" / workflow
        if path.is_file():
            content = path.read_text(encoding="utf-8-sig")
            publication_gate = "explicit publication approval" if workflow.startswith("create") else "explicit human approval"
            for gate in ("STOP for MVP approval", "STOP for technical-plan approval", publication_gate):
                check(gate in content, f"{workflow}: missing approval gate {gate!r}")

    paths = sorted((root / ".codex/agents").glob("*.toml"))
    check(len(paths) == len(ROLES), "Expected exactly nine agent TOML files")
    names = []
    for path in paths:
        data = read_toml(path)
        name = data.get("name")
        if isinstance(name, str):
            names.append(name)
        for field in ("name", "description", "developer_instructions"):
            check(isinstance(data.get(field), str) and bool(data[field].strip()), f"{path.name}: missing/empty {field}")
        check(name == path.stem.replace("-", "_"), f"{path.name}: role does not match filename")
        if name in ("reviewer", "security"):
            check(data.get("sandbox_mode") == "read-only", f"{path.name}: expected read-only")
    check(set(names) == ROLES and len(names) == len(set(names)), "Agent roles missing, unexpected or duplicated")

    skill_root = root / ".agents/skills"
    directories = {p.name for p in skill_root.iterdir() if p.is_dir()} if skill_root.is_dir() else set()
    check(directories == SKILLS, "Expected exactly the five factory skill directories")
    for name in sorted(SKILLS):
        path = skill_root / name / "SKILL.md"
        try:
            content = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            errors.append(f"Cannot read {path.relative_to(root)}: {exc}")
            continue
        match = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n(.*)\Z", content, re.S)
        check(match is not None, f"{name}: missing YAML front matter")
        if match:
            header, body = match.groups()
            # Factory skills deliberately use simple, unquoted single-line fields.
            fields = {}
            for line in header.splitlines():
                key, sep, value = line.partition(":")
                check(bool(sep) and key in ("name", "description") and key not in fields,
                      f"{name}: invalid/duplicate front matter field")
                value = value.strip()
                check(bool(value) and not value.startswith(tuple('#[]{}&*!|>\'"%@`-?:'))
                      and ': ' not in value and ' #' not in value,
                      f"{name}: expected a nonempty plain YAML scalar")
                fields[key] = value
            check(fields.get("name") == name, f"{name}: name does not match directory")
            check(bool(fields.get("description")), f"{name}: missing description")
            check(bool(body.strip()), f"{name}: empty instructions")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    errors = validate(args.root.resolve())
    for error in errors:
        print(f"[FAIL] {error}")
    if errors:
        print(f"Factory validation failed: {len(errors)} error(s)")
        return 1
    print("[OK] TOML configuration, 9 agents, 5 skills and repository structure")
    return 0


if __name__ == "__main__":
    sys.exit(main())
