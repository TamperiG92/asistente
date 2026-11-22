# 🔧 SOLUCIONAR: "No pude conectarme con Ollama"

## 🎯 Problema

Midnight dice: **"No pude conectarme con Ollama. ¿Está corriendo?"**

---

## ✅ SOLUCIÓN RÁPIDA

### Opción 1: Usar el nuevo script (MÁS FÁCIL)

```
Doble clic en: INICIAR_CON_OLLAMA.bat
```

Este script:
- ✅ Verifica si Ollama está instalado
- ✅ Lo inicia si no está corriendo
- ✅ Descarga Mistral si falta
- ✅ Inicia Midnight automáticamente

---

## 📥 SI OLLAMA NO ESTÁ INSTALADO

### Paso 1: Descargar Ollama

**Sitio oficial:** https://ollama.com/download

1. Ve a la página
2. Descarga **Ollama para Windows**
3. Ejecuta el instalador
4. Sigue el asistente

### Paso 2: Descargar el modelo Mistral

Abre una terminal (PowerShell o CMD):

```bash
ollama pull mistral
```

Esto descarga el modelo (~4GB). Puede tardar varios minutos.

### Paso 3: Verificar que funciona

```bash
ollama run mistral "hola"
```

Si responde, ¡funciona! ✅

---

## ▶️ SI OLLAMA YA ESTÁ INSTALADO

### Iniciar Ollama

Abre una terminal:

```bash
ollama serve
```

**IMPORTANTE:** Deja esa ventana abierta (no la cierres).

Ahora en **otra terminal**:

```bash
cd c:\asistente
python interfaz.py
```

---

## 🔍 VERIFICAR SI OLLAMA ESTÁ CORRIENDO

### Método 1: Terminal

```bash
ollama list
```

Si muestra modelos, está corriendo ✅

### Método 2: Navegador

Abre en tu navegador:
```
http://localhost:11434
```

Si sale "Ollama is running", ¡funciona! ✅

---

## 🎮 FLUJO COMPLETO

### PRIMERA VEZ (con instalación):

```
1. Descargar Ollama → https://ollama.com/download
2. Instalar Ollama
3. Abrir terminal → ollama pull mistral
4. Ejecutar → INICIAR_CON_OLLAMA.bat
```

### VECES SIGUIENTES:

```
Opción A (Automático):
└─ Doble clic → INICIAR_CON_OLLAMA.bat

Opción B (Manual):
├─ Terminal 1 → ollama serve
└─ Terminal 2 → cd c:\asistente && python interfaz.py
```

---

## 💡 ALTERNATIVA: Usar sin Ollama para WhatsApp

**¿Solo quieres enviar mensajes de WhatsApp?**

Puedes usar pywhatkit directamente sin Ollama:

```python
# En terminal Python:
python
>>> from whatsapp_simple import enviar_a_contacto
>>> enviar_a_contacto("massiel", "hola")
```

Pero para usar Midnight completo (conversaciones, búsquedas, etc.) **SÍ necesitas Ollama**.

---

## ❓ PREGUNTAS FRECUENTES

### ¿Ollama es gratis?

**Sí**, Ollama y Mistral son 100% gratis y de código abierto.

### ¿Cuánto pesa?

- Ollama: ~200MB
- Mistral: ~4GB
- Total: ~4.2GB

### ¿Necesito internet?

Solo para descargar. Después funciona sin internet.

### ¿Es seguro?

Sí, todo corre local en tu PC. Nada se envía a servidores externos.

---

## ✅ CHECKLIST

- [ ] Ollama instalado
- [ ] Mistral descargado (`ollama pull mistral`)
- [ ] Ollama corriendo (`ollama serve`)
- [ ] Midnight iniciado (`python interfaz.py`)

---

## 🎉 TODO LISTO

Ahora ejecuta:

```
INICIAR_CON_OLLAMA.bat
```

Y prueba:

```
"envía mensaje a massiel diciendo hola"
```

**¡Debería funcionar! 🚀**

---

## 🆘 SI AÚN NO FUNCIONA

Verifica en orden:

1. **Ollama instalado:**
   ```bash
   ollama --version
   ```

2. **Mistral descargado:**
   ```bash
   ollama list
   ```

3. **Ollama corriendo:**
   ```bash
   curl http://localhost:11434
   ```

4. **Puerto 11434 libre:**
   ```bash
   netstat -an | findstr 11434
   ```

Si todo eso funciona y Midnight sigue fallando, avísame.
