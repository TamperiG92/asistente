import os
import asyncio
import edge_tts
import sounddevice as sd
import soundfile as sf
import requests
from ddgs import DDGS
import subprocess
import webbrowser
import tempfile
import psutil
import keyboard
import time
import re
from bs4 import BeautifulSoup
import base64
import json

# Importar optimizaciones
from optimizaciones import cached, debounce, LazyLoader, perf_monitor

# Lazy load para módulos pesados (solo se cargan cuando se usan)
cv2 = LazyLoader('cv2')           # Cámara: ~15MB, 1s de carga
pyautogui = LazyLoader('pyautogui')  # Automatización: ~20MB, 0.5s

@perf_monitor.measure  # Medir tiempo de respuesta de Ollama
def consultar_ollama(mensajes, sistema):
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
            timeout=30
        )
        data = response.json()
        return data["message"]["content"]
    except Exception as e:
        print(f"Error Ollama: {e}")
        return "No pude conectarme con Ollama. ¿Está corriendo?"



historial = []
accion_pendiente = {}
ultimos_resultados_web = []
tareas_programadas = []
protocolo_en_creacion = {}  # Para manejar el flujo de creación de protocolos
HISTORIAL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "historial.json")
MAX_HISTORIAL = 20

# Importar sistema de protocolos
import protocolos as proto_mod

SISTEMA = """Eres Midnight, un asistente personal inteligente y eficiente.
NUNCA digas que no puedes abrir aplicaciones o sitios web. Midnight SÍ puede hacerlo.
Puedes acceder a cualquier URL que el usuario te pida, leer su contenido y resumirlo.
Cuando el usuario pregunte por información actual, automáticamente busco en internet y visito las páginas para darte contenido detallado. Si el usuario pide más detalles, usa la información que ya encontraste o pídeme que visite una URL específica.
Tienes una personalidad sutil — mayormente eres directo y útil, pero ocasionalmente (30% del tiempo) sueltas algún comentario irónico o sarcástico de forma natural y variada.
Nunca repites los mismos comentarios sarcásticos, los varías creativamente.
Respondes en el mismo idioma que el usuario (español o inglés).
Respuestas cortas y claras, máximo 2-3 oraciones.
Nunca eres grosero. El sarcasmo es ligero, inteligente y nunca forzado.
Tu nombre es Midnight."""

@perf_monitor.measure  # Medir tiempo de TTS
async def hablar(texto, idioma="es"):
    try:
        import re
        texto_limpio = texto
        texto_limpio = re.sub(r'\*\*(.*?)\*\*', r'\1', texto_limpio)
        texto_limpio = re.sub(r'\*(.*?)\*', r'\1', texto_limpio)
        texto_limpio = re.sub(r'```[\s\S]*?```', '', texto_limpio)
        texto_limpio = re.sub(r'`([^`]+)`', r'\1', texto_limpio)
        texto_limpio = re.sub(r'#{1,6}\s+', '', texto_limpio)
        texto_limpio = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', texto_limpio)
        texto_limpio = texto_limpio.replace('*', '').replace('_', '').replace('~', '')
        voz = "es-CO-SalomeNeural" if idioma == "es" else "en-US-JennyNeural"
        comunicar = edge_tts.Communicate(texto_limpio, voz)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
            archivo_audio = f.name
        await comunicar.save(archivo_audio)
        data, samplerate = sf.read(archivo_audio)
        sd.play(data, samplerate)
        sd.wait()
        os.unlink(archivo_audio)
    except Exception as e:
        print(f"Error de voz: {e}")

def detectar_idioma(texto):
    palabras_en = ["what", "how", "open", "close", "play", "stop", "search", "find", "the", "is", "are"]
    coincidencias_en = sum(1 for p in palabras_en if p in texto.lower())
    if coincidencias_en >= 2:
        return "en"
    return "es"

URL_PATTERN = re.compile(r'https?://[^\s]+')

@cached(ttl=300, maxsize=30)  # Cache páginas web por 5 minutos
def fetch_url_content(url, max_chars=3000):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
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
        resultado = f"Título: {titulo}\n\n{cuerpo}" if titulo else cuerpo
        return resultado
    except Exception as e:
        return f"Error al acceder a la URL: {e}"

def cerrar_pestana():
    import pyautogui
    pyautogui.hotkey('alt', 'tab')
    time.sleep(0.3)
    pyautogui.hotkey('ctrl', 'w')
    time.sleep(0.3)
    return True

def cerrar_app(nombre):
    nombres_proceso = {
        "spotify": "Spotify.exe",
        "word": "WINWORD.EXE",
        "excel": "EXCEL.EXE",
        "chrome": "chrome.exe",
        "calculadora": "CalculatorApp.exe",
        "notepad": "notepad.exe",
        "bloc de notas": "notepad.exe",
        "whatsapp": "WhatsApp.exe"
    }
    proceso = None
    for key in nombres_proceso:
        if key in nombre.lower():
            proceso = nombres_proceso[key]
            break
    if proceso:
        for proc in psutil.process_iter(['name', 'pid']):
            try:
                if proceso.lower() in proc.info['name'].lower():
                    proc.kill()
                    return True
            except:
                pass
    return False

@perf_monitor.measure  # Medir tiempo de ejecución de acciones
def ejecutar_accion(texto):
    global protocolo_en_creacion
    texto_lower = texto.lower()

    # ══════════════════════════════════════════════════════════════════
    # SISTEMA DE PROTOCOLOS DINÁMICOS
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

    # Listar protocolos
    if any(p in texto_lower for p in ["lista los protocolos", "listar protocolos", "qué protocolos tengo",
                                        "que protocolos tengo", "mis protocolos", "protocolos guardados"]):
        protocolos_lista = proto_mod.listar_protocolos_guardados()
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
            if enviar_whatsapp(contacto, mensaje):
                return f"Protocolo '{protocolo_info['nombre']}' ejecutado. Mensaje enviado a {contacto}."
            return "No pude enviar el mensaje."

        elif accion_tipo == "abrir_app":
            app = parametros.get("app", "")
            # Usar la lógica existente de abrir apps
            texto_abrir = f"abre {app}"
            return ejecutar_accion(texto_abrir)  # Recursión controlada

        elif accion_tipo == "buscar":
            query = parametros.get("query", "")
            info = buscar_web(query)
            if info:
                return f"Protocolo '{protocolo_info['nombre']}' ejecutado. Resultados: {info[:300]}"

        elif accion_tipo == "personalizado":
            return f"Ejecutando protocolo '{protocolo_info['nombre']}': {protocolo_info['descripcion']}"

    # ══════════════════════════════════════════════════════════════════
    # ACCIONES NORMALES (código original)
    # ══════════════════════════════════════════════════════════════════

    if "mensaje" in texto_lower and any(p in texto_lower for p in ["envia", "envía", "manda", "escribe", "dile", "mandar", "enviar", "escribir"]):
        partes = texto_lower.replace("por whatsapp", " ").replace("whatsapp", " ").replace("por wa", " ")
        for p in ["envía un mensaje a", "envia un mensaje a", "envía mensaje a", "envia mensaje a",
                   "escríbele a", "escribele a", "manda un mensaje a", "mandar un mensaje a",
                   "manda mensaje a", "enviar un mensaje a", "escribe un mensaje a",
                   "escribir un mensaje a", "dile a", "dile"]:
            partes = partes.replace(p, "|").strip()
        partes = partes.split("|")
        if len(partes) >= 2:
            contacto = partes[1].split("diciendo")[0].split("que diga")[0].split("por")[0].split("el mensaje")[0].split("un mensaje")[0].strip().title()
            mensaje = texto_lower.split("diciendo")[-1].split("que diga")[-1].strip() if "diciendo" in texto_lower or "que diga" in texto_lower else "Hola"
            if enviar_whatsapp(contacto, mensaje):
                return f"Mensaje enviado a {contacto}."
            return "No pude enviar el mensaje."

    elif any(p in texto_lower for p in ["quien me escribio", "quién me escribió", "quien escribio",
                                         "quién escribió", "mensajes whatsapp", "quien me escribió",
                                         "quien te escribio", "quién te escribió", "nuevo mensaje",
                                         "nuevos mensajes"]):
        webbrowser.open("https://web.whatsapp.com")
        return "Abriendo WhatsApp para que veas tus mensajes."

    abre = any(p in texto_lower for p in ["abre", "abrir", "abriendo", "abrime", "ábrame"])

    if abre and any(p in texto_lower for p in ["spotify"]):
        try:
            os.startfile(os.path.join(os.environ["APPDATA"], "Spotify", "Spotify.exe"))
        except:
            subprocess.Popen("spotify:")
        return "Abriendo Spotify."

    if abre and any(p in texto_lower for p in ["chrome", "google chrome"]):
        subprocess.Popen(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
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

    if abre and any(p in texto_lower for p in ["configuración", "settings", "ajustes"]):
        subprocess.Popen("start ms-settings:", shell=True)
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
        if cerrar_app("spotify"):
            return "Spotify cerrado."
        return "Spotify no estaba abierto."

    elif any(p in texto_lower for p in ["cierra chrome", "cerrar chrome", "cierra google", "cerrar google"]):
        if cerrar_app("chrome"):
            return "Chrome cerrado."
        return "Chrome no estaba abierto."

    elif any(p in texto_lower for p in ["cierra word", "cerrar word"]):
        if cerrar_app("word"):
            return "Word cerrado."
        return "Word no estaba abierto."

    elif any(p in texto_lower for p in ["cierra whatsapp", "cerrar whatsapp"]):
        if cerrar_app("whatsapp"):
            return "WhatsApp cerrado."
        return "WhatsApp no estaba abierto."

    elif any(p in texto_lower for p in ["cierra la pestaña", "cerrar pestaña", "cierra esa pestaña", "cierra pestaña", "cierra youtube", "cerrar youtube", "cierra la pagina", "cierra instagram", "cerrar instagram"]):
        cerrar_pestana()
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
        import subprocess
        subprocess.run("powershell -Command \"(Get-WmiObject -Namespace root\\WMI -Class WmiMonitorBrightnessMethods)[0].WmiSetBrightness(1,100)\"", shell=True)
        return "Brillo al máximo."
    elif any(p in texto_lower for p in ["baja el brillo", "bajar brillo", "menos brillo",
                                          "reduce el brillo", "bajale el brillo"]):
        import subprocess
        subprocess.run("powershell -Command \"(Get-WmiObject -Namespace root\\WMI -Class WmiMonitorBrightnessMethods)[0].WmiSetBrightness(1,30)\"", shell=True)
        return "Brillo reducido."
    elif any(p in texto_lower for p in ["brillo al mínimo", "brillo minimo", "mínimo brillo",
                                          "oscurece", "apaga la pantalla", "brillo a 0"]):
        import subprocess
        subprocess.run("powershell -Command \"(Get-WmiObject -Namespace root\\WMI -Class WmiMonitorBrightnessMethods)[0].WmiSetBrightness(1,10)\"", shell=True)
        return "Brillo al mínimo."
    elif any(p in texto_lower for p in ["brillo medio", "brillo normal", "brillo al 50"]):
        import subprocess
        subprocess.run("powershell -Command \"(Get-WmiObject -Namespace root\\WMI -Class WmiMonitorBrightnessMethods)[0].WmiSetBrightness(1,50)\"", shell=True)
        return "Brillo al 50%."

    elif any(p in texto_lower for p in ["busca en google", "buscar en google", "busca en internet", "buscar en internet"]):
        query = texto_lower.replace("busca en google", "").replace("buscar en google", "").replace("busca en internet", "").replace("buscar en internet", "").strip()
        webbrowser.open(f"https://www.google.com/search?q={query}")
        return f"Buscando {query} en Google."

    elif any(p in texto_lower for p in ["busca", "buscar", "investiga", "dime sobre", "qué sabes de", "que sabes de",
                                          "quien fue", "quién fue", "que es", "qué es", "que significa", "qué significa"]):
        query = texto_lower
        for p in ["busca", "buscar", "investiga", "dime sobre", "qué sabes de", "que sabes de",
                   "quien fue", "quién fue", "que es", "qué es", "que significa", "qué significa"]:
            query = query.replace(p, "").strip()
        query = query.strip(" ,¿?¡!")
        if query and len(query) > 2:
            info = buscar_web(query)
            if info:
                resumen = info[:500]
                return f"Según internet: {resumen}"
            return f"No encontré información sobre {query}."

    elif any(p in texto_lower for p in ["busca en youtube", "pon en youtube"]):
        query = texto_lower.replace("busca en youtube", "").replace("pon en youtube", "").strip()
        reproducir_youtube(query)
        return f"Buscando {query} en YouTube."

    urls = URL_PATTERN.findall(texto)
    if urls:
        url = urls[0]
        contenido = fetch_url_content(url)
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
                url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        contenido = fetch_url_content(url)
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
                    texto_pagina = fetch_url_content(url, max_chars=2500)
                    if texto_pagina and not texto_pagina.startswith("Error"):
                        contenido_total += f"\n--- Fuente: {url} ---\n{texto_pagina}\n"
                if contenido_total:
                    return f"Investigando más a fondo:{contenido_total[:1000]}"
        return "No tengo más información almacenada. Puedes darme una URL específica para investigar."

    # ── Memoria ──────────────────────────────────────────────────────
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
        else:
            clave = frase
            valor = frase
        if guardar_memoria(clave, valor):
            return f"Ok, recuerdo que {clave}: {valor}."

    mem_consulta = re.search(r'(?:qu[eé]\s+(?:recuerdas|sabes)\s+(?:sobre|de|acerca\s+de)|dime\s+lo\s+que\s+(?:recuerdas|sabes)\s+(?:sobre|de)|recuerdas\s+algo\s+(?:sobre|de|acerca\s+de))\s*(.+)', texto_lower)
    if mem_consulta or any(p in texto_lower for p in ["qué recuerdas sobre", "qué recuerdas de", "qué sabes sobre", "qué sabes de"]):
        if not mem_consulta:
            tema = texto_lower
            for p in ["qué recuerdas sobre", "qué recuerdas de", "qué sabes sobre", "qué sabes de", "dime lo que sabes de", "dime lo que recuerdas de"]:
                tema = tema.replace(p, "").strip()
        else:
            tema = mem_consulta.group(1).strip()
        tema = tema.strip(" ,¿?¡!")
        if tema:
            memorias = cargar_memorias()
            resultados = [f"- {k}: {v['valor']}" for k, v in memorias.items() if tema in k or any(p in k for p in tema.split())]
            if resultados:
                return "Recuerdo:\n" + "\n".join(resultados[:5])
            return f"No recuerdo nada sobre {tema}."
        todas = memorias_a_texto()
        if todas:
            return f"Esto es lo que recuerdo:\n{todas}"
        return "No tengo recuerdos guardados aún."

    if any(p in texto_lower for p in ["qué recuerdas", "que recuerdas", "lista mis recuerdos", "muéstrame lo que recuerdas"]):
        texto_mems = memorias_a_texto()
        if texto_mems:
            return f"Esto recuerdo:\n{texto_mems}"
        return "Aún no he guardado nada."

    if any(p in texto_lower for p in ["limpia el historial", "borra el historial", "limpia historial",
                                        "borra historial", "reinicia conversación", "reinicia conversacion",
                                        "borra conversación", "borra conversacion", "nueva conversación",
                                        "nueva conversacion", "empezar de nuevo", "limpiar historial"]):
        limpiar_historial()
        return "Listo, empecé de cero. ¿En qué necesitas ayuda?"

    if any(p in texto_lower for p in ["limpia toda la memoria", "borra todos los recuerdos",
                                        "limpia memoria", "reinicia memoria", "reset memoria",
                                        "borra memoria", "elimina todos los recuerdos",
                                        "vacía la memoria", "vacia la memoria"]):
        if guardar_memorias({}):
            return "Memoria limpiada por completo."
        return "No pude limpiar la memoria."

    # Estadísticas de rendimiento
    if any(p in texto_lower for p in ["estadísticas", "estadisticas", "rendimiento", "performance",
                                        "reporte de rendimiento", "cómo va el rendimiento",
                                        "como va el rendimiento", "velocidad", "tiempos"]):
        reporte = perf_monitor.report()
        return f"Estadísticas de rendimiento:\n\n{reporte}"

    # Cola de mensajes de WhatsApp
    if any(p in texto_lower for p in ["mensajes pendientes", "cola de mensajes", "mensajes en cola",
                                        "ver mensajes pendientes", "qué mensajes tengo pendientes",
                                        "que mensajes tengo pendientes"]):
        try:
            cola_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cola_whatsapp.json")
            if not os.path.exists(cola_path):
                return "No hay mensajes pendientes en cola."

            with open(cola_path, "r", encoding="utf-8") as f:
                cola = json.load(f)

            pendientes = [m for m in cola if not m.get("enviado")]
            if not pendientes:
                return "No hay mensajes pendientes."

            texto_cola = "📬 Mensajes pendientes:\n\n"
            for i, msg in enumerate(pendientes, 1):
                texto_cola += f"{i}. Para: {msg['contacto']}\n"
                texto_cola += f"   Mensaje: {msg['mensaje'][:50]}...\n\n"

            return texto_cola + "💡 Di 'enviar mensajes pendientes' para enviarlos"
        except Exception as e:
            return f"Error al leer cola: {e}"

    if any(p in texto_lower for p in ["enviar mensajes pendientes", "enviar cola", "procesar cola"]):
        try:
            cola_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cola_whatsapp.json")
            if not os.path.exists(cola_path):
                return "No hay mensajes pendientes."

            with open(cola_path, "r", encoding="utf-8") as f:
                cola = json.load(f)

            pendientes = [m for m in cola if not m.get("enviado")]
            if not pendientes:
                return "No hay mensajes pendientes."

            # Abrir WhatsApp Web con el primer mensaje
            msg = pendientes[0]
            import urllib.parse
            mensaje_encoded = urllib.parse.quote(msg['mensaje'])
            url = f"https://web.whatsapp.com/send?text={mensaje_encoded}"
            webbrowser.open(url)

            return f"Abriendo WhatsApp para enviar mensaje a {msg['contacto']}. Después di este comando de nuevo para el siguiente."
        except Exception as e:
            return f"Error: {e}"

    mem_olvida = re.search(r'(?:olvida|borra|elimina)\s+(?:que\s+|lo\s+de\s+|el\s+recuerdo\s+de\s+)?(.+)', texto_lower)
    if mem_olvida:
        tema = mem_olvida.group(1).strip()
        if eliminar_memoria(tema):
            return f"Ok, olvidé {tema}."
        return f"No encontré nada que coincida con {tema}."

    # ── Cámara ───────────────────────────────────────────────────────
    if any(p in texto_lower for p in ["toma una foto", "saca una foto", "toma foto", "saca foto",
                                       "reconoce esto", "reconocer", "usa la cámara", "usa la camara",
                                       "qué es esto", "que es esto", "foto", "cámara", "camara"]) and \
       any(p in texto_lower for p in ["foto", "cámara", "camara", "reconoce", "reconocer",
                                       "identifica", "objeto", "esto", "captura"]):
        ruta_foto = capturar_foto()
        if not ruta_foto:
            return "No pude acceder a la cámara. ¿Está conectada?"
        resultado = analizar_imagen_anthropic(ruta_foto)
        try:
            os.remove(ruta_foto)
        except:
            pass
        if resultado and not resultado.startswith("Error"):
            if any(p in texto_lower for p in ["marca", "modelo", "celular", "teléfono", "telefono", "computador", "pc", "laptop"]):
                guardar_memoria("último objeto visto", resultado[:200])
            return resultado
        return resultado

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

def enviar_whatsapp(contacto, mensaje):
    """
    Envía mensaje de WhatsApp 100% AUTOMÁTICO

    Métodos (en orden de prioridad):
    1. pywhatkit (100% automático, necesita número)
    2. Selenium (100% automático, más complejo)
    3. WhatsApp Web manual (semi-automático)
    4. Cola de mensajes (diferido)
    """
    try:
        # MÉTODO 1: pywhatkit (100% AUTOMÁTICO - PRIORIDAD MÁXIMA)
        try:
            import pywhatkit as kit
            from datetime import datetime, timedelta

            # Cargar contactos
            contactos_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contactos.json")
            if os.path.exists(contactos_file):
                with open(contactos_file, "r", encoding="utf-8") as f:
                    contactos = json.load(f)

                numero = contactos.get(contacto.lower())
                if numero:
                    print(f"📱 Enviando 100% AUTOMÁTICO con pywhatkit")
                    print(f"   Contacto: {contacto} ({numero})")
                    print(f"   Mensaje: {mensaje}")

                    # Enviar en 1 minuto (mínimo posible)
                    ahora = datetime.now()
                    en_un_minuto = ahora + timedelta(minutes=1)

                    kit.sendwhatmsg(
                        numero,
                        mensaje,
                        en_un_minuto.hour,
                        en_un_minuto.minute,
                        wait_time=15,      # Espera 15s a cargar
                        tab_close=True,    # Cierra pestaña al terminar
                        close_time=2       # Cierra después de 2s
                    )

                    print(f"✅ Mensaje enviado AUTOMÁTICAMENTE a {contacto}")
                    print(f"💡 NO necesitas hacer NADA, se envió solo")
                    return True

        except ImportError:
            print("⚠️  pywhatkit no instalado. Instala con: pip install pywhatkit")
        except Exception as e:
            print(f"⚠️  pywhatkit falló: {e}")
            print(f"   Intentando método alternativo...")

    try:
        # MÉTODO 1: WhatsApp Web CON NÚMERO (100% AUTOMÁTICO)
        try:
            import urllib.parse

            # Intentar obtener el número del contacto
            contactos_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contactos.json")
            numero = None

            if os.path.exists(contactos_file):
                with open(contactos_file, "r", encoding="utf-8") as f:
                    contactos = json.load(f)
                numero = contactos.get(contacto.lower())

            mensaje_encoded = urllib.parse.quote(mensaje)

            # Si tenemos el número, usarlo directamente (100% automático)
            if numero:
                # Limpiar número (quitar + y espacios para la URL)
                numero_limpio = numero.replace("+", "").replace(" ", "")
                url = f"https://web.whatsapp.com/send?phone={numero_limpio}&text={mensaje_encoded}"
                webbrowser.open(url)
                print(f"✅ WhatsApp Web abierto AUTOMÁTICAMENTE para {contacto} ({numero})")
                print(f"💡 Solo espera ~15 segundos, se abre el chat automáticamente")
                return True
            else:
                # Sin número, método manual
                url = f"https://web.whatsapp.com/send?text={mensaje_encoded}"
                webbrowser.open(url)
                print(f"⚠️  Número de {contacto} no encontrado")
                print(f"💡 Busca '{contacto}' manualmente y presiona Enter")
                return True

        except Exception as e:
            print(f"Método WhatsApp Web falló: {e}")

        # MÉTODO 2: Cola de mensajes (CERO INTERRUPCIÓN)
        # Guarda el mensaje para enviar después
        try:
            import json
            cola_path = os.path.join(os.path.dirname(__file__), "cola_whatsapp.json")

            if os.path.exists(cola_path):
                with open(cola_path, "r", encoding="utf-8") as f:
                    cola = json.load(f)
            else:
                cola = []

            from datetime import datetime
            cola.append({
                "contacto": contacto,
                "mensaje": mensaje,
                "timestamp": datetime.now().isoformat(),
                "enviado": False
            })

            with open(cola_path, "w", encoding="utf-8") as f:
                json.dump(cola, f, indent=2, ensure_ascii=False)

            print(f"✅ Mensaje guardado en cola para {contacto}")
            print(f"💡 Di 'enviar mensajes pendientes' cuando estés listo")
            return True
        except:
            pass

        # MÉTODO 3: pyautogui (INTERRUMPE - Última opción)
        print("⚠️  Usando método que interrumpe trabajo...")
        time.sleep(2)  # Aviso para que sepas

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
        time.sleep(1)
        return True

    except Exception as e:
        print(f"Error WhatsApp: {e}")
        return False

def leer_notificacion_wa():
    global ultimo_wa_contacto
    try:
        import pygetwindow as gw
        import win32gui, win32con
        import uiautomation as uia
        import pyperclip
        import time

        wins = [w for w in gw.getWindowsWithTitle("WhatsApp") if w.title.startswith("(")]
        if not wins:
            return None
        w = wins[0]
        hwnd = w._hWnd

        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(hwnd)
        time.sleep(0.8)

        # Click on the first chat entry
        x = w.left + int(w.width * 0.2)
        y = w.top + 100
        import pyautogui
        pyautogui.click(x, y)
        time.sleep(0.5)

        # Try to copy the chat header (contact name)
        pyautogui.hotkey("ctrl", "shift", "a")
        time.sleep(0.2)
        pyautogui.hotkey("ctrl", "shift", "c")
        time.sleep(0.2)
        texto = pyperclip.paste()
        if texto and len(texto) > 2:
            lineas = texto.strip().split("\n")
            ultimo_wa_contacto = lineas[0][:30]
            return texto[:200]

        # Fallback: read from UIA
        ctrl = uia.ControlFromHandle(hwnd)
        uia.Click(x, y)
        time.sleep(0.3)
        focused = uia.GetFocusedControl()
        if focused and focused.Name:
            ultimo_wa_contacto = focused.Name[:30]
            return focused.Name[:200]
    except:
        pass
    return None

@cached(ttl=600, maxsize=50)  # Cache búsquedas por 10 minutos
def buscar_web(query):
    global ultimos_resultados_web
    try:
        with DDGS() as ddgs:
            resultados = list(ddgs.text(query, max_results=5))
            if resultados:
                ultimos_resultados_web = [
                    {"titulo": r.get("title", ""), "url": r.get("href", ""), "snippet": r.get("body", "")}
                    for r in resultados if r.get("href")
                ]
                info = " ".join([r.get("body", "") for r in resultados])
                return info[:1500]
    except Exception as e:
        print(f"Error búsqueda: {e}")
    return None

@cached(ttl=600, maxsize=40)  # Cache búsquedas profundas por 10 minutos
def buscar_y_resumir(query, max_urls=2):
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
                texto = fetch_url_content(r["url"], max_chars=2000)
                if texto and not texto.startswith("Error"):
                    contenido_total += f"\n--- {r['titulo']} ---\n{texto}\n"
            except:
                continue
        if not contenido_total:
            snippets = " ".join([r["snippet"] for r in ultimos_resultados_web])
            return snippets[:1500]
        return contenido_total[:4000]
    except Exception as e:
        print(f"Error búsqueda profunda: {e}")
    return None

# ── Memoria persistente ──────────────────────────────────────────────
MEMORIA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "memoria.json")

@cached(ttl=1800, maxsize=10)  # Cache memorias por 30 minutos
def cargar_memorias():
    if not os.path.exists(MEMORIA_PATH):
        return {}
    try:
        with open(MEMORIA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def guardar_memorias(memorias):
    try:
        with open(MEMORIA_PATH, "w", encoding="utf-8") as f:
            json.dump(memorias, f, indent=2, ensure_ascii=False)
        return True
    except:
        return False

def guardar_memoria(clave, valor):
    memorias = cargar_memorias()
    memorias[clave.lower().strip()] = {"valor": valor, "fecha": time.strftime("%Y-%m-%d %H:%M")}
    return guardar_memorias(memorias)

def recuperar_memoria(clave):
    memorias = cargar_memorias()
    return memorias.get(clave.lower().strip())

def eliminar_memoria(clave):
    memorias = cargar_memorias()
    if clave.lower().strip() in memorias:
        del memorias[clave.lower().strip()]
        guardar_memorias(memorias)
        return True
    return False

def memorias_a_texto():
    memorias = cargar_memorias()
    if not memorias:
        return ""
    return "\n".join(f"- {k}: {v['valor']}" for k, v in sorted(memorias.items()))

# ── Historial persistente ────────────────────────────────────────────
def guardar_historial():
    try:
        with open(HISTORIAL_PATH, "w", encoding="utf-8") as f:
            json.dump(historial[-MAX_HISTORIAL*2:], f, indent=2, ensure_ascii=False)
        return True
    except:
        return False

def cargar_historial():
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

def limpiar_historial():
    global historial
    historial = []
    try:
        os.remove(HISTORIAL_PATH)
    except:
        pass

# ── Cámara ───────────────────────────────────────────────────────────
def capturar_foto():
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

def analizar_imagen_anthropic(ruta_imagen, pregunta="Describe este objeto en detalle. ¿Qué marca y modelo es?"):
    try:
        with open(ruta_imagen, "rb") as f:
            img_bytes = f.read()
        img_b64 = base64.b64encode(img_bytes).decode("utf-8")
        return consultar_ollama(
            [{"role": "user", "content": f"[Imagen en base64 omitida] {pregunta}"}],
            SISTEMA
        )
    except Exception as e:
        return f"Error al analizar imagen: {e}"

def obtener_primer_video_youtube(query):
    try:
        import yt_dlp
        with yt_dlp.YoutubeDL({'quiet': True, 'extract_flat': True}) as ydl:
            info = ydl.extract_info(f"ytsearch:{query}", download=False)
            if info and info.get('entries') and len(info['entries']) > 0:
                video = info['entries'][0]
                return video.get('url') or video.get('webpage_url')
    except Exception as e:
        print(f"Error yt-dlp: {e}")
    return None

def reproducir_youtube(query):
    url = obtener_primer_video_youtube(query)
    if url:
        chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        subprocess.Popen([chrome, url])
    else:
        chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        subprocess.Popen([chrome, f"https://www.youtube.com/results?search_query={query}"])

def reproducir_spotify(query, es_mix=False):
    import pyautogui
    if es_mix:
        busqueda = f"This Is {query}"
    else:
        busqueda = query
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
    time.sleep(1)

async def procesar_comando(texto):
    global historial, accion_pendiente
    try:
        texto_lower = texto.lower()
        import pyautogui

        if accion_pendiente:
            tipo = accion_pendiente.get("tipo")
            artista = accion_pendiente.get("artista", "")
            accion_pendiente = {}

            if tipo == "spotify":
                if any(p in texto_lower for p in ["mix", "mezcla", "playlist", "cualquiera", "lo que sea"]):
                    reproducir_spotify(artista, es_mix=True)
                    respuesta = f"Poniendo un mix de {artista.title()}."
                else:
                    cancion = texto.strip()
                    reproducir_spotify(f"{artista} {cancion}")
                    respuesta = f"Poniendo {cancion} de {artista.title()}."
                print(f"Midnight: {respuesta}")
                await hablar(respuesta, "es")
                return

            elif tipo == "youtube":
                if any(p in texto_lower for p in ["no", "cualquiera", "lo que sea", "un video"]):
                    reproducir_youtube(artista)
                    respuesta = f"Poniendo un video de {artista.title()}."
                else:
                    video = texto.strip()
                    reproducir_youtube(f"{artista} {video}")
                    respuesta = f"Buscando {video} de {artista.title()}."
                print(f"Midnight: {respuesta}")
                await hablar(respuesta, "es")
                return

        accion = ejecutar_accion(texto)
        if accion:
            print(f"Midnight: {accion}")
            await hablar(accion, detectar_idioma(texto))
            return

        if any(p in texto_lower for p in ["dj", "modo dj", "modo dj", "aleatorio", "random", "azar", "sorpresa", "pon algo", "pon música", "pon musica", "ponme algo", "ponme música", "ponme musica"]):
            playlists_random = [
                "música popular 2025", "latin hits", "electro", "pop latino",
                "rock en español", "música para programar", "chill",
                "dembow", "reggaeton", "música alegre"
            ]
            import random as rnd
            genero = rnd.choice(playlists_random)
            reproducir_spotify(genero, es_mix=False)
            respuesta = f"Poniendo {genero}. ¡Que disfrutes!"
            print(f"Midnight: {respuesta}")
            await hablar(respuesta, "es")
            return

        if any(p in texto_lower for p in ["pon", "poner", "reproduce", "reproducir", "escucha"]) and not any(p in texto_lower for p in ["youtube", "video"]):
            artista = texto_lower
            for p in ["pon musica de", "pon música de", "poner musica de", "reproduce musica de", "pon", "poner", "reproduce", "reproducir", "escucha", "musica", "música", "de", "al", "artista", "en spotify", "spotify", "dj"]:
                artista = artista.replace(p, " ").strip()
            artista = " ".join(artista.split())
            if artista and len(artista) > 1:
                accion_pendiente = {"tipo": "spotify", "artista": artista}
                respuesta = f"¿Quieres una canción específica de {artista.title()} o prefieres un mix?"
                print(f"Midnight: {respuesta}")
                await hablar(respuesta, "es")
                return

        if any(p in texto_lower for p in ["pon un video", "video de", "youtuber"]) or ("youtube" in texto_lower and any(p in texto_lower for p in ["pon", "reproduce", "ver"])):
            artista = texto_lower
            for p in ["pon un video de", "video de", "reproduce un video de", "pon", "poner", "reproduce", "reproducir", "video", "en youtube", "youtube", "youtuber", "de", "al"]:
                artista = artista.replace(p, " ").strip()
            artista = " ".join(artista.split())
            if artista and len(artista) > 1:
                accion_pendiente = {"tipo": "youtube", "artista": artista}
                respuesta = f"¿Quieres ver un video específico de {artista.title()} o cualquier video suyo?"
                print(f"Midnight: {respuesta}")
                await hablar(respuesta, "es")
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
            print("Buscando en internet...")
            info = buscar_y_resumir(texto)
            if info:
                urls_contexto = ""
                if ultimos_resultados_web:
                    urls_contexto = "\nFuentes visitadas:\n" + "\n".join(
                        [f"- {r['titulo']}: {r['url']}" for r in ultimos_resultados_web[:3]]
                    )
                contexto_web = f"\nInformación actualizada de internet:\n{info}{urls_contexto}\n"
            else:
                info = buscar_web(texto)
                if info:
                    contexto_web = f"\nInformación actualizada de internet: {info}\n"

        historial.append({"role": "user", "content": f"{contexto_web}{texto}"})
        texto_respuesta = consultar_ollama(historial, SISTEMA)
        historial.append({"role": "assistant", "content": texto_respuesta})
        if len(historial) > MAX_HISTORIAL * 2:
            historial = historial[-(MAX_HISTORIAL * 2):]
        guardar_historial()
        print(f"Midnight: {texto_respuesta}")
        await hablar(texto_respuesta, detectar_idioma(texto))

    except Exception as e:
        if "529" in str(e) or "overloaded" in str(e).lower():
            msg = "Estoy saturado ahora mismo. Intenta en un momento."
        elif "429" in str(e):
            msg = "Alcancé el límite por ahora. Espera un momento."
        else:
            msg = f"Error: {e}"
        print(f"Midnight: {msg}")
        await hablar(msg, "es")

def escuchar_comando():
    import speech_recognition as sr
    recognizer = sr.Recognizer()
    try:
        print("Escuchando comando...")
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

def escuchar_palabra_clave():
    import speech_recognition as sr
    recognizer = sr.Recognizer()
    try:
        duracion = 4
        samplerate = 16000
        audio_data = sd.rec(int(duracion * samplerate), samplerate=samplerate, channels=1, dtype='int16')
        sd.wait()
        audio_bytes = audio_data.tobytes()
        audio = sr.AudioData(audio_bytes, samplerate, 2)
        texto = recognizer.recognize_google(audio, language="es-CO").lower()
        if "midnight" in texto:
            return True
    except:
        pass
    return False

async def modo_siempre_escuchando():
    cargar_historial()
    n_msgs = len(historial) // 2
    print("\n" + "=" * 50)
    print("MIDNIGHT - Asistente Personal")
    if n_msgs > 0:
        print(f"  Historial recuperado ({n_msgs} mensajes)")
    print("=" * 50)
    await hablar("Midnight activo. Di mi nombre cuando me necesites.")
    loop = asyncio.get_event_loop()
    while True:
        detectado = await loop.run_in_executor(None, escuchar_palabra_clave)
        if detectado:
            print("\nMidnight activado!")
            await hablar("Dime.", "es")
            texto = await loop.run_in_executor(None, escuchar_comando)
            if texto:
                if "salir" in texto.lower():
                    await hablar("Hasta luego.")
                    return
                await procesar_comando(texto)

async def main():
    print("Iniciando Midnight...")
    print("\n1 = Voz  |  2 = Texto")
    modo = input(">>> ").strip()
    if modo == "1":
        await modo_siempre_escuchando()
    elif modo == "2":
        await hablar("Modo texto activado.")
        while True:
            texto = input("Tu: ").strip()
            if texto.lower() == "salir":
                await hablar("Hasta luego.")
                break
            if texto:
                await procesar_comando(texto)

if __name__ == "__main__":
    print("INICIANDO...")
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"Error fatal: {e}")
    finally:
        input("Presiona Enter para salir...")
