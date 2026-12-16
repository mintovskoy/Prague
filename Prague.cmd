@echo off
setlocal
cd /d "%~dp0"
set "TEMP=%~dp0tmp"
set "TMP=%~dp0tmp"
set "MOZ_CRASHREPORTER_DISABLE=1"
set "PRAGUE_EXE=%~dp0obj\dist\prague-rail\prague.exe"
set "MODE=normal"
if /I "%~1"=="private" set "MODE=private"
if /I "%~1"=="check" set "MODE=check"
if /I "%~1"=="smoke" set "MODE=smoke"
if "%MODE%"=="normal" if not "%~1"=="" exit /b 3
if not exist "%PRAGUE_EXE%" goto :notready
if not exist "logs\verified-rail.json" goto :notready
python -I -S -B "%~dp0stage-rail\preflight.py" "%MODE%"
if errorlevel 1 goto :notready
if "%MODE%"=="check" exit /b 0
if "%MODE%"=="smoke" exit /b 0
if "%MODE%"=="private" (
  start "Prague" "%PRAGUE_EXE%" --new-instance -profile "%~dp0data\test-rail-private" -private-window
) else (
  start "Prague" "%PRAGUE_EXE%" --new-instance -profile "%~dp0data\test-rail"
)
exit /b %errorlevel%
:notready
echo Prague Rail did not pass the package or startup checks. See logs\build-rail.log.
exit /b 2
