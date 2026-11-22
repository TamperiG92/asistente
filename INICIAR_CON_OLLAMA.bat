@echo off
title MIDNIGHT - Con Ollama
color 0A

echo.
echo ========================================
echo       MIDNIGHT - Iniciando sistema
echo ========================================
echo.

REM Verificar si Ollama está instalado
where ollama >nul 2>nul
if %errorlevel% neq 0 (
    echo.
    echo ❌ ERROR: Ollama no está instalado
    echo.
    echo Instala Ollama desde: https://ollama.com/download
    echo.
    pause
    exit /b 1
)

echo ✅ Ollama detectado
echo.

REM Verificar si Ollama ya está corriendo
curl -s http://localhost:11434 >nul 2>nul
if %errorlevel% equ 0 (
    echo ✅ Ollama ya está corriendo
    echo.
) else (
    echo 📡 Iniciando Ollama...
    start "Ollama Server" /min ollama serve
    echo ⏳ Esperando 5 segundos...
    timeout /t 5 /nobreak >nul
    echo ✅ Ollama iniciado
    echo.
)

REM Verificar que Mistral está descargado
ollama list | findstr /i "mistral" >nul
if %errorlevel% neq 0 (
    echo.
    echo ⚠️  Modelo Mistral no encontrado
    echo 📥 Descargando Mistral (esto puede tardar)...
    echo.
    ollama pull mistral
    echo.
    echo ✅ Mistral descargado
    echo.
)

echo ========================================
echo       Iniciando Midnight
echo ========================================
echo.

cd /d "%~dp0"
python interfaz.py

pause
