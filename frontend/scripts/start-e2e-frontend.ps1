param(
    [int]$Port = 4173,
    [string]$ApiBaseUrl = "http://127.0.0.1:8001/api/v1"
)

$ErrorActionPreference = "Stop"
$env:VITE_API_BASE_URL = $ApiBaseUrl

npm run dev -- --host 127.0.0.1 --port $Port
if ($LASTEXITCODE -ne 0) {
    throw "El frontend E2E terminó con un error."
}
