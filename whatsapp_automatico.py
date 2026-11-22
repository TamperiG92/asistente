"""
📱 WHATSAPP 100% AUTOMÁTICO
Envía mensajes sin NINGUNA intervención tuya
"""

import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

# Ruta para guardar la sesión de WhatsApp
SESSION_PATH = os.path.join(os.path.dirname(__file__), "whatsapp_session")

class WhatsAppBot:
    """Bot de WhatsApp 100% automático"""

    def __init__(self, headless=False):
        """
        Args:
            headless: True = invisible, False = muestra navegador
        """
        self.driver = None
        self.headless = headless
        self.inicializado = False

    def iniciar(self):
        """Inicia el navegador y WhatsApp Web"""
        try:
            chrome_options = Options()

            # Usar perfil persistente para mantener sesión
            chrome_options.add_argument(f"user-data-dir={SESSION_PATH}")

            # Modo headless (invisible)
            if self.headless:
                chrome_options.add_argument("--headless")
                chrome_options.add_argument("--disable-gpu")

            # Opciones adicionales
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--window-size=1920,1080")

            # Iniciar navegador
            self.driver = webdriver.Chrome(options=chrome_options)

            # Abrir WhatsApp Web
            self.driver.get("https://web.whatsapp.com")

            print("🌐 WhatsApp Web abierto")

            # Esperar a que cargue (primera vez necesita escanear QR)
            if not self._esta_logueado():
                print("📱 ESCANEA EL CÓDIGO QR en el navegador")
                print("   (Solo necesitas hacerlo UNA VEZ)")

                # Esperar hasta 60 segundos para escanear QR
                WebDriverWait(self.driver, 60).until(
                    lambda driver: self._esta_logueado()
                )
                print("✅ Sesión iniciada y guardada")
            else:
                print("✅ Sesión ya iniciada")

            self.inicializado = True
            return True

        except Exception as e:
            print(f"❌ Error al iniciar: {e}")
            return False

    def _esta_logueado(self):
        """Verifica si ya está logueado"""
        try:
            # Buscar la barra de búsqueda (solo aparece si está logueado)
            self.driver.find_element(By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]')
            return True
        except:
            return False

    def enviar_mensaje(self, contacto, mensaje):
        """
        Envía mensaje automáticamente

        Args:
            contacto: Nombre del contacto
            mensaje: Texto del mensaje

        Returns:
            bool: True si se envió correctamente
        """
        try:
            if not self.inicializado:
                print("⚠️  Bot no inicializado. Llama a .iniciar() primero")
                return False

            # 1. Buscar contacto
            search_box = WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]'))
            )

            search_box.clear()
            search_box.click()
            search_box.send_keys(contacto)
            time.sleep(2)  # Esperar resultados de búsqueda

            # 2. Hacer clic en el primer resultado
            try:
                contacto_element = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, f'//span[@title="{contacto}"]'))
                )
                contacto_element.click()
                time.sleep(1)
            except:
                # Si no encuentra por título exacto, hacer clic en el primer resultado
                search_box.send_keys(Keys.ENTER)
                time.sleep(1)

            # 3. Escribir mensaje
            message_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="10"]'))
            )

            # Enviar mensaje línea por línea (para soportar saltos de línea)
            lineas = mensaje.split('\n')
            for i, linea in enumerate(lineas):
                message_box.send_keys(linea)
                if i < len(lineas) - 1:
                    message_box.send_keys(Keys.SHIFT + Keys.ENTER)

            # 4. Enviar
            message_box.send_keys(Keys.ENTER)

            print(f"✅ Mensaje enviado a {contacto}")
            time.sleep(1)
            return True

        except Exception as e:
            print(f"❌ Error al enviar mensaje: {e}")
            return False

    def cerrar(self):
        """Cierra el navegador"""
        if self.driver:
            self.driver.quit()
            print("👋 Bot cerrado")


# ══════════════════════════════════════════════════════════════════════
# VERSIÓN SIMPLIFICADA PARA MIDNIGHT
# ══════════════════════════════════════════════════════════════════════

# Bot global (se mantiene activo)
_bot_global = None

def inicializar_bot(primera_vez=False):
    """
    Inicializa el bot de WhatsApp

    Args:
        primera_vez: True si es la primera vez (muestra navegador para escanear QR)
    """
    global _bot_global

    if _bot_global is not None and _bot_global.inicializado:
        print("✅ Bot ya está activo")
        return _bot_global

    # Crear bot (visible solo la primera vez para escanear QR)
    _bot_global = WhatsAppBot(headless=not primera_vez)

    if _bot_global.iniciar():
        return _bot_global
    else:
        _bot_global = None
        return None

def enviar_whatsapp_automatico(contacto, mensaje):
    """
    Envía mensaje de WhatsApp 100% automático

    Returns:
        bool: True si se envió
    """
    global _bot_global

    try:
        # Si el bot no está inicializado, inicializarlo
        if _bot_global is None or not _bot_global.inicializado:
            print("🤖 Inicializando bot de WhatsApp...")

            # Verificar si ya hay sesión guardada
            primera_vez = not os.path.exists(SESSION_PATH)

            bot = inicializar_bot(primera_vez=primera_vez)
            if not bot:
                return False

        # Enviar mensaje
        return _bot_global.enviar_mensaje(contacto, mensaje)

    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def cerrar_bot():
    """Cierra el bot (usar al terminar Midnight)"""
    global _bot_global
    if _bot_global:
        _bot_global.cerrar()
        _bot_global = None


# ══════════════════════════════════════════════════════════════════════
# INSTALACIÓN
# ══════════════════════════════════════════════════════════════════════

"""
PASO 1: Instalar dependencias
-----------------------------
pip install selenium

PASO 2: Instalar ChromeDriver
------------------------------
1. Verifica tu versión de Chrome: chrome://settings/help
2. Descarga ChromeDriver: https://chromedriver.chromium.org/downloads
3. Coloca chromedriver.exe en C:\\Windows\\ (o añade al PATH)

PASO 3: Primera ejecución (SOLO UNA VEZ)
-----------------------------------------
1. Ejecuta este archivo: python whatsapp_automatico.py
2. Se abrirá Chrome con WhatsApp Web
3. Escanea el código QR con tu teléfono
4. ¡Listo! La sesión queda guardada

PASO 4: Uso normal
-------------------
Ahora Midnight enviará mensajes automáticamente sin que hagas nada.
"""


# ══════════════════════════════════════════════════════════════════════
# TEST
# ══════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 70)
    print("🤖 WHATSAPP BOT - CONFIGURACIÓN INICIAL")
    print("=" * 70)
    print()

    # Verificar si es la primera vez
    if not os.path.exists(SESSION_PATH):
        print("📱 PRIMERA VEZ - Necesitas escanear el código QR")
        print()
        print("   1. Se abrirá Chrome con WhatsApp Web")
        print("   2. Escanea el QR con tu teléfono")
        print("   3. ¡Listo! No tendrás que hacerlo nunca más")
        print()
        input("Presiona Enter para continuar...")

    # Inicializar bot
    bot = WhatsAppBot(headless=False)  # Visible para configuración

    if bot.iniciar():
        print()
        print("✅ Bot inicializado correctamente")
        print()

        # Test de envío
        print("🧪 TEST: Enviar mensaje de prueba")
        contacto = input("Nombre del contacto: ")
        mensaje = input("Mensaje: ")

        if bot.enviar_mensaje(contacto, mensaje):
            print()
            print("✅ ¡Mensaje enviado!")
            print()
            print("=" * 70)
            print("🎉 CONFIGURACIÓN COMPLETA")
            print("=" * 70)
            print()
            print("Ahora Midnight enviará mensajes automáticamente.")
            print("No necesitarás hacer nada más.")
        else:
            print("❌ Error al enviar mensaje")

        input("\nPresiona Enter para cerrar...")
        bot.cerrar()
    else:
        print("❌ Error al inicializar el bot")
