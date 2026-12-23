@echo off
setlocal

set ROOT=%~dp0

echo =========================
echo CV STOP SCRIPT
echo =========================

echo.
echo [3] Stop core-system

cd /d "%~dp0core-system"
call cv-docker-compose-down.bat

@REM  echo.
@REM  echo [4] Stop desktop

@REM  cd /d "%~dp0desktop"

@REM  taskkill /FI "WINDOWTITLE eq cv-desktop-1*" /F
@REM  taskkill /FI "WINDOWTITLE eq cv-desktop-2*" /F
@REM  taskkill /FI "WINDOWTITLE eq pc-gui*" /F
@REM  taskkill /FI "WINDOWTITLE eq webbot*" /F

@REM echo.
@REM echo [-] python 
@REM @REM taskkill /IM python.exe /F
@REM @REM taskkill /IM pythonw.exe /F

@REM  echo.
@REM  echo [5] Selenium 
@REM  taskkill /IM chromedriver.exe /F
@REM  taskkill /IM msedgedriver.exe /F

echo.
echo =========================
echo ALL SERVICES STOPED
echo =========================

@REM pause