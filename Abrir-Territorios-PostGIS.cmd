@echo off
setlocal
set "PGPASSFILE=%LOCALAPPDATA%\JoanaGeoLab\acesso\joana.conf"
call "%~dp0..\geolab-local\Abrir-GeoLab.cmd" teste
if errorlevel 1 exit /b 1
start "" "C:\Program Files\QGIS 3.44.12\bin\qgis-ltr-bin.exe" --profile default --project "%~dp0Territorios-PostGIS.qgz"
