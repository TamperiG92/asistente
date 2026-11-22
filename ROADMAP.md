# 🗺️ ROADMAP DE IMPLEMENTACIÓN - OPTIMIZACIONES MIDNIGHT

## 📊 Estado Actual

- ✅ **Fase 0 (completada):** Análisis y estrategia definida
- ✅ **Cambios aplicados:**
  - `optimizaciones.py` importado en `asistente.py` e `interfaz.py`
  - Cache aplicado a `buscar_web()`
  - Performance monitoring en `consultar_ollama()`
  - Lazy loading de `cv2`

---

## 🎯 FASE 1: Quick Wins (1-2 días) ⚡

**Objetivo:** Mejoras de rendimiento inmediatas con cambios mínimos

### Día 1 - Mañana (2-3 horas)

#### 1.1 Aplicar cache a más funciones
```python
# En asistente.py
@cached(ttl=300)
def fetch_url_content(url, max_chars=3000):
    # Evita re-descargar páginas ya visitadas

@cached(ttl=1800)
def cargar_memorias():
    # Cache de archivo de memoria (evita I/O)

@cached(ttl=600)
def buscar_y_resumir(query, max_urls=2):
    # Cache de búsquedas web profundas
```

**Beneficio esperado:** 60% menos latencia en búsquedas repetidas

#### 1.2 Lazy loading de módulos pesados adicionales
```python
# En asistente.py e interfaz.py
yt_dlp = LazyLoader('yt_dlp')      # ~50MB, 2s de carga
pyautogui = LazyLoader('pyautogui') # ~20MB, 0.5s
```

**Beneficio esperado:** Inicio 30% más rápido (3-5s → 2-3s)

### Día 1 - Tarde (2-3 horas)

#### 1.3 Debounce para input de usuario
```python
# En interfaz.py
@debounce(wait=0.3)
def procesar_texto_input(self):
    """Espera 300ms después de que el usuario pare de escribir"""
    # Evita procesar mientras está escribiendo
```

**Beneficio esperado:** Menos procesamiento innecesario, UI más fluida

#### 1.4 Throttle para animaciones
```python
# En interfaz.py
@throttle(wait=0.033)  # Max 30 FPS
def actualizar_orbe(self):
    """Limita redibujado del canvas a 30 FPS"""
```

**Beneficio esperado:** CPU en animación: 15-25% → 10-15%

### Día 2 - Mañana (2 horas)

#### 1.5 Performance monitoring en funciones críticas
```python
# En asistente.py
@perf_monitor.measure
def ejecutar_accion(texto):
    # Medir qué acciones son más lentas

@perf_monitor.measure
def hablar(texto, idioma="es"):
    # Medir rendimiento de TTS
```

**Beneficio:** Datos para optimizaciones futuras

#### 1.6 Comando para ver estadísticas
```python
# En interfaz.py - agregar comando
if "estadísticas" in texto_lower or "rendimiento" in texto_lower:
    return perf_monitor.report()
```

**Beneficio:** Visibilidad de rendimiento

---

## 🏗️ FASE 2: Refactorización Modular (3-4 días)

**Objetivo:** Código mantenible y escalable

### Día 3 - Estructura de carpetas

#### 2.1 Crear estructura modular
```
asistente/
├── acciones/
│   ├── __init__.py
│   ├── base.py          ← Clase base GestorAcciones
│   ├── aplicaciones.py  ← Abrir/cerrar apps
│   ├── multimedia.py    ← Control música/video
│   ├── sistema.py       ← Brillo, volumen, etc.
│   ├── web.py           ← Búsquedas y navegación
│   └── memoria.py       ← Recordar/olvidar
├── integraciones/
│   ├── __init__.py
│   ├── ollama.py        ← Cliente Ollama separado
│   └── speech.py        ← TTS/STT separado
└── persistencia/
    ├── __init__.py
    ├── memoria.py       ← Sistema de memoria
    └── historial.py     ← Gestión de historial
```

**Tiempo estimado:** 2 horas

### Día 4 - Crear módulos base

#### 2.2 Implementar acciones/base.py
```python
from abc import ABC, abstractmethod
from typing import Optional

class GestorAcciones(ABC):
    @abstractmethod
    def procesar(self, texto: str) -> Optional[str]:
        pass
```

#### 2.3 Implementar acciones/aplicaciones.py
- Extraer código de abrir/cerrar apps de `ejecutar_accion()`
- ~300 líneas → archivo separado

#### 2.4 Implementar acciones/multimedia.py
- Extraer control de música, volumen, brillo
- ~300 líneas → archivo separado

**Tiempo estimado:** 4-5 horas

### Día 5 - Completar módulos

#### 2.5 Implementar módulos restantes
- `acciones/sistema.py`
- `acciones/web.py`
- `acciones/memoria.py`

#### 2.6 Refactorizar `ejecutar_accion()` en interfaz.py
```python
def ejecutar_accion(self, texto: str):
    """Ahora solo 10 líneas"""
    for gestor in self.gestores:
        resultado = gestor.procesar(texto)
        if resultado:
            return resultado
    return None
```

**Tiempo estimado:** 5-6 horas

### Día 6 - Testing y pulido

#### 2.7 Verificar que todo funciona
- Probar cada gestor individualmente
- Probar comandos complejos
- Verificar que no se rompió nada

#### 2.8 Documentar nuevos módulos
- Docstrings en cada clase
- Ejemplos de uso

**Tiempo estimado:** 3-4 horas

---

## ⚡ FASE 3: Optimizaciones Avanzadas (2-3 días)

**Objetivo:** Performance óptimo

### Día 7 - WorkerPool

#### 3.1 Implementar pool de workers para búsquedas
```python
# En asistente.py
from optimizaciones import WorkerPool

self.pool = WorkerPool(max_workers=4)

def buscar_async(self, query):
    task_id = self.pool.submit(buscar_y_resumir, query)
    return task_id
```

#### 3.2 Búsquedas no bloqueantes en UI
```python
# En interfaz.py
task_id = self.buscar_async(query)
# UI no se bloquea
# Mostrar "Buscando..." mientras espera
```

**Beneficio:** UI 100% responsive durante búsquedas

### Día 8 - Optimización de animación

#### 3.3 Reescribir animación del orbe
- Usar `canvas.coords()` en vez de delete/create
- Implementar double buffering
- Reducir redibujados innecesarios

**Beneficio:** CPU animación: 10-15% → 5-10%

### Día 9 - Cache inteligente de Ollama

#### 3.4 Sistema de cache contextual
```python
# Solo cachea respuestas cortas y factuales
def deberia_cachear(respuesta):
    return len(respuesta) < 200 and not tiene_contexto_temporal(respuesta)
```

---

## 🎨 FASE 4: Mejoras Visuales (2 días)

**Objetivo:** Interfaz más atractiva y usable

### Día 10 - UX improvements

#### 4.1 Keyboard shortcuts
- Ctrl+L: Limpiar chat
- Ctrl+M: Ver memoria
- Ctrl+H: Ver historial
- Escape: Cancelar operación

#### 4.2 Tooltips y mejoras visuales
- Tooltip en botones
- Indicador visual de "pensando"
- Resaltado de código en respuestas

### Día 11 - Configuración

#### 4.3 Sistema de configuración
```json
// config.json
{
  "tema": {
    "orbe_color": "#BB00FF",
    "velocidad_animacion": 1.0
  },
  "comportamiento": {
    "cache_ttl": 600,
    "max_workers": 4
  }
}
```

---

## 📋 CHECKLIST DE IMPLEMENTACIÓN

### Fase 1: Quick Wins ⚡
- [x] Importar `optimizaciones.py`
- [x] Cache en `buscar_web()`
- [x] Lazy load de `cv2`
- [ ] Cache en `fetch_url_content()`
- [ ] Cache en `cargar_memorias()`
- [ ] Lazy load de `yt_dlp` y `pyautogui`
- [ ] Debounce en input de usuario
- [ ] Throttle en animación del orbe
- [ ] Performance monitoring en funciones críticas
- [ ] Comando para ver estadísticas

### Fase 2: Refactorización 🏗️
- [ ] Crear estructura de carpetas
- [ ] Implementar `acciones/base.py`
- [ ] Implementar `acciones/aplicaciones.py`
- [ ] Implementar `acciones/multimedia.py`
- [ ] Implementar `acciones/sistema.py`
- [ ] Implementar `acciones/web.py`
- [ ] Implementar `acciones/memoria.py`
- [ ] Refactorizar `ejecutar_accion()` a 10 líneas
- [ ] Testing completo
- [ ] Documentación

### Fase 3: Avanzadas ⚡
- [ ] Implementar WorkerPool
- [ ] Búsquedas no bloqueantes
- [ ] Optimizar animación del orbe
- [ ] Cache inteligente de Ollama

### Fase 4: Visual 🎨
- [ ] Keyboard shortcuts
- [ ] Tooltips y UX
- [ ] Sistema de configuración

---

## 📊 KPIs - Métricas de Éxito

| Fase | KPI | Meta |
|------|-----|------|
| Fase 1 | Tiempo de inicio | < 3s |
| Fase 1 | CPU en idle | < 5% |
| Fase 1 | Búsqueda repetida | < 50ms |
| Fase 2 | Líneas en `ejecutar_accion()` | < 20 |
| Fase 2 | Archivos modulares | ≥ 5 |
| Fase 3 | UI responsive durante búsqueda | 100% |
| Fase 3 | CPU en animación | < 10% |
| Fase 4 | Shortcuts implementados | ≥ 4 |

---

## 🎯 PRIORIZACIÓN

### Crítico (hacer primero):
1. ✅ Cache de búsquedas web (ya hecho)
2. Lazy loading adicional
3. Debounce de input

### Importante (hacer pronto):
4. Refactorización modular
5. WorkerPool para búsquedas
6. Optimización de animación

### Nice to have (si hay tiempo):
7. Keyboard shortcuts
8. Sistema de configuración
9. Mejoras visuales avanzadas

---

## 📅 TIMELINE RESUMIDO

```
Semana 1 (5 días)
├── Día 1-2: Fase 1 (Quick Wins)         ✅ 60% ya hecho
├── Día 3-6: Fase 2 (Refactorización)    🔜 Siguiente paso
└── Día 7-9: Fase 3 (Avanzadas)          ⏳ Después

Semana 2 (opcional)
└── Día 10-11: Fase 4 (Visual)           🎨 Mejoras UX
```

---

## 🚀 CÓMO EMPEZAR AHORA MISMO

### Paso 1: Terminar Fase 1 (1-2 horas)
```bash
# Editar asistente.py
# Añadir @cached a fetch_url_content, cargar_memorias
# Añadir lazy loading de yt_dlp
```

### Paso 2: Crear estructura (30 min)
```bash
mkdir acciones integraciones persistencia
# Crear archivos __init__.py
```

### Paso 3: Primer gestor (2 horas)
```bash
# Implementar acciones/aplicaciones.py
# Mover código de apps de ejecutar_accion()
```

---

## 📚 RECURSOS

- 📄 `ESTRATEGIA_OPTIMIZACION.md` - Guía completa
- 📄 `ejemplo_refactorizacion.py` - Código antes/después
- 📄 `RESUMEN_VISUAL.txt` - Referencia rápida
- 📄 `optimizaciones.py` - Tools genéricos

---

**🎯 PRÓXIMO PASO INMEDIATO:**

Terminar Fase 1 → Aplicar cache y lazy loading a las funciones restantes.

**Tiempo estimado:** 1-2 horas  
**Impacto:** Alto (mejora visible inmediata)

---

*Fecha de creación: 2026-11-21*  
*Última actualización: 2026-11-21*  
*Estado: En progreso - Fase 1 al 60%*
