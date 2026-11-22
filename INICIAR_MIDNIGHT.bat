@echo off
title MIDNIGHT - Asistente Personal
color 0A

echo.
echo ========================================
echo       MIDNIGHT - Asistente Personal
echo ========================================
echo.
echo Iniciando...
echo.

REM Cambiar al directorio del script
cd /d "%~dp0"

REM Ejecutar Midnight (modo texto por defecto)
python interfaz.py

pause
