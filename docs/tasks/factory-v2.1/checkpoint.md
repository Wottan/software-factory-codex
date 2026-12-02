# Checkpoint Factory V2.1

## Estabilización 2.1.0

- Historia Factory V2.1, workflow `maintain-factory`, impacto 3. La solicitud «Software Factory V2.1 — Estabilización definitiva» autoriza el delta local, las pruebas en fixtures independientes y la revisión.
- Rama `feature/factory-v2.1`, HEAD y base del delta `e205e159757b0b04983de026468a2e4ae6eea653`. La base estable `v2.0.0` apunta a `4da6b5bf2bd198d19109438938b0b7032f06c455`.
- Fase y condición: `RELEASE_CANDIDATE / AWAITING_APPROVAL` para el candidato local. La CI remota del delta estable queda pendiente. La huella, los gates y la evidencia del piloto se registran en el [handoff estable](release-candidate.md).
- La autorización histórica de publicación se consumió en PR #4. Las acciones de integración sobre el candidato estable requieren una decisión humana nueva por acción.
- Próxima acción tras aprobación explícita: verificar la huella, preparar el commit autorizado, actualizar el PR #4 si se autoriza el push y verificar la CI del SHA resultante. Merge, tag y release requieren autorización correspondiente.

## Registro histórico del RC1

Los estados, resultados y próximas acciones de esta sección corresponden al cierre local previo a la publicación del RC1. El PR #4 materializó esa autorización y la CI posterior pasó.

- Story: Factory V2.1. Workflow: maintain-factory. Target impact: level 3.
- Phase and condition: INTEGRATION / ACTIVE for authorized draft publication. Local qualification is approved. Remote CI evidence remains pending.
- Scope: qualify snapshot provenance, Codex runtime and candidate versioning with narrowly scoped local corrections.
- Instructions: session startup instructions still apply. The principal reread the V2.1 AGENTS.md, maintenance workflow and policies from disk and applied them for RC work. No claim of CLI startup loading that revision.
- Baseline: feature/factory-v2.1, 4da6b5bf2bd198d19109438938b0b7032f06c455, v2.0.0.
- Previous diff fingerprint reconciled: 4e204a4a7e44a523fd45fd8dbc2803a5c67d028258cc9a652b66a1f22169e5fb.
- Candidate fingerprint: SHA-256 of the raw output of `git diff --binary HEAD` is `cbe47b4309fcb1a340f3e38bf6a1efbcd21edb9519addae1d570484e05cce062`. HEAD identifies the baseline. The working diff identifies the candidate. Two untracked evidence files are inventoried separately and excluded from the fingerprint.
- Reviews: Reviewer and Security independently reviewed this phase in parallel, completed and released their slots. Both asked for full manifest coverage. This exposed an omitted template README, now restored by an exact allowlist entry. See quality-gates.md.
- Next action: verify the staged candidate fingerprint, commit the approved candidate, push the feature branch and open a draft PR against main. Verify GitHub Actions against the published SHA.
- Recommendation: GO for authorized draft publication. Experimental adoption awaits remote CI and separate pilot approval.

| Story | Authorized action | Scope | Artifact or candidate | Human decision | Source reference | Validity |
| --- | --- | --- | --- | --- | --- | --- |
| Factory V2.1 | Local implementation and validation | Initial V2.1 scope | Local tooling over v2.0.0 | Approved | Software Factory V2.1 implementation request | Historical implementation scope |
| Factory V2.1 RC | Local RC work, snapshot checks and tightly scoped corrections | Authorized feature worktree and isolated temporary fixtures | 2.1.0-rc.1 local diff | Approved | User request, Calificacion del Release Candidate, sections 1 to 6 | Historical RC1 scope |
| Factory V2.1 RC | Commit, push feature branch to origin, open draft PR against main and inspect Actions | Factory repository | 2.1.0-rc.1 candidate fingerprint above | Approved | User request, Publicación del candidato | Consumed by PR #4 and its CI verification |

## Evaluated inputs

- `AGENTS.md` (modified)
- `README.md` (modified)
- `factory/VERSION` (modified)
- `factory/policies/agent-orchestration.md` (modified)
- `factory/policies/definition-of-done.md` (modified)
- `factory/policies/security.md` (modified)
- `factory/templates/story/checkpoint.md` (modified)
- `factory/templates/story/quality-gates.md` (modified)
- `factory/workflows/create-product.md` (modified)
- `factory/workflows/enhance-product.md` (modified)
- `factory/workflows/maintain-factory.md` (modified)
- `scripts/new-product.ps1` (modified)
- `scripts/test_validate_factory.py` (modified)
- `scripts/validate_factory.py` (modified)

## Evidence files

- `docs/tasks/factory-v2.1/checkpoint.md` (new local evidence)
- `docs/tasks/factory-v2.1/quality-gates.md` (new local evidence)
