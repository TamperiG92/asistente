@echo off
chcp 65001 >nul
echo ═══════════════════════════════════════════════════════════════════════════════
echo    🧹 LIMPIEZA DE REPOSITORIO - Midnight
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
echo Este script eliminará archivos DUPLICADOS y OBSOLETOS
echo.
echo 📊 Archivos a eliminar:
echo    - __pycache__/ (276K)
echo    - microfono.lock
echo    - 5 documentos duplicados de WhatsApp
echo    - 4 documentos obsoletos de análisis
echo    - 2 scripts viejos de WhatsApp
echo    - 3 documentos de resumen duplicados
echo.
echo Total: ~390K + duplicación (60%% de archivos)
echo.
echo ⚠️  IMPORTANTE: Esta acción NO se puede deshacer
echo.
pause

echo.
echo 🗑️  Eliminando archivos...
echo.

REM 1. __pycache__
if exist __pycache__ (
    rmdir /s /q __pycache__
    echo ✅ Eliminado: __pycache__/
) else (
    echo ⚠️  No existe: __pycache__/
)

REM 2. Lock file
if exist microfono.lock (
    del /f microfono.lock
    echo ✅ Eliminado: microfono.lock
)

REM 3. Documentación duplicada de WhatsApp
if exist GUIA_FINAL_WHATSAPP.md del /f GUIA_FINAL_WHATSAPP.md && echo ✅ Eliminado: GUIA_FINAL_WHATSAPP.md
if exist README_WHATSAPP.md del /f README_WHATSAPP.md && echo ✅ Eliminado: README_WHATSAPP.md
if exist RESUMEN_WHATSAPP.txt del /f RESUMEN_WHATSAPP.txt && echo ✅ Eliminado: RESUMEN_WHATSAPP.txt
if exist WHATSAPP_SIN_INTERRUPCIONES.md del /f WHATSAPP_SIN_INTERRUPCIONES.md && echo ✅ Eliminado: WHATSAPP_SIN_INTERRUPCIONES.md
if exist INSTALAR_WHATSAPP_AUTOMATICO.md del /f INSTALAR_WHATSAPP_AUTOMATICO.md && echo ✅ Eliminado: INSTALAR_WHATSAPP_AUTOMATICO.md

REM 4. Resúmenes duplicados
if exist RESUMEN_FINAL.txt del /f RESUMEN_FINAL.txt && echo ✅ Eliminado: RESUMEN_FINAL.txt

REM 5. Test obsoleto
if exist test_whatsapp_automatico.py del /f test_whatsapp_automatico.py && echo ✅ Eliminado: test_whatsapp_automatico.py

REM 6. Scripts WhatsApp viejos
if exist whatsapp_simple.py del /f whatsapp_simple.py && echo ✅ Eliminado: whatsapp_simple.py
if exist whatsapp_background.py del /f whatsapp_background.py && echo ✅ Eliminado: whatsapp_background.py

REM 7. Documentación obsoleta
if exist ANALISIS_MIDNIGHT.md del /f ANALISIS_MIDNIGHT.md && echo ✅ Eliminado: ANALISIS_MIDNIGHT.md
if exist ESTRATEGIA_OPTIMIZACION.md del /f ESTRATEGIA_OPTIMIZACION.md && echo ✅ Eliminado: ESTRATEGIA_OPTIMIZACION.md
if exist IMPLEMENTACION_COMPLETA.md del /f IMPLEMENTACION_COMPLETA.md && echo ✅ Eliminado: IMPLEMENTACION_COMPLETA.md
if exist ROADMAP.md del /f ROADMAP.md && echo ✅ Eliminado: ROADMAP.md

REM 8. Guías duplicadas
if exist GUIA_RAPIDA.md del /f GUIA_RAPIDA.md && echo ✅ Eliminado: GUIA_RAPIDA.md
if exist SOLUCIONAR_OLLAMA.md del /f SOLUCIONAR_OLLAMA.md && echo ✅ Eliminado: SOLUCIONAR_OLLAMA.md

echo.
echo ═══════════════════════════════════════════════════════════════════════════════
echo    ✅ LIMPIEZA COMPLETADA
echo ═══════════════════════════════════════════════════════════════════════════════
echo.
echo 📊 Resultado:
echo    - Archivos eliminados: ~17
echo    - Espacio liberado: ~390K
echo    - Repo más limpio: ✅
echo.
echo 🎯 Próximo paso:
echo    git status
echo    git add -A
echo    git commit -m "🧹 Clean: Eliminar archivos duplicados y obsoletos"
echo.
pause
