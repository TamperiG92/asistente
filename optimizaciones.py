"""
Optimizaciones y utilidades para mejorar el rendimiento de Midnight
"""
import time
import functools
import threading
import asyncio
from typing import Optional, Dict, Any, Callable
from collections import OrderedDict

# ═══════════════════════════════════════════════════════════════════════
# CACHE LRU CON TTL (Time To Live)
# ═══════════════════════════════════════════════════════════════════════

class TTLCache:
    """Cache con límite de tamaño y tiempo de expiración"""

    def __init__(self, maxsize: int = 128, ttl: int = 300):
        """
        Args:
            maxsize: Número máximo de items en cache
            ttl: Tiempo de vida en segundos
        """
        self.cache = OrderedDict()
        self.maxsize = maxsize
        self.ttl = ttl
        self.lock = threading.Lock()

    def get(self, key: str) -> Optional[Any]:
        """Obtiene valor del cache si existe y no ha expirado"""
        with self.lock:
            if key in self.cache:
                value, timestamp = self.cache[key]
                if time.time() - timestamp < self.ttl:
                    # Mover al final (LRU)
                    self.cache.move_to_end(key)
                    return value
                else:
                    # Expirado, eliminar
                    del self.cache[key]
        return None

    def set(self, key: str, value: Any):
        """Guarda valor en cache"""
        with self.lock:
            if key in self.cache:
                del self.cache[key]
            self.cache[key] = (value, time.time())
            # Si excede maxsize, eliminar el más antiguo
            if len(self.cache) > self.maxsize:
                self.cache.popitem(last=False)

    def clear(self):
        """Limpia todo el cache"""
        with self.lock:
            self.cache.clear()

    def stats(self) -> Dict[str, int]:
        """Retorna estadísticas del cache"""
        with self.lock:
            current_time = time.time()
            valid = sum(1 for _, (_, ts) in self.cache.items()
                       if current_time - ts < self.ttl)
            return {
                "size": len(self.cache),
                "valid": valid,
                "expired": len(self.cache) - valid,
                "maxsize": self.maxsize
            }

# ═══════════════════════════════════════════════════════════════════════
# DECORADOR DE CACHE
# ═══════════════════════════════════════════════════════════════════════

def cached(ttl: int = 300, maxsize: int = 128):
    """
    Decorador para cachear resultados de funciones

    Uso:
        @cached(ttl=600)
        def busqueda_lenta(query):
            return resultado
    """
    cache = TTLCache(maxsize=maxsize, ttl=ttl)

    def decorator(func: Callable):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Crear key del cache
            key = f"{func.__name__}:{str(args)}:{str(sorted(kwargs.items()))}"

            # Intentar obtener del cache
            result = cache.get(key)
            if result is not None:
                return result

            # Ejecutar función y cachear
            result = func(*args, **kwargs)
            cache.set(key, result)
            return result

        # Agregar método para limpiar cache
        wrapper.clear_cache = cache.clear
        wrapper.cache_stats = cache.stats

        return wrapper
    return decorator

# ═══════════════════════════════════════════════════════════════════════
# DEBOUNCE (Limitar frecuencia de ejecución)
# ═══════════════════════════════════════════════════════════════════════

def debounce(wait: float):
    """
    Decorador que limita la frecuencia de llamadas a una función

    Útil para funciones que se llaman muy frecuentemente (ej. eventos de teclado)

    Args:
        wait: Tiempo mínimo en segundos entre ejecuciones
    """
    def decorator(func: Callable):
        last_call = [0.0]

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            if now - last_call[0] >= wait:
                last_call[0] = now
                return func(*args, **kwargs)

        return wrapper
    return decorator

# ═══════════════════════════════════════════════════════════════════════
# THROTTLE (Agrupar llamadas rápidas)
# ═══════════════════════════════════════════════════════════════════════

def throttle(wait: float):
    """
    Similar a debounce, pero ejecuta la primera llamada inmediatamente
    y luego espera el tiempo especificado
    """
    def decorator(func: Callable):
        last_call = [0.0]
        lock = threading.Lock()

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            with lock:
                if now - last_call[0] >= wait:
                    last_call[0] = now
                    return func(*args, **kwargs)

        return wrapper
    return decorator

# ═══════════════════════════════════════════════════════════════════════
# LAZY LOADER (Carga bajo demanda)
# ═══════════════════════════════════════════════════════════════════════

class LazyLoader:
    """
    Carga módulos solo cuando se necesitan

    Uso:
        cv2 = LazyLoader('cv2')
        # cv2 no se importa hasta que se use
        cap = cv2.VideoCapture(0)  # Aquí se importa
    """

    def __init__(self, module_name: str):
        self.module_name = module_name
        self._module = None

    def _load(self):
        if self._module is None:
            self._module = __import__(self.module_name)
        return self._module

    def __getattr__(self, name):
        return getattr(self._load(), name)

    def __dir__(self):
        return dir(self._load())

# ═══════════════════════════════════════════════════════════════════════
# POOL DE TRABAJADORES PARA TAREAS ASÍNCRONAS
# ═══════════════════════════════════════════════════════════════════════

from concurrent.futures import ThreadPoolExecutor
import queue

class WorkerPool:
    """Pool de workers para ejecutar tareas en background"""

    def __init__(self, max_workers: int = 4):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.futures = {}

    def submit(self, func: Callable, *args, **kwargs) -> int:
        """
        Envía una tarea al pool

        Returns:
            task_id: ID único de la tarea
        """
        future = self.executor.submit(func, *args, **kwargs)
        task_id = id(future)
        self.futures[task_id] = future
        return task_id

    def get_result(self, task_id: int, timeout: float = None) -> Optional[Any]:
        """Obtiene resultado de una tarea"""
        if task_id in self.futures:
            try:
                result = self.futures[task_id].result(timeout=timeout)
                del self.futures[task_id]
                return result
            except Exception as e:
                print(f"Error en task {task_id}: {e}")
                del self.futures[task_id]
        return None

    def is_done(self, task_id: int) -> bool:
        """Verifica si una tarea terminó"""
        if task_id in self.futures:
            return self.futures[task_id].done()
        return True

    def shutdown(self):
        """Cierra el pool"""
        self.executor.shutdown(wait=True)

# ═══════════════════════════════════════════════════════════════════════
# MEDIDOR DE RENDIMIENTO
# ═══════════════════════════════════════════════════════════════════════

class PerformanceMonitor:
    """Monitorea el rendimiento de funciones"""

    def __init__(self):
        self.stats = {}
        self.lock = threading.Lock()

    def measure(self, func: Callable):
        """Decorador para medir tiempo de ejecución"""
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start = time.perf_counter()
            result = func(*args, **kwargs)
            elapsed = time.perf_counter() - start

            with self.lock:
                name = func.__name__
                if name not in self.stats:
                    self.stats[name] = {
                        "calls": 0,
                        "total_time": 0.0,
                        "min_time": float('inf'),
                        "max_time": 0.0
                    }

                self.stats[name]["calls"] += 1
                self.stats[name]["total_time"] += elapsed
                self.stats[name]["min_time"] = min(self.stats[name]["min_time"], elapsed)
                self.stats[name]["max_time"] = max(self.stats[name]["max_time"], elapsed)

            return result

        return wrapper

    def report(self) -> str:
        """Genera reporte de rendimiento"""
        with self.lock:
            if not self.stats:
                return "No hay datos de rendimiento"

            lines = ["Performance Report:", "=" * 60]
            for name, data in sorted(self.stats.items()):
                avg = data["total_time"] / data["calls"]
                lines.append(
                    f"{name:30} | Calls: {data['calls']:5} | "
                    f"Avg: {avg*1000:.2f}ms | "
                    f"Min: {data['min_time']*1000:.2f}ms | "
                    f"Max: {data['max_time']*1000:.2f}ms"
                )

            return "\n".join(lines)

    def reset(self):
        """Reinicia estadísticas"""
        with self.lock:
            self.stats.clear()

# Instancia global
perf_monitor = PerformanceMonitor()

# ═══════════════════════════════════════════════════════════════════════
# EJEMPLO DE USO
# ═══════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Ejemplo 1: Cache con TTL
    @cached(ttl=5, maxsize=10)
    def busqueda_lenta(query):
        print(f"Buscando '{query}'...")
        time.sleep(2)
        return f"Resultados de {query}"

    print(busqueda_lenta("python"))  # Toma 2s
    print(busqueda_lenta("python"))  # Instantáneo (desde cache)
    time.sleep(6)
    print(busqueda_lenta("python"))  # Toma 2s (cache expirado)

    # Ejemplo 2: Debounce
    @debounce(wait=1.0)
    def on_typing(text):
        print(f"Procesando: {text}")

    for i in range(5):
        on_typing(f"texto {i}")
        time.sleep(0.3)
    # Solo procesa una vez

    # Ejemplo 3: Performance Monitor
    @perf_monitor.measure
    def tarea_pesada():
        time.sleep(0.1)
        return "done"

    for _ in range(10):
        tarea_pesada()

    print(perf_monitor.report())
