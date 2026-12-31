@echo off
setlocal
title SciTaste Research Desk
cd /d "%~dp0"
where openssl.exe >nul 2>&1
if errorlevel 1 if exist "%ProgramFiles%\Git\usr\bin\openssl.exe" set "PATH=%PATH%;%ProgramFiles%\Git\usr\bin"
where openssl.exe >nul 2>&1
if errorlevel 1 (
  echo OpenSSL is required. Install Git for Windows or add OpenSSL to PATH.
  pause
  exit /b 1
)
where py.exe >nul 2>&1
if errorlevel 1 (
  python.exe -I "%~dp0SciTaste-Station.pyz" %*
) else (
  py.exe -3 -I "%~dp0SciTaste-Station.pyz" %*
)
if errorlevel 1 (
  echo Check Python 3.10+, OpenSSL, and the network connection.
  pause
  exit /b 1
)
