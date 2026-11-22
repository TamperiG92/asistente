# 🚀 INSTALAR WHATSAPP 100% AUTOMÁTICO

## 🎯 Tienes 2 opciones:

---

## ✅ OPCIÓN 1: pywhatkit (RECOMENDADA - MUY FÁCIL) ⚡

**Lo mejor si:**
- Tienes los números de teléfono de tus contactos
- Quieres algo simple y rápido
- No quieres configuraciones complejas

### Instalación (2 minutos):

```bash
# 1. Instalar pywhatkit
pip install pywhatkit

# 2. Listo! Ya funciona
```

### Configurar contactos:

```bash
# Ejecuta whatsapp_simple.py
python whatsapp_simple.py

# O agrega contactos manualmente
```

**Ventajas:**
- ✅ Instalación de 1 minuto
- ✅ 100% automático
- ✅ No requiere escanear QR
- ✅ No requiere Selenium

**Desventajas:**
- ⚠️ Necesitas números con código (+573001234567)

---

## 🤖 OPCIÓN 2: Selenium (MÁS POTENTE)

**Lo mejor si:**
- No tienes los números guardados
- Quieres usar solo nombres de contactos
- No te importa configuración inicial

### Instalación (5 minutos):

```bash
# 1. Instalar selenium
pip install selenium

# 2. Instalar ChromeDriver
# Ir a: chrome://settings/help
# Ver versión de Chrome
# Descargar de: https://chromedriver.chromium.org/downloads
# Colocar chromedriver.exe en C:\Windows

# 3. Primera vez: escanear QR
python whatsapp_automatico.py
# Se abre Chrome, escaneas QR
# ¡Solo UNA VEZ!

# 4. Listo! Funciona automáticamente
```

**Ventajas:**
- ✅ Usa nombres de contactos (no necesitas números)
- ✅ 100% automático después de configurar
- ✅ Más control y funciones

**Desventajas:**
- ⚠️ Configuración inicial más compleja
- ⚠️ Requiere ChromeDriver

---

## 💡 ¿CUÁL ELEGIR?

### ⚡ Elige pywhatkit si:
- Quieres algo rápido y simple
- Tienes números de tus contactos
- No quieres complicaciones

### 🤖 Elige Selenium si:
- Solo sabes los nombres (no números)
- Quieres más control
- No te importa configuración inicial

---

## 🎮 INSTALACIÓN RÁPIDA - pywhatkit

### Opción A: Script automático

```bash
python instalar_pywhatkit.py
```

### Opción B: Manual

```bash
# 1. Instalar
pip install pywhatkit

# 2. Guardar tus contactos
python
>>> from whatsapp_simple import guardar_contacto
>>> guardar_contacto("midnight", "+573001234567")
>>> guardar_contacto("mama", "+573009876543")
>>> exit()

# 3. ¡Listo!
```

---

## 🧪 PROBAR

### Con pywhatkit:
```bash
python whatsapp_simple.py
```

### Con Selenium:
```bash
python whatsapp_automatico.py
```

---

## 🔧 INTEGRACIÓN EN MIDNIGHT

Después de instalar cualquiera de las dos opciones, edita `asistente.py`:

### Para pywhatkit:
```python
from whatsapp_simple import enviar_a_contacto

def enviar_whatsapp(contacto, mensaje):
    return enviar_a_contacto(contacto, mensaje)
```

### Para Selenium:
```python
from whatsapp_automatico import enviar_whatsapp_automatico

def enviar_whatsapp(contacto, mensaje):
    return enviar_whatsapp_automatico(contacto, mensaje)
```

---

## ❓ PROBLEMAS COMUNES

### "pip: command not found"
```bash
python -m pip install pywhatkit
```

### "chromedriver not found"
1. Descarga: https://chromedriver.chromium.org/downloads
2. Versión debe coincidir con tu Chrome
3. Coloca en C:\Windows o añade al PATH

### "Session not found"
- Primera vez con Selenium: necesitas escanear QR
- Ejecuta: `python whatsapp_automatico.py`

---

## 📊 COMPARACIÓN

| Característica | pywhatkit | Selenium |
|----------------|-----------|----------|
| Instalación | ⚡ 1 min | 🔧 5 min |
| Requiere número | ✅ Sí | ❌ No |
| Configuración | Ninguna | Escanear QR (1 vez) |
| Automatización | 100% | 100% |
| Estabilidad | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## ✅ RECOMENDACIÓN FINAL

**Usa pywhatkit** (es más fácil y rápido)

Solo necesitas:
1. `pip install pywhatkit`
2. Guardar números de contactos
3. ¡Listo!

---

## 🎯 SIGUIENTE PASO

Elige tu opción y ejecuta:

### pywhatkit (recomendado):
```bash
pip install pywhatkit
python whatsapp_simple.py
```

### Selenium (avanzado):
```bash
pip install selenium
# Descargar ChromeDriver
python whatsapp_automatico.py
```

---

*Ambas opciones funcionan 100% automático*  
*Elige la que sea más fácil para ti*
