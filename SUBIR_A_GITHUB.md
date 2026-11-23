# 🚀 SUBIR MIDNIGHT A GITHUB - GUÍA RÁPIDA

## ✅ VERIFICACIÓN PREVIA

**Estado actual:**
- ✅ `.gitignore` configurado correctamente
- ✅ `protocolos_data.json` NO se subirá (protegido)
- ✅ `contactos.json` NO se subirá (protegido)
- ✅ Archivos sensibles protegidos: 6 archivos
- ✅ Archivos a subir: 25 archivos (código + docs)
- ✅ Repositorio limpio y listo

**Archivos protegidos (NO se suben):**
```
❌ contactos.json
❌ protocolos_data.json
❌ memoria.json
❌ historial.json
❌ gastos.json
❌ cola_whatsapp.json
```

---

## 🎯 OPCIÓN 1: USAR GITHUB CLI (MÁS RÁPIDO)

Si tienes `gh` instalado:

```powershell
# 1. Verificar que estás autenticado
gh auth status

# 2. Crear repo privado y subir todo en un comando
gh repo create Midnight_asistente --private --source=. --push

# 3. ¡Listo! 🎉
```

**Si no tienes `gh` instalado:**
```powershell
# Instalar GitHub CLI
winget install --id GitHub.cli
```

---

## 🎯 OPCIÓN 2: CREAR MANUALMENTE (PASO A PASO)

### Paso 1: Crear repositorio en GitHub

1. **Ir a GitHub:**
   - Abre: https://github.com/new

2. **Llenar el formulario:**
   ```
   Repository name:        Midnight_asistente
   Description:            Asistente personal inteligente con IA local
   
   Visibility:             🔒 Private (IMPORTANTE)
   
   ❌ NO marcar "Add a README file"
   ❌ NO marcar ".gitignore"
   ❌ NO marcar "Choose a license"
   ```

3. **Click en "Create repository"**

---

### Paso 2: Conectar tu repositorio local con GitHub

GitHub te mostrará instrucciones. **Usa estos comandos en PowerShell:**

```powershell
cd c:\asistente

# Conectar con GitHub (copia la URL de tu repo)
git remote add origin https://github.com/TU_USUARIO/Midnight_asistente.git

# Cambiar rama a main (GitHub usa main, no master)
git branch -M main

# Subir código
git push -u origin main
```

**IMPORTANTE:** Reemplaza `TU_USUARIO` con tu usuario de GitHub.

---

### Paso 3: Autenticación (primera vez)

Cuando hagas `git push`, GitHub te pedirá autenticación:

**Opción A: GitHub CLI (recomendado)**
```powershell
gh auth login
```

**Opción B: Personal Access Token**
1. Ve a: https://github.com/settings/tokens
2. Click "Generate new token" → "Classic"
3. Permisos: marca `repo` (todos)
4. Copia el token
5. Úsalo como contraseña cuando Git lo pida

---

## ✅ VERIFICAR QUE SUBIÓ CORRECTAMENTE

```powershell
# 1. Ver remotes configurados
git remote -v

# 2. Ver último commit
git log --oneline -1

# 3. Ver estado
git status
```

**En GitHub:**
1. Ve a: https://github.com/TU_USUARIO/Midnight_asistente
2. Verifica que están los 25 archivos
3. **IMPORTANTE:** Verifica que NO están:
   - ❌ contactos.json
   - ❌ protocolos_data.json
   - ❌ memoria.json
   - ❌ historial.json

---

## 🔐 SEGURIDAD - MUY IMPORTANTE

### ✅ Archivos que SÍ se suben (25 archivos):

```
✅ asistente.py
✅ interfaz.py
✅ config.py
✅ optimizaciones.py
✅ protocolos.py
✅ test_basico.py
✅ demo_protocolos.py
✅ ejemplo_refactorizacion.py
✅ configurar_contactos.py
✅ whatsapp_automatico.py
✅ test_optimizaciones.py
✅ INICIAR_*.bat (6 scripts)
✅ README.md
✅ CHANGELOG.md
✅ requirements.txt
✅ INSTRUCCIONES_GITHUB.md
✅ RESUMEN_VISUAL.txt
✅ RESUMEN_MEJORAS_NOV22.md
✅ LIMPIEZA_ARCHIVOS.txt
✅ LIMPIAR_REPO.bat
✅ .gitignore
```

### ❌ Archivos que NO se suben (protegidos):

```
❌ contactos.json          - Números de teléfono
❌ protocolos_data.json    - Protocolos personales
❌ memoria.json            - Memoria personal
❌ historial.json          - Conversaciones
❌ gastos.json             - Datos financieros
❌ cola_whatsapp.json      - Mensajes pendientes
```

---

## 🚨 SI ALGO SALE MAL

### Problema: "Ya existe un remote origin"

```powershell
# Ver qué remote existe
git remote -v

# Eliminar y recrear
git remote remove origin
git remote add origin https://github.com/TU_USUARIO/Midnight_asistente.git
```

### Problema: "Authentication failed"

```powershell
# Usar GitHub CLI
gh auth login

# O configurar credential helper
git config --global credential.helper wincred
```

### Problema: "Accidentalmente subí un archivo sensible"

```powershell
# 1. Quitarlo del historial
git rm --cached archivo_sensible.json
git commit -m "Remove sensitive file"

# 2. Forzar push
git push --force

# 3. CAMBIAR las contraseñas/números que estaban ahí
```

---

## 🔄 COMANDOS ÚTILES DESPUÉS DE SUBIR

### Subir cambios nuevos:

```powershell
cd c:\asistente

# Ver cambios
git status

# Agregar cambios
git add .

# Commit
git commit -m "Descripción del cambio"

# Subir
git push
```

### Ver historial:

```powershell
# Log completo
git log

# Log resumido
git log --oneline

# Log gráfico
git log --graph --oneline --all
```

### Clonar en otra máquina:

```powershell
# Clonar repo
git clone https://github.com/TU_USUARIO/Midnight_asistente.git

# Entrar
cd Midnight_asistente

# Crear archivos sensibles manualmente
# (contactos.json, protocolos_data.json, etc.)
```

---

## 📊 TU COMMIT ACTUAL

```
Commit: 75b840f
Branch: master (cambiar a main)
Archivos: 25 archivos
Tamaño: ~748K
```

---

## 🎯 RESUMEN DE PASOS

**Ruta rápida (con gh):**
```powershell
gh repo create Midnight_asistente --private --source=. --push
```

**Ruta manual:**
```powershell
# 1. Crear repo en https://github.com/new
# 2. Conectar
git remote add origin https://github.com/TU_USUARIO/Midnight_asistente.git
git branch -M main
git push -u origin main
```

**Verificar:**
```powershell
# En terminal
git remote -v

# En navegador
https://github.com/TU_USUARIO/Midnight_asistente
```

---

**🎉 ¡Listo para subir a GitHub!**

**Cualquier problema:**
- Lee la sección "🚨 SI ALGO SALE MAL"
- Verifica que .gitignore está correcto
- Asegúrate de que el repo es PRIVADO

**Después de subir:**
- ✅ Verifica que protocolos_data.json NO está en GitHub
- ✅ Verifica que contactos.json NO está en GitHub
- ✅ Verifica que el repo es PRIVADO (🔒)
