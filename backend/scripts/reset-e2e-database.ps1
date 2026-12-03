$ErrorActionPreference = "Stop"

. (Join-Path $PSScriptRoot "e2e-environment.ps1")

& (Join-Path $PSScriptRoot "start-local-postgres.ps1")
if ($LASTEXITCODE -ne 0) {
    throw "No fue posible iniciar PostgreSQL para E2E."
}

$backendRoot = Set-AnunciosYaE2eEnvironment
Push-Location $backendRoot
try {
    uv run python -m scripts.clear_e2e_database
    if ($LASTEXITCODE -ne 0) {
        throw "No fue posible vaciar de forma segura la base E2E."
    }

    uv run alembic downgrade base
    if ($LASTEXITCODE -ne 0) {
        throw "Falló el downgrade de la base E2E."
    }

    uv run alembic upgrade head
    if ($LASTEXITCODE -ne 0) {
        throw "Falló la migración desde la base vacía."
    }

    uv run python -m seed.seed_demo
    if ($LASTEXITCODE -ne 0) {
        throw "Falló la primera ejecución del seed E2E."
    }

    uv run python -m seed.seed_demo
    if ($LASTEXITCODE -ne 0) {
        throw "El seed E2E no fue repetible."
    }

    uv run python -m scripts.seed_hu04_e2e
    if ($LASTEXITCODE -ne 0) {
        throw "Falló la fixture E2E de HU-04."
    }

    uv run python -m scripts.seed_hu04_e2e
    if ($LASTEXITCODE -ne 0) {
        throw "La fixture E2E de HU-04 no fue repetible."
    }

    uv run python -m scripts.seed_hu08_e2e
    if ($LASTEXITCODE -ne 0) {
        throw "Falló la fixture E2E de HU-08."
    }

    uv run python -m scripts.seed_hu08_e2e
    if ($LASTEXITCODE -ne 0) {
        throw "La fixture E2E de HU-08 no fue repetible."
    }

    uv run python -m scripts.seed_hu09_e2e
    if ($LASTEXITCODE -ne 0) {
        throw "Falló la fixture E2E de HU-09."
    }

    uv run python -m scripts.seed_hu09_e2e
    if ($LASTEXITCODE -ne 0) {
        throw "La fixture E2E de HU-09 no fue repetible."
    }

    uv run python -m scripts.seed_hu10_e2e
    if ($LASTEXITCODE -ne 0) {
        throw "Falló la fixture E2E de HU-10."
    }

    uv run python -m scripts.seed_hu10_e2e
    if ($LASTEXITCODE -ne 0) {
        throw "La fixture E2E de HU-10 no fue repetible."
    }

    uv run python -m scripts.seed_hu05_e2e
    if ($LASTEXITCODE -ne 0) {
        throw "Falló la fixture E2E de HU-05."
    }

    uv run python -m scripts.seed_hu05_e2e
    if ($LASTEXITCODE -ne 0) {
        throw "La fixture E2E de HU-05 no fue repetible."
    }

    uv run python -m scripts.seed_hu07_e2e
    if ($LASTEXITCODE -ne 0) {
        throw "Falló la fixture E2E de HU-07."
    }

    uv run python -m scripts.seed_hu07_e2e
    if ($LASTEXITCODE -ne 0) {
        throw "La fixture E2E de HU-07 no fue repetible."
    }

    Write-Output "Base E2E migrada; seed y fixtures HU-04/HU-05/HU-07/HU-08/HU-09/HU-10 ejecutados dos veces."
}
finally {
    Pop-Location
}
