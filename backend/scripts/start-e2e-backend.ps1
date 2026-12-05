param(
    [int]$Port = 8001,
    [string]$FrontendOrigin = "http://127.0.0.1:4173"
)

$ErrorActionPreference = "Stop"

. (Join-Path $PSScriptRoot "e2e-environment.ps1")
$backendRoot = Set-AnunciosYaE2eEnvironment
$env:ANUNCIOSYA_CORS_ORIGINS = "[`"$FrontendOrigin`"]"
$env:ANUNCIOSYA_PAYMENT_REVIEWER_IDS = '["73f3989d-dc2c-4ca8-839d-dcdbd0f5e411"]'

Push-Location $backendRoot
try {
    uv run uvicorn app.main:app --host 127.0.0.1 --port $Port
    if ($LASTEXITCODE -ne 0) {
        throw "El backend E2E terminó con un error."
    }
}
finally {
    Pop-Location
}
