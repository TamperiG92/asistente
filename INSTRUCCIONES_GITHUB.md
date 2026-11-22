# 📤 SUBIR A GITHUB - Instrucciones

## 🎯 Repositorio Local Listo

✅ Git inicializado  
✅ Commit inicial creado (34 archivos)  
✅ .gitignore configurado (datos sensibles excluidos)

---

## 🔐 Archivos que NO se subirán

✅ **contactos.json** - Números de teléfono  
✅ **protocolos_data.json** - Protocolos personales  
✅ **memoria.json** - Memoria personal  
✅ **historial.json** - Conversaciones  
✅ **gastos.json** - Datos financieros  
✅ **cola_whatsapp.json** - Mensajes pendientes  

---

## 📝 OPCIÓN 1: Crear repo desde GitHub (MÁS FÁCIL)

### Paso 1: Crear repositorio en GitHub

1. Ve a: **https://github.com/new**

2. Llena el formulario:
   ```
   Repository name: Midnight_asistente
   Description: Asistente personal inteligente con IA local
   Visibility: 🔒 Private (IMPORTANTE)
   
   ❌ NO marques "Add a README file"
   ❌ NO marques ".gitignore"
   ❌ NO marques "Choose a license"
   ```

3. Click en **"Create repository"**

### Paso 2: Conectar y subir

GitHub te mostrará instrucciones. Usa estas en PowerShell:

```powershell
cd c:\asistente

# Conectar con GitHub (copia la URL que GitHub te dio)
git remote add origin https://github.com/TU_USUARIO/Midnight_asistente.git

# Cambiar rama a main (GitHub usa main, no master)
git branch -M main

# Subir código
git push -u origin main
```

---

## 🔧 OPCIÓN 2: Usar GitHub CLI (gh)

Si tienes GitHub CLI instalado:

```powershell
cd c:\asistente

# Crear repo privado directamente
gh repo create Midnight_asistente --private --source=. --push

# ¡Listo!
```

---

## 🔑 Autenticación

La primera vez que hagas push, GitHub te pedirá autenticación:

### Método 1: GitHub CLI (recomendado)
```powershell
gh auth login
```

### Método 2: Personal Access Token

1. Ve a: https://github.com/settings/tokens
2. "Generate new token" → "Classic"
3. Permisos: `repo` (todos)
4. Copia el token
5. Úsalo como contraseña cuando Git lo pida

---

## ✅ VERIFICAR QUE SUBIÓ

Después del push, verifica:

```powershell
# Ver remotes configurados
git remote -v

# Ver último commit
git log --oneline -1

# Ver qué archivos están trackeados
git ls-files
```

---

## 🔄 Comandos útiles para después

### Subir cambios nuevos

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

### Crear .gitignore para un archivo nuevo

Si quieres excluir un archivo nuevo:

```powershell
# Editar .gitignore
notepad .gitignore

# Agregar línea: nombre_archivo.json

# Si ya lo agregaste por error:
git rm --cached nombre_archivo.json
git commit -m "Remove sensitive file"
```

### Ver historial

```powershell
# Log completo
git log

# Log resumido
git log --oneline

# Log gráfico
git log --graph --oneline --all
```

---

## 🛡️ IMPORTANTE: Verificar antes de cada push

Siempre verifica que NO subirás datos sensibles:

```powershell
# Ver qué archivos vas a subir
git status

# Ver contenido de cambios
git diff

# Verificar que archivos sensibles están ignorados
cat .gitignore
```

**Si accidentalmente subes un archivo sensible:**

```powershell
# Quitarlo del historial (PELIGROSO - solo si es necesario)
git rm --cached archivo_sensible.json
git commit -m "Remove sensitive file"
git push --force

# Luego CAMBIA las contraseñas/números que estaban ahí
```

---

## 📊 Tu commit inicial

```
Commit: f6b211b
Mensaje: 🌙 Initial commit - Midnight v2.1
Archivos: 34
Líneas: 10,080
Branch: master (cambiar a main)
```

---

## 🎯 EJECUTAR AHORA

1. **Crear repo en GitHub:**
   - https://github.com/new
   - Nombre: `Midnight_asistente`
   - Private: ✅

2. **Conectar y subir:**
   ```powershell
   cd c:\asistente
   git remote add origin https://github.com/TU_USUARIO/Midnight_asistente.git
   git branch -M main
   git push -u origin main
   ```

3. **Verificar:**
   - Ir a tu repo en GitHub
   - Verificar que los archivos están ahí
   - Verificar que contactos.json NO está

---

**🎉 ¡Listo para subir a GitHub!**
