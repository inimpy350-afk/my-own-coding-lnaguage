@echo off
cd /d "%~dp0"
py mak.py %*
if errorlevel 1 pause
