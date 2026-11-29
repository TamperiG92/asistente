import tkinter as tk
import math
import random
import asyncio
import threading
import os
import re
import socket
import subprocess
import webbrowser
import tempfile
import time
import urllib.parse
import ipaddress
import json
import requests
from bs4 import BeautifulSoup
import edge_tts
import sounddevice as sd
import soundfile as sf
import speech_recognition as sr
import keyboard
import pyautogui
import psutil
from ddgs import DDGS
import base64
import importlib
import protocolos as proto_mod

# Importar optimizaciones
from optimizaciones import cached, debounce, LazyLoader, perf_monitor, throttle

# Importar monitor de WhatsApp
try:
    from whatsapp_monitor import WhatsAppMonitor, cerrar_whatsapp_completo
    WHATSAPP_MONITOR_DISPONIBLE = True
except ImportError:
    WHATSAPP_MONITOR_DISPONIBLE = False
    print("⚠️ WhatsApp Monitor no disponible (instala Selenium: pip install selenium)")

# Lazy load para módulos pesados
cv2 = LazyLoader('cv2')

NEGRO = "#000000"
MORADO_NEON = "#BB00FF"
MORADO_BRILLANTE = "#DD66FF"
FONDO = "#0a0014"
INSTANCE_LOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "interfaz.lock")
tareas_programadas = []

# Estado de procesamiento
procesamiento_activo = True
procesamiento_pausado = False
tarea_actual = None

@perf_monitor.measure  # Medir tiempo de respuesta de Ollama
def consultar_ollama(mensajes, sistema):
    """
    Consulta Ollama con manejo de errores mejorado.
    Detecta específicamente si Ollama está desconectado.
    """
    try:
        historial_ollama = [{"role": "system", "content": sistema}]
        historial_ollama.extend(mensajes)
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "mistral",
                "messages": historial_ollama,
                "stream": False
            },
            timeout=10  # Timeout reducido para fallar más rápido
        )

        if response.status_code != 200:
            print(f"⚠️ Error HTTP {response.status_code}: {response.text}")
            return f"⚠️ Petición incompleta (HTTP {response.status_code})"

        data = response.json()
        return data["message"]["content"]

    except requests.exceptions.ConnectionError:
        print("❌ Error: Ollama no está conectado")
        return "❌ No puedo conectarme con Ollama. Por favor, inicia Ollama con:\n  ollama serve\no usa INICIAR_MIDNIGHT_COMPLETO.bat"

    except requests.exceptions.Timeout:
        print("❌ Error: Timeout esperando respuesta de Ollama")
        return "⚠️ Petición incompleta (timeout). Ollama tardó demasiado en responder."

    except KeyError as e:
        print(f"❌ Error en formato de respuesta: {e}")
        return f"⚠️ Petición incompleta. Respuesta de Ollama en formato inesperado."

    except json.JSONDecodeError:
        print("❌ Error: Respuesta de Ollama no es JSON válido")
        return "⚠️ Petición incompleta. Ollama envió una respuesta inválida."

    except Exception as e:
        print(f"❌ Error inesperado: {type(e).__name__}: {e}")
        return f"⚠️ Petición incompleta ({type(e).__name__}). Error inesperado al procesar."

historial = []
MAX_HISTORIAL = 20
accion_pendiente = {}
ultimos_resultados_web = []
protocolo_en_creacion = {}  # Para manejar el flujo de creación de protocolos
GASTOS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gastos.json")
MEMORIA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "memoria.json")
HISTORIAL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "historial.json")

total_input_tokens = 0
total_output_tokens = 0
total_peticiones = 0
API_WARN_TOKEN = 50000
API_LIMIT = 500000

SISTEMA = """Eres Midnight, un asistente personal inteligente, directo y eficiente.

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

GASTOS:
- Registra gastos cuando el usuario diga "gasté X en Y" o "registra un gasto de X en Y".
- Si preguntan cuánto han gastado, responde con los montos registrados o di que no hay datos.

MEMORIA PERSISTENTE:
- Puedo recordar información entre sesiones. Cuando el usuario diga "recuerda que X" o "guarda que X", guardo ese dato.
- Cuando me pregunten "qué recuerdas sobre X" o "qué sabes sobre X", busco en mi memoria.
- Puedo ver lo que la cámara ve cuando el usuario dice "toma una foto" o "reconoce esto".
- Mi memoria se guarda en un archivo JSON y persiste aunque cierren la app.

CÁMARA:
- Si el usuario pide, puedo tomar una foto con la cámara y reconocer objetos, marcas y modelos.
- Cuando reconozco algo, también guardo esa info en mi memoria.
- Si detecto un producto, puedo buscar dónde comprarlo y dar fuentes con precios.

Tu nombre es Midnight."""

URL_PATTERN = re.compile(r'https?://[^\s]+')


class VentanaMidnight:
    def __init__(self):
        self.ventana = tk.Tk()
        self.ventana.title("Midnight")
        self.ventana.configure(bg=FONDO)
        self.ventana.attributes('-topmost', False)
        self.ventana.resizable(True, True)
        self.ventana.minsize(400, 600)

        ancho, alto = 440, 750
        pantalla_ancho = self.ventana.winfo_screenwidth()
        pantalla_alto = self.ventana.winfo_screenheight()
        x = pantalla_ancho - ancho - 20
        y = 20
        self.ventana.geometry(f"{ancho}x{alto}+{x}+{y}")

        # ── Barra superior ──────────────────────────────────────────────
        self.frame_superior = tk.Frame(self.ventana, bg="#0d001a", height=30)
        self.frame_superior.pack(fill="x")
        self.frame_superior.pack_propagate(False)

        lbl_titulo = tk.Label(self.frame_superior, text="⬡  MIDNIGHT",
                              bg="#0d001a", fg=MORADO_NEON,
                              font=("Consolas", 10, "bold"))
        lbl_titulo.pack(side="left", padx=10)

        # Indicador de estado (punto de color)
        self.lbl_estado_dot = tk.Label(self.frame_superior, text="●",
                                        bg="#0d001a", fg="#440066",
                                        font=("Helvetica", 9))
        self.lbl_estado_dot.pack(side="left", padx=2)

        self.lbl_estado_txt = tk.Label(self.frame_superior, text="en espera",
                                        bg="#0d001a", fg="#664488",
                                        font=("Consolas", 8))
        self.lbl_estado_txt.pack(side="left")

        btn_cerrar = tk.Label(self.frame_superior, text="✕",
                              bg="#0d001a", fg="#884488",
                              font=("Helvetica", 11, "bold"),
                              cursor="hand2")
        btn_cerrar.pack(side="right", padx=10)
        btn_cerrar.bind("<Button-1>", lambda e: self.cerrar())

        for w in [self.frame_superior, lbl_titulo]:
            w.bind("<ButtonPress-1>", self.iniciar_arrastre)
            w.bind("<B1-Motion>", self.mover_ventana)

        # ── Eclipse animado ──────────────────────────────────────────────
        self.canvas = tk.Canvas(self.ventana, width=ancho, height=200,
                                bg=FONDO, highlightthickness=0)
        self.canvas.pack(fill="x")

        self.canvas_items = {}
        self.rayos_data = []
        self.particulas_data = []
        self._inicializar_canvas()

        # ── Barra de tokens ──────────────────────────────────────────────
        self.frame_tokens = tk.Frame(self.ventana, bg="#0d001a", height=28)
        self.frame_tokens.pack(fill="x", padx=0)
        self.frame_tokens.pack_propagate(False)

        self.lbl_memoria = tk.Label(self.frame_tokens,
                                    text="🧠 0",
                                    bg="#0d001a", fg="#885599",
                                    font=("Consolas", 8),
                                    cursor="hand2")
        self.lbl_memoria.pack(side="left", padx=(8, 2), pady=4)
        self.lbl_memoria.bind("<Button-1>", self.mostrar_memorias_chat)
        self.lbl_memoria.bind("<Button-3>", self.menu_memoria)

        self.lbl_tokens = tk.Label(self.frame_tokens,
                                   text="⚡ 0  |  Req: 0",
                                   bg="#0d001a", fg="#885599",
                                   font=("Consolas", 7))
        self.lbl_tokens.pack(side="left", padx=2, pady=4)

        # Canvas para barra de progreso de tokens
        self.canvas_barra = tk.Canvas(self.frame_tokens, width=80, height=8,
                                      bg="#1a0028", highlightthickness=0)
        self.canvas_barra.pack(side="right", padx=8, pady=10)
        self.barra_fondo = self.canvas_barra.create_rectangle(0, 0, 80, 8, fill="#220033", outline="")
        self.barra_relleno = self.canvas_barra.create_rectangle(0, 0, 0, 8, fill=MORADO_NEON, outline="")

        # Separador
        sep = tk.Frame(self.ventana, bg="#2a0040", height=1)
        sep.pack(fill="x")

        # ── Chat ─────────────────────────────────────────────────────────
        self.frame_chat = tk.Frame(self.ventana, bg=FONDO)
        self.frame_chat.pack(fill="both", expand=True, padx=0, pady=0)

        self.chat_scroll = tk.Scrollbar(self.frame_chat, bg="#1a0028",
                                        troughcolor="#0d001a",
                                        activebackground=MORADO_NEON,
                                        width=6)
        self.chat_scroll.pack(side="right", fill="y")

        self.chat_text = tk.Text(self.frame_chat,
                                  bg=FONDO, fg="#ccaaee",
                                  font=("Consolas", 9),
                                  relief="flat", bd=0,
                                  wrap="word",
                                  state="disabled",
                                  cursor="arrow",
                                  yscrollcommand=self.chat_scroll.set,
                                  selectbackground="#3a0055",
                                  padx=10, pady=6)
        self.chat_text.pack(side="left", fill="both", expand=True)
        self.chat_scroll.config(command=self.chat_text.yview)

        # Tags de color para el chat
        self.chat_text.tag_config("midnight_name", foreground=MORADO_NEON,
                                   font=("Consolas", 8, "bold"))
        self.chat_text.tag_config("midnight_msg", foreground="#ddaaff",
                                   font=("Consolas", 9))
        self.chat_text.tag_config("user_name", foreground="#8844cc",
                                   font=("Consolas", 8, "bold"))
        self.chat_text.tag_config("user_msg", foreground="#aa77dd",
                                   font=("Consolas", 9))
        self.chat_text.tag_config("sistema", foreground="#553366",
                                   font=("Consolas", 7, "italic"))
        self.chat_text.tag_config("hora", foreground="#442255",
                                   font=("Consolas", 7))

        # Separador inferior
        sep2 = tk.Frame(self.ventana, bg="#2a0040", height=1)
        sep2.pack(fill="x")

        # ── Barra de control ──────────────────────────────────────────────
        self.frame_controles = tk.Frame(self.ventana, bg="#0d001a", height=32)
        self.frame_controles.pack(fill="x")
        self.frame_controles.pack_propagate(False)

        # Botón Pausar
        self.btn_pausar = tk.Label(self.frame_controles, text="⏸ Pausar",
                                    bg="#0d001a", fg="#886699",
                                    font=("Consolas", 8),
                                    cursor="hand2",
                                    padx=8, pady=4)
        self.btn_pausar.pack(side="left", padx=4)
        self.btn_pausar.bind("<Button-1>", self.pausar_procesamiento)

        # Botón Reanudar (inicialmente oculto)
        self.btn_reanudar = tk.Label(self.frame_controles, text="▶ Reanudar",
                                      bg="#0d001a", fg=MORADO_NEON,
                                      font=("Consolas", 8),
                                      cursor="hand2",
                                      padx=8, pady=4)
        # No se empaqueta aún

        # Botón Cancelar
        self.btn_cancelar = tk.Label(self.frame_controles, text="⏹ Cancelar",
                                      bg="#0d001a", fg="#aa4466",
                                      font=("Consolas", 8),
                                      cursor="hand2",
                                      padx=8, pady=4)
        self.btn_cancelar.pack(side="left", padx=4)
        self.btn_cancelar.bind("<Button-1>", self.cancelar_procesamiento)

        # Etiqueta de estado de procesamiento
        self.lbl_control_estado = tk.Label(self.frame_controles,
                                            text="",
                                            bg="#0d001a", fg="#664488",
                                            font=("Consolas", 7))
        self.lbl_control_estado.pack(side="right", padx=8)

        # Separador
        sep_controles = tk.Frame(self.ventana, bg="#2a0040", height=1)
        sep_controles.pack(fill="x")

        # ── Entrada de texto ──────────────────────────────────────────────
        self.frame_entrada = tk.Frame(self.ventana, bg="#0d001a", height=42)
        self.frame_entrada.pack(fill="x")
        self.frame_entrada.pack_propagate(False)

        # Botón micrófono
        self.btn_mic = tk.Label(self.frame_entrada, text="🎤",
                                 bg="#0d001a", fg="#553377",
                                 font=("Helvetica", 12),
                                 cursor="hand2")
        self.btn_mic.pack(side="left", padx=(8, 2), pady=6)
        self.btn_mic.bind("<Button-1>", self.activar_voz_manual)

        self.entry_texto = tk.Entry(self.frame_entrada,
                                    bg="#1a0028", fg="#ee99ff",
                                    insertbackground=MORADO_NEON,
                                    font=("Consolas", 10),
                                    relief="flat", bd=6)
        self.entry_texto.pack(side="left", fill="x", expand=True,
                              padx=(2, 4), pady=6)
        self.entry_texto.bind("<Return>", self.enviar_texto)

        btn_enviar = tk.Label(self.frame_entrada, text="▶",
                              bg=MORADO_NEON, fg="#0d001a",
                              font=("Helvetica", 10, "bold"),
                              width=3, cursor="hand2",
                              relief="flat")
        btn_enviar.pack(side="right", padx=(0, 8), pady=6)
        btn_enviar.bind("<Button-1>", self.enviar_texto)

        # ── Estado interno ─────────────────────────────────────────────
        self.intensidad = 1.0
        self.hablando = False
        self.escuchando = False
        self.procesando = False
        self.pulso = 0.0
        self.angulo = 0.0

        # Debounce para input del usuario
        self._ultimo_envio = 0
        self._debounce_delay = 0.3  # 300ms entre comandos
        self.activo = True
        self.x_arrastre = 0
        self.y_arrastre = 0

        # Monitor de WhatsApp
        self.whatsapp_monitor = None
        self.whatsapp_monitoreando = False
        self.pendiente_responder = None  # (contacto, mensaje) si está esperando respuesta

        # Contexto de conversación para búsquedas
        self.tema_actual = None  # Tema de la conversación actual
        self.ultimo_resumen = None  # Último resumen generado
        self.esperando_profundizar = False  # Si está esperando respuesta para profundizar

        self.canvas.bind("<ButtonPress-1>", self.iniciar_arrastre)
        self.canvas.bind("<B1-Motion>", self.mover_ventana)

        self.ventana.after(50, self.animar)
        self.ventana.after(1000, self._actualizar_tokens_ui)
        self.ventana.after(5000, self.verificar_tareas_programadas)
        self.ventana.after(2000, self._mostrar_mensaje_bienvenida)  # Mensaje de bienvenida
        self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar)

        self.loop_asyncio = asyncio.new_event_loop()
        hilo = threading.Thread(target=self._ejecutar_loop, daemon=True)
        hilo.start()

    def rgb_hex(self, r, g, b):
        r = max(0, min(255, int(r)))
        g = max(0, min(255, int(g)))
        b = max(0, min(255, int(b)))
        return f"#{r:02x}{g:02x}{b:02x}"

    # ── Chat visual ────────────────────────────────────────────────────
    def agregar_mensaje_chat(self, quien, texto, sistema=False):
        """Inserta un mensaje en el chat de forma segura desde cualquier hilo."""
        def _insertar():
            self.chat_text.config(state="normal")
            hora = time.strftime("%H:%M")
            if sistema:
                self.chat_text.insert("end", f"  {texto}\n", "sistema")
            elif quien == "midnight":
                self.chat_text.insert("end", f"\n  Midnight  ", "midnight_name")
                self.chat_text.insert("end", hora + "\n", "hora")
                # Envolver el texto con sangría
                for linea in texto.split("\n"):
                    if linea.strip():
                        self.chat_text.insert("end", f"  {linea}\n", "midnight_msg")
            else:
                self.chat_text.insert("end", f"\n  Tú  ", "user_name")
                self.chat_text.insert("end", hora + "\n", "hora")
                for linea in texto.split("\n"):
                    if linea.strip():
                        self.chat_text.insert("end", f"  {linea}\n", "user_msg")
            self.chat_text.config(state="disabled")
            self.chat_text.see("end")
        self.ventana.after(0, _insertar)

    # ── Contador de tokens en tiempo real ─────────────────────────────
    def _actualizar_tokens_ui(self):
        if not self.activo:
            return
        total = total_input_tokens + total_output_tokens
        restante = max(0, API_LIMIT - total)
        pct = min(1.0, total / API_LIMIT)
        # Color dinámico según uso
        if pct < 0.5:
            color_barra = MORADO_NEON
        elif pct < 0.8:
            color_barra = "#ff8800"
        else:
            color_barra = "#ff2200"
        ancho_barra = int(100 * pct)
        try:
            self.canvas_barra.coords(self.barra_relleno, 0, 0, ancho_barra, 8)
            self.canvas_barra.itemconfig(self.barra_relleno, fill=color_barra)
            self.lbl_tokens.config(
                text=f"Tokens: {total:,}  |  Req: {total_peticiones}  |  Libre: {restante:,}"
            )
        except Exception:
            pass
        self.ventana.after(2000, self._actualizar_tokens_ui)

    # ── Estado visual del orbe ─────────────────────────────────────────
    def _set_estado(self, estado):
        """Actualiza el indicador de estado en la barra superior."""
        colores = {
            "espera":      ("#440066", "#664488", "en espera"),
            "escuchando":  (MORADO_BRILLANTE, MORADO_BRILLANTE, "escuchando..."),
            "procesando":  ("#ff8800", "#cc6600", "procesando..."),
            "hablando":    (MORADO_NEON, MORADO_NEON, "hablando..."),
        }
        dot, txt_color, label = colores.get(estado, colores["espera"])
        def _upd():
            self.lbl_estado_dot.config(fg=dot)
            self.lbl_estado_txt.config(fg=txt_color, text=label)
        self.ventana.after(0, _upd)

    # ── Activar voz manualmente desde botón ───────────────────────────
    def activar_voz_manual(self, event=None):
        if self.escuchando or self.hablando or self.procesando:
            return
        def _escuchar():
            asyncio.run_coroutine_threadsafe(self._escucha_manual(), self.loop_asyncio)
        threading.Thread(target=_escuchar, daemon=True).start()

    async def _escucha_manual(self):
        self.escuchando = True
        self._set_estado("escuchando")
        await self.hablar("Dime.", "es")
        texto = await self.loop_asyncio.run_in_executor(None, self.escuchar_comando)
        self.escuchando = False
        if texto and self.activo:
            self.agregar_mensaje_chat("usuario", texto)
            self.procesando = True
            self._set_estado("procesando")
            await self.procesar_comando(texto)
            self.procesando = False
        self._set_estado("espera")

    def _inicializar_canvas(self):
        items = {}
        w, h = 440, 200
        cx, cy = w // 2, h // 2

        for i in range(8, 0, -1):
            r_size = 80 + i * 7
            item = self.canvas.create_oval(
                cx - r_size, cy - r_size * 0.7, cx + r_size, cy + r_size * 0.7,
                fill="", outline=""
            )
            items[f"fondo_{i}"] = item

        random.seed(42)
        for i in range(12):
            ang = random.uniform(0, math.pi * 2)
            largo = random.randint(30, 70)
            self.rayos_data.append((ang, largo, random.randint(1, 2)))
            item = self.canvas.create_line(0, 0, 0, 0, fill="", width=1)
            items[f"rayo_{i}"] = item

        random.seed(123)
        for i in range(30):
            ang = random.uniform(0, math.pi * 2)
            dist = random.randint(45, 85)
            radio = random.uniform(0.5, 2.0)
            self.particulas_data.append((ang, dist, radio))
            item = self.canvas.create_oval(0, 0, 0, 0, fill="", outline="")
            items[f"part_{i}"] = item

        for i in range(22):
            item = self.canvas.create_oval(0, 0, 0, 0, fill="", outline="")
            items[f"luna_{i}"] = item

        for suf in ["borde1", "borde2", "borde3", "cuerpo", "onda_0", "onda_1", "onda_2"]:
            item = self.canvas.create_oval(0, 0, 0, 0, fill="", outline="")
            items[suf] = item

        for suf in ["estado"]:
            item = self.canvas.create_text(0, 0, text="", fill="", font=("Helvetica", 9, "bold"))
            items[suf] = item

        self.canvas_items = items

    def dibujar_eclipse(self):
        w = self.canvas.winfo_width() or 440
        h = self.canvas.winfo_height() or 200
        cx, cy = w // 2, h // 2

        target = 2.0 if self.hablando else 1.4 if self.escuchando else 1.0
        self.intensidad += (target - self.intensidad) * 0.06

        # Nebulosa fondo
        for i in range(7, 0, -1):
            r = 55 + i * 12
            a = min(0.3, i * 0.025 * self.intensidad)
            color = self.rgb_hex(int(100 * a), 0, int(200 * a))
            self.canvas.coords(self.canvas_items[f"fondo_{i}"],
                cx-r, cy-r*0.7, cx+r, cy+r*0.7)
            self.canvas.itemconfig(self.canvas_items[f"fondo_{i}"],
                fill=color, outline="")

        # Anillos orbitales
        for i, (radio, velocidad, alpha_base) in enumerate(
                [(100, 1.0, 0.12), (82, -0.7, 0.18), (65, 1.4, 0.22)]):
            puntos = []
            for a in range(0, 361, 4):
                rad = math.radians(a + self.angulo * velocidad)
                px = cx + radio * math.cos(rad)
                py = cy + radio * math.sin(rad) * 0.3
                puntos.extend([px, py])
            if len(puntos) >= 4:
                alpha = min(1.8, alpha_base * self.intensidad)
                color = self.rgb_hex(int(50*alpha), 0, int(200*alpha))
                self.canvas.coords(self.canvas_items[f"rayo_{i}"], *puntos[:4])
                self.canvas.create_line(puntos, fill=color,
                    width=2 if self.hablando else 1, smooth=True,
                    tags="orbital")

        # Pulso
        if self.hablando:
            pf = math.sin(self.pulso * 4) * 0.3 + 1.2
        elif self.escuchando:
            pf = math.sin(self.pulso * 2) * 0.15 + 1.05
        else:
            pf = math.sin(self.pulso) * 0.06 + 1.0
        luna_r = int(32 * pf)

        # Corona
        capas = 16 if self.hablando else 10
        for i in range(22, 0, -1):
            if i > capas:
                self.canvas.itemconfig(self.canvas_items[f"luna_{i-1}"],
                    fill="", outline="")
                continue
            r2 = luna_r + i * 5
            a = min(0.5, (capas - i) * 0.055 * min(2, self.intensidad))
            color = self.rgb_hex(int(80*a), 0, int(255*a))
            self.canvas.coords(self.canvas_items[f"luna_{i-1}"],
                cx-r2, cy-r2, cx+r2, cy+r2)
            self.canvas.itemconfig(self.canvas_items[f"luna_{i-1}"],
                fill=color, outline="")

        # Borde brillante — parpadea al hablar
        brillo = 0.6 + math.sin(self.pulso * 8) * 0.4 if self.hablando else 0.7
        b = int(brillo * 187)
        borde_color = self.rgb_hex(b // 2, 0, b)
        grosor = 3 if self.hablando else 2
        self.canvas.coords(self.canvas_items["borde1"],
            cx-luna_r-1, cy-luna_r-1, cx+luna_r+1, cy+luna_r+1)
        self.canvas.itemconfig(self.canvas_items["borde1"],
            outline=borde_color, width=grosor)

        # Segundo anillo
        b2 = int(0.2 * self.intensidad * 153)
        color2 = self.rgb_hex(b2 // 2, 0, min(255, b2))
        self.canvas.coords(self.canvas_items["borde2"],
            cx-luna_r-9, cy-luna_r-9, cx+luna_r+9, cy+luna_r+9)
        self.canvas.itemconfig(self.canvas_items["borde2"],
            outline=color2, width=1)

        self.canvas.coords(self.canvas_items["borde3"],
            cx-luna_r-18, cy-luna_r-18, cx+luna_r+18, cy+luna_r+18)
        self.canvas.itemconfig(self.canvas_items["borde3"],
            outline="", width=0)

        # Núcleo negro
        self.canvas.coords(self.canvas_items["cuerpo"],
            cx-luna_r+1, cy-luna_r+1, cx+luna_r-1, cy+luna_r-1)
        self.canvas.itemconfig(self.canvas_items["cuerpo"],
            fill="#000000", outline="")

        # Ondas expansivas al hablar
        self.canvas.delete("onda_tag")
        if self.hablando:
            if not hasattr(self, '_ondas'):
                self._ondas = []
            if random.random() < 0.1:
                self._ondas.append({"r": luna_r + 2, "alpha": 0.7})
            nuevas = []
            for o in self._ondas:
                o["r"] += 2.5
                o["alpha"] -= 0.025
                if o["alpha"] > 0:
                    a = int(o["alpha"] * 187)
                    color = self.rgb_hex(a // 2, 0, a)
                    r = int(o["r"])
                    self.canvas.create_oval(cx-r, cy-r, cx+r, cy+r,
                        outline=color, width=1, tags="onda_tag")
                    nuevas.append(o)
            self._ondas = nuevas
        else:
            self._ondas = []

        # Barras de audio al hablar
        self.canvas.delete("barra_tag")
        if self.hablando:
            nbars = 7
            bw, gap = 4, 3
            total_w = nbars * (bw + gap) - gap
            start_x = cx - total_w // 2
            for i in range(nbars):
                bh = int(abs(math.sin(self.pulso * 6 + i * 0.8)) * 18 + 4)
                x = start_x + i * (bw + gap)
                y = cy - bh // 2
                self.canvas.create_rectangle(x, y, x+bw, y+bh,
                    fill="#bb00ff", outline="", tags="barra_tag")

        # Puntos pulsantes al escuchar
        self.canvas.delete("punto_tag")
        if self.escuchando:
            for i in range(3):
                a = abs(math.sin(self.pulso * 3 + i * 2))
                color = self.rgb_hex(int(187*a), 0, int(255*a))
                px = cx - 10 + i * 10
                self.canvas.create_oval(px-3, cy-3, px+3, cy+3,
                    fill=color, outline="", tags="punto_tag")

        # Estado texto
        self.canvas.delete("estado_txt")
        if self.escuchando:
            dots = "." * (int(self.pulso * 4) % 4 + 1)
            self.canvas.create_text(cx, cy + luna_r + 22,
                text=f"escuchando{dots}",
                fill="#dd66ff", font=("Consolas", 8, "bold"),
                tags="estado_txt")
        elif self.hablando:
            self.canvas.create_text(cx, cy + luna_r + 22,
                text="hablando...",
                fill="#dd66ff", font=("Consolas", 8, "bold"),
                tags="estado_txt")

        self.canvas.delete("orbital")

    @throttle(wait=0.040)  # Throttle a 40ms (25 FPS) para reducir CPU
    def _actualizar_valores_animacion(self):
        """Actualiza los valores de la animación (con throttle para reducir CPU)"""
        self.pulso += 0.05
        self.angulo += 0.006

    def animar(self):
        if not self.activo:
            return
        self._actualizar_valores_animacion()
        self.dibujar_eclipse()
        self.ventana.after(40, self.animar)

    def iniciar_arrastre(self, event):
        self.x_arrastre = event.x
        self.y_arrastre = event.y

    def mover_ventana(self, event):
        x = self.ventana.winfo_x() + event.x - self.x_arrastre
        y = self.ventana.winfo_y() + event.y - self.y_arrastre
        self.ventana.geometry(f"+{x}+{y}")

    def enviar_texto(self, event=None):
        """Envía texto con debounce para evitar spam de comandos"""
        texto = self.entry_texto.get().strip()
        if not texto:
            return

        # Debounce: evitar envíos muy rápidos
        tiempo_actual = time.time()
        tiempo_desde_ultimo = tiempo_actual - self._ultimo_envio

        if tiempo_desde_ultimo < self._debounce_delay:
            # Muy rápido, esperar un poco
            tiempo_restante = self._debounce_delay - tiempo_desde_ultimo
            self.ventana.after(
                int(tiempo_restante * 1000),
                lambda: self._enviar_texto_real(texto)
            )
            return

        self._enviar_texto_real(texto)

    def _enviar_texto_real(self, texto):
        """Envío real del texto (después del debounce)"""
        self._ultimo_envio = time.time()
        self.entry_texto.delete(0, "end")

        if self.activo:
            # Agregar el mensaje del usuario al chat desde el hilo principal
            self.agregar_mensaje_chat("usuario", texto)
            # Marcar para que procesar_comando no lo duplique
            self._chat_usuario_ya_agregado = True
            asyncio.run_coroutine_threadsafe(
                self.procesar_comando(texto), self.loop_asyncio)

    def cerrar(self):
        self.activo = False

        # Cerrar monitor de WhatsApp si está activo
        if self.whatsapp_monitor:
            try:
                self.whatsapp_monitor.cerrar()
            except:
                pass

        try:
            os.remove(INSTANCE_LOCK)
        except:
            pass
        try:
            self.loop_asyncio.call_soon_threadsafe(self.loop_asyncio.stop)
        except:
            pass
        self.ventana.destroy()

    def pausar_procesamiento(self, event=None):
        """Pausa el procesamiento actual"""
        global procesamiento_pausado
        procesamiento_pausado = True

        # Actualizar UI
        self.btn_pausar.pack_forget()
        self.btn_reanudar.pack(side="left", padx=4)
        self.btn_reanudar.bind("<Button-1>", self.reanudar_procesamiento)

        self.lbl_control_estado.config(text="⏸ PAUSADO", fg="#ffaa66")
        self.agregar_mensaje_sistema("⏸ Procesamiento pausado. Click en 'Reanudar' para continuar.")
        print("⏸ Procesamiento pausado por el usuario")

    def reanudar_procesamiento(self, event=None):
        """Reanuda el procesamiento"""
        global procesamiento_pausado
        procesamiento_pausado = False

        # Actualizar UI
        self.btn_reanudar.pack_forget()
        self.btn_pausar.pack(side="left", padx=4)

        self.lbl_control_estado.config(text="▶ Activo", fg=MORADO_NEON)
        self.agregar_mensaje_sistema("▶ Procesamiento reanudado.")
        print("▶ Procesamiento reanudado")

        # Limpiar el texto después de 2 segundos
        self.ventana.after(2000, lambda: self.lbl_control_estado.config(text=""))

    def cancelar_procesamiento(self, event=None):
        """Cancela la tarea actual en ejecución"""
        global procesamiento_activo, tarea_actual

        if self.procesando:
            # Si algo se está procesando, cancelarlo
            procesamiento_activo = False
            self.procesando = False

            self.lbl_control_estado.config(text="⏹ CANCELADO", fg="#ff6666")
            self.agregar_mensaje_sistema("⏹ Procesamiento cancelado. Listo para nueva petición.")
            print("⏹ Procesamiento cancelado por el usuario")

            # Restaurar estado
            self.ventana.after(2000, lambda: (
                setattr(globals(), 'procesamiento_activo', True),
                self.lbl_control_estado.config(text="")
            ))
        else:
            # No hay nada procesándose
            self.agregar_mensaje_sistema("ℹ️ No hay ningún procesamiento activo para cancelar.")

    def agregar_mensaje_sistema(self, texto):
        """Agrega un mensaje del sistema al chat"""
        self.chat_text.config(state="normal")
        self.chat_text.insert("end", f"[Sistema] {texto}\n", "sistema")
        self.chat_text.config(state="disabled")
        self.chat_text.see("end")

    def _mostrar_mensaje_bienvenida(self):
        """Muestra mensaje de bienvenida al iniciar"""
        bienvenida = """🌙 Midnight está listo

💡 Di "ayuda" para ver qué puedo hacer

📱 Comandos rápidos:
• "¿Qué mensajes tengo?" - Ver WhatsApp sin abrir
• "Envía mensaje a [persona] diciendo [texto]"
• "Busca [tema]" - Buscar en internet
• "Abre [app]" - Abrir aplicación
• "Recuerda que [info]" - Guardar en memoria

🎯 Solo pregúntame lo que necesites"""
        self.agregar_mensaje_chat("midnight", bienvenida)

    def callback_notificacion_whatsapp(self, remitente, mensaje, cantidad):
        """Callback cuando llega un mensaje de WhatsApp"""
        # Caso especial: múltiples contactos
        if remitente == "Múltiples contactos":
            # Es un resumen de múltiples mensajes
            self.agregar_mensaje_chat("midnight", mensaje)

            # Hablar el resumen
            asyncio.run_coroutine_threadsafe(
                self.hablar(mensaje),
                self.loop_asyncio
            )
            return

        # Caso normal: un solo contacto
        # Preview medio (100 caracteres)
        preview = mensaje[:100]
        if len(mensaje) > 100:
            preview += "..."

        # Formato: "[Contacto] te escribió: [mensaje]"
        texto_notif = f"{remitente} te escribió: {preview}"

        # Si hay más mensajes del mismo contacto
        if cantidad > 1:
            texto_notif += f" (+{cantidad-1} más)"

        self.agregar_mensaje_chat("midnight", texto_notif)

        # Guardar pendiente para responder
        self.pendiente_responder = (remitente, mensaje)

        # Preguntar si quiere responder
        pregunta = "¿Quieres responder?"
        self.agregar_mensaje_chat("midnight", pregunta)

        # Hablar la notificación con el nuevo formato
        texto_hablado = f"{remitente} te escribió: {preview}. {pregunta}"
        asyncio.run_coroutine_threadsafe(
            self.hablar(texto_hablado),
            self.loop_asyncio
        )

    async def hablar(self, texto, idioma="es"):
        self.hablando = True
        try:
            # DESACTIVADO TEMPORALMENTE - Edge TTS da error 403
            # Microsoft cambió su API y está bloqueado
            print(f"🔇 Voz desactivada (Edge TTS no disponible)")
            print(f"   Texto que se diría: {texto[:100]}...")
            return  # Salir sin intentar hablar

            # Código original comentado:
            # texto_limpio = texto
            # texto_limpio = re.sub(r'\*\*(.*?)\*\*', r'\1', texto_limpio)
            # texto_limpio = re.sub(r'\*(.*?)\*', r'\1', texto_limpio)
            # texto_limpio = re.sub(r'```[\s\S]*?```', '', texto_limpio)
            # texto_limpio = re.sub(r'`([^`]+)`', r'\1', texto_limpio)
            # texto_limpio = re.sub(r'#{1,6}\s+', '', texto_limpio)
            # texto_limpio = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', texto_limpio)
            # texto_limpio = texto_limpio.replace('*', '').replace('_', '').replace('~', '')
            # voz = "es-CO-SalomeNeural" if idioma == "es" else "en-US-JennyNeural"
            # comunicar = edge_tts.Communicate(texto_limpio, voz)
            # with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
            #     archivo_audio = f.name
            # await comunicar.save(archivo_audio)
            # data, samplerate = sf.read(archivo_audio)
            # sd.play(data, samplerate)
            # sd.wait()
            # os.unlink(archivo_audio)
        except Exception as e:
            print(f"Error de voz: {e}")
        finally:
            self.hablando = False

    def detectar_idioma(self, texto):
        palabras_en = ["what", "how", "open", "close", "play", "stop", "search", "find", "the", "is", "are"]
        coincidencias_en = sum(1 for p in palabras_en if p in texto.lower())
        return "en" if coincidencias_en >= 2 else "es"

    def buscar_web(self, query):
        global ultimos_resultados_web
        try:
            with DDGS() as ddgs:
                resultados = list(ddgs.text(query, max_results=5))
                if resultados:
                    ultimos_resultados_web = [
                        {"titulo": r.get("title", ""), "url": r.get("href", ""), "snippet": r.get("body", "")}
                        for r in resultados if r.get("href")
                    ]
                    return " ".join([r.get("body", "") for r in resultados])[:1500]
        except Exception as e:
            print(f"Error búsqueda: {e}")
        return None

    def buscar_inteligente(self, pregunta, profundizar=False):
        """
        Búsqueda inteligente con resumen por voz

        Args:
            pregunta: La pregunta del usuario
            profundizar: Si es True, genera resumen más detallado

        Returns:
            str: Respuesta con resumen + pregunta de seguimiento
        """
        try:
            print(f"🔍 Buscando: {pregunta}")

            # Buscar en DuckDuckGo
            with DDGS() as ddgs:
                resultados = list(ddgs.text(pregunta, max_results=5))
                if not resultados:
                    return "No encontré información sobre eso."

            # Extraer snippets de los resultados
            snippets = []
            for r in resultados[:5]:
                snippet = r.get("body", "")
                if snippet:
                    snippets.append(snippet)

            if not snippets:
                return "No encontré información relevante."

            # Unir snippets
            info_completa = " ".join(snippets)[:2000]

            # Generar resumen con Ollama
            if profundizar:
                sistema = "Eres un asistente que genera resúmenes informativos detallados. Sé preciso y completo."
                mensaje_usuario = f"""Basándote en esta información: {info_completa}

Genera un resumen DETALLADO (5-7 oraciones) sobre: {pregunta}

Incluye los puntos más importantes y detalles relevantes."""
            else:
                sistema = "Eres un asistente que genera resúmenes muy breves y concisos. Máximo 2-3 oraciones."
                mensaje_usuario = f"""Basándote en esta información: {info_completa}

Genera un resumen MUY BREVE (2-3 oraciones máximo) sobre: {pregunta}

Sé conciso y directo."""

            mensajes = [{"role": "user", "content": mensaje_usuario}]
            resumen = consultar_ollama(mensajes, sistema)

            # Si Ollama falla completamente, abrir navegador
            if not resumen or "error" in resumen.lower() or "⚠️" in resumen or "❌" in resumen or "No puedo conectarme" in resumen or "timeout" in resumen.lower():
                print(f"⚠️ Ollama falló, abriendo navegador...")
                # Abrir Google con la búsqueda
                import urllib.parse
                chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
                url_busqueda = f"https://www.google.com/search?q={urllib.parse.quote_plus(pregunta)}"
                try:
                    subprocess.Popen([chrome, url_busqueda])
                except Exception:
                    webbrowser.open(url_busqueda)

                return f"No pude generar el resumen, pero abrí Google con tu búsqueda: {pregunta}"

            # Guardar contexto
            self.tema_actual = pregunta
            self.ultimo_resumen = resumen

            # Generar pregunta de seguimiento
            if not profundizar:
                self.esperando_profundizar = True
                pregunta_seguimiento = "\n\n¿Quieres que profundice en este tema?"
            else:
                self.esperando_profundizar = False
                pregunta_seguimiento = "\n\n¿Algo más sobre este tema?"

            respuesta_final = resumen + pregunta_seguimiento

            print(f"✅ Resumen generado: {resumen[:100]}...")
            return respuesta_final

        except Exception as e:
            print(f"❌ Error en búsqueda inteligente: {e}")
            # Si hay error, abrir navegador como fallback
            import urllib.parse
            chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
            url_busqueda = f"https://www.google.com/search?q={urllib.parse.quote_plus(pregunta)}"
            try:
                subprocess.Popen([chrome, url_busqueda])
            except Exception:
                webbrowser.open(url_busqueda)
            return f"Hubo un error, pero abrí Google con tu búsqueda: {pregunta}"

    @cached(ttl=600, maxsize=40)  # Cache búsquedas profundas por 10 minutos
    def buscar_y_resumir(self, query, max_urls=2):
        global ultimos_resultados_web
        try:
            with DDGS() as ddgs:
                resultados = list(ddgs.text(query, max_results=5))
                if not resultados:
                    return None
                ultimos_resultados_web = [
                    {"titulo": r.get("title", ""), "url": r.get("href", ""), "snippet": r.get("body", "")}
                    for r in resultados if r.get("href")
                ]
            contenido_total = ""
            for r in ultimos_resultados_web[:max_urls]:
                try:
                    texto = self.fetch_url_content(r["url"], max_chars=2000)
                    if texto and not texto.startswith("Error"):
                        contenido_total += f"\n--- {r['titulo']} ---\n{texto}\n"
                except:
                    continue
            if not contenido_total:
                return " ".join([r["snippet"] for r in ultimos_resultados_web])[:1500]
            return contenido_total[:4000]
        except:
            return None

    @cached(ttl=300, maxsize=30)  # Cache páginas web por 5 minutos
    def fetch_url_content(self, url, max_chars=3000):
        try:
            parsed = urllib.parse.urlparse(url)
            if parsed.scheme not in ("http", "https"):
                return "Error: solo se permiten URLs HTTP/HTTPS."
            try:
                host_ip = socket.gethostbyname(parsed.hostname)
                if ipaddress.ip_address(host_ip).is_private:
                    return "Error: no se puede acceder a direcciones privadas."
            except socket.gaierror:
                return "Error: no se pudo resolver la URL."
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            resp = requests.get(url, headers=headers, timeout=15)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "lxml")
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()
            titulo = soup.title.string.strip() if soup.title and soup.title.string else ""
            textos = []
            for tag in soup.find_all(["h1", "h2", "h3", "p", "li"]):
                t = tag.get_text(strip=True)
                if t and len(t) > 20:
                    textos.append(t)
            cuerpo = " ".join(textos)[:max_chars]
            return f"Título: {titulo}\n\n{cuerpo}" if titulo else cuerpo
        except Exception as e:
            return f"Error al acceder a la URL: {e}"

    def cerrar_app(self, nombre):
        # WhatsApp usa función especial
        if "whatsapp" in nombre.lower():
            if WHATSAPP_MONITOR_DISPONIBLE:
                cerrados = cerrar_whatsapp_completo()
                return cerrados > 0
            else:
                # Fallback: cerrar por nombre de proceso
                muertos = 0
                for proc in psutil.process_iter(['name', 'pid']):
                    try:
                        nombre_proc = proc.info['name'].lower()
                        if 'whatsapp' in nombre_proc:
                            proc.kill()
                            muertos += 1
                    except:
                        pass
                return muertos > 0

        # Otras aplicaciones
        nombres_proceso = {
            "spotify": "Spotify.exe", "word": "WINWORD.EXE", "excel": "EXCEL.EXE",
            "chrome": "chrome.exe", "calculadora": "CalculatorApp.exe",
            "notepad": "notepad.exe", "bloc de notas": "notepad.exe"
        }
        for key in nombres_proceso:
            if key in nombre.lower():
                proceso = nombres_proceso[key]
                muertos = 0
                for proc in psutil.process_iter(['name', 'pid']):
                    try:
                        if proceso.lower() in proc.info['name'].lower():
                            proc.kill()
                            muertos += 1
                    except:
                        pass
                return muertos > 0
        return False

    def cerrar_pestana(self):
        pyautogui.hotkey('alt', 'tab')
        time.sleep(0.3)
        pyautogui.hotkey('ctrl', 'w')
        return True

    def enviar_whatsapp(self, contacto, mensaje):
        """
        Envía mensaje de WhatsApp abriendo la APLICACIÓN directamente
        """
        try:
            import urllib.parse

            print(f"\n🔍 DEBUG - enviar_whatsapp()")
            print(f"   Contacto recibido: '{contacto}'")
            print(f"   Mensaje recibido: '{mensaje}'")

            # Obtener número del contacto
            contactos_file = os.path.join(os.path.dirname(__file__), "contactos.json")
            numero = None

            if os.path.exists(contactos_file):
                with open(contactos_file, "r", encoding="utf-8") as f:
                    contactos = json.load(f)
                print(f"   Contactos disponibles: {list(contactos.keys())}")
                numero = contactos.get(contacto.lower())
                print(f"   Número encontrado para '{contacto.lower()}': {numero}")
            else:
                print(f"   ❌ Archivo contactos.json no existe")

            mensaje_encoded = urllib.parse.quote(mensaje)

            # MÉTODO 1: Abrir aplicación de WhatsApp (PREFERIDO)
            if numero:
                numero_limpio = numero.replace("+", "").replace(" ", "")
                # URI para abrir WhatsApp Desktop/App directamente
                whatsapp_uri = f"whatsapp://send?phone={numero_limpio}&text={mensaje_encoded}"
                print(f"   URI generada: {whatsapp_uri}")

                try:
                    # Intentar abrir con la app de WhatsApp
                    subprocess.Popen(["cmd", "/c", "start", whatsapp_uri], shell=True)
                    print(f"   ✅ Comando ejecutado - WhatsApp debería abrirse")
                    self.agregar_mensaje_sistema(f"✅ WhatsApp abierto para {contacto}. Presiona Enter para enviar.")
                    return True
                except Exception as e:
                    print(f"   ⚠️ App WhatsApp no disponible: {e}")
                    # Fallback a WhatsApp Web
                    url = f"https://web.whatsapp.com/send?phone={numero_limpio}&text={mensaje_encoded}"
                    webbrowser.open(url)
                    print(f"   🌐 Abrí WhatsApp Web como alternativa")
                    self.agregar_mensaje_sistema(f"🌐 WhatsApp Web abierto para {contacto}")
                    return True
            else:
                # Sin número, abrir WhatsApp Web con el mensaje copiado al portapapeles
                print(f"   ⚠️ Contacto '{contacto}' no encontrado en contactos.json")
                print(f"   📋 Abriendo WhatsApp Web para búsqueda manual")

                # Copiar mensaje al portapapeles
                try:
                    import pyperclip
                    pyperclip.copy(mensaje)
                    print(f"   ✅ Mensaje copiado al portapapeles")
                except:
                    pass

                # Abrir WhatsApp Web sin número (pantalla principal)
                webbrowser.open("https://web.whatsapp.com")
                self.agregar_mensaje_sistema(f"💬 WhatsApp Web abierto. Busca a '{contacto}' y pega el mensaje: '{mensaje}'")
                return True

        except Exception as e:
            print(f"   ❌ Error al enviar WhatsApp: {e}")
            self.agregar_mensaje_sistema(f"❌ Error: {e}")
            return False
            return False

            # MÉTODO 2: Cola de mensajes (CERO INTERRUPCIÓN)
            try:
                import json
                from datetime import datetime
                cola_path = os.path.join(os.path.dirname(__file__), "cola_whatsapp.json")

                if os.path.exists(cola_path):
                    with open(cola_path, "r", encoding="utf-8") as f:
                        cola = json.load(f)
                else:
                    cola = []

                cola.append({
                    "contacto": contacto,
                    "mensaje": mensaje,
                    "timestamp": datetime.now().isoformat(),
                    "enviado": False
                })

                with open(cola_path, "w", encoding="utf-8") as f:
                    json.dump(cola, f, indent=2, ensure_ascii=False)

                print(f"✅ Mensaje guardado en cola para {contacto}")
                return True
            except:
                pass

            # MÉTODO 3: pyautogui (INTERRUMPE - Última opción)
            print("⚠️  Usando método que interrumpe trabajo...")
            time.sleep(2)

            try:
                os.startfile("whatsapp://")
            except:
                webbrowser.open("https://web.whatsapp.com")
            time.sleep(5)
            pyautogui.hotkey('ctrl', 'f')
            time.sleep(1.5)
            pyautogui.typewrite(contacto, interval=0.05)
            time.sleep(2.5)
            pyautogui.press('enter')
            time.sleep(1.5)
            pyautogui.typewrite(mensaje, interval=0.05)
            time.sleep(0.5)
            pyautogui.press('enter')
            return True
        except:
            return False

    def obtener_primer_video_youtube(self, query):
        try:
            import yt_dlp
            with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True}) as ydl:
                info = ydl.extract_info(f"ytsearch:{query}", download=False)
                if info and info.get('entries') and len(info['entries']) > 0:
                    video = info['entries'][0]
                    return video.get('url') or video.get('webpage_url')
        except:
            pass
        return None

    def reproducir_youtube(self, query):
        url = self.obtener_primer_video_youtube(query)
        chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        if url:
            subprocess.Popen([chrome, url])
        else:
            subprocess.Popen([chrome, f"https://www.youtube.com/results?search_query={query}"])

    def reproducir_spotify(self, query, es_mix=False):
        busqueda = f"This Is {query}" if es_mix else query
        os.startfile(f"spotify:search:{busqueda}")
        time.sleep(5)
        try:
            wins = pyautogui.getWindowsWithTitle("Spotify")
            if wins:
                win = wins[0]
                win.activate()
                time.sleep(0.3)
                pyautogui.click(win.left + win.width // 2, win.top + 10)
        except:
            pyautogui.hotkey('alt', 'tab')
        time.sleep(0.5)
        pyautogui.press('enter')
        time.sleep(1)
        pyautogui.press('enter')

    def cargar_gastos(self):
        if not os.path.exists(GASTOS_PATH):
            return []
        try:
            with open(GASTOS_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return []

    def guardar_gastos(self, gastos):
        try:
            with open(GASTOS_PATH, "w", encoding="utf-8") as f:
                json.dump(gastos, f, indent=2, ensure_ascii=False)
            return True
        except:
            return False

    def agregar_gasto(self, monto, categoria="general", descripcion=""):
        gastos = self.cargar_gastos()
        gastos.append({
            "fecha": time.strftime("%Y-%m-%d"),
            "monto": monto,
            "categoria": categoria.lower(),
            "descripcion": descripcion
        })
        return self.guardar_gastos(gastos)

    def total_gastos_mes(self):
        gastos = self.cargar_gastos()
        mes_actual = time.strftime("%Y-%m")
        del_mes = [g for g in gastos if g["fecha"].startswith(mes_actual)]
        total = sum(g["monto"] for g in del_mes)
        return total, del_mes

    def total_gastos_hoy(self):
        gastos = self.cargar_gastos()
        hoy = time.strftime("%Y-%m-%d")
        del_dia = [g for g in gastos if g["fecha"] == hoy]
        total = sum(g["monto"] for g in del_dia)
        return total, del_dia

    def gastos_por_categoria(self, gastos):
        cats = {}
        for g in gastos:
            c = g["categoria"]
            cats[c] = cats.get(c, 0) + g["monto"]
        return cats

    # ── Memoria persistente ──────────────────────────────────────────
    @cached(ttl=1800, maxsize=10)  # Cache memorias por 30 minutos
    def cargar_memorias(self):
        if not os.path.exists(MEMORIA_PATH):
            return {}
        try:
            with open(MEMORIA_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}

    def guardar_memorias(self, memorias):
        try:
            with open(MEMORIA_PATH, "w", encoding="utf-8") as f:
                json.dump(memorias, f, indent=2, ensure_ascii=False)
            return True
        except:
            return False

    def guardar_memoria(self, clave, valor):
        memorias = self.cargar_memorias()
        memorias[clave.lower().strip()] = {"valor": valor, "fecha": time.strftime("%Y-%m-%d %H:%M")}
        return self.guardar_memorias(memorias)

    def recuperar_memoria(self, clave):
        memorias = self.cargar_memorias()
        return memorias.get(clave.lower().strip())

    def eliminar_memoria(self, clave):
        memorias = self.cargar_memorias()
        if clave.lower().strip() in memorias:
            del memorias[clave.lower().strip()]
            self.guardar_memorias(memorias)
            return True
        return False

    def memorias_a_texto(self):
        memorias = self.cargar_memorias()
        if not memorias:
            return ""
        partes = []
        for clave, info in sorted(memorias.items()):
            partes.append(f"- {clave}: {info['valor']}")
        return "\n".join(partes)

    def actualizar_contador_memoria(self):
        try:
            memorias = self.cargar_memorias()
            n = len(memorias)
            self.lbl_memoria.config(text=f"🧠 {n}")
        except:
            pass

    def mostrar_memorias_chat(self, event=None):
        texto = self.memorias_a_texto()
        if texto:
            self.agregar_mensaje_chat("midnight", f"MIS RECUERDOS:\n{texto}")
        else:
            self.agregar_mensaje_chat("midnight", "No tengo recuerdos guardados aún. Di 'recuerda que X' para guardar algo.")

    def menu_memoria(self, event):
        menu = tk.Menu(self.ventana, tearoff=0, bg="#1a0028", fg="#ddaaff",
                       activebackground=MORADO_NEON, activeforeground=NEGRO,
                       font=("Consolas", 9))
        menu.add_command(label="Mostrar recuerdos", command=self.mostrar_memorias_chat)
        menu.add_separator()
        menu.add_command(label="Limpiar toda la memoria", command=self._confirmar_limpiar_memoria)
        menu.add_separator()
        menu.add_command(label="Limpiar historial de chat", command=self._confirmar_limpiar_historial)
        menu.tk_popup(event.x_root, event.y_root)

    def _confirmar_limpiar_memoria(self):
        import tkinter.messagebox as mb
        if mb.askyesno("Limpiar memoria", "¿Borrar todos los recuerdos guardados?", parent=self.ventana):
            self.guardar_memorias({})
            self.actualizar_contador_memoria()
            self.agregar_mensaje_chat("midnight", "Memoria limpiada.", sistema=True)

    def _confirmar_limpiar_historial(self):
        import tkinter.messagebox as mb
        if mb.askyesno("Limpiar historial", "¿Borrar todo el historial de la conversación?\nMidnight ya no recordará lo que hablaron antes.", parent=self.ventana):
            self.limpiar_historial()
            self.chat_text.config(state="normal")
            self.chat_text.delete("1.0", "end")
            self.chat_text.config(state="disabled")
            self.agregar_mensaje_chat("midnight", "Historial limpiado.", sistema=True)

    # ── Historial persistente ─────────────────────────────────────────
    def guardar_historial(self):
        try:
            with open(HISTORIAL_PATH, "w", encoding="utf-8") as f:
                json.dump(historial[-MAX_HISTORIAL*2:], f, indent=2, ensure_ascii=False)
            return True
        except:
            return False

    def cargar_historial(self):
        global historial
        if not os.path.exists(HISTORIAL_PATH):
            return
        try:
            with open(HISTORIAL_PATH, "r", encoding="utf-8") as f:
                datos = json.load(f)
            if isinstance(datos, list):
                historial = datos
        except:
            pass

    def limpiar_historial(self):
        global historial
        historial = []
        try:
            os.remove(HISTORIAL_PATH)
        except:
            pass
        return True

    # ── Cámara ───────────────────────────────────────────────────────
    def capturar_foto(self):
        try:
            cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
            if not cap.isOpened():
                return None
            ret, frame = cap.read()
            cap.release()
            if not ret:
                return None
            ruta = os.path.join(tempfile.gettempdir(), "midnight_foto.jpg")
            cv2.imwrite(ruta, frame)
            return ruta
        except Exception as e:
            print(f"Error cámara: {e}")
            return None

    def analizar_imagen_anthropic(self, ruta_imagen, pregunta="Describe este objeto en detalle. ¿Qué marca y modelo es?"):
        try:
            with open(ruta_imagen, "rb") as f:
                img_bytes = f.read()
            img_b64 = base64.b64encode(img_bytes).decode("utf-8")
            img_type = "image/jpeg"

            return consultar_ollama(
                [{"role": "user", "content": f"[Imagen en base64 omitida] {pregunta}"}],
                ""
            )
        except Exception as e:
            return f"Error al analizar imagen: {e}"

    def verificar_tareas_programadas(self):
        if not self.activo:
            return
        hora_actual = time.strftime("%H:%M")
        for tarea in tareas_programadas:
            if tarea["hora"] == hora_actual and not tarea["ejecutada"]:
                tarea["ejecutada"] = True
                resultado = self.enviar_whatsapp(tarea["contacto"], tarea["mensaje"])
                msg = f"Mensaje enviado a {tarea['contacto']} como programaste."
                self.agregar_mensaje_chat("midnight", msg)
                asyncio.run_coroutine_threadsafe(
                    self.hablar(msg, "es"), self.loop_asyncio)
        self.ventana.after(30000, self.verificar_tareas_programadas)

    def ejecutar_accion(self, texto):
        global total_input_tokens, total_output_tokens, total_peticiones, protocolo_en_creacion
        texto_lower = texto.lower()

        # ══════════════════════════════════════════════════════════════════
        # PANEL SECRETO DE PROTOCOLOS - DETECTAR CÓDIGO
        # ══════════════════════════════════════════════════════════════════

        # Intentar abrir panel con código (solo si es texto corto y sin espacios)
        if len(texto) <= 12 and " " not in texto and not any(c.isspace() for c in texto):
            try:
                from panel_protocolos import abrir_panel_protocolos
                # Intentar abrir con este código
                if abrir_panel_protocolos(texto):
                    # Se abrió el panel - no procesar más
                    return None  # No retornar nada, solo abrió el panel
            except:
                pass  # No es el código, continuar normalmente

        # ══════════════════════════════════════════════════════════════════
        # BÚSQUEDA INTELIGENTE CON RESUMEN
        # ══════════════════════════════════════════════════════════════════

        # Detectar cambio de tema
        if any(cambio in texto_lower for cambio in ["cambiando de tema", "cambia de tema", "otro tema"]):
            self.tema_actual = None
            self.ultimo_resumen = None
            self.esperando_profundizar = False
            return "Ok, cambiando de tema. ¿Qué quieres saber?"

        # Si está esperando respuesta para profundizar
        if self.esperando_profundizar:
            if any(afirmacion in texto_lower for afirmacion in ["sí", "si", "claro", "dale", "profundiza", "más", "mas"]):
                self.esperando_profundizar = False
                if self.tema_actual:
                    respuesta = self.buscar_inteligente(self.tema_actual, profundizar=True)
                    return respuesta
            elif any(negacion in texto_lower for negacion in ["no", "nah", "nop", "luego", "después", "despues"]):
                self.esperando_profundizar = False
                self.tema_actual = None
                return "Ok, si necesitas algo más, avísame."
            # Si no es ni sí ni no, continuar con detección normal

        # ══════════════════════════════════════════════════════════════════
        # BÚSQUEDAS CON NAVEGADOR (comando explícito "busca")
        # ══════════════════════════════════════════════════════════════════

        # Detectar "busca imágenes de X" o "buscar imágenes de X"
        if any(p in texto_lower for p in ["busca imágenes", "buscar imágenes", "buscame imágenes",
                                           "busca imagenes", "buscar imagenes", "buscame imagenes"]):
            query = texto_lower
            for p in ["busca imágenes de", "buscar imágenes de", "buscame imágenes de",
                     "busca imagenes de", "buscar imagenes de", "buscame imagenes de",
                     "busca imágenes", "buscar imágenes", "buscame imágenes",
                     "busca imagenes", "buscar imagenes", "buscame imagenes"]:
                query = query.replace(p, "").strip()
            query = query.strip(" ,¿?¡!")

            if query and len(query) > 2:
                chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
                url_busqueda = f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}&tbm=isch"
                try:
                    subprocess.Popen([chrome, url_busqueda])
                except Exception:
                    webbrowser.open(url_busqueda)
                return f"Abrí Google Imágenes con la búsqueda de {query}."

        # Detectar "busca X" genérico (sin "imágenes")
        elif any(p in texto_lower for p in ["busca ", "buscar ", "buscame ", "búscame "]):
            # Excluir si es parte de crear protocolo
            if not protocolo_en_creacion:
                query = texto_lower
                for p in ["busca ", "buscar ", "buscame ", "búscame "]:
                    query = query.replace(p, "").strip()
                query = query.strip(" ,¿?¡!")

                if query and len(query) > 2:
                    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
                    url_busqueda = f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}"
                    try:
                        subprocess.Popen([chrome, url_busqueda])
                    except Exception:
                        webbrowser.open(url_busqueda)
                    return f"Abrí Google con la búsqueda de {query}."

        # Detectar búsqueda de noticias (caso especial)
        if any(palabra in texto_lower for palabra in ["noticias", "noticia", "últimas noticias", "ultimas noticias", "qué pasó", "que paso"]):
            # Buscar noticias recientes
            query = texto_lower
            for p in ["noticias de", "noticia de", "noticias sobre", "noticia sobre",
                     "últimas noticias", "ultimas noticias", "qué pasó con", "que paso con"]:
                query = query.replace(p, "").strip()
            query = query.strip(" ,¿?¡!")

            if query and len(query) > 2:
                chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
                # Google News con búsqueda
                url_busqueda = f"https://news.google.com/search?q={urllib.parse.quote_plus(query)}"
                try:
                    subprocess.Popen([chrome, url_busqueda])
                except Exception:
                    webbrowser.open(url_busqueda)
                return f"Abrí Google News con noticias sobre: {query}"

        # Detectar preguntas directas (sin "busca") → resumen inteligente
        palabras_pregunta = ["por qué", "porque", "por que", "cómo", "como", "cuándo", "cuando",
                           "dónde", "donde", "quién", "quien", "qué es", "que es", "qué son", "que son"]

        es_pregunta = any(palabra in texto_lower for palabra in palabras_pregunta)

        # Si es una pregunta y NO dice "busca" explícitamente
        if es_pregunta and not protocolo_en_creacion and len(texto.split()) > 2:
            # Verificar que no sea un comando específico (abrir, enviar, etc.)
            comandos_especificos = ["abre", "abrir", "envía", "envia", "manda", "cierra", "cerrar", "busca", "buscar"]
            if not any(cmd in texto_lower for cmd in comandos_especificos):
                print(f"🤔 Pregunta detectada: {texto}")
                respuesta = self.buscar_inteligente(texto, profundizar=False)
                return respuesta

        # ══════════════════════════════════════════════════════════════════
        # SISTEMA DE PROTOCOLOS DINÁMICOS - NUEVO
        # ══════════════════════════════════════════════════════════════════

        # Si estamos en proceso de crear un protocolo
        if protocolo_en_creacion:
            paso = protocolo_en_creacion.get("paso")

            # Paso 2: Usuario explicó qué hace el protocolo
            if paso == "esperando_descripcion":
                descripcion = texto.strip()
                protocolo_en_creacion["descripcion"] = descripcion

                # Detectar tipo de acción
                if any(p in texto_lower for p in ["mensaje", "enviar", "envía", "manda", "whatsapp", "wa"]):
                    protocolo_en_creacion["accion_tipo"] = "mensaje_whatsapp"
                    protocolo_en_creacion["paso"] = "esperando_contacto"
                    return f"Entendido. El protocolo '{protocolo_en_creacion['nombre']}' enviará un mensaje. ¿A quién se lo envío?"

                elif any(p in texto_lower for p in ["abrir", "abre", "abrir aplicación", "app"]):
                    protocolo_en_creacion["accion_tipo"] = "abrir_app"
                    protocolo_en_creacion["paso"] = "esperando_app"
                    return f"Ok. ¿Qué aplicación debo abrir?"

                elif any(p in texto_lower for p in ["buscar", "busca", "investigar", "buscar en"]):
                    protocolo_en_creacion["accion_tipo"] = "buscar"
                    protocolo_en_creacion["paso"] = "esperando_query"
                    return f"Perfecto. ¿Qué debo buscar?"

                else:
                    # Acción genérica
                    protocolo_en_creacion["accion_tipo"] = "personalizado"
                    protocolo_en_creacion["paso"] = "finalizar"
                    proto_mod.crear_protocolo(
                        protocolo_en_creacion["nombre"],
                        descripcion,
                        "personalizado",
                        {"descripcion": descripcion}
                    )
                    nombre = protocolo_en_creacion["nombre"]
                    protocolo_en_creacion = {}
                    return f"Protocolo '{nombre}' creado. Di '{nombre}' para ejecutarlo."

            # Paso 3: Usuario especificó contacto/app/query
            elif paso == "esperando_contacto":
                contacto = texto.strip().title()
                proto_mod.crear_protocolo(
                    protocolo_en_creacion["nombre"],
                    protocolo_en_creacion["descripcion"],
                    "mensaje_whatsapp",
                    {"contacto": contacto, "mensaje": protocolo_en_creacion.get("mensaje", "Hola")}
                )
                nombre = protocolo_en_creacion["nombre"]
                protocolo_en_creacion = {}
                return f"Protocolo '{nombre}' creado. Cuando digas '{nombre}', enviaré un mensaje a {contacto}."

            elif paso == "esperando_app":
                app = texto.strip().lower()
                proto_mod.crear_protocolo(
                    protocolo_en_creacion["nombre"],
                    protocolo_en_creacion["descripcion"],
                    "abrir_app",
                    {"app": app}
                )
                nombre = protocolo_en_creacion["nombre"]
                protocolo_en_creacion = {}
                return f"Protocolo '{nombre}' creado. Di '{nombre}' para abrir {app}."

            elif paso == "esperando_query":
                query = texto.strip()
                proto_mod.crear_protocolo(
                    protocolo_en_creacion["nombre"],
                    protocolo_en_creacion["descripcion"],
                    "buscar",
                    {"query": query}
                )
                nombre = protocolo_en_creacion["nombre"]
                protocolo_en_creacion = {}
                return f"Protocolo '{nombre}' creado. Di '{nombre}' para buscar '{query}'."

        # Crear nuevo protocolo
        if any(p in texto_lower for p in ["crea el protocolo", "crear protocolo", "nuevo protocolo",
                                            "protocolo nuevo", "define protocolo"]):
            # Extraer nombre del protocolo
            nombre_protocolo = ""
            for patron in ["crea el protocolo", "crear protocolo", "nuevo protocolo", "protocolo nuevo", "define protocolo"]:
                if patron in texto_lower:
                    nombre_protocolo = texto_lower.split(patron)[-1].strip()
                    break

            if nombre_protocolo:
                # Verificar si ya existe
                if proto_mod.protocolo_existe(nombre_protocolo):
                    return f"El protocolo '{nombre_protocolo}' ya existe. ¿Quieres reemplazarlo?"

                # Iniciar proceso de creación
                protocolo_en_creacion = {
                    "nombre": nombre_protocolo,
                    "paso": "esperando_descripcion"
                }
                return f"Ok, creando protocolo '{nombre_protocolo}'. ¿En qué consiste? ¿Qué debe hacer?"
            else:
                return "¿Cómo quieres llamar al protocolo? Ejemplo: 'crea el protocolo iter'"

        # Listar protocolos (solo visibles)
        if any(p in texto_lower for p in ["lista los protocolos", "listar protocolos", "qué protocolos tengo",
                                            "que protocolos tengo", "mis protocolos", "protocolos guardados"]):
            protocolos_lista = proto_mod.listar_protocolos_guardados(solo_visibles=True)
            if protocolos_lista:
                lista_texto = "\n".join([f"• {nombre}: {desc}" for nombre, desc in protocolos_lista.items()])
                return f"Protocolos disponibles:\n{lista_texto}"
            else:
                return "No tienes protocolos guardados aún. Di 'crea el protocolo [nombre]' para crear uno."

        # Ejecutar protocolo guardado
        protocolo_info = proto_mod.obtener_protocolo(texto_lower)
        if protocolo_info:
            accion_tipo = protocolo_info.get("accion_tipo")
            parametros = protocolo_info.get("parametros", {})

            if accion_tipo == "mensaje_whatsapp":
                contacto = parametros.get("contacto", "")
                mensaje = parametros.get("mensaje", "Hola")
                if self.enviar_whatsapp(contacto, mensaje):
                    return f"Protocolo '{protocolo_info['nombre']}' ejecutado. Mensaje enviado a {contacto}."
                return "No pude enviar el mensaje."

            elif accion_tipo == "abrir_app":
                app = parametros.get("app", "")
                # Usar la lógica existente de abrir apps
                texto_abrir = f"abre {app}"
                return self.ejecutar_accion(texto_abrir)  # Recursión controlada

            elif accion_tipo == "buscar":
                query = parametros.get("query", "")
                info = self.buscar_web(query)
                if info:
                    return f"Protocolo '{protocolo_info['nombre']}' ejecutado. Resultados: {info[:300]}"

            elif accion_tipo == "personalizado":
                # Protocolo personalizado - ejecutar según la acción específica
                accion = parametros.get("accion", "")

                if accion == "mensaje_whatsapp":
                    contacto = parametros.get("contacto", "")
                    mensaje = parametros.get("mensaje", "Hola")
                    if self.enviar_whatsapp(contacto, mensaje):
                        return f"✅ Protocolo '{protocolo_info['nombre']}' ejecutado. Mensaje enviado a {contacto}."
                    return f"❌ Error al ejecutar protocolo '{protocolo_info['nombre']}': No pude enviar el mensaje."

                elif accion == "abrir_app":
                    app = parametros.get("app", "")
                    texto_abrir = f"abre {app}"
                    return self.ejecutar_accion(texto_abrir)

                elif accion == "buscar":
                    query = parametros.get("query", "")
                    info = self.buscar_web(query)
                    if info:
                        return f"✅ Protocolo '{protocolo_info['nombre']}' ejecutado. Resultados: {info[:300]}"
                    return f"❌ Error al ejecutar protocolo '{protocolo_info['nombre']}': No se encontraron resultados."

                else:
                    return f"⚠️ Protocolo '{protocolo_info['nombre']}': Acción '{accion}' no reconocida."

        # ══════════════════════════════════════════════════════════════════
        # CÓDIGO ORIGINAL DE PROTOCOLOS (mantener por compatibilidad)
        # ══════════════════════════════════════════════════════════════════

        if proto_mod.ejecutar_protocolo(texto_lower):
            return f"Protocolo ejecutado."

        # Crear nuevo protocolo
        if any(p in texto_lower for p in ["crea un protocolo", "nuevo protocolo", 
            "agrega un protocolo", "añade un protocolo", "crear protocolo"]):
            nombre = ""
            accion_desc = texto
            for p in ["crea un protocolo llamado", "nuevo protocolo llamado",
                      "agrega un protocolo llamado", "añade un protocolo llamado",
                      "crear protocolo llamado"]:
                if p in texto_lower:
                    resto = texto_lower.split(p)[-1]
                    partes = resto.split("que")
                    nombre = partes[0].strip()
                    if len(partes) > 1:
                        accion_desc = "que" + partes[1].strip()
                    break
            if nombre:
                accion_pendiente["tipo"] = "crear_protocolo"
                accion_pendiente["nombre"] = nombre
                accion_pendiente["descripcion"] = accion_desc
                # Generar código con Ollama
                prompt = f"""Genera código Python para un protocolo llamado '{nombre}' que {accion_desc}.
El código debe usar estas funciones disponibles:
- subprocess.Popen("app.exe") para abrir apps
- keyboard.send("play/pause media") para música
- keyboard.send("volume up/down") para volumen
- webbrowser.open("url") para abrir sitios web
- os.startfile("ruta") para abrir archivos

Responde SOLO con el código Python de una función llamada 'protocolo_{nombre.replace(' ','_')}' sin explicaciones ni markdown."""
                codigo = consultar_ollama([{"role": "user", "content": prompt}], "Eres un generador de código Python. Responde SOLO con código, sin explicaciones.")
                accion_pendiente["codigo"] = codigo
                return f"Protocolo '{nombre}' generado. Aquí está el código:\n\n{codigo}\n\n¿Lo apruebas? (si/no)"

        # Confirmar protocolo
        if accion_pendiente.get("tipo") == "crear_protocolo":
            nombre = accion_pendiente.get("nombre", "")
            codigo = accion_pendiente.get("codigo", "")
            if any(p in texto_lower for p in ["si", "sí", "yes", "dale", "apruebo", "acepto"]):
                accion_pendiente.clear()
                try:
                    # Agregar al archivo de protocolos
                    nombre_func = f"protocolo_{nombre.replace(' ','_')}"
                    with open(r"C:\asistente\protocolos.py", "a", encoding="utf-8") as f:
                        f.write(f"\n\n{codigo}\n")
                        f.write(f"\nregistrar('{nombre}', {nombre_func})\n")
                    # Recargar el módulo
                    importlib.reload(proto_mod)
                    return f"Protocolo '{nombre}' guardado y activo. Ya puedes usarlo diciendo '{nombre}'."
                except Exception as e:
                    return f"Error al guardar el protocolo: {e}"
            else:
                accion_pendiente.clear()
                return "Protocolo cancelado."

        # Listar protocolos
        if any(p in texto_lower for p in ["lista protocolos", "listar protocolos", 
            "qué protocolos tienes", "que protocolos tienes", "mis protocolos"]):
            lista = proto_mod.listar_protocolos()
            if lista:
                return f"Protocolos activos: {', '.join(lista)}"
            return "No hay protocolos guardados aún."

        # Eliminar protocolo
        if any(p in texto_lower for p in ["elimina el protocolo", "borra el protocolo", 
            "eliminar protocolo", "borrar protocolo"]):
            for p in ["elimina el protocolo", "borra el protocolo", 
                      "eliminar protocolo", "borrar protocolo"]:
                texto_lower = texto_lower.replace(p, "").strip()
            nombre_eliminar = texto_lower.strip()
            if nombre_eliminar:
                return f"Para eliminar protocolos edita manualmente C:\\asistente\\protocolos.py y quita la función '{nombre_eliminar}'."

        if any(p in texto_lower for p in ["envía", "envia", "envías", "manda", "escribe", "dile", "mandar", "enviar", "escribir"]) and not protocolo_en_creacion:

            # Verificar si tiene hora programada
            hora_match = re.search(r'a\s+las?\s+(\d{1,2}(?::\d{2})?)\s*(am|pm|de la mañana|de la tarde|de la noche)?', texto_lower)
            if hora_match:
                hora_str = hora_match.group(1)
                periodo = hora_match.group(2) or ""
                if ":" in hora_str:
                    hora, minuto = map(int, hora_str.split(":"))
                else:
                    hora, minuto = int(hora_str), 0
                if any(p in periodo for p in ["pm", "tarde", "noche"]) and hora != 12:
                    hora += 12
                if any(p in periodo for p in ["am", "mañana"]) and hora == 12:
                    hora = 0
                hora_programada = f"{hora:02d}:{minuto:02d}"
                contacto = ""
                mensaje = ""
                for p in ["envía un mensaje a", "envia un mensaje a", "manda un mensaje a", "escríbele a", "escribele a", "dile a"]:
                    if p in texto_lower:
                        resto = texto_lower.split(p)[-1]
                        partes = resto.split("diciendo")
                        contacto = partes[0].split("a las")[0].strip().title()
                        if len(partes) > 1:
                            mensaje = partes[1].split("a las")[0].strip()
                        break
                if contacto and mensaje:
                    tareas_programadas.append({
                        "hora": hora_programada,
                        "contacto": contacto,
                        "mensaje": mensaje,
                        "ejecutada": False
                    })
                    return f"Listo, le enviaré '{mensaje}' a {contacto} a las {hora_programada}."

            # Si no tiene hora, enviar de inmediato
            partes = texto_lower.replace("por whatsapp", " ").replace("whatsapp", " ").replace("por wa", " ")

            # Patrones de envío de mensaje
            patrones = [
                "envía un mensaje a", "envia un mensaje a", "envía mensaje a", "envia mensaje a",
                "escríbele a", "escribele a", "manda un mensaje a", "mandar un mensaje a",
                "manda mensaje a", "enviar un mensaje a", "escribe un mensaje a",
                "escribir un mensaje a", "dile a", "envía a", "envia a", "manda a",
                "escribe a", "enviar a", "mandar a"
            ]

            for p in patrones:
                partes = partes.replace(p, "|").strip()
            partes = partes.split("|")

            if len(partes) >= 2:
                # Extraer contacto y mensaje
                resto = partes[1].strip()
                contacto = ""
                mensaje = "Hola"

                # Buscar separadores explícitos (diciendo, que, :)
                separador_encontrado = False
                for separador in ["diciendo", "que diga", "que ", ":"]:
                    if separador in resto:
                        partes_msg = resto.split(separador, 1)
                        contacto = partes_msg[0].strip().title()
                        if len(partes_msg) > 1:
                            mensaje = partes_msg[1].strip()
                        separador_encontrado = True
                        break

                # Si no hay separador, forma simple: "envía a Massiel hola"
                if not separador_encontrado:
                    palabras = resto.split()
                    if len(palabras) >= 2:
                        # Primera palabra = contacto, resto = mensaje
                        contacto = palabras[0].title()
                        mensaje = " ".join(palabras[1:])
                    elif len(palabras) == 1:
                        # Solo contacto, mensaje por defecto
                        contacto = palabras[0].title()
                        mensaje = "Hola"

                # Limpiar mensaje de palabras extras
                mensaje = mensaje.replace("por favor", "").replace("porfavor", "").strip()

                if contacto:
                    print(f"📤 Intentando enviar a: {contacto}")
                    print(f"💬 Mensaje: {mensaje}")
                    self.agregar_mensaje_sistema(f"📤 Enviando mensaje a {contacto}...")
                    resultado = self.enviar_whatsapp(contacto, mensaje)
                    print(f"✅ Resultado: {resultado}")
                    if resultado:
                        return "Listo"  # Respuesta simple, el detalle ya está en agregar_mensaje_sistema
                    return "Error al abrir WhatsApp"
                else:
                    return "No entendí a quién quieres enviar el mensaje."

        # ═══════════════════════════════════════════════════════════════
        # COMANDOS DE WHATSAPP MONITOR
        # ═══════════════════════════════════════════════════════════════

        # Responder sí/no cuando hay mensaje pendiente
        if self.pendiente_responder and any(p in texto_lower for p in ["sí", "si", "claro", "dale", "ok", "yes"]):
            contacto, mensaje_original = self.pendiente_responder
            self.pendiente_responder = None
            return f"¿Qué le quieres contestar a {contacto}?"

        elif self.pendiente_responder and any(p in texto_lower for p in ["no", "nop", "nope", "luego", "después"]):
            contacto, _ = self.pendiente_responder
            self.pendiente_responder = None
            return f"Entendido, no le responderé a {contacto} por ahora."

        # Ver mensajes sin abrir WhatsApp
        elif any(p in texto_lower for p in ["quien me escribio", "quién me escribió", "quien escribio",
                                              "quién escribió", "mensajes whatsapp", "quien me escribió",
                                              "quien te escribio", "quién te escribió", "nuevo mensaje",
                                              "nuevos mensajes", "que mensajes tengo", "qué mensajes",
                                              "mensajes nuevos"]):
            if not WHATSAPP_MONITOR_DISPONIBLE:
                webbrowser.open("https://web.whatsapp.com")
                return "⚠️ Monitor de WhatsApp no disponible. Instala Selenium con: pip install selenium\nAbriendo WhatsApp Web..."

            # Mejor abrir WhatsApp Web directamente (más rápido y confiable)
            webbrowser.open("https://web.whatsapp.com")
            return "Abriendo WhatsApp Web para que veas tus mensajes. 📱"

        # Iniciar monitoreo de WhatsApp
        elif any(p in texto_lower for p in ["monitorear whatsapp", "monitorear wa", "activar notificaciones whatsapp",
                                              "iniciar monitoreo", "vigilar whatsapp"]):
            if not WHATSAPP_MONITOR_DISPONIBLE:
                return "⚠️ Monitor de WhatsApp no disponible. Instala Selenium con: pip install selenium"

            if not self.whatsapp_monitor:
                self.whatsapp_monitor = WhatsAppMonitor(callback_notificacion=self.callback_notificacion_whatsapp)
                if self.whatsapp_monitor.iniciar_whatsapp_web():
                    self.whatsapp_monitor.iniciar_monitoreo()
                    self.whatsapp_monitoreando = True
                    return "✅ Monitoreo de WhatsApp iniciado. Te avisaré cuando lleguen mensajes."
                else:
                    return "❌ No pude iniciar WhatsApp Web. Verifica tu conexión."
            else:
                return "⚠️ Ya está monitoreando WhatsApp."

        # Detener monitoreo
        elif any(p in texto_lower for p in ["detener monitoreo", "parar monitoreo", "desactivar notificaciones whatsapp"]):
            if self.whatsapp_monitor:
                self.whatsapp_monitor.detener_monitoreo()
                self.whatsapp_monitoreando = False
                return "⏹️ Monitoreo de WhatsApp detenido."
            else:
                return "⚠️ No hay monitoreo activo."

        abre = any(p in texto_lower for p in ["abre", "abrir", "abriendo", "abrime", "ábrame"])

        if abre and any(p in texto_lower for p in ["spotify"]):
            try:
                os.startfile(os.path.join(os.environ["APPDATA"], "Spotify", "Spotify.exe"))
            except:
                subprocess.Popen("spotify:")
            return "Abriendo Spotify."

        if abre and any(p in texto_lower for p in ["chrome", "google chrome"]):
            subprocess.Popen([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--restore-last-session"])
            return "Abriendo Chrome."

        if abre and any(p in texto_lower for p in ["calculadora"]):
            subprocess.Popen("calc.exe")
            return "Calculadora abierta."

        if abre and any(p in texto_lower for p in ["bloc de notas", "notepad", "bloc"]):
            subprocess.Popen("notepad.exe")
            return "Bloc de notas listo."

        if abre and any(p in texto_lower for p in ["word"]):
            try:
                subprocess.Popen(r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE")
            except:
                subprocess.Popen("WINWORD.EXE")
            return "Abriendo Word."

        if abre and any(p in texto_lower for p in ["excel"]):
            try:
                subprocess.Popen(r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE")
            except:
                subprocess.Popen("EXCEL.EXE")
            return "Abriendo Excel."

        if abre and any(p in texto_lower for p in ["powerpoint", "power point"]):
            try:
                subprocess.Popen(r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE")
            except:
                subprocess.Popen("POWERPNT.EXE")
            return "Abriendo PowerPoint."

        if abre and any(p in texto_lower for p in ["canva"]):
            webbrowser.open("https://www.canva.com")
            return "Abriendo Canva."

        if abre and any(p in texto_lower for p in ["explorador de archivos", "explorador"]):
            subprocess.Popen("explorer.exe")
            return "Explorador abierto."

        if abre and any(p in texto_lower for p in ["instagram", "ig"]):
            webbrowser.open("https://www.instagram.com")
            return "Abriendo Instagram."

        if abre and any(p in texto_lower for p in ["discord"]):
            try:
                os.startfile("discord://")
            except:
                webbrowser.open("https://discord.com/app")
            return "Abriendo Discord."

        if abre and any(p in texto_lower for p in ["steam"]):
            try:
                subprocess.Popen(r"C:\Program Files (x86)\Steam\steam.exe")
            except:
                webbrowser.open("https://store.steampowered.com")
            return "Abriendo Steam."

        if abre and any(p in texto_lower for p in ["whatsapp"]):
            try:
                os.startfile("whatsapp://")
            except:
                webbrowser.open("https://web.whatsapp.com")
            return "Abriendo WhatsApp."

        if abre and any(p in texto_lower for p in ["youtube", "yt"]):
            webbrowser.open("https://www.youtube.com")
            return "YouTube abierto."

        if abre and any(p in texto_lower for p in ["google"]):
            webbrowser.open("https://www.google.com")
            return "Google abierto."

        if abre and any(p in texto_lower for p in ["gemini"]):
            webbrowser.open("https://gemini.google.com")
            return "Gemini abierto."

        if abre and any(p in texto_lower for p in ["claude"]):
            webbrowser.open("https://claude.ai")
            return "Claude abierto."

        if abre and any(p in texto_lower for p in ["terminal", "símbolo del sistema", "simbolo del sistema",
                                                     "cmd", "powershell", "consola", "command prompt"]):
            subprocess.Popen("powershell.exe")
            return "Terminal abierta."

        if abre and any(p in texto_lower for p in ["administrador de tareas", "task manager",
                                                     "administrador", "monitor del sistema"]):
            subprocess.Popen("taskmgr.exe")
            return "Administrador de tareas abierto."

        if abre and any(p in texto_lower for p in ["panel de control", "control panel"]):
            subprocess.Popen("control.exe")
            return "Panel de control abierto."

        if abre and any(p in texto_lower for p in ["teams", "microsoft teams"]):
            try:
                subprocess.Popen(os.path.join(os.environ["LOCALAPPDATA"], 
                    "Microsoft", "Teams", "current", "Teams.exe"))
            except:
                webbrowser.open("https://teams.microsoft.com")
            return "Abriendo Teams."

        if abre and any(p in texto_lower for p in ["zoom"]):
            try:
                subprocess.Popen(os.path.join(os.environ["APPDATA"],
                    "Zoom", "bin", "Zoom.exe"))
            except:
                webbrowser.open("https://zoom.us/join")
            return "Abriendo Zoom."

        if abre and any(p in texto_lower for p in ["netflix"]):
            webbrowser.open("https://www.netflix.com")
            return "Abriendo Netflix."

        if abre and any(p in texto_lower for p in ["twitter", "x"]):
            webbrowser.open("https://www.twitter.com")
            return "Abriendo X."

        if abre and any(p in texto_lower for p in ["tiktok"]):
            webbrowser.open("https://www.tiktok.com")
            return "Abriendo TikTok."

        if abre and any(p in texto_lower for p in ["outlook", "correo"]):
            try:
                subprocess.Popen(os.path.join(
                    r"C:\Program Files\Microsoft Office\root\Office16", "OUTLOOK.EXE"))
            except:
                webbrowser.open("https://outlook.live.com")
            return "Abriendo Outlook."

        if abre and any(p in texto_lower for p in ["vscode", "visual studio code", "visual studio"]):
            try:
                subprocess.Popen(os.path.join(os.environ["LOCALAPPDATA"],
                    "Programs", "Microsoft VS Code", "Code.exe"))
            except:
                subprocess.Popen("code", shell=True)
            return "Abriendo VS Code."

        if abre and any(p in texto_lower for p in ["notion"]):
            webbrowser.open("https://www.notion.so")
            return "Abriendo Notion."

        if abre and any(p in texto_lower for p in ["chatgpt", "chat gpt"]):
            webbrowser.open("https://chat.openai.com")
            return "Abriendo ChatGPT."

        if abre and any(p in texto_lower for p in ["configuración", "settings", "ajustes"]):
            subprocess.Popen(["ms-settings:"], shell=True)
            return "Configuración abierta."

        if abre and any(p in texto_lower for p in ["administrador de dispositivos", "device manager",
                                                     "dispositivos"]):
            subprocess.Popen("devmgmt.msc")
            return "Administrador de dispositivos abierto."

        if abre and any(p in texto_lower for p in ["ejecutar", "run"]):
            subprocess.Popen("rundll32.exe shell32.dll,#61")
            return "Ejecutar abierto."

        if abre and any(p in texto_lower for p in ["carpeta de descargas", "descargas", "downloads"]):
            subprocess.Popen("explorer.exe shell:downloads")
            return "Carpeta de descargas abierta."

        elif any(p in texto_lower for p in ["cierra spotify", "cerrar spotify"]):
            return "Spotify cerrado." if self.cerrar_app("spotify") else "Spotify no estaba abierto."

        elif any(p in texto_lower for p in ["cierra chrome", "cerrar chrome", "cierra google", "cerrar google"]):
            return "Chrome cerrado." if self.cerrar_app("chrome") else "Chrome no estaba abierto."

        elif any(p in texto_lower for p in ["cierra word", "cerrar word"]):
            return "Word cerrado." if self.cerrar_app("word") else "Word no estaba abierto."

        elif any(p in texto_lower for p in ["cierra whatsapp", "cerrar whatsapp"]):
            return "WhatsApp cerrado." if self.cerrar_app("whatsapp") else "WhatsApp no estaba abierto."

        elif any(p in texto_lower for p in ["cierra la pestaña", "cerrar pestaña", "cierra esa pestaña",
                                             "cierra pestaña", "cierra youtube", "cerrar youtube",
                                             "cierra la pagina", "cierra instagram", "cerrar instagram"]):
            self.cerrar_pestana()
            return "Pestaña cerrada."

        elif any(p in texto_lower for p in ["pausa", "pausar"]):
            keyboard.send("play/pause media")
            return "Pausado."

        elif any(p in texto_lower for p in ["continua", "play"]):
            keyboard.send("play/pause media")
            return "Reproduciendo."

        elif any(p in texto_lower for p in ["siguiente cancion", "cambia la cancion", "siguiente"]):
            keyboard.send("next track")
            return "Siguiente canción."

        elif any(p in texto_lower for p in ["cancion anterior", "anterior"]):
            keyboard.send("previous track")
            return "Canción anterior."

        elif any(p in texto_lower for p in ["sube el volumen", "subir volumen", "mas volumen"]):
            for _ in range(5):
                keyboard.send("volume up")
            return "Volumen subido."

        elif any(p in texto_lower for p in ["baja el volumen", "bajar volumen", "menos volumen"]):
            for _ in range(5):
                keyboard.send("volume down")
            return "Volumen bajado."

        elif any(p in texto_lower for p in ["silencio", "mutear"]):
            keyboard.send("volume mute")
            return "Silenciado."

        elif any(p in texto_lower for p in ["sube el brillo", "subir brillo", "mas brillo",
                                              "aumenta el brillo", "más brillo"]):
            subprocess.run("powershell -Command \"(Get-WmiObject -Namespace root\\WMI -Class WmiMonitorBrightnessMethods)[0].WmiSetBrightness(1,100)\"", shell=True)
            return "Brillo al máximo."

        elif any(p in texto_lower for p in ["baja el brillo", "bajar brillo", "menos brillo",
                                              "reduce el brillo", "bajale el brillo"]):
            subprocess.run("powershell -Command \"(Get-WmiObject -Namespace root\\WMI -Class WmiMonitorBrightnessMethods)[0].WmiSetBrightness(1,30)\"", shell=True)
            return "Brillo reducido."

        elif any(p in texto_lower for p in ["brillo al mínimo", "brillo minimo", "mínimo brillo",
                                              "oscurece", "apaga la pantalla", "brillo a 0"]):
            subprocess.run("powershell -Command \"(Get-WmiObject -Namespace root\\WMI -Class WmiMonitorBrightnessMethods)[0].WmiSetBrightness(1,10)\"", shell=True)
            return "Brillo al mínimo."

        elif any(p in texto_lower for p in ["brillo medio", "brillo normal", "brillo al 50"]):
            subprocess.run("powershell -Command \"(Get-WmiObject -Namespace root\\WMI -Class WmiMonitorBrightnessMethods)[0].WmiSetBrightness(1,50)\"", shell=True)
            return "Brillo al 50%."

        # NOTA: Búsquedas genéricas movidas arriba (antes de preguntas directas)
        # para mejor organización y evitar conflictos

        elif any(p in texto_lower for p in ["busca en youtube", "pon en youtube"]):
            query = texto_lower.replace("busca en youtube", "").replace("pon en youtube", "").strip()
            self.reproducir_youtube(query)
            return f"Buscando {query} en YouTube."

        urls = URL_PATTERN.findall(texto)
        if urls:
            url = urls[0]
            contenido = self.fetch_url_content(url)
            if contenido and not contenido.startswith("Error"):
                return f"Contenido de la página: {contenido[:600]}"
            return contenido

        if any(p in texto_lower for p in ["entra a", "entra en", "ve a", "abre esta página", "abre esta pagina",
                                            "abre el sitio", "abre la página", "abre la pagina", "léeme",
                                            "lee esta página", "lee esta pagina", "dime que hay en",
                                            "qué hay en", "que hay en", "entra en la url", "abre url"]):
            query = texto_lower
            for p in ["entra a", "entra en", "ve a", "abre esta página", "abre esta pagina",
                       "abre el sitio", "abre la página", "abre la pagina", "léeme",
                       "lee esta página", "lee esta pagina", "dime que hay en",
                       "qué hay en", "que hay en", "entra en la url", "abre url"]:
                query = query.replace(p, " ").strip()
            query = query.strip(" ,¿?¡!")
            urls_encontradas = URL_PATTERN.findall(query)
            if urls_encontradas:
                url = urls_encontradas[0]
            else:
                query_clean = query.replace(" ", "")
                if "." in query_clean and not query_clean.startswith("http"):
                    url = "https://" + query_clean
                else:
                    url = f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}"
            contenido = self.fetch_url_content(url)
            if contenido and not contenido.startswith("Error"):
                return f"Contenido de la página: {contenido[:600]}"
            return contenido

        if any(p in texto_lower for p in ["más detalles", "mas detalles", "amplía", "amplia", "cuéntame más",
                                            "cuentame mas", "más información", "mas informacion",
                                            "más info", "mas info", "explícame más", "explicame mas",
                                            "dime más", "dime mas", "profundiza", "detalla"]):
            if ultimos_resultados_web:
                urls_a_visitar = [r["url"] for r in ultimos_resultados_web if r.get("url")]
                if urls_a_visitar:
                    contenido_total = ""
                    for url in urls_a_visitar[:2]:
                        texto_pagina = self.fetch_url_content(url, max_chars=2500)
                        if texto_pagina and not texto_pagina.startswith("Error"):
                            contenido_total += f"\n--- Fuente: {url} ---\n{texto_pagina}\n"
                    if contenido_total:
                        return f"Investigando más a fondo:{contenido_total[:1000]}"
            return "No tengo más información almacenada. Puedes darme una URL específica para investigar."

        if any(p in texto_lower for p in ["cuanto he gastado", "cuánto he gastado", "cuanto he consumido",
                                            "cuánto he consumido", "total de gastos", "mis gastos",
                                            "gastos del mes", "gastos del dia", "gastos del día",
                                            "consumo de api", "tokens consumidos", "peticiones api",
                                            "cuántas peticiones", "cuantas peticiones", "consumo de clave",
                                            "como voy de api", "cómo voy de api",
                                            "cuanto me queda", "cuánto me queda", "me queda de api",
                                            "me quedan", "cuanto llevo", "cuánto llevo"]):
            if "api" in texto_lower or "token" in texto_lower or "peticion" in texto_lower or "queda" in texto_lower:
                total = total_input_tokens + total_output_tokens
                restante = max(0, API_LIMIT - total)
                return f"Llevo {total_peticiones} peticiones, {total} tokens usados. Me quedan {restante} tokens disponibles (límite {API_LIMIT})."
            total_hoy, _ = self.total_gastos_hoy()
            total_mes, gastos_mes = self.total_gastos_mes()
            cats = self.gastos_por_categoria(gastos_mes)
            resumen_cat = ", ".join(f"{c}: ${m:,.0f}" for c, m in sorted(cats.items(), key=lambda x: -x[1]))
            return f"Llevas ${total_hoy:,.0f} hoy y ${total_mes:,.0f} este mes. Por categorías: {resumen_cat}."

        # ── Memoria: recordar ────────────────────────────────────────────
        mem_recuerda = re.search(r'recuerda\s+que\s+(.+?)\s*(?:de\s+que|es\s+que|son\s+que|y\s+que|\s+$|$)', texto_lower)
        if not mem_recuerda:
            mem_recuerda = re.search(r'recuerda\s+que\s+(.+)', texto_lower)
        if not mem_recuerda:
            mem_recuerda = re.search(r'guarda\s+que\s+(.+)', texto_lower)
        if not mem_recuerda:
            mem_recuerda = re.search(r'aprende\s+que\s+(.+)', texto_lower)
        if mem_recuerda:
            frase = mem_recuerda.group(1).strip()
            if ":" in frase:
                parts = frase.split(":", 1)
                clave, valor = parts[0].strip(), parts[1].strip()
            elif " es " in frase:
                parts = frase.split(" es ", 1)
                clave, valor = parts[0].strip(), parts[1].strip()
            elif " de " in frase and len(frase.split()) <= 5:
                clave = frase
                valor = "verdad"
            else:
                clave = frase
                valor = frase
            if self.guardar_memoria(clave, valor):
                return f"Ok, recuerdo que {clave}: {valor}."
            return "No pude guardar ese recuerdo."

        # ── Memoria: recordar algo con enlace (recuerda que X = URL/Y) ────
        mem_enlace = re.search(r'recuerda\s+(?:esta\s+)?(?:url|p[áa]gina|sitio|link|enlace|web)\s+(?:de|sobre|para|como)\s+(.+)', texto_lower)
        if mem_enlace:
            item = mem_enlace.group(1).strip()
            urls = URL_PATTERN.findall(texto)
            if urls:
                if self.guardar_memoria(f"enlace {item}", urls[0]):
                    return f"Guardado el enlace de {item}."
            return "No encontré una URL para guardar."

        # ── Memoria: consultar ────────────────────────────────────────────
        mem_consulta = re.search(r'(?:qu[eé]\s+(?:recuerdas|sabes)\s+(?:sobre|de|acerca\s+de)|dime\s+lo\s+que\s+(?:recuerdas|sabes)\s+(?:sobre|de)|recuerdas\s+algo\s+(?:sobre|de|acerca\s+de))\s*(.+)', texto_lower)
        if mem_consulta or any(p in texto_lower for p in ["qué recuerdas sobre", "qué recuerdas de", "qué sabes sobre", "qué sabes de", "recuerdas algo"]):
            if not mem_consulta:
                tema = texto_lower
                for p in ["qué recuerdas sobre", "qué recuerdas de", "qué sabes sobre", "qué sabes de", "recuerdas algo sobre", "recuerdas algo de", "recuerdas algo", "dime lo que sabes de", "dime lo que recuerdas de"]:
                    tema = tema.replace(p, "").strip()
            else:
                tema = mem_consulta.group(1).strip()
            tema = tema.strip(" ,¿?¡!")
            if tema:
                memorias = self.cargar_memorias()
                resultados = []
                for clave, info in memorias.items():
                    if tema in clave or any(p in clave for p in tema.split()):
                        resultados.append(f"- {clave}: {info['valor']}")
                if resultados:
                    return "Recuerdo:\n" + "\n".join(resultados[:5])
                return f"No recuerdo nada sobre {tema}."
            todas = self.memorias_a_texto()
            if todas:
                return f"Esto es lo que recuerdo:\n{todas}"
            return "No tengo recuerdos guardados aún."

        # ── Memoria: listar todo ─────────────────────────────────────────
        if any(p in texto_lower for p in ["qué recuerdas", "que recuerdas", "lista mis recuerdos", "listar recuerdos", "muéstrame lo que recuerdas", "muestrame lo que recuerdas", "todo lo que recuerdas"]):
            texto_mems = self.memorias_a_texto()
            if texto_mems:
                return f"Esto recuerdo:\n{texto_mems}"
            return "Aún no he guardado nada."

        # ── Memoria: olvidar ─────────────────────────────────────────────
        if any(p in texto_lower for p in ["limpia toda la memoria", "borra todos los recuerdos",
                                            "limpia memoria", "reinicia memoria", "reset memoria",
                                            "borra memoria", "elimina todos los recuerdos",
                                            "vacía la memoria", "vacia la memoria"]):
            if self.guardar_memorias({}):
                return "Memoria limpiada por completo."
            return "No pude limpiar la memoria."

        # Estadísticas de rendimiento
        if any(p in texto_lower for p in ["estadísticas", "estadisticas", "rendimiento", "performance",
                                            "reporte de rendimiento", "cómo va el rendimiento",
                                            "como va el rendimiento", "velocidad", "tiempos"]):
            reporte = perf_monitor.report()
            return f"Estadísticas de rendimiento:\n\n{reporte}"

        # Ayuda - Qué puede hacer Midnight
        if any(p in texto_lower for p in ["qué puedes hacer", "que puedes hacer", "ayuda", "help",
                                            "qué sabes hacer", "que sabes hacer", "comandos", "guía",
                                            "guia", "cómo te uso", "como te uso", "qué haces",
                                            "que haces", "para qué sirves", "para que sirves"]):
            ayuda = """🌙 **MIDNIGHT - GUÍA RÁPIDA**

📱 **WHATSAPP:**
• "¿Qué mensajes me han enviado?" - Ve mensajes sin abrir WhatsApp
• "Envía mensaje a [persona] diciendo [texto]" - Enviar mensaje
• "Monitorear WhatsApp" - Activar notificaciones automáticas

🌐 **BÚSQUEDAS:**
• "Busca [tema]" - Buscar en internet
• "Resume [URL]" - Resumir página web
• "Noticias sobre [tema]" - Buscar noticias

📂 **APLICACIONES:**
• "Abre [app]" - Spotify, Chrome, Word, Excel, etc.
• "Cierra [app]" - Cerrar aplicación

💾 **MEMORIA:**
• "Recuerda que [info]" - Guardar información
• "¿Qué recuerdas de [tema]?" - Consultar memoria
• "Muéstrame tus memorias" - Ver todas

🎯 **PROTOCOLOS:**
• "Crea el protocolo [nombre]" - Crear comando personalizado
• "Lista los protocolos" - Ver protocolos creados
• "[nombre]" - Ejecutar protocolo

⚙️ **SISTEMA:**
• "Toma una foto" - Usar cámara y reconocer objetos
• "Estadísticas" - Ver rendimiento
• "Pausa/Reanuda/Cancela" - Controlar procesamiento

💡 **CONVERSACIÓN:**
Solo pregúntame lo que necesites y yo te ayudo.

📄 **Más info:** Lee README.md"""
            return ayuda

        mem_olvida = re.search(r'(?:olvida|borra|elimina)\s+(?:que\s+|lo\s+de\s+|el\s+recuerdo\s+de\s+)?(.+)', texto_lower)
        if mem_olvida:
            tema = mem_olvida.group(1).strip()
            if self.eliminar_memoria(tema):
                return f"Ok, olvidé {tema}."
            return f"No encontré nada que coincida con {tema}."

        # ── Borrar historial de conversación ─────────────────────────────
        if any(p in texto_lower for p in ["limpia el historial", "borra el historial", "limpia historial",
                                            "borra historial", "reinicia conversación", "reinicia conversacion",
                                            "borra conversación", "borra conversacion", "nueva conversación",
                                            "nueva conversacion", "empezar de nuevo", "limpiar historial"]):
            self.limpiar_historial()
            self.chat_text.config(state="normal")
            self.chat_text.delete("1.0", "end")
            self.chat_text.config(state="disabled")
            self.agregar_mensaje_chat("midnight", "Historial borrado. Empezamos de cero.", sistema=True)
            return "Listo, empecé de cero. ¿En qué necesitas ayuda?"

        # ── Cámara: tomar foto y reconocer ───────────────────────────────
        if any(p in texto_lower for p in ["toma una foto", "saca una foto", "toma foto", "saca foto",
                                           "reconoce esto", "reconocer", "usa la cámara", "usa la camara",
                                           "qué es esto", "que es esto", "foto", "cámara", "camara",
                                           "qué objeto", "que objeto", "identifica"]) and \
           any(p in texto_lower for p in ["foto", "cámara", "camara", "reconoce", "reconocer",
                                           "identifica", "objeto", "esto", "captura"]):
            ruta_foto = self.capturar_foto()
            if not ruta_foto:
                return "No pude acceder a la cámara. ¿Está conectada?"
            resultado = self.analizar_imagen_anthropic(ruta_foto)
            try:
                os.remove(ruta_foto)
            except:
                pass
            if resultado and not resultado.startswith("Error"):
                # También guardarlo en memoria para referencia futura
                if any(p in texto_lower for p in ["marca", "modelo", "celular", "teléfono", "telefono", "computador", "pc", "laptop"]):
                    self.guardar_memoria("último objeto visto", resultado[:200])
                return resultado
            return resultado

        gasto_match = re.search(r'(?:gast[eé]|gast[eé]|registr[oa]|añad[oe]|a[ñn]ad[oe]|gastar|meter|gasto de)\s*(?:\$|€|eur|usd|pesos|colones|d[óo]lares)?\s*(\d+[.,]?\d*)\s*(?:\$|€|eur|usd|pesos|colones|d[óo]lares)?\s*(?:en|de|por|para)\s*(.+)', texto_lower)
        if gasto_match:
            monto = float(gasto_match.group(1).replace(",", "."))
            descripcion = gasto_match.group(2).strip().split(" y ")[0][:50]
            categoria = descripcion
            if self.agregar_gasto(monto, categoria, descripcion):
                return f"Registrado: ${monto:,.0f} en {descripcion}."
            return "No pude registrar el gasto."

        # ── Detección de productos/artículos para comprar ────────────────
        palabras_compra = ["comprar", "precio de", "cuánto cuesta", "cuanto cuesta",
                           "dónde compro", "donde compro", "conseguir", "adquirir",
                           "quiero un", "quiero una", "busco un", "busco una",
                           "cuánto vale", "cuanto vale", "dónde venden", "donde venden",
                           "quiero comprar", "necesito comprar", "cotizar"]
        if any(p in texto_lower for p in palabras_compra):
            producto = texto_lower
            for p in palabras_compra + ["el", "la", "los", "las", "un", "una"]:
                producto = producto.replace(p, " ").strip()
            producto = " ".join(producto.split())[:60]
            if producto and len(producto) > 2:
                accion_pendiente["tipo"] = "compra"
                accion_pendiente["producto"] = producto
                return f"¿Quieres que abra dónde puedes comprar {producto}?"

        # ── Respuesta a confirmación de compra ───────────────────────────
        if accion_pendiente.get("tipo") == "compra":
            producto = accion_pendiente.get("producto", "")
            if any(p in texto_lower for p in ["sí", "si", "yes", "dale", "claro", "abre", "muéstrame", "muestrame"]):
                accion_pendiente.clear()
                chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
                url_mercado = f"https://www.mercadolibre.com.co/search?q={urllib.parse.quote_plus(producto)}"
                url_amazon = f"https://www.amazon.com/s?k={urllib.parse.quote_plus(producto)}"
                try:
                    subprocess.Popen([chrome, url_mercado])
                    time.sleep(0.5)
                    subprocess.Popen([chrome, url_amazon])
                except Exception:
                    webbrowser.open(url_mercado)
                return f"Abrí MercadoLibre y Amazon con resultados para {producto}."
            else:
                accion_pendiente.clear()

        # Detectar tarea programada
        hora_match = re.search(r'a\s+las?\s+(\d{1,2}(?::\d{2})?)\s*(am|pm|de la mañana|de la tarde|de la noche)?', texto_lower)
        if hora_match and any(p in texto_lower for p in ["envia", "envía", "manda", "escribe", "dile", "enviar", "mandar"]):
            hora_str = hora_match.group(1)
            periodo = hora_match.group(2) or ""
            if ":" in hora_str:
                hora, minuto = map(int, hora_str.split(":"))
            else:
                hora, minuto = int(hora_str), 0
            if any(p in periodo for p in ["pm", "tarde", "noche"]) and hora != 12:
                hora += 12
            if any(p in periodo for p in ["am", "mañana"]) and hora == 12:
                hora = 0
            hora_programada = f"{hora:02d}:{minuto:02d}"
            contacto = ""
            mensaje = ""
            for p in ["envía un mensaje a", "envia un mensaje a", "manda un mensaje a", "escríbele a", "escribele a", "dile a"]:
                if p in texto_lower:
                    resto = texto_lower.split(p)[-1]
                    partes = resto.split("diciendo")
                    contacto = partes[0].split("a las")[0].strip().title()
                    if len(partes) > 1:
                        mensaje = partes[1].split("a las")[0].strip()
                    break
            if contacto and mensaje:
                tareas_programadas.append({
                    "hora": hora_programada,
                    "contacto": contacto,
                    "mensaje": mensaje,
                    "ejecutada": False
                })
                return f"Listo, le enviaré '{mensaje}' a {contacto} a las {hora_programada}."

        return None

    async def procesar_comando(self, texto):
        global historial, accion_pendiente, procesamiento_pausado, procesamiento_activo
        try:
            # Verificar si el procesamiento está pausado
            while procesamiento_pausado:
                await asyncio.sleep(0.5)  # Esperar mientras está pausado

            # Verificar si fue cancelado
            if not procesamiento_activo:
                procesamiento_activo = True  # Restaurar para próxima petición
                return

            texto_lower = texto.lower()
            idioma = self.detectar_idioma(texto)

            # Muestra en chat el mensaje del usuario (si no fue ya añadido por voz manual)
            # Solo desde texto escrito; el de voz ya lo agrega _escucha_manual / bucle_asistente
            # Lo manejamos con un flag para no duplicar
            if not getattr(self, "_chat_usuario_ya_agregado", False):
                self.agregar_mensaje_chat("usuario", texto)
            self._chat_usuario_ya_agregado = False

            self.procesando = True
            self._set_estado("procesando")

            async def _responder(respuesta_texto, lang="es"):
                self.agregar_mensaje_chat("midnight", respuesta_texto)
                self._set_estado("hablando")
                await self.hablar(respuesta_texto, lang)
                self._set_estado("espera")

            if accion_pendiente:
                tipo = accion_pendiente.get("tipo")
                artista = accion_pendiente.get("artista", "")
                accion_pendiente = {}

                if tipo == "spotify":
                    if any(p in texto_lower for p in ["mix", "mezcla", "playlist", "cualquiera", "lo que sea"]):
                        self.reproducir_spotify(artista, es_mix=True)
                        respuesta = f"Poniendo un mix de {artista.title()}."
                    else:
                        cancion = texto.strip()
                        self.reproducir_spotify(f"{artista} {cancion}")
                        respuesta = f"Poniendo {cancion} de {artista.title()}."
                    await _responder(respuesta, "es")
                    return

                elif tipo == "youtube":
                    if any(p in texto_lower for p in ["no", "cualquiera", "lo que sea", "un video"]):
                        self.reproducir_youtube(artista)
                        respuesta = f"Poniendo un video de {artista.title()}."
                    else:
                        video = texto.strip()
                        self.reproducir_youtube(f"{artista} {video}")
                        respuesta = f"Buscando {video} de {artista.title()}."
                    await _responder(respuesta, "es")
                    return

            print(f"\n🔍 DEBUG - procesar_comando()")
            print(f"   Texto: '{texto}'")
            accion = self.ejecutar_accion(texto)
            print(f"   Acción retornada: {accion}")
            if accion:
                print(f"   ✅ Ejecutando acción, NO pasará por Ollama")
                await _responder(accion, idioma)
                return
            print(f"   ⚠️ No hay acción, pasará por Ollama...")

            if any(p in texto_lower for p in ["dj", "modo dj", "aleatorio", "random", "azar",
                                               "sorpresa", "pon algo", "pon música", "pon musica",
                                               "ponme algo", "ponme música", "ponme musica"]):
                playlists_random = [
                    "música popular 2025", "latin hits", "electro", "pop latino",
                    "rock en español", "música para programar", "chill",
                    "dembow", "reggaeton", "música alegre"
                ]
                genero = random.choice(playlists_random)
                self.reproducir_spotify(genero, es_mix=False)
                await _responder(f"Poniendo {genero}. ¡Que disfrutes!", "es")
                return

            if any(p in texto_lower for p in ["pon", "poner", "reproduce", "reproducir", "escucha"]) and \
               not any(p in texto_lower for p in ["youtube", "video"]):
                artista = texto_lower
                for p in ["pon musica de", "pon música de", "poner musica de", "reproduce musica de",
                          "pon", "poner", "reproduce", "reproducir", "escucha", "musica", "música",
                          "de", "al", "artista", "en spotify", "spotify", "dj"]:
                    artista = artista.replace(p, " ").strip()
                artista = " ".join(artista.split())
                if artista and len(artista) > 1:
                    accion_pendiente = {"tipo": "spotify", "artista": artista}
                    await _responder(f"¿Quieres una canción específica de {artista.title()} o prefieres un mix?", "es")
                    return

            if any(p in texto_lower for p in ["pon un video", "video de", "youtuber"]) or \
               ("youtube" in texto_lower and any(p in texto_lower for p in ["pon", "reproduce", "ver"])):
                artista = texto_lower
                for p in ["pon un video de", "video de", "reproduce un video de", "pon", "poner",
                          "reproduce", "reproducir", "video", "en youtube", "youtube", "youtuber", "de", "al"]:
                    artista = artista.replace(p, " ").strip()
                artista = " ".join(artista.split())
                if artista and len(artista) > 1:
                    accion_pendiente = {"tipo": "youtube", "artista": artista}
                    await _responder(f"¿Quieres ver un video específico de {artista.title()} o cualquier video suyo?", "es")
                    return

            necesita_web = any(p in texto_lower for p in [
                "clima", "temperatura", "tiempo en", "noticias", "que paso",
                "precio", "dolar", "dollar", "peso", "tasa", "cambio", "cotizacion",
                "quien es", "donde queda", "cuando fue", "ultimo", "hoy", "ahora",
                "actualmente", "reciente", "hora en", "que hora es en", "hora actual",
                "busca", "buscar", "investiga", "dime sobre", "qué sabes", "que sabes",
                "quien fue", "quién fue", "qué es", "que es", "qué significa", "que significa",
                "cuándo", "cuando", "dónde", "donde", "por qué", "porque", "cómo", "como"
            ]) or "?" in texto

            contexto_web = ""
            if necesita_web:
                self.agregar_mensaje_chat("midnight", "Buscando...", sistema=True)
                info = self.buscar_web(texto)
                if info:
                    contexto_web = (
                        f"\n[DATOS DE INTERNET]:\n{info[:800]}\n"
                        f"\nINSTRUCCIÓN ESPECIAL: Haz un resumen MUY corto (máximo 3 oraciones) "
                        f"de lo más importante. Al final pregunta: '¿Quieres saber más sobre este tema?'\n"
                    )
                    accion_pendiente["tipo"] = "seguimiento_web"
                    accion_pendiente["tema"] = texto
            # ── Inyectar memorias relevantes ──────────────────────────────
            contexto_memoria = ""
            memorias = self.cargar_memorias()
            if memorias:
                mem_relevantes = []
                for clave, info in memorias.items():
                    if any(p in texto_lower for p in clave.split()) or \
                       any(p in texto_lower for p in info.get("valor", "").lower().split()):
                        mem_relevantes.append(f"- {clave}: {info['valor']}")
                if mem_relevantes:
                    contexto_memoria = "\n[MIS RECUERDOS — usa esta info si es relevante]:\n" + "\n".join(mem_relevantes[:5]) + "\n"

            historial.append({"role": "user", "content": f"{contexto_memoria}{contexto_web}{texto}"})
            if len(historial) > MAX_HISTORIAL * 2:
                historial = historial[-(MAX_HISTORIAL * 2):]

            global total_input_tokens, total_output_tokens, total_peticiones
            texto_respuesta = consultar_ollama(historial, SISTEMA)
            historial.append({"role": "assistant", "content": texto_respuesta})
            # Autoaprendizaje — guardar conocimiento nuevo
            if any(p in texto_lower for p in ["codigo", "código", "función", "funcion", 
                "programar", "python", "javascript", "algoritmo", "error", "bug",
                "como se hace", "cómo se hace", "explica", "enseña", "ensena"]):
                clave_mem = f"aprendizaje_{time.strftime('%Y%m%d_%H%M%S')}"
                resumen = texto_respuesta[:300] if len(texto_respuesta) > 300 else texto_respuesta
                self.guardar_memoria(clave_mem, f"Tema: {texto[:100]} | Respuesta: {resumen}")
                self.actualizar_contador_memoria()

            await _responder(texto_respuesta, idioma)

            # ── Auto-guardar ─────────────────────────────────────────────
            self.guardar_historial()
            self.actualizar_contador_memoria()

        except Exception as e:
            if "529" in str(e) or "overloaded" in str(e).lower():
                msg = "Estoy saturado ahora mismo. Intenta en un momento."
            elif "429" in str(e):
                msg = "Alcancé el límite por ahora. Espera un momento."
            else:
                msg = f"Error: {e}"
            self.agregar_mensaje_chat("midnight", msg)
            self._set_estado("hablando")
            await self.hablar(msg, "es")
            self._set_estado("espera")

    def escuchar_comando(self):
        recognizer = sr.Recognizer()
        try:
            duracion = 6
            samplerate = 16000
            audio_data = sd.rec(int(duracion * samplerate), samplerate=samplerate, channels=1, dtype='int16')
            sd.wait()
            audio_bytes = audio_data.tobytes()
            audio = sr.AudioData(audio_bytes, samplerate, 2)
            texto = recognizer.recognize_google(audio, language="es-CO")
            print(f"Tu: {texto}")
            return texto
        except:
            return None

    def escuchar_palabra_clave(self):
        recognizer = sr.Recognizer()
        try:
            duracion = 4
            samplerate = 16000
            audio_data = sd.rec(int(duracion * samplerate), samplerate=samplerate, channels=1, dtype='int16')
            sd.wait()
            audio_bytes = audio_data.tobytes()
            audio = sr.AudioData(audio_bytes, samplerate, 2)
            texto = recognizer.recognize_google(audio, language="es-CO").lower()
            return "midnight" in texto
        except:
            pass
        return False

    async def bucle_asistente(self):
        self._set_estado("espera")
        while self.activo:
            detectado = await self.loop_asyncio.run_in_executor(None, self.escuchar_palabra_clave)
            if detectado and self.activo:
                self._set_estado("escuchando")
                await self.hablar("Dime.", "es")
                self.escuchando = True
                texto = await self.loop_asyncio.run_in_executor(None, self.escuchar_comando)
                self.escuchando = False
                if texto and self.activo:
                    if "salir" in texto.lower():
                        self.agregar_mensaje_chat("midnight", "Hasta luego.")
                        await self.hablar("Hasta luego.")
                        self.cerrar()
                        return
                    self.agregar_mensaje_chat("usuario", texto)
                    self._chat_usuario_ya_agregado = True
                    self.procesando = True
                    await self.procesar_comando(texto)
                    self.procesando = False
                self._set_estado("espera")

    def _ejecutar_loop(self):
        asyncio.set_event_loop(self.loop_asyncio)
        async def iniciar():
            # Cargar historial persistente
            self.cargar_historial()
            self.actualizar_contador_memoria()
            n_msgs = len(historial) // 2
            if n_msgs > 0:
                self.agregar_mensaje_chat("midnight", f"Historial recuperado ({n_msgs} mensajes anteriores).", sistema=True)
            msg_bienvenida = "Midnight activo. Di mi nombre cuando me necesites."
            self.agregar_mensaje_chat("midnight", msg_bienvenida, sistema=True)
            await self.hablar(msg_bienvenida)
            await self.bucle_asistente()
        self.loop_asyncio.run_until_complete(iniciar())

    def ejecutar(self):
        try:
            self.ventana.mainloop()
        except:
            pass


def ya_hay_instancia():
    if not os.path.exists(INSTANCE_LOCK):
        return False
    try:
        with open(INSTANCE_LOCK) as f:
            pid = int(f.read().strip())
        if psutil.pid_exists(pid):
            return True
    except:
        pass
    try:
        os.remove(INSTANCE_LOCK)
    except:
        pass
    return False


def main():
    if ya_hay_instancia():
        return
    with open(INSTANCE_LOCK, "w") as f:
        f.write(str(os.getpid()))
    try:
        ventana = VentanaMidnight()
        ventana.ejecutar()
    finally:
        try:
            os.remove(INSTANCE_LOCK)
        except:
            pass

if __name__ == "__main__":
    main()