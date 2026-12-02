# Workflow for Factory tooling maintenance

1. Read README and policy. Check Git status and remote alignment and preserve local changes. Run the baseline and verify the authorized isolated branch and open or recover the story checkpoint.
2. Record approved tooling scope and apply the lifecycle in the orchestration policy. Use functional analysis and technical design where the change requires those gates. Verify any separate implementation approval required for the story. Stop for human approval if the scope expands.
3. Update tooling and regression checks. Check runtime configuration against the installed version. Exercise generation in a temporary independent repository.
4. Apply impact-based gates and update the checkpoint. Run the README smoke test after a Codex migration.
5. Keep a ready candidate in RELEASE_CANDIDATE until integration occurs. Review final evidence and obtain explicit human approval before commit, push, pull request, merge or deploy.
