@echo off
rem BGL Freight & Fuel v1.3.3 (per-row Edit/Delete wala version)
cd /d "%~dp0"
py bgl_app.py
if errorlevel 1 pause
