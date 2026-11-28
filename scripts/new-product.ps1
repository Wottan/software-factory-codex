[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)]
  [ValidatePattern('^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$')]
  [ValidateLength(3, 50)]
  [string]$Name,

  [string]$ProductsRoot,

  [ValidateRange(1024, 65535)]
  [int]$PostgresPort = 15432,

  [switch]$Publish,

  [string]$Owner
)

$ErrorActionPreference = 'Stop'
$factoryRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path

# Products live NEXT TO the factory, never inside its Git repository.
if ([string]::IsNullOrWhiteSpace($ProductsRoot)) {
  $ProductsRoot = Join-Path (Split-Path $factoryRoot -Parent) 'products'
}
$productsRootFull = [System.IO.Path]::GetFullPath($ProductsRoot)
$factoryFull = [System.IO.Path]::GetFullPath($factoryRoot).TrimEnd([char[]]@('\', '/'))
$comparison = if ([System.IO.Path]::DirectorySeparatorChar -eq [char]'\') {
  [StringComparison]::OrdinalIgnoreCase
} else {
  [StringComparison]::Ordinal
}
if ($productsRootFull.TrimEnd([char[]]@('\', '/')).Equals($factoryFull, $comparison) -or
    $productsRootFull.StartsWith($factoryFull + [System.IO.Path]::DirectorySeparatorChar, $comparison)) {
  throw 'ProductsRoot must be outside the software-factory repository.'
}
$dst = Join-Path $productsRootFull $Name
$ancestor = $productsRootFull
while ($ancestor) {
  $item = Get-Item -LiteralPath $ancestor -Force -ErrorAction SilentlyContinue
  if ($item -and ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) {
    throw "ProductsRoot cannot traverse a symbolic link or junction: $ancestor"
  }
  if (Test-Path -LiteralPath (Join-Path $ancestor '.git')) {
    throw "ProductsRoot cannot be inside an existing Git repository: $ancestor"
  }
  $parent = [System.IO.Directory]::GetParent($ancestor)
  $ancestor = if ($parent) { $parent.FullName } else { $null }
}
if (Test-Path -LiteralPath $dst) { throw "Product already exists: $dst" }

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  throw 'Git is required to create an independent product repository.'
}
foreach ($variable in @('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR', 'GIT_OBJECT_DIRECTORY', 'GIT_NAMESPACE')) {
  if ([Environment]::GetEnvironmentVariable($variable)) {
    throw "Unset $variable before creating an independent product repository."
  }
}
if ($Publish) {
  if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    throw 'GitHub CLI (gh) is required for -Publish.'
  }
  & gh auth status *> $null
  if ($LASTEXITCODE -ne 0) { throw 'Authenticate GitHub CLI before publishing: gh auth login' }
}

New-Item -ItemType Directory -Path $productsRootFull -Force | Out-Null
New-Item -ItemType Directory -Path $dst | Out-Null
foreach ($dir in @('backend', 'frontend', 'infra', 'docs/product', 'docs/architecture', 'docs/adr', 'docs/tasks', 'factory')) {
  New-Item -ItemType Directory -Path (Join-Path $dst $dir) -Force | Out-Null
}

# Snapshot agent runtime and governance into the NEW independent repo.
foreach ($relative in @('.codex', '.agents', 'factory/policies', 'factory/workflows', 'factory/templates')) {
  $parts = $relative.Replace('/', [System.IO.Path]::DirectorySeparatorChar)
  $parent = if ($relative.StartsWith('factory/')) { Join-Path $dst 'factory' } else { $dst }
  Copy-Item -LiteralPath (Join-Path $factoryRoot $parts) -Destination $parent -Recurse -Force
}
Copy-Item -LiteralPath (Join-Path $factoryRoot 'factory/VERSION') -Destination (Join-Path $dst 'factory/VERSION')
foreach ($file in @('AGENTS.md', '.gitignore', '.gitattributes')) {
  Copy-Item -LiteralPath (Join-Path $factoryRoot $file) -Destination (Join-Path $dst $file) -Force
}
Add-Content -LiteralPath (Join-Path $dst 'AGENTS.md') -Encoding UTF8 -Value @"

## Independent product workspace
This repository is its own Git and GitHub project, not part of the Software Factory repository.
Only edit files within this product workspace. Never modify other products or the factory.
Use factory/workflows/create-product.md for new features and factory/workflows/enhance-product.md for maintenance.
Never create or publish a remote repository without the owner's explicit approval.
"@

Copy-Item -LiteralPath (Join-Path $factoryRoot 'factory/templates/product-spec/requirements-template.md') -Destination (Join-Path $dst 'docs/product/requirements.md')
Copy-Item -LiteralPath (Join-Path $factoryRoot 'factory/templates/spring-react/infra/docker-compose.yml') -Destination (Join-Path $dst 'infra/docker-compose.yml')
Copy-Item -LiteralPath (Join-Path $factoryRoot 'factory/templates/spring-react/infra/.env.example') -Destination (Join-Path $dst 'infra/.env.example')

$composePath = Join-Path $dst 'infra/docker-compose.yml'
$compose = Get-Content -LiteralPath $composePath -Raw -Encoding UTF8
$compose = $compose.Replace('name: sf-product', "name: sf-$Name")
$compose = $compose.Replace('127.0.0.1:15432:5432', "127.0.0.1:$($PostgresPort):5432")
Set-Content -LiteralPath $composePath -Value $compose -Encoding UTF8

$readme = @'
# {{NAME}}

Independent product repository bootstrapped by Software Factory Codex.
Backend and frontend are blueprints only until the first approved implementation.

## Stack
- Java 21, Spring Boot, Maven Wrapper, PostgreSQL/Flyway
- React, TypeScript, Vite
- Docker Compose for local PostgreSQL

## Workflow
1. Open this directory in VS Code and run Codex HERE (not from the factory repository).
2. Read AGENTS.md and factory/workflows/create-product.md.
3. Delegate product_analyst and use idea-to-prd to draft docs/product/requirements.md.
4. Approve MVP scope; delegate architect and approve architecture before writing code.
5. Implement vertical slices; run QA, security and reviewer checks; require human review for releases.

factory/VERSION identifies the factory release used at generation.
The agents, skills, policies and templates were copied as a snapshot.
Later updates to the factory do not automatically change this product.

Local PostgreSQL is configured in infra/docker-compose.yml at port {{PORT}}.
Create infra/.env locally from infra/.env.example and replace the example password.
Never commit infra/.env or credentials. Do not touch other projects' containers.

GitHub publishing is an explicit optional action. All product code and history
live in this repository, not in the Software Factory repository.
'@
$readme = $readme.Replace('{{NAME}}', $Name).Replace('{{PORT}}', [string]$PostgresPort)
Set-Content -LiteralPath (Join-Path $dst 'README.md') -Value $readme -Encoding UTF8

& git -C $dst init -b main
if ($LASTEXITCODE -ne 0) { throw 'git init failed for product.' }

if ($Publish) {
  # -Publish is an explicit authorization to create a PRIVATE remote repository.
  & git -C $dst add --all
  if ($LASTEXITCODE -ne 0) { throw 'git add failed.' }
  & git -C $dst commit -m "chore(product): bootstrap $Name"
  if ($LASTEXITCODE -ne 0) { throw 'git commit failed. Verify Git user.name and user.email.' }
  $repoName = if ([string]::IsNullOrWhiteSpace($Owner)) { $Name } else { "$Owner/$Name" }
  & gh repo create $repoName --private --source $dst --remote origin --push
  if ($LASTEXITCODE -ne 0) { throw "GitHub publishing failed. Local repository remains at $dst." }
  Write-Host "Private GitHub repository created: $repoName" -ForegroundColor Green
}

Write-Host "Independent product repository created: $dst" -ForegroundColor Green
Write-Host 'No Docker containers or paid services were started.' -ForegroundColor DarkGray
