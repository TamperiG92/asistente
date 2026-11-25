# 🌙 PANEL DE PROTOCOLOS - Midnight v2.1.3

## 🔐 ACCESO AL PANEL

### Primera vez
1. En Midnight, escribe cualquier código corto (1-12 caracteres, sin espacios)
2. Se abrirá la ventana de acceso al panel
3. **Código por defecto:** `midnight`
4. Escribe `midnight` y presiona Enter

### Después de la primera vez
- Escribe tu código secreto en Midnight para abrir el panel
- Si no lo cambiaste, el código sigue siendo `midnight`

---

## ⚙️ CAMBIAR CÓDIGO DE ACCESO

1. Abre el panel con tu código actual
2. Haz clic en **⚙️ Config**
3. Selecciona **Cambiar código**
4. Ingresa tu código actual
5. Escribe el nuevo código (4-8 caracteres)
6. ¡Listo! Ahora usa el nuevo código

**IMPORTANTE:** 
- El código está cifrado con SHA-256
- Guardado en `.panel_config.json` (NO se sube a GitHub)
- Si lo olvidas, deberás borrar `.panel_config.json` para restablecerlo

---

## 📋 FUNCIONES DEL PANEL

### ✅ Crear protocolo
1. Haz clic en **➕ Nuevo**
2. Llena los campos:
   - **Nombre:** Palabra clave para activar el protocolo
   - **Descripción:** Qué hace el protocolo
   - **Tipo:** Tipo de acción (mensaje_whatsapp, abrir_app, buscar, personalizado)
   - **Parámetros:** Configuración en formato JSON
   - **Oculto:** Si se marca, no aparece en "lista protocolos"
3. Haz clic en **💾 Guardar**

**Ejemplo de parámetros para mensaje de WhatsApp:**
```json
{
  "accion": "mensaje_whatsapp",
  "contacto": "Nombre del contacto",
  "mensaje": "Texto del mensaje"
}
```

---

### 👁️ Ver/Editar protocolo
1. Selecciona un protocolo de la lista
2. Haz clic en **👁️ Ver/Editar**
3. Modifica los campos que necesites
4. Haz clic en **💾 Guardar**

---

### 🔄 Cambiar visibilidad
1. Selecciona un protocolo
2. Haz clic en **🔄 Visible/Oculto**
3. El estado cambiará automáticamente

**Visible:** Aparece cuando dices "lista protocolos"
**Oculto:** Funciona pero NO aparece en la lista

---

### 🗑️ Eliminar protocolo
1. Selecciona un protocolo
2. Haz clic en **🗑️ Eliminar**
3. Confirma la eliminación

---

### 📤 Exportar protocolos
1. Haz clic en **📤 Exportar**
2. Elige formato:
   - **JSON:** Archivo de datos `.json`
   - **Python:** Código Python `.py`
3. Guarda el archivo donde quieras

---

### 📥 Importar protocolos
1. Haz clic en **📥 Importar**
2. Selecciona un archivo:
   - Archivo JSON exportado
   - Código Python con protocolos
3. Los protocolos se agregarán automáticamente

---

## 🎯 PROTOCOLOS OCULTOS

Los protocolos marcados como "ocultos":
- ✅ Siguen funcionando al decir su nombre
- ✅ Están guardados en `protocolos_data.json`
- ❌ NO aparecen cuando dices "lista protocolos"
- ❌ NO aparecen en el mensaje de bienvenida

**Uso:** Para protocolos secretos o de emergencia que no quieres mostrar.

---

## 🔒 SEGURIDAD

### ¿Qué se protege?
- Código de acceso cifrado con SHA-256
- Archivo `.panel_config.json` en `.gitignore`
- Protocolos guardados en `protocolos_data.json` (también ignorado)

### ¿Qué NO se sube a GitHub?
- `.panel_config.json` (tu código)
- `protocolos_data.json` (tus protocolos)
- `whatsapp_session/` (sesión de WhatsApp)
- `contactos.json`, `memoria.json`, etc.

---

## 💡 CONSEJOS

1. **Código corto:** Usa algo fácil de escribir pero difícil de adivinar
2. **Protocolos secretos:** Marca como "oculto" los protocolos de emergencia
3. **Backups:** Exporta tus protocolos cada cierto tiempo
4. **Parámetros JSON:** Valida el JSON antes de guardar (el panel te avisará si está mal)
5. **Nombres únicos:** Evita nombres de protocolos que se parezcan demasiado

---

## 🐛 PROBLEMAS COMUNES

### "No abre el panel"
- Verifica que el código tenga 1-12 caracteres sin espacios
- Prueba con `midnight` si es la primera vez

### "Código incorrecto"
- Si olvidaste el código, borra `.panel_config.json`
- El código volverá a ser `midnight`

### "Protocolo no aparece en la lista"
- Verifica que esté marcado como "Visible"
- Cierra y vuelve a abrir el panel
- Revisa que se guardó correctamente

### "Error al guardar protocolo"
- Verifica que los parámetros sean JSON válido
- Usa comillas dobles `"`, no simples `'`
- Cierra correctamente llaves `{}` y corchetes `[]`

---

## 📊 ESTRUCTURA DEL PANEL

```
┌─────────────────────────────────────────────┐
│          🌙 PANEL DE PROTOCOLOS             │
├─────────────────────────────────────────────┤
│                                             │
│  📋 Protocolos:                             │
│  ┌─────────────────────────────────────┐   │
│  │ Nombre │ Descripción │ Tipo │ Visible│   │
│  ├─────────────────────────────────────┤   │
│  │ iter   │ ...         │ ...  │ Sí    │   │
│  │ itern  │ ...         │ ...  │ Sí    │   │
│  └─────────────────────────────────────┘   │
│                                             │
│  [➕ Nuevo] [👁️ Ver] [🔄 Visible] [🗑️ Elim] │
│  [📤 Export] [📥 Import] [⚙️ Config]        │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 🎉 ¡LISTO!

Ahora puedes gestionar tus protocolos de forma segura y organizada.

**Recuerda:** El panel es SECRETO. Midnight no lo menciona en ayuda ni en ningún comando.
