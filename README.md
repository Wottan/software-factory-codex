# Codex Software Factory — independent products

This repository stores only factory agents, skills, workflows, templates and scripts. **Every product is a separate Git repository**, outside this repository, and gets a separate PRIVATE GitHub repository when authorized.

## Bootstrap a product from PowerShell

From the factory directory, after pulling latest main:

    .\scripts\verify.ps1 -CI
    .\scripts\new-product.ps1 -Name mi-primer-saas

The new project is created in a sibling products folder, e.g. C:\Users\DELL\dev\products\mi-primer-saas when the factory is in C:\Users\DELL\dev\software-factory.

You may choose the parent folder and isolated PostgreSQL host port:

    .\scripts\new-product.ps1 -Name otro-saas -ProductsRoot "$HOME\dev\products" -PostgresPort 15433

The generator initializes a separate local Git repository with main; it copies Codex agents and skills, project policies and documentation, and Docker Compose. No commit, remote, server, dependencies or application code are created by default.

Start a NEW Codex session from the product directory, not the factory:

    cd "$HOME\dev\products\mi-primer-saas"
    code .
    codex

In the product, follow factory/workflows/create-product.md, requiring MVP approval and subsequent architecture approval before coding. Then build small vertical slices and execute tests.

## GitHub publication is a separate approval gate

From the product directory, review the files and only after explicit approval:

    git add .
    git diff --cached --check
    git diff --cached
    git commit -m "chore(product): initialize product"
    gh repo create Wottan/mi-primer-saas --private --source . --remote origin --push

Alternatively, the factory script accepts -Publish -Owner Wottan but this requires EXPLICIT authorization and performs commit and publication in one step. The separate manual publication is the safer default.

Use unique names; the generator refuses to overwrite existing products. Product secrets, CI, branches, PRs, and deploys are isolated. Agent and skill definitions are copied as snapshots and updated independently for each product.

## CI and costs

The central .github/workflows/factory-ci.yml runs scripts/verify.ps1 -CI using Ubuntu, PowerShell and Python. It checks 9 agents, 5 skills, structure and regression tests. Product CI is configured later within each product. Codex and private GitHub Actions are subject to plan usage quotas. No paid services, new remote repositories or deployments occur automatically.

## Layout

- AGENTS.md: central orchestrator instructions
- .codex/agents and .agents/skills: reusable agent configurations
- factory/workflows and factory/policies: workflows and engineering policies
- factory/templates: reusable blueprints, not executable applications
- scripts/new-product.ps1: independent product bootstrap
- products/.gitkeep: historical placeholder, not a product destination
