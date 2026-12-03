$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root "backend"
$envFile = Join-Path $backend ".env"
$frontendModules = Join-Path $root "frontend\node_modules"

if (-not (Test-Path $envFile)) {
    Copy-Item (Join-Path $backend ".env.example") $envFile
    Write-Output "Configuración local creada en backend/.env."
}

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    throw "Falta uv. Instálalo desde https://docs.astral.sh/uv/ y vuelve a ejecutar npm run dev."
}

if (-not (Test-Path $frontendModules)) {
    Write-Output "Instalando dependencias del frontend (solo la primera vez)..."
    npm --prefix (Join-Path $root "frontend") install --no-audit --no-fund
    if ($LASTEXITCODE -ne 0) {
        throw "No fue posible instalar las dependencias del frontend."
    }
}

uv sync --directory $backend
if ($LASTEXITCODE -ne 0) {
    throw "No fue posible sincronizar las dependencias del backend."
}

$postgresScript = Join-Path $backend "scripts/start-local-postgres.ps1"
& $postgresScript
if ($LASTEXITCODE -ne 0) {
    throw "No fue posible iniciar PostgreSQL local."
}

Push-Location $root
try {
    uv run --directory backend alembic upgrade head
    if ($LASTEXITCODE -ne 0) {
        throw "No fue posible aplicar las migraciones locales."
    }

    uv run --directory backend python -m seed.seed_demo
    if ($LASTEXITCODE -ne 0) {
        throw "No fue posible cargar los datos de demostración."
    }

    Write-Output "Entorno local listo. Iniciando API y frontend..."
}
finally {
    Pop-Location
}
