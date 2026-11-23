@echo off
chcp 65001 >nul
echo ═══════════════════════════════════════════════════════════════════════════════
echo    🚀 CREAR REPOSITORIO PRIVADO EN GITHUB - Midnight
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
echo Este script te guiará para crear el repositorio en GitHub
echo.
echo 🔒 PRIVADO: El repo será privado
echo 🛡️  SEGURO: protocolos_data.json NO se subirá
echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
echo 📋 VERIFICACIÓN DE ARCHIVOS SENSIBLES
echo.
echo Archivos que NO se subirán (en .gitignore):
echo   ❌ contactos.json
echo   ❌ protocolos_data.json
echo   ❌ memoria.json
echo   ❌ historial.json
echo   ❌ gastos.json
echo   ❌ cola_whatsapp.json
echo.
pause
echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo    OPCIÓN 1: USAR GITHUB CLI (RECOMENDADO)
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
echo ¿Tienes GitHub CLI (gh) instalado?
echo.
echo Para verificar: gh --version
echo.
choice /C SN /M "¿Continuar con GitHub CLI?"

if errorlevel 2 goto MANUAL
if errorlevel 1 goto GHCLI

:GHCLI
echo.
echo Verificando GitHub CLI...
gh --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ❌ GitHub CLI no está instalado
    echo.
    echo Para instalarlo:
    echo   winget install --id GitHub.cli
    echo.
    echo Después de instalar, reinicia PowerShell y ejecuta:
    echo   gh auth login
    echo   gh repo create Midnight_asistente --private --source=. --push
    echo.
    pause
    goto END
)

echo ✅ GitHub CLI detectado
echo.
echo Verificando autenticación...
gh auth status >nul 2>&1
if errorlevel 1 (
    echo.
    echo ⚠️  No estás autenticado
    echo.
    echo Ejecutando: gh auth login
    echo.
    gh auth login
    if errorlevel 1 (
        echo.
        echo ❌ Error en autenticación
        pause
        goto END
    )
)

echo.
echo ✅ Autenticado correctamente
echo.
echo Creando repositorio privado...
echo.
gh repo create Midnight_asistente --private --source=. --push

if errorlevel 1 (
    echo.
    echo ❌ Error al crear repositorio
    pause
    goto END
)

echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo    ✅ REPOSITORIO CREADO EXITOSAMENTE
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
echo 🎉 Tu código está en GitHub!
echo.
echo 🔗 URL: https://github.com/[TU_USUARIO]/Midnight_asistente
echo.
echo ⚠️  VERIFICAR:
echo   1. Que el repo es PRIVADO (🔒)
echo   2. Que NO están: contactos.json, protocolos_data.json
echo.
pause
goto END

:MANUAL
echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo    OPCIÓN 2: CREAR MANUALMENTE
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
echo 📝 PASOS:
echo.
echo 1. Abre tu navegador en: https://github.com/new
echo.
echo 2. Llena el formulario:
echo    - Repository name: Midnight_asistente
echo    - Description: Asistente personal inteligente con IA local
echo    - Visibility: 🔒 Private (IMPORTANTE)
echo    - NO marcar "Add a README"
echo    - NO marcar ".gitignore"
echo    - NO marcar "Choose a license"
echo.
echo 3. Click "Create repository"
echo.
echo 4. GitHub te mostrará una URL como:
echo    https://github.com/TU_USUARIO/Midnight_asistente.git
echo.
echo 5. COPIA esa URL
echo.
pause
echo.
echo ¿Ya creaste el repositorio en GitHub? (Y/N)
choice /C SN /M "¿Continuar?"

if errorlevel 2 goto END
if errorlevel 1 goto CONECTAR

:CONECTAR
echo.
echo Ahora vamos a conectar tu repo local con GitHub
echo.
set /p REPO_URL="Pega la URL del repositorio: "

if "%REPO_URL%"=="" (
    echo.
    echo ❌ URL vacía. Intenta de nuevo.
    pause
    goto END
)

echo.
echo Conectando con GitHub...
echo.

REM Verificar si ya existe un remote origin
git remote -v | findstr "origin" >nul 2>&1
if not errorlevel 1 (
    echo ⚠️  Ya existe un remote origin, eliminando...
    git remote remove origin
)

REM Agregar nuevo remote
git remote add origin %REPO_URL%

REM Cambiar a main
git branch -M main

echo.
echo Subiendo código a GitHub...
echo.
git push -u origin main

if errorlevel 1 (
    echo.
    echo ═══════════════════════════════════════════════════════════════════════════════
    echo    ⚠️  ERROR AL SUBIR
    echo ═══════════════════════════════════════════════════════════════════════════════
    echo.
    echo Posibles causas:
    echo   1. No estás autenticado
    echo   2. URL incorrecta
    echo   3. No tienes permisos
    echo.
    echo Soluciones:
    echo   - Para autenticarse: gh auth login
    echo   - O usa: git config --global credential.helper wincred
    echo   - Luego ejecuta: git push -u origin main
    echo.
    pause
    goto END
)

echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo    ✅ REPOSITORIO SUBIDO EXITOSAMENTE
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
echo 🎉 Tu código está en GitHub!
echo.
echo 🔗 Abre tu navegador en: %REPO_URL:.git=%
echo.
echo ⚠️  VERIFICAR:
echo   1. Que el repo es PRIVADO (🔒)
echo   2. Que NO están: contactos.json, protocolos_data.json
echo   3. Que hay 25 archivos aproximadamente
echo.
pause
goto END

:END
echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
pause
