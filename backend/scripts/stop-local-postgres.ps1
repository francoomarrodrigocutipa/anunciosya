$ErrorActionPreference = "Stop"
$root = Join-Path $env:LOCALAPPDATA "AnunciosYa\postgresql"
$pgCtl = Join-Path $root "runtime\pgsql\bin\pg_ctl.exe"
$data = Join-Path $root "data"

if (-not (Test-Path $pgCtl) -or -not (Test-Path $data)) {
    throw "No se encontró el PostgreSQL local de AnunciosYa en $root."
}

& $pgCtl -D $data status *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Output "PostgreSQL ya está detenido."
    exit 0
}

& $pgCtl -D $data stop
if ($LASTEXITCODE -ne 0) {
    throw "No fue posible detener PostgreSQL."
}
