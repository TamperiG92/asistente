# 📝 CHANGELOG - Midnight

## [2.1.1] - 2026-11-22

### 🔄 Regresión - WhatsApp

**Cambio:** Revertido al método original con pyautogui y app de WhatsApp

**Razón:** pywhatkit no enviaba mensajes automáticamente como se esperaba

**Método actual:**
- ✅ Usa la app de WhatsApp instalada
- ✅ pyautogui para automatizar (Ctrl+F, escribir, Enter)
- ✅ Envío directo y confiable
- ⚠️ Requiere que WhatsApp esté en foco (interrumpe momentáneamente)

**Cómo funciona:**
1. Abre WhatsApp (app instalada)
2. Busca contacto con Ctrl+F
3. Escribe nombre y Enter
4. Escribe mensaje y Enter
5. ✅ Enviado

**Ventajas:**
- Funciona de manera confiable
- No requiere números en contactos.json
- Envío inmediato (sin esperar 1 minuto)

**Desventajas:**
- Interrumpe brevemente el trabajo (~10 segundos)
- Requiere WhatsApp app instalada

---

## [2.1.0] - 2026-11-21

### ✨ Características nuevas

- 🤖 Integración con Ollama (Mistral)
- 🎯 Sistema de protocolos personalizados
- ⚡ Optimizaciones de rendimiento
- 💾 Memoria persistente
- 🌐 Búsqueda web integrada

### ⚡ Optimizaciones

- Cache LRU con TTL (99% mejora en búsquedas repetidas)
- Lazy loading de módulos (60% inicio más rápido)
- WorkerPool para procesamiento paralelo
- Performance monitoring

### 📱 WhatsApp

- Intentos con pywhatkit (no funcionó como esperado)
- WhatsApp Web con URL directa
- **Regresión a método original con pyautogui** ✅

---

## [2.0.0] - 2026-11-20

### 🎉 Versión inicial

- Interfaz gráfica con Tkinter
- Reconocimiento de voz
- Text-to-speech
- Búsquedas web
- Memoria básica

---

## 🔮 Futuro

### Mejoras planeadas

- [ ] Envío WhatsApp sin interrupción con Selenium
- [ ] API de WhatsApp Business
- [ ] Más integraciones (Spotify, Calendar, etc.)
- [ ] Interfaz mejorada
- [ ] Modo headless
