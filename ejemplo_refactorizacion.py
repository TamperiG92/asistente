"""
EJEMPLO: Cómo refactorizar ejecutar_accion()

ANTES: 1600 líneas en una función
DESPUÉS: Código modular y mantenible
"""

# ══════════════════════════════════════════════════════════════════
# ❌ ANTES - TODO EN UNA FUNCIÓN (interfaz.py actual)
# ══════════════════════════════════════════════════════════════════

def ejecutar_accion_OLD(texto):
    """1600 líneas de código inmanejable"""
    texto_lower = texto.lower()

    # Bloque 1: WhatsApp (100 líneas)
    if "mensaje" in texto_lower and any(p in texto_lower for p in ["envia", "envía", "manda"]):
        # 50 líneas de código para WhatsApp...
        pass
    elif any(p in texto_lower for p in ["quien me escribio", "quién me escribió"]):
        # Más código WhatsApp...
        pass

    # Bloque 2: Aplicaciones (300 líneas)
    abre = any(p in texto_lower for p in ["abre", "abrir"])
    if abre and any(p in texto_lower for p in ["spotify"]):
        # código...
        pass
    if abre and any(p in texto_lower for p in ["chrome"]):
        # código...
        pass
    # ... 20 aplicaciones más

    # Bloque 3: Cerrar apps (200 líneas)
    elif any(p in texto_lower for p in ["cierra spotify"]):
        # código...
        pass
    # ... 20 más

    # Bloque 4: Multimedia (300 líneas)
    elif any(p in texto_lower for p in ["pausa", "pausar"]):
        # código...
        pass
    # ... muchos más

    # Bloque 5: Sistema (200 líneas)
    # Bloque 6: Búsqueda (300 líneas)
    # Bloque 7: Memoria (200 líneas)
    # ... etc (total: 1600 líneas)


# ══════════════════════════════════════════════════════════════════
# ✅ DESPUÉS - CÓDIGO MODULAR
# ══════════════════════════════════════════════════════════════════

# ────────────────────────────────────────────────────────────────
# Archivo: acciones/base.py
# ────────────────────────────────────────────────────────────────
from abc import ABC, abstractmethod
from typing import Optional

class GestorAcciones(ABC):
    """Clase base para todos los gestores de acciones"""

    @abstractmethod
    def procesar(self, texto: str) -> Optional[str]:
        """
        Procesa un comando de texto.

        Returns:
            str si el comando fue procesado
            None si no es responsabilidad de este gestor
        """
        pass


# ────────────────────────────────────────────────────────────────
# Archivo: acciones/aplicaciones.py
# ────────────────────────────────────────────────────────────────
import subprocess
import os
from .base import GestorAcciones

class GestorAplicaciones(GestorAcciones):
    """Maneja abrir y cerrar aplicaciones"""

    APPS = {
        "spotify": {
            "abrir": lambda: os.startfile(os.path.join(os.environ["APPDATA"], "Spotify", "Spotify.exe")),
            "cerrar": "Spotify.exe"
        },
        "chrome": {
            "abrir": lambda: subprocess.Popen(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
            "cerrar": "chrome.exe"
        },
        "word": {
            "abrir": lambda: subprocess.Popen(r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE"),
            "cerrar": "WINWORD.EXE"
        },
        # Añadir más apps fácilmente
    }

    def procesar(self, texto: str) -> Optional[str]:
        texto_lower = texto.lower()

        # Detectar si quiere abrir
        if any(p in texto_lower for p in ["abre", "abrir", "abriendo"]):
            return self._abrir_app(texto_lower)

        # Detectar si quiere cerrar
        if any(p in texto_lower for p in ["cierra", "cerrar"]):
            return self._cerrar_app(texto_lower)

        return None  # No es mi responsabilidad

    def _abrir_app(self, texto: str) -> Optional[str]:
        """Abre una aplicación"""
        for nombre, config in self.APPS.items():
            if nombre in texto:
                try:
                    config["abrir"]()
                    return f"{nombre.title()} abierto."
                except Exception as e:
                    return f"Error al abrir {nombre}: {e}"
        return None

    def _cerrar_app(self, texto: str) -> Optional[str]:
        """Cierra una aplicación"""
        import psutil
        for nombre, config in self.APPS.items():
            if nombre in texto:
                proceso = config["cerrar"]
                for proc in psutil.process_iter(['name', 'pid']):
                    try:
                        if proceso.lower() in proc.info['name'].lower():
                            proc.kill()
                            return f"{nombre.title()} cerrado."
                    except:
                        pass
                return f"{nombre.title()} no estaba abierto."
        return None


# ────────────────────────────────────────────────────────────────
# Archivo: acciones/multimedia.py
# ────────────────────────────────────────────────────────────────
import keyboard
from .base import GestorAcciones

class GestorMultimedia(GestorAcciones):
    """Maneja control de música, videos y volumen"""

    COMANDOS = {
        ("pausa", "pausar"): ("play/pause media", "Pausado."),
        ("continua", "play"): ("play/pause media", "Reproduciendo."),
        ("siguiente", "siguiente cancion"): ("next track", "Siguiente canción."),
        ("anterior", "cancion anterior"): ("previous track", "Canción anterior."),
        ("silencio", "mutear"): ("volume mute", "Silenciado."),
    }

    def procesar(self, texto: str) -> Optional[str]:
        texto_lower = texto.lower()

        # Buscar comando directo
        for palabras_clave, (tecla, respuesta) in self.COMANDOS.items():
            if any(p in texto_lower for p in palabras_clave):
                keyboard.send(tecla)
                return respuesta

        # Volumen
        if any(p in texto_lower for p in ["sube el volumen", "subir volumen"]):
            for _ in range(5):
                keyboard.send("volume up")
            return "Volumen subido."

        if any(p in texto_lower for p in ["baja el volumen", "bajar volumen"]):
            for _ in range(5):
                keyboard.send("volume down")
            return "Volumen bajado."

        return None


# ────────────────────────────────────────────────────────────────
# Archivo: acciones/sistema.py
# ────────────────────────────────────────────────────────────────
import subprocess
from .base import GestorAcciones

class GestorSistema(GestorAcciones):
    """Maneja configuraciones del sistema (brillo, etc.)"""

    def procesar(self, texto: str) -> Optional[str]:
        texto_lower = texto.lower()

        # Brillo
        if any(p in texto_lower for p in ["sube el brillo", "subir brillo"]):
            self._cambiar_brillo(100)
            return "Brillo al máximo."

        if any(p in texto_lower for p in ["baja el brillo", "bajar brillo"]):
            self._cambiar_brillo(30)
            return "Brillo reducido."

        if any(p in texto_lower for p in ["brillo medio", "brillo normal"]):
            self._cambiar_brillo(50)
            return "Brillo al 50%."

        return None

    @staticmethod
    def _cambiar_brillo(nivel: int):
        """Cambia el brillo de la pantalla"""
        cmd = f'powershell -Command "(Get-WmiObject -Namespace root\\WMI -Class WmiMonitorBrightnessMethods)[0].WmiSetBrightness(1,{nivel})"'
        subprocess.run(cmd, shell=True)


# ────────────────────────────────────────────────────────────────
# Archivo: acciones/web.py
# ────────────────────────────────────────────────────────────────
import webbrowser
from .base import GestorAcciones

class GestorWeb(GestorAcciones):
    """Maneja búsquedas y navegación web"""

    SITIOS = {
        "youtube": "https://www.youtube.com",
        "google": "https://www.google.com",
        "instagram": "https://www.instagram.com",
        "discord": "https://discord.com/app",
        "whatsapp": "https://web.whatsapp.com",
        "gemini": "https://gemini.google.com",
        "claude": "https://claude.ai",
    }

    def procesar(self, texto: str) -> Optional[str]:
        texto_lower = texto.lower()

        # Abrir sitios web
        if any(p in texto_lower for p in ["abre", "abrir"]):
            for nombre, url in self.SITIOS.items():
                if nombre in texto_lower:
                    webbrowser.open(url)
                    return f"{nombre.title()} abierto."

        # Búsqueda en Google
        if any(p in texto_lower for p in ["busca en google", "buscar en google"]):
            query = self._extraer_query(texto_lower, ["busca en google", "buscar en google"])
            webbrowser.open(f"https://www.google.com/search?q={query}")
            return f"Buscando {query} en Google."

        return None

    @staticmethod
    def _extraer_query(texto: str, palabras_clave: list) -> str:
        """Extrae el query de búsqueda"""
        for palabra in palabras_clave:
            texto = texto.replace(palabra, "")
        return texto.strip()


# ────────────────────────────────────────────────────────────────
# Archivo: acciones/memoria.py
# ────────────────────────────────────────────────────────────────
import re
from .base import GestorAcciones
from persistencia.memoria import guardar_memoria, recuperar_memoria

class GestorMemoria(GestorAcciones):
    """Maneja comandos de memoria persistente"""

    def procesar(self, texto: str) -> Optional[str]:
        texto_lower = texto.lower()

        # Recordar
        mem_recuerda = re.search(r'recuerda\s+que\s+(.+)', texto_lower)
        if mem_recuerda:
            return self._guardar_memoria(mem_recuerda.group(1).strip())

        # Consultar
        if any(p in texto_lower for p in ["qué recuerdas sobre", "qué sabes de"]):
            return self._consultar_memoria(texto_lower)

        # Olvidar
        if any(p in texto_lower for p in ["olvida", "borra"]):
            return self._olvidar_memoria(texto_lower)

        return None

    def _guardar_memoria(self, frase: str) -> str:
        """Guarda un recuerdo"""
        if ":" in frase:
            clave, valor = frase.split(":", 1)
        elif " es " in frase:
            clave, valor = frase.split(" es ", 1)
        else:
            clave = valor = frase

        guardar_memoria(clave.strip(), valor.strip())
        return f"Ok, recuerdo que {clave}: {valor}."

    # ... más métodos


# ══════════════════════════════════════════════════════════════════
# Archivo: interfaz.py (SIMPLIFICADO)
# ══════════════════════════════════════════════════════════════════

from acciones.aplicaciones import GestorAplicaciones
from acciones.multimedia import GestorMultimedia
from acciones.sistema import GestorSistema
from acciones.web import GestorWeb
from acciones.memoria import GestorMemoria

class MidnightUI:
    def __init__(self):
        # Inicializar gestores
        self.gestores = [
            GestorAplicaciones(),
            GestorMultimedia(),
            GestorSistema(),
            GestorWeb(),
            GestorMemoria(),
        ]

    def ejecutar_accion(self, texto: str) -> Optional[str]:
        """
        Ahora solo 10 líneas en lugar de 1600 ✅

        Delega a gestores especializados en cadena.
        El primero que pueda procesar el comando, lo hace.
        """
        # Intentar con cada gestor
        for gestor in self.gestores:
            resultado = gestor.procesar(texto)
            if resultado is not None:
                return resultado

        # Si nadie procesó el comando
        return None


# ══════════════════════════════════════════════════════════════════
# COMPARACIÓN FINAL
# ══════════════════════════════════════════════════════════════════

print("""
╔════════════════════════════════════════════════════════════════╗
║                     COMPARACIÓN                                ║
╠════════════════════════════════════════════════════════════════╣
║                                                                ║
║  ANTES:                                                        ║
║  ❌ 1 archivo con 1600 líneas                                 ║
║  ❌ Función imposible de mantener                             ║
║  ❌ Bugs difíciles de encontrar                               ║
║  ❌ No se puede testear                                       ║
║  ❌ Añadir nueva acción = buscar dónde en 1600 líneas        ║
║                                                                ║
║  DESPUÉS:                                                      ║
║  ✅ 6 archivos especializados                                 ║
║  ✅ Función principal: 10 líneas                              ║
║  ✅ Cada gestor: 50-100 líneas                                ║
║  ✅ Fácil de testear                                          ║
║  ✅ Añadir nueva acción = crear nuevo gestor                  ║
║  ✅ Bugs aislados por categoría                               ║
║                                                                ║
╠════════════════════════════════════════════════════════════════╣
║  BENEFICIOS:                                                   ║
║  🚀 Código 10x más mantenible                                 ║
║  🧪 Testeable por módulos                                     ║
║  🔧 Extensible (añadir gestores fácilmente)                   ║
║  📚 Documentable y comprensible                               ║
║  👥 Colaboración más fácil                                    ║
╚════════════════════════════════════════════════════════════════╝
""")

# ══════════════════════════════════════════════════════════════════
# EJEMPLO DE USO
# ══════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    ui = MidnightUI()

    # Probar comandos
    comandos_test = [
        "abre spotify",
        "pausa la música",
        "sube el brillo",
        "abre youtube",
        "recuerda que mi color favorito es azul",
    ]

    for cmd in comandos_test:
        resultado = ui.ejecutar_accion(cmd)
        print(f"Comando: {cmd}")
        print(f"Resultado: {resultado}\n")
