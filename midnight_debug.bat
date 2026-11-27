@echo off
echo ============================================
echo   MIDNIGHT - DEBUG MODE
echo ============================================
echo.
echo Iniciando Midnight con consola visible...
echo Si hay errores, apareceran aqui.
echo.
echo Presiona Ctrl+C para cerrar.
echo ============================================
echo.

cd /d "C:\asistente"
"C:\Python314\python.exe" "C:\asistente\interfaz.py"

echo.
echo ============================================
echo Midnight cerrado.
echo ============================================
pause
