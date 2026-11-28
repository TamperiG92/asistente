# 📋 PENDIENTES - Midnight
**Última actualización:** 2026-11-28

---

## ✅ COMPLETADO HOY (2026-11-28)

### Bugs corregidos:
- [x] ✅ **Fix parsing mensajes:** "envía a Massiel hola" ahora funciona correctamente
  - Antes: contacto = "Massiel Hola" ❌
  - Ahora: contacto = "Massiel", mensaje = "hola" ✅
- [x] ✅ **Botones Cancelar/Pausar:** Ya funcionan correctamente
  - Cancelar → "⏹ Procesamiento cancelado"
  - Pausar → "⏸ Procesamiento pausado"

## ✅ COMPLETADO AYER (2026-11-27)

### Funcionalidades nuevas:
- [x] ✅ Midnight abre desde búsqueda de Windows
- [x] ✅ Acceso directo creado y funcional
- [x] ✅ Fix: Archivo lock bloqueando inicio
- [x] ✅ Búsqueda inteligente con resumen IA
- [x] ✅ Notificaciones WhatsApp mejoradas
- [x] ✅ Búsqueda de imágenes en Google
- [x] ✅ Envío de mensajes sin decir "mensaje"
- [x] ✅ WhatsApp Web abre correctamente

---

## 🧪 PENDIENTE DE PROBAR

### 1. 🔍 **Búsqueda Inteligente**
- [ ] Probar pregunta directa: "por qué el cielo es azul"
- [ ] Verificar que genera resumen con Ollama
- [ ] Probar profundizar: decir "sí" cuando pregunte
- [ ] Verificar que mantiene contexto
- [ ] Probar cambio de tema: "cambiando de tema"

### 2. 🖼️ **Búsqueda de Imágenes**
- [ ] Probar: "busca imágenes de perros"
- [ ] Verificar que abre Google Imágenes
- [ ] Probar: "busca recetas" (sin imágenes)
- [ ] Verificar que abre Google normal

### 3. 📱 **Envío de Mensajes** ✅ CORREGIDO
- [x] ✅ Probar: "envía a Massiel hola"
- [x] ✅ Parsing correcto: contacto="Massiel", mensaje="hola"
- [ ] Verificar que abre WhatsApp Web
- [ ] Verificar que mensaje está pre-escrito
- [ ] Presionar Enter y confirmar envío
- [ ] Probar otras formas: "dile a X que Y"

### 4. 📢 **Notificaciones WhatsApp**
- [ ] Activar: "monitorear whatsapp"
- [ ] Pedir a alguien que escriba
- [ ] Verificar formato: "[Nombre] te escribió: [mensaje]"
- [ ] Verificar que pregunta "¿Quieres responder?"
- [ ] Probar con múltiples mensajes

### 5. 🔐 **Panel de Protocolos**
- [ ] Abrir con "midnight"
- [ ] Verificar que "intern" aparece
- [ ] Intentar editar (debe pedir código)
- [ ] Cambiar visibilidad
- [ ] Crear protocolo nuevo
- [ ] Exportar/importar

### 6. 🚨 **Protocolo "intern"**
- [ ] Decir "intern"
- [ ] Verificar que intenta enviar mensaje
- [ ] Confirmar con Massiel si llegó

---

## 🐛 BUGS CONOCIDOS

### 7. ⚠️ **Selenium no funciona**
**Síntoma:** WhatsApp Web se abre pero manual (no automático)

**Causa:** Selenium/ChromeDriver no configurado

**Solución temporal:** Funciona con navegador (presionar Enter manual)

**Solución permanente:**
```bash
pip install selenium webdriver-manager
```

### 8. 🔍 **Ollama timeout**
**Síntoma:** "Petición incompleta (timeout)"

**Causa:** Ollama no está corriendo o tarda mucho

**Solución:**
```bash
ollama serve
```
O usar: `INICIAR_MIDNIGHT_COMPLETO.bat`

---

## 📤 SUBIR A GITHUB (PENDIENTE)

### Pasos:
1. [ ] Verificar .gitignore protege archivos sensibles
2. [ ] Crear repo PRIVADO en GitHub
3. [ ] `git remote add origin [URL]`
4. [ ] `git push -u origin master`
5. [ ] Confirmar archivos sensibles NO subidos:
   - ❌ contactos.json
   - ❌ protocolos_data.json
   - ❌ .panel_config.json
   - ❌ memoria.json
   - ❌ historial.json
   - ❌ gastos.json
   - ❌ whatsapp_session/

---

## 🔧 MEJORAS FUTURAS

### Panel de Protocolos
- [ ] Botón "🧪 Probar" para ejecutar desde panel
- [ ] Búsqueda/filtro de protocolos
- [ ] Mostrar fecha de creación
- [ ] Categorías o tags
- [ ] Duplicar protocolo

### WhatsApp
- [ ] Envío 100% automático con Selenium
- [ ] Respuestas automáticas inteligentes
- [ ] Leer mensajes completos (no solo preview)
- [ ] Enviar imágenes/archivos

### Búsqueda Inteligente
- [ ] Resúmenes más largos opcionales
- [ ] Guardar conversación de búsqueda
- [ ] Sugerir preguntas relacionadas
- [ ] Buscar en fuentes específicas

### General
- [ ] Modo offline (sin Ollama)
- [ ] Atajos de teclado personalizados
- [ ] Themes/skins
- [ ] Logs de actividad
- [ ] Estadísticas de uso

---

## 📝 COMANDOS ÚTILES

### Iniciar Midnight:
```
Win + "midnight" + Enter
```

### Búsquedas:
```
"por qué el cielo es azul" → Resumen IA
"busca recetas" → Google
"busca imágenes de gatos" → Google Imágenes
```

### Mensajes:
```
"envía a Massiel hola"
"dile a David que todo bien"
"manda a Mamá: llego tarde"
```

### WhatsApp Monitor:
```
"monitorear whatsapp" → Activa notificaciones
"detener monitoreo" → Desactiva
```

### Panel:
```
Escribe: "midnight" → Abre panel
Código: midnight
```

---

## 🎯 PRIORIDAD PARA MAÑANA

1. ✅ **PROBAR** todo lo implementado hoy
2. 🔧 **FIX** bugs que se encuentren
3. 📤 **SUBIR** a GitHub (PRIVADO)
4. 📱 **CONFIGURAR** Selenium para envío automático
5. 🤖 **CREAR** más protocolos útiles

---

## 📊 PROGRESO

**Funcionalidades totales:** 15
**Completadas:** 8 (53%)
**En testing:** 6 (40%)
**Pendientes:** 1 (7%)

---

## 🆘 SI ALGO NO FUNCIONA

### Midnight no abre:
```powershell
Remove-Item c:\asistente\interfaz.lock -Force
```

### Ollama timeout:
```bash
ollama serve
```

### WhatsApp no envía:
- Verifica contacto en contactos.json
- Verifica Chrome instalado
- Presiona Enter manualmente

### Panel no abre:
- Verifica código: "midnight"
- Lee COMO_INICIAR.md
- Lee PANEL_PROTOCOLOS.md

---

**Estado del proyecto:** 🟢 Funcional - En testing
**Siguiente milestone:** Testing completo + GitHub
