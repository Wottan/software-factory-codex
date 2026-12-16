param([switch]$CI)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Write-Host '=== Factory repository validation ===' -ForegroundColor Cyan
foreach ($script in Get-ChildItem -LiteralPath $PSScriptRoot -Filter '*.ps1' -File) {
  $tokens = $null
  $parseErrors = $null
  [System.Management.Automation.Language.Parser]::ParseFile($script.FullName, [ref]$tokens, [ref]$parseErrors) | Out-Null
  if ($parseErrors.Count -gt 0) { throw ($parseErrors -join [Environment]::NewLine) }
}
Write-Host '[OK] PowerShell syntax'
$python = $null
$candidates = @('python3', 'python', 'py')
if ($env:OS -eq 'Windows_NT') {
  $candidates += @(Get-Command 'python3.*.exe' -CommandType Application -ErrorAction SilentlyContinue |
    Select-Object -ExpandProperty Source -Unique)
}
foreach ($candidate in $candidates) {
  if (Get-Command $candidate -ErrorAction SilentlyContinue) {
    try {
      & $candidate -c 'import sys, tomllib; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>$null
      if ($LASTEXITCODE -eq 0) { $python = $candidate; break }
    } catch { }
  }
}
if ($null -eq $python) {
  throw 'Factory validation requires Python 3.11+ with tomllib available in PATH.'
}
& $python (Join-Path $PSScriptRoot 'validate_factory.py') --root $root --preflight
if ($LASTEXITCODE -ne 0) { throw 'Factory repository validation failed.' }
$suiteTimer = [Diagnostics.Stopwatch]::StartNew()
& $python -B (Join-Path $PSScriptRoot 'test_validate_factory.py')
$suiteExitCode = $LASTEXITCODE
$suiteTimer.Stop()
Write-Host ('Factory regression elapsed: {0:F2} s' -f $suiteTimer.Elapsed.TotalSeconds)
if ($suiteExitCode -ne 0) { throw 'Factory validator regression checks failed.' }
if ($CI) {
  Write-Host '[OK] CI checks completed; no authentication or Docker checks.'
  exit 0
}
$ErrorActionPreference = 'Continue'
Write-Host '=== Software Factory V2: preflight ===' -ForegroundColor Cyan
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
