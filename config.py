"""
Configuración centralizada de Midnight
Mejora la mantenibilidad y permite personalización fácil
"""
import os
import json
from pathlib import Path

# ═══════════════════════════════════════════════════════════════════════
# RUTAS
# ═══════════════════════════════════════════════════════════════════════

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

HISTORIAL_PATH = DATA_DIR / "historial.json"
MEMORIA_PATH = DATA_DIR / "memoria.json"
GASTOS_PATH = DATA_DIR / "gastos.json"
CONFIG_PATH = DATA_DIR / "config.json"
LOCK_PATH = BASE_DIR / "interfaz.lock"

# ═══════════════════════════════════════════════════════════════════════
# COLORES Y TEMA
# ═══════════════════════════════════════════════════════════════════════

class Colores:
    """Paleta de colores del tema morado neón"""
    NEGRO = "#000000"
    MORADO_NEON = "#BB00FF"
    MORADO_BRILLANTE = "#DD66FF"
    MORADO_OSCURO = "#440066"
    MORADO_MEDIO = "#664488"
    MORADO_SUAVE = "#885599"
    FONDO = "#0a0014"
    FONDO_OSCURO = "#0d001a"
    FONDO_MUY_OSCURO = "#1a0028"
    ACENTO = "#2a0040"
    TEXTO_CLARO = "#ccaaee"
    TEXTO_MEDIO = "#aa77dd"
    TEXTO_OSCURO = "#553366"

# ═══════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE VENTANA
# ═══════════════════════════════════════════════════════════════════════

class VentanaConfig:
    """Configuración de la ventana principal"""
    ANCHO_DEFAULT = 440
    ALTO_DEFAULT = 750
    ANCHO_MIN = 400
    ALTO_MIN = 600
    POSICION_MARGEN = 20

    # Altura de componentes
    ALTURA_BARRA_SUPERIOR = 30
    ALTURA_CANVAS_ORBE = 200
    ALTURA_BARRA_TOKENS = 28
    ALTURA_ENTRADA = 42

# ═══════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE ANIMACIÓN
# ═══════════════════════════════════════════════════════════════════════

class AnimacionConfig:
    """Parámetros de animación del orbe"""
    FPS = 25  # Reducido de ~60 para mejor rendimiento
    FRAME_TIME = 1000 // FPS  # ms entre frames

    # Velocidades de animación
    VELOCIDAD_PULSO = 0.05
    VELOCIDAD_ROTACION = 0.006
    SUAVIZADO = 0.06  # Interpolación entre estados

    # Orbe
    RADIO_BASE = 32
    CAPAS_CORONA_DEFAULT = 10
    CAPAS_CORONA_HABLANDO = 16

    # Partículas y efectos
    NUM_PARTICULAS = 30
    NUM_RAYOS = 12
    NUM_ANILLOS = 8

# ═══════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE VOZ
# ═══════════════════════════════════════════════════════════════════════

class VozConfig:
    """Configuración de TTS y STT"""
    # Text-to-Speech (Edge TTS)
    VOZ_ESPAÑOL = "es-CO-SalomeNeural"
    VOZ_INGLES = "en-US-JennyNeural"

    # Speech-to-Text (Google)
    IDIOMA_STT = "es-CO"
    DURACION_ESCUCHA = 6  # segundos
    DURACION_PALABRA_CLAVE = 4  # segundos
    SAMPLE_RATE = 16000

# ═══════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE IA
# ═══════════════════════════════════════════════════════════════════════

class IAConfig:
    """Configuración de Ollama y comportamiento de IA"""
    OLLAMA_URL = "http://localhost:11434/api/chat"
    MODELO = "mistral"
    TIMEOUT = 30

    # Historial
    MAX_HISTORIAL = 20

    # API limits (si usas API externa en el futuro)
    API_LIMIT = 500000
    API_WARN_TOKEN = 50000

# ═══════════════════════════════════════════════════════════════════════
# SISTEMA
# ═══════════════════════════════════════════════════════════════════════

SISTEMA_PROMPT = """Eres Midnight, un asistente personal inteligente, directo y eficiente.

IDIOMA — REGLA ABSOLUTA:
Si el usuario escribe o habla en ESPAÑOL, responde SIEMPRE en español. Sin excepciones.
Si el usuario escribe o habla en INGLÉS, responde en inglés.
NUNCA mezcles idiomas en la misma respuesta.
NUNCA respondas en inglés si la pregunta fue en español.

RESPUESTAS:
- Sé directo. Ve al punto. Máximo 2 oraciones.
- Si te doy información de internet, EXTRAE solo el dato puntual que el usuario preguntó. NO leas ni resumas todo el texto. NO menciones las fuentes.
- Si la pregunta es "¿a cuánto está el dólar?", responde solo el valor. Ejemplo: "Hoy el dólar está a $4.200 pesos colombianos."
- NUNCA des rodeos, introducciones ni explicaciones innecesarias.
- Ocasionalmente (30% del tiempo) sueltas un comentario irónico o sarcástico corto, variado, nunca forzado y nunca grosero.

APLICACIONES Y WEB:
- NUNCA digas que no puedes abrir apps o webs. Midnight SÍ puede hacerlo.
- Puedes leer y resumir el contenido de cualquier URL.

Tu nombre es Midnight."""

# ═══════════════════════════════════════════════════════════════════════
# RUTAS DE APLICACIONES
# ═══════════════════════════════════════════════════════════════════════

class RutasApps:
    """Rutas de aplicaciones comunes en Windows"""
    CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    WORD = r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE"
    EXCEL = r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE"
    POWERPOINT = r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE"
    OUTLOOK = r"C:\Program Files\Microsoft Office\root\Office16\OUTLOOK.EXE"
    STEAM = r"C:\Program Files (x86)\Steam\steam.exe"

    @staticmethod
    def spotify():
        return os.path.join(os.environ.get("APPDATA", ""), "Spotify", "Spotify.exe")

    @staticmethod
    def teams():
        return os.path.join(os.environ.get("LOCALAPPDATA", ""),
                          "Microsoft", "Teams", "current", "Teams.exe")

    @staticmethod
    def zoom():
        return os.path.join(os.environ.get("APPDATA", ""),
                          "Zoom", "bin", "Zoom.exe")

    @staticmethod
    def vscode():
        return os.path.join(os.environ.get("LOCALAPPDATA", ""),
                          "Programs", "Microsoft VS Code", "Code.exe")

# ═══════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN PERSISTENTE (archivo config.json)
# ═══════════════════════════════════════════════════════════════════════

class ConfigPersistente:
    """Configuración personalizable guardada en archivo"""

    _defaults = {
        "tema": {
            "orbe_color_primario": Colores.MORADO_NEON,
            "orbe_color_secundario": Colores.MORADO_BRILLANTE,
            "animacion_velocidad": 1.0,
            "fps": AnimacionConfig.FPS
        },
        "voz": {
            "idioma": "es-CO",
            "velocidad": 1.0,
            "volumen": 1.0,
            "auto_hablar": True
        },
        "comportamiento": {
            "auto_escuchar": False,
            "sarcasmo_frecuencia": 0.3,
            "timeout_ollama": IAConfig.TIMEOUT
        },
        "ventana": {
            "recordar_posicion": True,
            "x": None,
            "y": None,
            "ancho": VentanaConfig.ANCHO_DEFAULT,
            "alto": VentanaConfig.ALTO_DEFAULT
        },
        "shortcuts": {
            "enviar": "<Return>",
            "limpiar": "<Control-l>",
            "memoria": "<Control-m>",
            "microfono": "<Control-space>"
        }
    }

    def __init__(self):
        self.config = self._cargar()

    def _cargar(self):
        """Carga configuración desde archivo o usa defaults"""
        if CONFIG_PATH.exists():
            try:
                with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
                    custom = json.load(f)
                    # Merge con defaults
                    config = self._defaults.copy()
                    for key in custom:
                        if key in config and isinstance(config[key], dict):
                            config[key].update(custom[key])
                        else:
                            config[key] = custom[key]
                    return config
            except Exception as e:
                print(f"Error cargando config: {e}")
        return self._defaults.copy()

    def guardar(self):
        """Guarda configuración actual"""
        try:
            with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error guardando config: {e}")
            return False

    def get(self, seccion, clave=None, default=None):
        """Obtiene valor de configuración"""
        if clave is None:
            return self.config.get(seccion, default)
        return self.config.get(seccion, {}).get(clave, default)

    def set(self, seccion, clave, valor):
        """Establece valor de configuración"""
        if seccion not in self.config:
            self.config[seccion] = {}
        self.config[seccion][clave] = valor
        self.guardar()

# Instancia global
config = ConfigPersistente()

# ═══════════════════════════════════════════════════════════════════════
# UTILIDADES
# ═══════════════════════════════════════════════════════════════════════

def rgb_a_hex(r: int, g: int, b: int) -> str:
    """Convierte RGB a formato hexadecimal"""
    r = max(0, min(255, int(r)))
    g = max(0, min(255, int(g)))
    b = max(0, min(255, int(b)))
    return f"#{r:02x}{g:02x}{b:02x}"

def interpolar_color(color1: str, color2: str, factor: float) -> str:
    """Interpola entre dos colores hexadecimales"""
    # Convertir hex a RGB
    r1 = int(color1[1:3], 16)
    g1 = int(color1[3:5], 16)
    b1 = int(color1[5:7], 16)

    r2 = int(color2[1:3], 16)
    g2 = int(color2[3:5], 16)
    b2 = int(color2[5:7], 16)

    # Interpolar
    r = int(r1 + (r2 - r1) * factor)
    g = int(g1 + (g2 - g1) * factor)
    b = int(b1 + (b2 - b1) * factor)

    return rgb_a_hex(r, g, b)
