# 🚀 Cómo Iniciar Midnight

## 📌 MÉTODOS DISPONIBLES

### 1. ✅ **Desde el Escritorio** (MÁS FÁCIL)
- Doble clic en **Midnight.lnk** en tu escritorio
- Se abrirá automáticamente en segundo plano
- No verás ventana de consola

**Ubicación:** `C:\Users\dell\OneDrive\Escritorio\Midnight.lnk`

---

### 2. 🎯 **Desde el archivo .bat**
```
Ubicación: C:\asistente\midnight.bat
Método: Doble clic en el archivo
```

**Otros archivos .bat disponibles:**
- `INICIAR_MIDNIGHT.bat` - Inicia con consola visible
- `INICIAR_CON_OLLAMA.bat` - Inicia Ollama primero, luego Midnight
- `INICIAR_MIDNIGHT_COMPLETO.bat` - Inicia todo el sistema

---

### 3. 💻 **Desde la Terminal**

**PowerShell:**
```powershell
cd c:\asistente
python interfaz.py
```

**CMD:**
```cmd
cd c:\asistente
python interfaz.py
```

**Git Bash:**
```bash
cd /c/asistente
python interfaz.py
```

---

### 4. 🔍 **Desde el Menú Inicio de Windows** ✅ RECOMENDADO

**Método 1: Buscar** (YA CONFIGURADO)
1. Presiona `Win` (tecla de Windows)
2. Escribe "Midnight"
3. Aparecerá el acceso directo ✅
4. Enter para abrir

**Ubicación del acceso directo:**
- `C:\Users\dell\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Midnight.lnk`

**Método 2: Anclar a Inicio**
1. Busca "Midnight" con Win
2. Click derecho → "Anclar a Inicio"
3. Ahora aparecerá como mosaico en el menú de inicio

---

## 🔧 TROUBLESHOOTING

### ❌ "No abre nada" (PROBLEMA COMÚN)
**Causa 1:** Archivo de lock bloqueando el inicio

**Solución (MÁS COMÚN):**
```powershell
# Eliminar archivo de lock
Remove-Item "c:\asistente\interfaz.lock" -Force
```

Luego intenta abrir Midnight de nuevo.

**Causa 2:** Ya está abierto en segundo plano

**Solución:**
1. Busca el ícono de Midnight en la bandeja del sistema (esquina inferior derecha)
2. O verifica procesos:
   ```powershell
   Get-Process | Where-Object {$_.ProcessName -like "*python*"}
   ```
3. Si está corriendo, ciérralo primero:
   ```powershell
   Stop-Process -Name pythonw -Force
   ```

**Causa 3:** Error al iniciar (usar modo debug)

**Solución:**
```
Ejecuta: c:\asistente\midnight_debug.bat
```
Verás los errores en la consola.

---

### ❌ "Error al ejecutar"
**Verifica que todo existe:**

```powershell
# 1. Verificar Python
Test-Path "C:\Python314\pythonw.exe"

# 2. Verificar interfaz.py
Test-Path "C:\asistente\interfaz.py"

# 3. Verificar acceso directo
Test-Path "C:\Users\dell\OneDrive\Escritorio\Midnight.lnk"
```

**Si algo no existe:**
- Python: Reinstalar Python 3.14
- interfaz.py: Verificar que el proyecto está en `C:\asistente`
- Acceso directo: Volver a crearlo (ver más abajo)

---

### ❌ "Dice 'módulo no encontrado'"
**Instalar dependencias:**

```bash
cd c:\asistente
pip install -r requirements.txt
```

---

## 🛠️ RECREAR ACCESO DIRECTO

Si el acceso directo se borró o no funciona:

**PowerShell (como administrador):**
```powershell
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("C:\Users\dell\OneDrive\Escritorio\Midnight.lnk")
$Shortcut.TargetPath = "C:\asistente\midnight.bat"
$Shortcut.WorkingDirectory = "C:\asistente"
$Shortcut.Description = "Midnight - Asistente Personal Inteligente"
$Shortcut.IconLocation = "C:\Windows\System32\shell32.dll,278"
$Shortcut.Save()
Write-Output "✅ Acceso directo creado"
```

---

## 🎯 INICIAR AUTOMÁTICAMENTE CON WINDOWS

### Método 1: Inicio de Windows
1. Presiona `Win + R`
2. Escribe: `shell:startup`
3. Copia `Midnight.lnk` en esa carpeta
4. Ahora se iniciará cada vez que enciendas la PC

### Método 2: Tarea Programada
```powershell
# Crear tarea que ejecute Midnight al iniciar sesión
$action = New-ScheduledTaskAction -Execute "C:\asistente\midnight.bat"
$trigger = New-ScheduledTaskTrigger -AtLogOn
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERNAME" -LogonType Interactive
Register-ScheduledTask -TaskName "Midnight" -Action $action -Trigger $trigger -Principal $principal -Description "Iniciar Midnight al inicio"
```

---

## 📝 VERIFICAR QUE ESTÁ CORRIENDO

### Método 1: Procesos
```powershell
Get-Process | Where-Object {$_.ProcessName -eq "pythonw"}
```

Si aparece `pythonw` → Midnight está corriendo ✅

### Método 2: Ventana de Midnight
Busca una pequeña ventana flotante morada en tu pantalla

### Método 3: Bandeja del sistema
Busca un ícono en la esquina inferior derecha (puede estar oculto)

---

## 🔄 CERRAR MIDNIGHT

### Método 1: Desde la interfaz
Di "adiós" o "cierra" a Midnight

### Método 2: Desde PowerShell
```powershell
Stop-Process -Name pythonw -Force
```

### Método 3: Administrador de tareas
1. `Ctrl + Shift + Esc`
2. Buscar `pythonw.exe`
3. Finalizar tarea

---

## 💡 TIPS

### Atajo de teclado personalizado
1. Click derecho en `Midnight.lnk`
2. Propiedades
3. Campo "Tecla de método abreviado"
4. Presiona tu combinación (ej: `Ctrl + Alt + M`)
5. Aplicar → Aceptar

Ahora puedes abrir Midnight con ese atajo ✨

### Anclar a la barra de tareas
1. Click derecho en `Midnight.lnk`
2. "Anclar a la barra de tareas"
3. Ahora está siempre visible abajo

---

## 📍 UBICACIONES IMPORTANTES

```
Proyecto:              C:\asistente\
Escritorio:            C:\Users\dell\OneDrive\Escritorio\
Acceso directo (Escritorio):  
                       C:\Users\dell\OneDrive\Escritorio\Midnight.lnk
Acceso directo (Menú Inicio):  
                       C:\Users\dell\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Midnight.lnk
Python:                C:\Python314\pythonw.exe
Interfaz:              C:\asistente\interfaz.py
Inicio .bat:           C:\asistente\midnight.bat
```

---

**Última actualización:** 2026-11-26
**Estado:** ✅ Acceso directo creado y funcional
