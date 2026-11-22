# 🚀 GUÍA RÁPIDA - MIDNIGHT

## 📱 Problema Resuelto

**Error:** "Country Code Missing"  
**Causa:** Números sin código de país (+57)  
**Solución:** ✅ Ya corregido en `contactos.json`

---

## 🎯 INICIAR MIDNIGHT (SIN VSCode)

### Opción 1: Doble clic (MÁS FÁCIL)

```
Doble clic en: INICIAR_MIDNIGHT.bat
```

### Opción 2: Terminal

```bash
cd c:\asistente
python interfaz.py
```

### Opción 3: Modo voz

```bash
cd c:\asistente
python asistente.py
```

---

## 📋 TUS CONTACTOS ACTUALES

✅ **massiel**: +573195633605  
✅ **david felipe**: +573157131157

---

## ➕ AGREGAR MÁS CONTACTOS

### Opción A: Configurador (RECOMENDADO)

```bash
python configurar_contactos.py
```

Sigue el menú:
1. Agregar contacto
2. Escribe nombre
3. Escribe número (con o sin +57)
4. ¡Listo!

### Opción B: Manual

Edita `contactos.json`:
```json
{
  "massiel": "+573195633605",
  "david felipe": "+573157131157",
  "nuevo_contacto": "+573001234567"
}
```

**IMPORTANTE:** Formato: `"+57XXXXXXXXXX"`

---

## 🧪 PROBAR WHATSAPP

1. Inicia Midnight:
   ```bash
   INICIAR_MIDNIGHT.bat
   ```

2. Di o escribe:
   ```
   envía mensaje a massiel diciendo hola
   ```

3. Midnight:
   - 📱 Programa el mensaje automáticamente
   - ⏰ Se envía en 2 minutos
   - ✅ NO toca tu teclado
   - ✅ Cierra la pestaña solo

---

## ❓ PREGUNTAS FRECUENTES

### ¿Necesito VSCode abierto?

**NO.** Midnight funciona solo:
- Doble clic en `INICIAR_MIDNIGHT.bat`
- O `python interfaz.py`

### ¿Por qué tarda 2 minutos?

pywhatkit necesita mínimo 2 minutos. Es automático, no tienes que hacer nada.

### ¿Puedo usar otro código de país?

Sí, cambia `+57` por tu código:
- 🇨🇴 Colombia: `+57`
- 🇲🇽 México: `+52`
- 🇺🇸 USA: `+1`
- 🇪🇸 España: `+34`

### ¿Qué pasa si no tengo el número?

Midnight usa el método alternativo (WhatsApp Web manual).

---

## 🎮 COMANDOS ÚTILES

### WhatsApp
```
"envía mensaje a [contacto] diciendo [mensaje]"
"mensajes pendientes"
"enviar mensajes pendientes"
```

### Protocolos
```
"crea el protocolo iter"
"lista los protocolos"
"iter" (ejecutar protocolo)
```

### Sistema
```
"estadísticas"
"rendimiento"
"abre spotify"
"busca [tema]"
```

---

## 📊 VERIFICAR CONTACTOS

```bash
python configurar_contactos.py
```

Opción 2 → Ver todos los contactos guardados

---

## 🔧 SI ALGO FALLA

### Error: "Country Code Missing"

1. Abre `contactos.json`
2. Verifica que todos tengan `+57` al inicio
3. Formato correcto: `"+573001234567"`

### Error: "pywhatkit not found"

```bash
pip install pywhatkit
```

### Midnight no inicia

```bash
# Ver errores
python interfaz.py
```

---

## ✅ RESUMEN

1. **Iniciar Midnight:**
   ```
   INICIAR_MIDNIGHT.bat
   ```

2. **Enviar WhatsApp:**
   ```
   "envía mensaje a massiel diciendo hola"
   ```

3. **Agregar contactos:**
   ```
   python configurar_contactos.py
   ```

---

## 🎉 ¡TODO LISTO!

- ✅ Contactos corregidos con +57
- ✅ Midnight funciona sin VSCode
- ✅ WhatsApp automático sin usar teclado

**Ejecuta `INICIAR_MIDNIGHT.bat` y prueba! 🚀**
