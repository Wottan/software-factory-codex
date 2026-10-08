# Software Factory v1 — Codex / Windows

Software Factory personal de **bajo costo**, preparada para crear y mejorar productos con Java 21, Spring Boot, React, TypeScript, PostgreSQL y Docker Compose. No incluye modelos locales, servidores de agentes ni API keys. Usa tu autenticación de **Codex con ChatGPT**.

> Estado: esta versión prepara **roles de subagentes, instrucciones, skills, workflows y scripts**, con CI para validar la fábrica. Todavía no implementa ni despliega un producto. Las pruebas de aplicación se incorporan a medida que se construye cada producto.

## Instalación (PowerShell en Windows)

1. Extraé el ZIP de forma que exista `C:\dev\software-factory\AGENTS.md` (podés elegir otra carpeta).
2. Abrí PowerShell **en esa carpeta**, no en `C:\WINDOWS\system32`.
3. Ejecutá:

```powershell
cd C:\dev\software-factory
.\scripts\verify.ps1
code .
git init
codex
```

Si `verify.ps1` está bloqueado por una política local, podés revisar su contenido y ejecutarlo mediante `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\verify.ps1` solo para ese proceso. No requiere privilegios de administrador.

4. En Codex, pedí: **“Leé AGENTS.md; revisá las skills y los agentes disponibles. No modifiques archivos. Enumerá los roles de la fábrica y explicá el flujo create-product.”**
5. Aprobado el diagnóstico, creá tu primer workspace local:

```powershell
.\scripts\new-product.ps1 -Name mi-primer-saas
```

6. Iniciá `codex` desde la raíz y pedí: **“Usá la skill `idea-to-prd` y el workflow `factory/workflows/create-product.md` para definir el MVP de `products/mi-primer-saas`. Prepará documentación; no implementes hasta que apruebe el plan.”**

## Integración continua de la fábrica

`.github/workflows/factory-ci.yml` corre en push a `main` y pull requests hacia
`main`. Usa un solo job Ubuntu 24.04, timeout de cinco minutos, checkout de un
commit y cancelación de ejecuciones anteriores de la misma rama o PR. El token
solo tiene permiso de lectura y no se conserva en el checkout. No usa secretos,
servicios, despliegues, matrices, caches ni artefactos.

Ejecuta `scripts/verify.ps1 -CI` con PowerShell 7 (`pwsh`) y Python 3.11 o superior,
incluidos en el runner Ubuntu. El modo CI omite autenticación Codex y consultas
a Docker. Valida sintaxis TOML, configuración conservadora, nueve roles, cinco
skills (metadatos simples YAML sin comillas y contenido) y estructura de la fábrica; también ejecuta las
pruebas de regresión del validador. Cualquier fallo obligatorio termina con
código distinto de cero. Esto no comprueba compatibilidad de la configuración
con todas las versiones de Codex ni ejecuta pruebas de productos inexistentes.

Para reproducir localmente, instalá Python 3.11+ y agregá su ejecutable a PATH:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/verify.ps1 -CI
```

También funciona con `pwsh -NoProfile -File scripts/verify.ps1 -CI`. Sin `-CI`,
después de las mismas validaciones se ejecuta el preflight local; sus avisos de
herramientas, autenticación y Docker son informativos.

Los runners estándar son gratuitos en repositorios públicos. En privados
consumen la cuota de minutos de la cuenta; este workflow no garantiza costo cero
si se supera esa cuota. Ver [documentación de runners de GitHub](https://docs.github.com/en/actions/reference/runners/github-hosted-runners).

`.gitattributes` normaliza texto a LF, incluidos scripts PowerShell, y reserva
CRLF para `.bat`/`.cmd`. La normalización de archivos ya versionados se aplicará
cuando se agreguen a Git; no se ejecuta `git add --renormalize` automáticamente.
Los cambios quedan sujetos a revisión humana antes de commit, push o merge.

## Estructura

- `AGENTS.md`: instrucciones del agente principal (orquestador).
- `.codex/config.toml`: límites y modo de permisos conservador para la sesión local.
- `.codex/agents/*.toml`: subagentes reales de Codex; no son servicios independientes.
- `.agents/skills/*/SKILL.md`: procedimientos reutilizables reconocidos por Codex.
- `factory/workflows/`: protocolos para producto nuevo y mejora.
- `factory/templates/`: artefactos base y convenciones.
- `factory/policies/`: calidad, arquitectura y reglas de seguridad.
- `products/`: un directorio por producto (fase v1).
- `scripts/`: verificación y bootstrap para Windows.

## Reglas de costo y seguridad

- Limitar a **2 subagentes concurrentes**, delegar solo tareas independientes.
- No usar API keys, herramientas premium ni desplegar en la nube sin tu autorización.
- Evitar agentes paralelos editando el mismo archivo: serializar cambios o usar worktrees aislados.
- Todos los roles que producen código deben devolver evidencias de tests ejecutados.
- No ejecutar comandos destructivos, no borrar contenedores/volúmenes ajenos. El contenedor existente `adintar-local` de SQL Server queda fuera del alcance.
- Las reglas escritas en AGENTS.md son **instrucciones**, no controles inviolables. Mantené confirmaciones del sistema y revisá las operaciones sensibles.

## Docker y PostgreSQL

El template usa PostgreSQL en `localhost:15432` para evitar puertos habituales. No se inicia hasta que se copie al producto y se ejecute `docker compose up -d` dentro de ese producto.

## Próximas fases

1. Configurar el primer producto en `products/<nombre>` y validar una funcionalidad vertical real.
2. Automatizar builds y tests, integrar CI en cada repositorio del producto.
3. Separar repositorios por producto cuando haya crecimiento y permitir PRs por agente.
4. Evaluar un orquestador con estado/persistencia solo si el volumen de productos lo justifica.
