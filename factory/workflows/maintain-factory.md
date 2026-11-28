# Workflow for Factory tooling maintenance

1. Read README and policy. Check Git status and remote alignment and preserve local changes. Run the baseline and use an isolated branch.
2. Record approved scope and use the orchestration policy. Stop for human approval if the scope expands.
3. Update tooling and regression checks. Check runtime configuration against the installed version. Exercise generation in a temporary independent repository.
4. Apply impact-based gates and update the checkpoint. Run the README smoke test after a Codex migration.
5. Review final evidence and obtain explicit human approval before commit, push, pull request, merge or deploy.
