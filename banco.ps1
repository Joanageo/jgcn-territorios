param([switch]$Validar)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
 $env:PGPASSFILE="$env:LOCALAPPDATA\JoanaGeoLab\acesso\joana.conf"
 $env:PGCLIENTENCODING='UTF8'
 $scriptSQL=if ($Validar) {'sql/03_validar.sql'} else {'sql/carregar.sql'}
 & "$env:LOCALAPPDATA\JoanaGeoLab\pgsql\bin\psql.exe" -X -w -h 127.0.0.1 -p 5433 -U joana -d geolab -1 -v ON_ERROR_STOP=1 -f $scriptSQL
 if ($LASTEXITCODE) {throw 'Falha. A transação não foi confirmada.'}
} finally {Pop-Location}
