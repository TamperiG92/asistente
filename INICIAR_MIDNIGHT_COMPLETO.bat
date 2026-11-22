@echo off
title MIDNIGHT - Sistema Completo
color 0A

echo.
echo ========================================
echo       MIDNIGHT - Iniciando
echo ========================================
echo.

REM Verificar Ollama
echo [1/3] Verificando Ollama...

where ollama >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Ollama no está instalado
    echo.
    echo Descarga desde: https://ollama.com/download
    echo.
    pause
    exit /b 1
)

echo ✅ Ollama instalado

REM Verificar si Ollama está corriendo
curl -s http://localhost:11434 >nul 2>nul
if %errorlevel% equ 0 (
    echo ✅ Ollama ya está corriendo
) else (
    echo 📡 Iniciando Ollama...
    start "Ollama Server" /min cmd /c "ollama serve"

    echo ⏳ Esperando que Ollama inicie...
    timeout /t 3 /nobreak >nul

    REM Verificar de nuevo
    curl -s http://localhost:11434 >nul 2>nul
    if %errorlevel% equ 0 (
        echo ✅ Ollama iniciado correctamente
    ) else (
        echo ⚠️  Ollama tardando en iniciar, continuando...
    )
)

echo.
echo [2/3] Verificando modelo Mistral...

ollama list | findstr /i "mistral" >nul
if %errorlevel% neq 0 (
    echo ⚠️  Mistral no encontrado
    echo 📥 Descargando (esto puede tardar)...
    ollama pull mistral
    echo ✅ Mistral descargado
) else (
    echo ✅ Mistral disponible
)

echo.
echo [3/3] Iniciando Midnight...
echo.
echo ========================================
echo       MIDNIGHT LISTO
echo ========================================
echo.

cd /d "%~dp0"
python interfaz.py

pause
