@echo off
echo ============================================
echo   MIDNIGHT - MODO DEBUG WHATSAPP
echo ============================================
echo.
echo Este modo muestra TODOS los mensajes de debug.
echo.
echo INSTRUCCIONES:
echo 1. Espera a que Midnight se abra
echo 2. Di: "envia a Massiel hola"
echo 3. Copia TODO lo que sale en esta consola
echo 4. Pegalo en el chat con Claude
echo.
echo ============================================
echo.
pause
echo.
echo Iniciando Midnight...
echo.

cd /d "C:\asistente"
"C:\Python314\python.exe" "C:\asistente\interfaz.py"

echo.
echo ============================================
echo Midnight cerrado.
echo ============================================
pause
