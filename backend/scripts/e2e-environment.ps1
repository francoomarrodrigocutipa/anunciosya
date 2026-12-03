function Get-AnunciosYaEnvValue {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )

    $line = Get-Content $Path |
        Where-Object { $_ -match "^\s*$([regex]::Escape($Name))\s*=" } |
        Select-Object -Last 1
    if (-not $line) {
        throw "No se encontró $Name en $Path."
    }
    return ($line -split "=", 2)[1].Trim().Trim('"').Trim("'")
}

function Set-AnunciosYaE2eEnvironment {
    $backendRoot = Split-Path -Parent $PSScriptRoot
    $envPath = Join-Path $backendRoot ".env"
    if (-not (Test-Path $envPath)) {
        throw "Falta backend/.env. Créalo desde backend/.env.example."
    }

    $testDatabaseUrl = Get-AnunciosYaEnvValue `
        -Path $envPath `
        -Name "ANUNCIOSYA_TEST_DATABASE_URL"
    if ($testDatabaseUrl -notmatch "/([^/?#]+)(?:[?#].*)?$") {
        throw "ANUNCIOSYA_TEST_DATABASE_URL no contiene un nombre de base válido."
    }
    $databaseName = $Matches[1]
    if (-not $databaseName.EndsWith("_test", [StringComparison]::OrdinalIgnoreCase)) {
        throw "Operación cancelada: la base E2E debe terminar en _test."
    }

    $env:ANUNCIOSYA_DATABASE_URL = $testDatabaseUrl
    $env:ANUNCIOSYA_ENVIRONMENT = "e2e"
    $env:ANUNCIOSYA_DEBUG = "false"
    $env:ANUNCIOSYA_SESSION_COOKIE_SECURE = "false"
    return $backendRoot
}
