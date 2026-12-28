@echo off
rem CamilleLand one-click launcher (Windows)
setlocal
set "ROOT_DIR=%~dp0"
cd /d "%ROOT_DIR%"

set http_proxy=
set https_proxy=
set HTTP_PROXY=
set HTTPS_PROXY=

where python >nul 2>nul
if %errorlevel%==0 (
    python launch_island.py
) else (
    py -3 launch_island.py
)

if %errorlevel% neq 0 pause
endlocal
