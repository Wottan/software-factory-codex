# Codex Software Factory — independent products

This repository stores only factory agents, skills, workflows, templates and scripts. **Every product is a separate Git repository**, outside this repository, and gets a separate PRIVATE GitHub repository when authorized.

## Factory version

The local candidate declares `2.1.0-rc.1` in `factory/VERSION`. The version file accepts `MAJOR.MINOR.PATCH` and `MAJOR.MINOR.PATCH-rc.N` with a positive candidate number. A future authorized tag for this candidate would be `v2.1.0-rc.1`. It refers to the exact committed candidate. Until that tag exists on the matching candidate commit, snapshots generated from local candidate inputs have development provenance. The existing `v2.0.0` tag remains the stable baseline.

## Bootstrap a product from PowerShell

From the factory directory, after pulling latest main:

    .\scripts\verify.ps1 -CI
    .\scripts\new-product.ps1 -Name mi-primer-saas

The new project is created in a sibling products folder, e.g. C:\Users\DELL\dev\products\mi-primer-saas when the factory is in C:\Users\DELL\dev\software-factory.

You may choose the parent folder and isolated PostgreSQL host port:

    .\scripts\new-product.ps1 -Name otro-saas -ProductsRoot "$HOME\dev\products" -PostgresPort 15433

The generator initializes a separate local Git repository with main; it copies Codex agents and skills, project policies and documentation, and Docker Compose. No commit, remote, server, dependencies or application code are created by default.

The generated `factory/SNAPSHOT.md` records the source commit and identifies either a development snapshot or a snapshot matching the local release tag. It records SHA-256 hashes of the copied inputs before product-specific transformations. A local tag alone provides no proof of remote publication. The generator labels a snapshot as release-tag only if HEAD matches the version tag and the generator and copied inputs match committed bytes. `factory/VERSION` records the declared source version. Development snapshots can include local edits to eligible committed files. The generator copies only eligible files listed in HEAD and rejects reparse points along source paths.

Start a NEW Codex session from the product directory, not the factory:

    cd "$HOME\dev\products\mi-primer-saas"
    code .
    codex

To bootstrap a new product, follow factory/workflows/create-product.md, requiring MVP approval and subsequent architecture approval before coding. Then build small vertical slices and execute tests. Use factory/workflows/enhance-product.md for new stories in an existing product and factory/workflows/maintain-factory.md for Factory tooling.

## GitHub publication is a separate approval gate

From the product directory, review the files and only after explicit approval:

    git add .
    git diff --cached --check
    git diff --cached
    git commit -m "chore(product): initialize product"
    gh repo create Wottan/mi-primer-saas --private --source . --remote origin --push

Alternatively, the factory script accepts -Publish -Owner Wottan but use this opt-in only after obtaining explicit human authorization for the candidate and all three actions it performs (commit, private remote creation and push). The separate manual publication is the safer default.

Use unique names; the generator refuses to overwrite existing products. Product secrets, CI, branches, PRs, and deploys are isolated. Agent and skill definitions are copied as snapshots and updated independently for each product.

## Update an existing product

1. In the product's own workspace, check Git status and open a migration branch after preserving local work. Read `factory/VERSION` if present and identify the desired Factory release.
2. Compare each current file against the previous Factory snapshot and the V2 equivalent. Review `.codex/config.toml`, custom agents, skills, policies, workflows and story templates. For a product without snapshot metadata, use its Git history to establish the baseline.
3. Show and review the proposed diff before applying it. Merge the V2 settings and tooling by file, preserving product-specific configuration and instructions. Add new templates only where compatible. Keep existing product documents and code untouched. Record the adopted tooling version separately in the migration record if it differs from the generation version.
4. Validate in the product's workspace using its own gates and a fresh Codex session. Review the final diff. Obtain explicit human approval before committing or publishing. Repeat manually for each authorized product.

## Smoke test for Codex CLI 0.172.0

The [versioned schema](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/config.schema.json) accepts the V2 table. The [runtime at that tag](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/config/mod.rs) gives the explicit V2 limit precedence and subtracts the principal thread when allocating child capacity.

From the Factory directory in a fresh PowerShell terminal, run:

    git status --short --branch
    codex.cmd --version
    codex.cmd features list
    codex.cmd --strict-config --sandbox read-only --no-alt-screen

Run these from a normal signed-in Windows PowerShell session with an already trusted workspace and a resolvable Codex home. If the CLI reports a home resolution error, record the failure before retrying in that session. Capture the binary Git diff and hashes of relevant untracked files before and after the probe because the candidate can already contain local changes.

Use the native `codex` command on platforms without the Windows npm shim. Start a new session without resuming an old thread. Confirm the workspace is trusted, capture startup diagnostics, and require `multi_agent_v2` to be true. Codex 0.172.0 lists the deprecated `multi_agent` flag as true by default even after its key is removed. The V2 backend takes precedence. Check that startup emits no legacy-configuration warning and that V2 runtime tools are active. Confirm the active agent/tool catalog exposes the nine custom roles and the session skill catalog shows the five Factory skills. Workspace definitions alone are insufficient evidence.

Send this prompt in the new session:

> Execute a workspace read-only Multi-Agent V2 smoke test. First report the nine custom roles and five Factory skills exposed by this session. Spawn reviewer to count V2 policy files and security to count story templates, with no model override and without inheriting the principal's conversation history. For each task, request only the count and paths. Keep both slots occupied while attempting one additional read-only spawn as a capacity probe. Record an explicit runtime rejection and the active thread count if available. If a slot has already been released, the rejection test is inconclusive and can be retried with both assigned tasks still active. If the probe starts unexpectedly, interrupt it and report FAIL. Consolidate the two genuine results, release the subagents, and report startup warnings and any unavailable evidence. Make no changes to repository files.

After exiting, compare `git status --short --branch` and the working diff with the preflight. Record runtime messages and the two agent outputs in the gate report outside the smoke session. If CLI execution is blocked by the host, run these steps manually in the trusted workspace. The feature list only confirms configuration resolution. In ephemeral CLI sessions, inheriting conversation history can fail with `no rollout found`; use the minimal-context mode for the two probes.

## CI and costs

The central .github/workflows/factory-ci.yml runs scripts/verify.ps1 -CI using Ubuntu, PowerShell and Python. It checks the Codex V2 configuration, 9 agents, 5 skills, PowerShell syntax, workflows with pinned Actionlint, and regression tests including a temporary isolated product. Product CI is configured later within each product. Use focused checks during edits, reuse evidence when inputs are unchanged, and reserve full suites and scans for release candidates. See [agent orchestration](factory/policies/agent-orchestration.md) and [impact levels](factory/policies/definition-of-done.md). Codex and private GitHub Actions are subject to plan usage quotas. No paid services, new remote repositories or deployments occur automatically.

## Resume an interrupted story

Copy the [checkpoint](factory/templates/story/checkpoint.md) and [gate report](factory/templates/story/quality-gates.md) into the story's task folder. Update after each stage and before costly operations. To resume, send `Reanudar US-004` using the story's actual identifier. Follow the orchestration policy to reconcile Git, scope and approval sources, invalidate affected evidence and continue from the next authorized action. Keep secrets and sensitive data out of both files.

## Layout

- AGENTS.md: central orchestrator instructions
- .codex/agents and .agents/skills: reusable agent configurations
- factory/workflows and factory/policies: workflows and engineering policies
- factory/templates: reusable blueprints, not executable applications
- scripts/new-product.ps1: independent product bootstrap
- products/.gitkeep: historical placeholder, not a product destination
