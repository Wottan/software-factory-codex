# Software Factory 2.1.0 — candidato estable

Versión declarada `2.1.0`, pendiente de publicación. Base del delta `e205e159757b0b04983de026468a2e4ae6eea653` en `feature/factory-v2.1`. El tag publicado `v2.0.0` sigue apuntando a `4da6b5bf2bd198d19109438938b0b7032f06c455`. [Checkpoint](checkpoint.md)

Los worktrees registrados son `software-factory` en `main` y `software-factory-v2.1` en la rama candidata. Ambas referencias coinciden con las ramas visibles en origin. El PR #4 sigue en borrador y su SHA RC1 pasó 21 pruebas en Ubuntu y Actionlint 1.7.7. [PR #4](https://github.com/Wottan/software-factory-codex/pull/4) · [CI de RC1](https://github.com/Wottan/software-factory-codex/actions/runs/46446596880)

El [informe del piloto](piloto-commerce-saas.md) consolida evidencias, límites, lecciones y backlog. Los nueve agentes, las cinco skills, el generador y la arquitectura de monolito modular se conservan.

## Inventario

| Archivo | Cambio |
| --- | --- |
| `factory/VERSION` | Declara 2.1.0 |
| `README.md` | Estado de publicación, procedencia y guía de actualización |
| `scripts/test_validate_factory.py` | Regresión de procedencia estable y enrutamiento generado, con cobertura RC conservada |
| `docs/tasks/factory-v2.1/checkpoint.md` | Recuperación, estado y decisiones de integración |
| `docs/tasks/factory-v2.1/quality-gates.md` | Enlace al estado actual desde el informe histórico |
| `docs/tasks/factory-v2.1/piloto-commerce-saas.md` | Resultados del piloto y backlog |
| `docs/tasks/factory-v2.1/release-candidate.md` | Handoff, controles y huella |

`.harness-map.md` preexistía como archivo local ajeno al candidato.

## Gates

| Control | Estado | Evidencia |
| --- | --- | --- |
| Suite completa y QA de Factory | PASS | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/verify.ps1 -CI`, salida 0. Sintaxis PowerShell, TOML, nueve agentes, cinco skills y 22 pruebas en 43.734 s. |
| Aislamiento, procedencia e instrucciones | PASS | Fixtures Git temporales para RC1 y 2.1.0 con tags coincidentes, HEAD distinto, entradas modificadas y extras excluidos. Se verificaron la versión, todos los hashes del manifiesto, la raíz Git independiente y el enrutamiento de creación y mejora. La guía de adopción conserva revisión por archivo y aprobación humana. |
| Workflows | PASS | Actionlint 1.7.7 local, salida 0. |
| Secretos | PASS | Gitleaks 8.24.2 con redacción sobre el historial desde v2.0.0 hasta RC1, el diff estable y los dos documentos nuevos. |
| Revisiones independientes | PASS | Reviewer y Security en solo lectura. Sin problemas funcionales ni hallazgos altos o críticos de seguridad. Se atendió la observación de Reviewer sobre el estado histórico del checkpoint. |
| Codex Multi-Agent V2 | PASS, evidencia reutilizada | CLI 0.172.0 local. El bloque de smoke de README, la configuración, los agentes, las skills, AGENTS, políticas y plantillas de historia coinciden con RC1. Se reutilizan sus resultados de arranque, catálogo, capacidad y liberación de plazas. La huella de integridad anterior corresponde al worktree histórico. [Evidencia del smoke](quality-gates.md) |
| CI remota del delta estable | NOT RUN | Requiere commit y push autorizados. La CI verde de PR #4 cubre el SHA RC1. |
| Build, dependencias, imágenes y migraciones de aplicación | NOT APPLICABLE | El delta de Factory cambia versión, documentación y pruebas de tooling. |

## Huella y decisión

Huella SHA-256: `5b3e18e45f3112d9ede4bd85df5208117ab2a32dfc3db7a22d30d069681fe6a8`

La huella cubre los siete archivos del inventario, ordenados por ruta relativa. Para cada archivo se concatena la ruta UTF-8, NUL, el SHA-256 hexadecimal de sus bytes y LF. En este handoff se reemplazan previamente los 64 caracteres de la huella por `PENDING_FINGERPRINT`. HEAD identifica la base del delta. El índice debe estar vacío al comprobar esta huella.

**GO para aprobar la integración inicial del candidato local. NO-GO para publicar 2.1.0 hasta verificar la CI remota del SHA estable y obtener las autorizaciones aplicables.** Mantener `v2.0.0` como referencia de retorno. Tras aprobación, verificar la huella, actualizar PR #4 mediante las acciones autorizadas y comprobar que sus checks cubran el SHA estable. Para publicar, comprobar que `v2.1.0` apunte al commit estable integrado.

La comprobación de puntos de reanálisis y el acceso a archivos siguen en operaciones distintas. La garantía de procedencia presupone un workspace confiable y un destino controlado. El smoke histórico no verificó la confianza persistida por separado. La cobertura de adopción se limita al piloto de Commerce y a los fixtures de Factory.
