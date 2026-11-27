#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
   WHATSAPP MONITOR - Midnight v2.1.3
═══════════════════════════════════════════════════════════════════════════════

Sistema de monitoreo de mensajes de WhatsApp:
- Notificaciones en tiempo real
- Lectura de mensajes sin abrir chats
- Preguntar si quiere responder
- Respuesta automática

Usa WhatsApp Web con Selenium para NO interrumpir el trabajo del usuario.
"""

import time
import os
import json
import psutil
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import threading


class WhatsAppMonitor:
    """Monitor de mensajes de WhatsApp sin interrumpir"""

    def __init__(self, callback_notificacion=None):
        """
        Inicializa el monitor de WhatsApp

        Args:
            callback_notificacion: Función a llamar cuando llegue un mensaje
                                   callback(remitente, mensaje, timestamp)
        """
        self.driver = None
        self.monitoreando = False
        self.mensajes_vistos = set()
        self.callback_notificacion = callback_notificacion
        self.thread_monitor = None

        # Ruta de sesión para mantener login
        self.session_path = os.path.join(
            os.path.dirname(__file__),
            "whatsapp_session"
        )

    def iniciar_whatsapp_web(self):
        """Inicia WhatsApp Web en segundo plano"""
        try:
            # Configurar Chrome en modo headless (segundo plano)
            chrome_options = Options()
            chrome_options.add_argument("--headless")  # Modo invisible
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")

            # Mantener sesión (para no tener que escanear QR cada vez)
            if os.path.exists(self.session_path):
                chrome_options.add_argument(f"user-data-dir={self.session_path}")

            # Iniciar driver
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.get("https://web.whatsapp.com")

            # Esperar a que cargue (máximo 30 segundos)
            print("⏳ Esperando a que cargue WhatsApp Web...")
            WebDriverWait(self.driver, 30).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-testid='chat-list']"))
            )

            print("✅ WhatsApp Web cargado correctamente")
            return True

        except TimeoutException:
            print("❌ Error: WhatsApp Web no cargó. ¿Escaneaste el QR?")
            return False
        except Exception as e:
            print(f"❌ Error al iniciar WhatsApp Web: {e}")
            return False

    def obtener_mensajes_no_leidos(self):
        """
        Obtiene la lista de chats con mensajes no leídos

        Returns:
            list: [(nombre_contacto, mensaje_preview, cantidad_no_leidos), ...]
        """
        try:
            mensajes = []

            # Buscar todos los chats con badge de no leídos
            chats = self.driver.find_elements(
                By.CSS_SELECTOR,
                "div[data-testid='cell-frame-container']"
            )

            for chat in chats:
                try:
                    # Verificar si tiene badge de no leídos
                    badge = chat.find_elements(By.CSS_SELECTOR, "span[data-testid='icon-unread-count']")

                    if badge:
                        # Obtener nombre del contacto
                        nombre_elem = chat.find_element(By.CSS_SELECTOR, "span[dir='auto'][title]")
                        nombre = nombre_elem.get_attribute("title")

                        # Obtener preview del mensaje
                        try:
                            mensaje_elem = chat.find_element(By.CSS_SELECTOR, "span.selectable-text")
                            mensaje = mensaje_elem.text
                        except:
                            mensaje = "[Mensaje multimedia]"

                        # Obtener cantidad de no leídos
                        try:
                            cantidad = int(badge[0].text)
                        except:
                            cantidad = 1

                        mensajes.append((nombre, mensaje, cantidad))

                except Exception as e:
                    continue

            return mensajes

        except Exception as e:
            print(f"❌ Error al obtener mensajes: {e}")
            return []

    def obtener_ultimo_mensaje(self, contacto):
        """
        Obtiene el último mensaje de un contacto específico sin abrir el chat

        Args:
            contacto: Nombre del contacto

        Returns:
            str: Texto del último mensaje
        """
        try:
            # Buscar el chat del contacto
            chats = self.driver.find_elements(
                By.CSS_SELECTOR,
                "div[data-testid='cell-frame-container']"
            )

            for chat in chats:
                try:
                    nombre_elem = chat.find_element(By.CSS_SELECTOR, "span[dir='auto'][title]")
                    nombre = nombre_elem.get_attribute("title").lower()

                    if contacto.lower() in nombre:
                        # Obtener preview del mensaje
                        mensaje_elem = chat.find_element(By.CSS_SELECTOR, "span.selectable-text")
                        return mensaje_elem.text

                except:
                    continue

            return None

        except Exception as e:
            print(f"❌ Error al obtener último mensaje: {e}")
            return None

    def enviar_mensaje(self, contacto, mensaje):
        """
        Envía un mensaje a un contacto sin interrumpir el trabajo

        Args:
            contacto: Nombre del contacto
            mensaje: Texto del mensaje

        Returns:
            bool: True si se envió correctamente
        """
        try:
            # Buscar el chat del contacto
            search_box = self.driver.find_element(By.CSS_SELECTOR, "div[contenteditable='true'][data-tab='3']")
            search_box.click()
            search_box.clear()
            search_box.send_keys(contacto)
            time.sleep(1)

            # Click en el primer resultado
            primer_resultado = self.driver.find_element(
                By.CSS_SELECTOR,
                "div[data-testid='cell-frame-container']"
            )
            primer_resultado.click()
            time.sleep(0.5)

            # Escribir mensaje
            message_box = self.driver.find_element(
                By.CSS_SELECTOR,
                "div[contenteditable='true'][data-tab='10']"
            )
            message_box.click()
            message_box.send_keys(mensaje)
            time.sleep(0.3)

            # Enviar (Enter)
            from selenium.webdriver.common.keys import Keys
            message_box.send_keys(Keys.ENTER)

            print(f"✅ Mensaje enviado a {contacto}")
            return True

        except Exception as e:
            print(f"❌ Error al enviar mensaje: {e}")
            return False

    def iniciar_monitoreo(self):
        """Inicia el monitoreo de mensajes en segundo plano"""
        if self.monitoreando:
            print("⚠️ Ya se está monitoreando")
            return False

        self.monitoreando = True
        self.thread_monitor = threading.Thread(target=self._loop_monitoreo, daemon=True)
        self.thread_monitor.start()
        print("✅ Monitoreo de WhatsApp iniciado")
        return True

    def detener_monitoreo(self):
        """Detiene el monitoreo de mensajes"""
        self.monitoreando = False
        if self.thread_monitor:
            self.thread_monitor.join(timeout=2)
        print("⏹️ Monitoreo de WhatsApp detenido")

    def _loop_monitoreo(self):
        """Loop de monitoreo (corre en thread separado)"""
        while self.monitoreando:
            try:
                mensajes = self.obtener_mensajes_no_leidos()

                # Acumular mensajes nuevos
                mensajes_nuevos = []

                for nombre, mensaje, cantidad in mensajes:
                    # Crear ID único para el mensaje
                    msg_id = f"{nombre}:{mensaje[:50]}"

                    # Si no lo hemos visto antes, agregarlo a nuevos
                    if msg_id not in self.mensajes_vistos:
                        self.mensajes_vistos.add(msg_id)
                        mensajes_nuevos.append((nombre, mensaje, cantidad))

                # Si hay mensajes nuevos, notificar
                if mensajes_nuevos and self.callback_notificacion:
                    if len(mensajes_nuevos) == 1:
                        # Un solo contacto: notificación normal
                        nombre, mensaje, cantidad = mensajes_nuevos[0]
                        self.callback_notificacion(nombre, mensaje, cantidad)
                    else:
                        # Múltiples contactos: resumen agrupado
                        contactos = [nombre for nombre, _, _ in mensajes_nuevos]
                        contactos_str = ", ".join(contactos)
                        mensaje_resumen = f"Tienes {len(mensajes_nuevos)} mensajes: de {contactos_str}"
                        # Llamar callback con formato especial para múltiples mensajes
                        self.callback_notificacion("Múltiples contactos", mensaje_resumen, len(mensajes_nuevos))

                # Esperar 5 segundos antes de revisar de nuevo
                time.sleep(5)

            except Exception as e:
                print(f"❌ Error en loop de monitoreo: {e}")
                time.sleep(10)

    def cerrar(self):
        """Cierra el monitor y el navegador"""
        self.detener_monitoreo()

        if self.driver:
            try:
                self.driver.quit()
            except:
                pass

        print("✅ WhatsApp Monitor cerrado")


# ═══════════════════════════════════════════════════════════════════════════
# FUNCIONES DE UTILIDAD
# ═══════════════════════════════════════════════════════════════════════════

def cerrar_whatsapp_completo():
    """
    Cierra WhatsApp completamente (todas las instancias)

    Returns:
        int: Número de procesos cerrados
    """
    nombres_whatsapp = [
        "WhatsApp.exe",
        "WhatsApp.Root.exe",
        "WhatsAppDesktop.exe",
        "chrome.exe"  # Si está usando WhatsApp Web
    ]

    cerrados = 0

    for proceso_nombre in nombres_whatsapp:
        for proc in psutil.process_iter(['name', 'pid']):
            try:
                # Verificar nombre
                if proceso_nombre.lower() in proc.info['name'].lower():
                    # Si es chrome, verificar que sea WhatsApp Web
                    if "chrome" in proceso_nombre.lower():
                        try:
                            cmdline = proc.cmdline()
                            if not any("whatsapp" in arg.lower() for arg in cmdline):
                                continue  # No es WhatsApp Web
                        except:
                            continue

                    # Cerrar proceso
                    proc.terminate()
                    proc.wait(timeout=3)
                    cerrados += 1
                    print(f"✅ Cerrado: {proc.info['name']} (PID: {proc.info['pid']})")

            except psutil.NoSuchProcess:
                pass
            except psutil.TimeoutExpired:
                # Si no termina, forzar
                try:
                    proc.kill()
                    cerrados += 1
                except:
                    pass
            except Exception as e:
                print(f"⚠️ Error al cerrar proceso: {e}")

    return cerrados


def listar_procesos_whatsapp():
    """
    Lista todos los procesos de WhatsApp corriendo

    Returns:
        list: [(nombre, pid), ...]
    """
    procesos = []

    for proc in psutil.process_iter(['name', 'pid']):
        try:
            nombre = proc.info['name']
            if 'whatsapp' in nombre.lower():
                procesos.append((nombre, proc.info['pid']))
        except:
            pass

    return procesos


# ═══════════════════════════════════════════════════════════════════════════
# EJEMPLO DE USO
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    def callback_notificacion(remitente, mensaje, cantidad):
        """Callback cuando llega un mensaje"""
        print(f"\n📱 NUEVO MENSAJE de {remitente}:")
        print(f"   {mensaje}")
        print(f"   ({cantidad} mensaje(s) no leído(s))")

    # Crear monitor
    monitor = WhatsAppMonitor(callback_notificacion=callback_notificacion)

    # Iniciar WhatsApp Web
    if monitor.iniciar_whatsapp_web():
        # Iniciar monitoreo
        monitor.iniciar_monitoreo()

        # Mantener corriendo
        try:
            print("\n✅ Monitoreando WhatsApp...")
            print("   Presiona Ctrl+C para detener\n")

            while True:
                time.sleep(1)

        except KeyboardInterrupt:
            print("\n⏹️ Deteniendo monitor...")
            monitor.cerrar()
