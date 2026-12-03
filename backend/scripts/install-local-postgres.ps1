param(
    [int]$Port = 5433,
    [string]$User = "anunciosya",
    [string]$Password = "AnunciosYa_Dev_2026!"
)

$ErrorActionPreference = "Stop"
$postgresVersion = "17.12-2"
$archiveName = "postgresql-$postgresVersion-windows-x64-binaries.zip"
$downloadUrl = "https://get.enterprisedb.com/postgresql/$archiveName"
$expectedSha256 = "520c8c6f19abb3b31fa83ec5e486e2f769eedd7593d94e60a7cda8a5bfb4df91"
$root = Join-Path $env:LOCALAPPDATA "AnunciosYa\postgresql"
$runtime = Join-Path $root "runtime"
$pgCtl = Join-Path $runtime "pgsql\bin\pg_ctl.exe"
$initDb = Join-Path $runtime "pgsql\bin\initdb.exe"
$data = Join-Path $root "data"

if (Test-Path $pgCtl) {
    exit 0
}
if ($env:OS -ne "Windows_NT" -or -not [Environment]::Is64BitOperatingSystem) {
    throw "El arranque automático de PostgreSQL requiere Windows de 64 bits."
}

New-Item -ItemType Directory -Force -Path $root | Out-Null
$archive = Join-Path $root $archiveName
$staging = Join-Path $root "runtime-installing"

if (-not (Test-Path $archive)) {
    Write-Output "Descargando PostgreSQL portátil $postgresVersion (solo la primera vez)..."
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri $downloadUrl -OutFile $archive
}

$actualSha256 = (Get-FileHash -Algorithm SHA256 -Path $archive).Hash.ToLowerInvariant()
if ($actualSha256 -ne $expectedSha256) {
    Remove-Item -Force $archive
    throw "La descarga de PostgreSQL no superó la verificación SHA-256."
}

if (Test-Path $staging) {
    Remove-Item -Recurse -Force $staging
}
New-Item -ItemType Directory -Force -Path $staging | Out-Null
Write-Output "Descomprimiendo PostgreSQL portátil..."
Expand-Archive -Path $archive -DestinationPath $staging -Force

$stagedPgCtl = Join-Path $staging "pgsql\bin\pg_ctl.exe"
if (-not (Test-Path $stagedPgCtl)) {
    throw "El archivo descargado no contiene la distribución esperada de PostgreSQL."
}
if (Test-Path $runtime) {
    Remove-Item -Recurse -Force $runtime
}
Move-Item -Path $staging -Destination $runtime
Remove-Item -Force $archive

if (-not (Test-Path (Join-Path $data "PG_VERSION"))) {
    New-Item -ItemType Directory -Force -Path $data | Out-Null
    $passwordFile = Join-Path $root "init-password.txt"
    try {
        Set-Content -Path $passwordFile -Value $Password -Encoding Ascii -NoNewline
        & $initDb `
            -D $data `
            -U $User `
            "--pwfile=$passwordFile" `
            "--auth-host=scram-sha-256" `
            "--auth-local=trust" `
            "--encoding=UTF8"
        if ($LASTEXITCODE -ne 0) {
            throw "No fue posible inicializar el PostgreSQL portátil."
        }
    }
    finally {
        if (Test-Path $passwordFile) {
            Remove-Item -Force $passwordFile
        }
    }

    Add-Content -Path (Join-Path $data "postgresql.conf") -Value @"

# Configuración local administrada por AnunciosYa.
listen_addresses = '127.0.0.1'
port = $Port
"@
}

Write-Output "PostgreSQL portátil quedó preparado en $root."
