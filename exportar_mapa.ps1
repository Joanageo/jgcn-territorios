$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
 $env:PGPASSFILE="$env:LOCALAPPDATA\JoanaGeoLab\acesso\joana.conf"
 $env:PGCLIENTENCODING='UTF8'
 New-Item -ItemType Directory -Force derivados/web | Out-Null
 & "$env:LOCALAPPDATA\JoanaGeoLab\pgsql\bin\psql.exe" -X -w -h 127.0.0.1 -p 5433 -U joana -d geolab -1 -v ON_ERROR_STOP=1 -f sql/05_webgis.sql
 if ($LASTEXITCODE) {throw 'Erro no banco'}
 python exportar_mapa.py
 if ($LASTEXITCODE) {throw 'Verifique os dados e a malha'}
} finally {Pop-Location}
