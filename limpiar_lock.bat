@echo off
echo ============================================
echo   MIDNIGHT - LIMPIAR LOCK
echo ============================================
echo.
echo Este script elimina el archivo de lock
echo que puede impedir que Midnight se inicie.
echo.

if exist "C:\asistente\interfaz.lock" (
    del /F /Q "C:\asistente\interfaz.lock"
    echo [OK] Archivo de lock eliminado.
    echo.
    echo Ahora puedes iniciar Midnight normalmente.
) else (
    echo [INFO] No hay archivo de lock.
    echo.
    echo Midnight deberia iniciar normalmente.
)

echo.
echo ============================================
pause
