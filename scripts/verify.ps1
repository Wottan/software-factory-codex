$ErrorActionPreference = 'Continue'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Write-Host '=== Software Factory v1: preflight ===' -ForegroundColor Cyan
$cmds = @('java','javac','mvn','node','npm','git','docker','codex','code')
foreach ($c in $cmds) {
  $found = Get-Command $c -ErrorAction SilentlyContinue
  if ($null -eq $found) { Write-Host "[FALTA] $c" -ForegroundColor Yellow }
  else { Write-Host "[OK] $c" -ForegroundColor Green }
}
Write-Host '=== Codex authentication ==='
try { codex login status } catch { Write-Warning $_ }
Write-Host '=== Docker Engine ==='
try { docker info --format '{{.ServerVersion}}' } catch { Write-Warning $_ }
Write-Host '=== Factory config ==='
$agents = @(Get-ChildItem (Join-Path $root '.codex/agents') -Filter '*.toml')
$skills = @(Get-ChildItem (Join-Path $root '.agents/skills') -Directory)
Write-Host "Agentes: $($agents.Count); skills: $($skills.Count)"
$missing = @()
foreach ($f in @('AGENTS.md','.codex/config.toml','factory/workflows/create-product.md','factory/workflows/enhance-product.md')) {
  if (-not (Test-Path (Join-Path $root $f))) {$missing += $f}
}
if ($missing.Count -gt 0) { Write-Warning ("Archivos faltantes: " + ($missing -join ', ')) }
else { Write-Host '[OK] archivos principales' -ForegroundColor Green }
Write-Host 'No se inició ni modificó ningún contenedor o producto.'
