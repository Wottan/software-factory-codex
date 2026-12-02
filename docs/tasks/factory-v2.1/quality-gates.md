# Factory 2.1.0-rc.1 quality gates

Candidate identity and evaluated file inventory are in [checkpoint.md](checkpoint.md).

This report preserves local RC1 evidence. The RC1 draft PR subsequently passed remote CI with 21 tests and Actionlint 1.7.7. See the [stable handoff](release-candidate.md) for current gate status and reuse boundaries.

| Control | Status | Evidence |
| --- | --- | --- |
| Historical stable baseline | PASS | Prior phase ran Windows PowerShell CI with 17 tests on v2.0.0. |
| Historical V2.1 implementation | PASS | Prior phase ran Windows PowerShell CI with 19 tests. Initial working diff SHA-256 reconciled with its checkpoint. |
| Final local CI | PASS | Exit 0, 21 tests in 43.923 s. Windows PowerShell, Python 3.14, PowerShell syntax, TOML, nine roles and five skills. |
| Snapshot provenance | PASS | Temporary fixture with independent Git history, candidate tag and detached linked worktree. Matching tag yields release-tag, mismatched tag yields development, tracked content and generator edits yield development. Untracked and index-only new files are excluded; eligible unchanged content retains release-tag. Manifest inventory and every recorded SHA-256 checked against the source and copied bytes, with AGENTS checked before its appended product instructions. |
| Isolation and instructions | PASS | Worktree-aware generation, separate product Git roots, unborn main, no remote, nested destination and source junction rejection, and generated routing checks. |
| Independent review | PASS | Reviewer and Security ran in parallel. Their manifest coverage finding led to a full inventory assertion, which exposed the omitted template README. The generator now includes that exact path; Reviewer confirmed the correction in a follow-up. |
| Integrated session | PASS | Nine custom roles and five Factory skills visible. Agent catalog showed Reviewer and Security running concurrently and later completed. Applies to the integrated surface only. |
| CLI version and local diagnostics | PASS | CLI 0.172.0. Read help for the main command, features and exec before probing. CODEX_HOME was undefined; USERPROFILE, HOMEDRIVE, HOMEPATH and LOCALAPPDATA were defined. .NET GetFolderPath(UserProfile) returned an empty string. No persistent environment or execution policies were changed. |
| CLI configuration and strict startup | PASS | Codex CLI 0.172.0 resolved `multi_agent_v2` as `stable true`. A fresh `--strict-config --sandbox read-only --no-alt-screen` TUI started in a permitted PTY and exited 0. The session recorded `multi_agent_version: v2` and sandbox `read-only`. Startup proceeded without a trust prompt. Explicit persisted trust was not independently established. |
| CLI agent and skill catalogs | PASS | The active `spawn_agent` schema exposed `product_analyst`, `architect`, `backend`, `frontend`, `database`, `qa`, `security`, `reviewer` and `devops`. The session skill catalog exposed `idea-to-prd`, `architecture-design`, `implement-feature`, `quality-gates` and `release-candidate`. |
| CLI runtime capacity and cleanup | PASS | `list_agents` showed `/root`, `/root/policy_count` and `/root/story_count` all `running` immediately before `collab spawn failed: agent thread limit reached`. Both children used `fork_turns: none` and no model override. Both completed, a new probe reclaimed a slot and was interrupted, and the final list showed zero active children. The integrated session independently reproduced the rejection. |
| Post-smoke integrity | PASS | Branch, HEAD, empty index, full status, binary diff SHA-256 and SHA-256 for all 42 tracked and relevant untracked files matched before and after both smoke sessions. Only this report and the checkpoint were then updated. |
| Regression rerun | NOT RUN | Inputs matched the recorded candidate. The prior 21-test result remains the applicable local evidence. |
| Diff hygiene | PASS | git diff --check exit 0. Index empty and only expected files present. |
| Remote CI and Actionlint | NOT RUN | Get-Command and where.exe did not locate Actionlint; the pinned remote CI step remains pending. |

## Reproduction and handoff

Run local CI in the candidate worktree. The execution policy argument is scoped to the spawned PowerShell process.

```powershell
# Run from the Factory candidate worktree.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/verify.ps1 -CI
git diff --check
```

Use a fresh normal signed-in PowerShell session with the workspace already trusted and Codex home resolvable. Capture the before and after values by running the status, diff hash and untracked hash commands again after exiting the CLI. Use the available Python 3.11+ executable if the launcher has a different name.

```powershell
# Run from the Factory candidate worktree.
git status --short --branch --untracked-files=all
python3.14.exe -c "import hashlib,subprocess; print(hashlib.sha256(subprocess.check_output(['git','diff','--binary','HEAD'])).hexdigest())"
git ls-files --others --exclude-standard | ForEach-Object { Get-FileHash -LiteralPath $_ -Algorithm SHA256 }
codex.cmd --version
codex.cmd features list
codex.cmd --strict-config --sandbox read-only --no-alt-screen
```

Expect effective multi_agent_v2=true and strict startup without a legacy configuration warning. Use the [README smoke prompt](../../../README.md#smoke-test-for-codex-cli-01720). Verify nine roles and five Factory skills, keep two read-only children active while requesting a third, record an explicit capacity rejection, then collect both results and verify both slots were released. If capacity is available because a child finished first, the rejection check is inconclusive. Expect identical before/after status, tracked diff hash and untracked hashes.

## Provenance and residual risk

CLI Reviewer returned four paths: `factory/policies/agent-orchestration.md`, `factory/policies/coding-standards.md`, `factory/policies/definition-of-done.md` and `factory/policies/security.md`. CLI Security returned two paths: `factory/templates/story/checkpoint.md` and `factory/templates/story/quality-gates.md`.

The default shell initially failed to resolve `CODEX_HOME`. The retry set it for the process only. A noninteractive attempt failed with `TERM=dumb`, and the sandboxed PTY reported Windows access denied while accessing Codex runtime data. The successful PTY used additional host authorization while the CLI session itself operated read-only. Its warning panel showed embedded mode required by `--strict-config`, an unauthenticated Postman MCP server and less than 50% of the five-hour usage limit remaining. It showed no legacy configuration warning. The deprecated `multi_agent` feature was listed as `true`, while the session metadata directly confirmed V2. The child CLI's PowerShell constrained-language restriction prevented its initial .NET hash attempt. The parent verified the raw byte hashes using Python.

At local RC1 qualification, 2.1.0-rc.1 was the declared version and the branch still pointed to the stable baseline. The fixture established local content provenance. PR #4 later published the candidate commit for draft review. The v2.0.0 tag remains the stable baseline.

The reparse-point check and later file access are separate operations. A concurrent substitution of an origin or destination path between those operations is outside the current guarantee. The intended runbook uses a trusted local workspace and controlled product root.

The prior declarative desk checks remain recorded as historical validation: intake, resume, pending approval, scope change, candidate change, stale evidence, missing approval source and unauthorized publication. No lifecycle engine or runtime approval enforcement was introduced.

## Approval and rollback

The user approved local qualification and explicitly authorized the RC1 commit, feature-branch push, draft PR and Actions inspection. That approval was consumed by PR #4 and its CI verification. The v2.0.0 tag provides the stable baseline.
