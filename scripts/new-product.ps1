param(
  [Parameter(Mandatory=$true)]
  [ValidatePattern('^[a-z][a-z0-9-]{2,49}$')]
  [string]$Name
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$dst = Join-Path $root ('products/' + $Name)
if (Test-Path $dst) { throw "Ya existe el producto: $dst" }
$dirs = @('backend','frontend','infra','docs/product','docs/architecture','docs/adr','docs/tasks')
foreach ($d in $dirs) { New-Item -ItemType Directory -Path (Join-Path $dst $d) -Force | Out-Null }
Copy-Item (Join-Path $root 'factory/templates/product-spec/requirements-template.md') (Join-Path $dst 'docs/product/requirements.md')
Copy-Item (Join-Path $root 'factory/templates/spring-react/infra/docker-compose.yml') (Join-Path $dst 'infra/docker-compose.yml')
Copy-Item (Join-Path $root 'factory/templates/spring-react/infra/.env.example') (Join-Path $dst 'infra/.env.example')
# Change the Compose project name so products do not share volumes unintentionally.
$compose = Join-Path $dst 'infra/docker-compose.yml'
(Get-Content $compose -Raw).Replace('name: sf-product', ('name: sf-' + $Name)) | Set-Content -Path $compose -Encoding UTF8
@"
# $Name

Product workspace initialized. No app code exists yet.

Next: use Codex from the Software Factory root with the idea-to-prd skill and
factory/workflows/create-product.md. Approve requirements before implementation.

PostgreSQL local (future): 127.0.0.1:15432; start with Docker Compose from infra/.
Only one local product may bind port 15432 at a time until ports are customized.
"@ | Set-Content -Path (Join-Path $dst 'README.md') -Encoding UTF8
Write-Host "Producto creado: $dst" -ForegroundColor Green
Write-Host "No se instaló software ni se iniciaron contenedores." -ForegroundColor DarkGray
