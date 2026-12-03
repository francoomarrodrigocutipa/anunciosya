param(
    [int]$Port = 5433,
    [string]$User = "anunciosya",
    [string]$Password = "AnunciosYa_Dev_2026!"
)

$ErrorActionPreference = "Stop"
$root = Join-Path $env:LOCALAPPDATA "AnunciosYa\postgresql"
$pgCtl = Join-Path $root "runtime\pgsql\bin\pg_ctl.exe"
$data = Join-Path $root "data"
$log = Join-Path $root "postgresql.log"

if (-not (Test-Path $pgCtl) -or -not (Test-Path $data)) {
    & (Join-Path $PSScriptRoot "install-local-postgres.ps1") `
        -Port $Port `
        -User $User `
        -Password $Password
    if ($LASTEXITCODE -ne 0) {
        throw "No fue posible preparar PostgreSQL local."
    }
}

& $pgCtl -D $data status *> $null
if ($LASTEXITCODE -eq 0) {
    Write-Output "PostgreSQL ya está iniciado."
}
else {
    & $pgCtl -D $data -l $log -o "-p $Port" start
    if ($LASTEXITCODE -ne 0) {
        throw "No fue posible iniciar PostgreSQL. Revisa $log."
    }
}

$psql = Join-Path $root "runtime\pgsql\bin\psql.exe"
$createdb = Join-Path $root "runtime\pgsql\bin\createdb.exe"
$previousPassword = $env:PGPASSWORD
$env:PGPASSWORD = $Password
try {
    foreach ($database in @("anunciosya", "anunciosya_test")) {
        $exists = & $psql `
            -h 127.0.0.1 `
            -p $Port `
            -U $User `
            -d postgres `
            -tAc "SELECT 1 FROM pg_database WHERE datname = '$database'"
        if ($LASTEXITCODE -ne 0) {
            throw "No fue posible consultar las bases locales de PostgreSQL."
        }
        if (($exists | Out-String).Trim() -ne "1") {
            & $createdb `
                -h 127.0.0.1 `
                -p $Port `
                -U $User `
                --maintenance-db=postgres `
                $database
            if ($LASTEXITCODE -ne 0) {
                throw "No fue posible crear la base local $database."
            }
            Write-Output "Base local $database creada."
        }
    }
}
finally {
    $env:PGPASSWORD = $previousPassword
}
