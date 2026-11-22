"""
📱 SISTEMA DE WHATSAPP EN SEGUNDO PLANO
Envía mensajes sin interrumpir tu trabajo
"""

import pywhatkit
import pyperclip
import time
import webbrowser
from datetime import datetime, timedelta

# ══════════════════════════════════════════════════════════════════════
# MÉTODO 1: pywhatkit (Recomendado - Simple)
# ══════════════════════════════════════════════════════════════════════

def enviar_whatsapp_instantaneo(numero, mensaje):
    """
    Envía mensaje de WhatsApp sin interrumpir trabajo

    Args:
        numero: Número con código de país (+57...)
        mensaje: Texto del mensaje

    Returns:
        bool: True si se envió
    """
    try:
        # Enviar en 1 minuto (mínimo de pywhatkit)
        ahora = datetime.now()
        en_un_minuto = ahora + timedelta(minutes=1)

        pywhatkit.sendwhatmsg(
            numero,
            mensaje,
            en_un_minuto.hour,
            en_un_minuto.minute,
            wait_time=15,  # Espera 15s a que cargue WhatsApp Web
            tab_close=True  # Cierra pestaña automáticamente
        )
        return True
    except Exception as e:
        print(f"Error pywhatkit: {e}")
        return False


def enviar_whatsapp_inmediato(numero, mensaje):
    """
    Envía mensaje AHORA MISMO usando pywhatkit
    Versión más rápida
    """
    try:
        pywhatkit.sendwhatmsg_instantly(
            numero,
            mensaje,
            wait_time=10,
            tab_close=True
        )
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False


# ══════════════════════════════════════════════════════════════════════
# MÉTODO 2: WhatsApp Web directo (Más rápido)
# ══════════════════════════════════════════════════════════════════════

def enviar_whatsapp_web_directo(contacto, mensaje):
    """
    Abre WhatsApp Web con el mensaje pre-escrito
    El usuario solo necesita dar Enter

    Ventaja: NO interrumpe el trabajo, solo abre una pestaña
    """
    try:
        # Formatear mensaje para URL
        import urllib.parse
        mensaje_encoded = urllib.parse.quote(mensaje)

        # Buscar contacto y abrir chat con mensaje
        url = f"https://web.whatsapp.com/send?text={mensaje_encoded}"

        # Si tienes el número, mejor aún:
        # url = f"https://web.whatsapp.com/send?phone={numero}&text={mensaje_encoded}"

        webbrowser.open(url)
        print(f"✅ WhatsApp Web abierto con mensaje listo para {contacto}")
        print("   Solo presiona Enter para enviar")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


# ══════════════════════════════════════════════════════════════════════
# MÉTODO 3: App de WhatsApp con clipboard (Híbrido)
# ══════════════════════════════════════════════════════════════════════

def preparar_mensaje_whatsapp(contacto, mensaje):
    """
    Copia el mensaje al clipboard y abre WhatsApp
    Tú solo pegas y envías (Ctrl+V, Enter)

    Ventaja: Usa la app instalada, mínima interrupción
    """
    try:
        import subprocess

        # Copiar mensaje al clipboard
        pyperclip.copy(mensaje)

        # Abrir WhatsApp (app instalada)
        try:
            subprocess.Popen(["whatsapp://"])
        except:
            # Fallback a WhatsApp Web
            webbrowser.open("https://web.whatsapp.com")

        print(f"✅ WhatsApp abierto")
        print(f"📋 Mensaje copiado al clipboard")
        print(f"💡 Busca '{contacto}', pega (Ctrl+V) y envía (Enter)")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


# ══════════════════════════════════════════════════════════════════════
# MÉTODO 4: Cola de mensajes (Envío diferido)
# ══════════════════════════════════════════════════════════════════════

import json
import os

COLA_MENSAJES = os.path.join(os.path.dirname(__file__), "cola_whatsapp.json")

def agregar_a_cola(contacto, mensaje, prioridad="normal"):
    """
    Agrega mensaje a cola para enviar después
    No interrumpe nada
    """
    try:
        # Cargar cola existente
        if os.path.exists(COLA_MENSAJES):
            with open(COLA_MENSAJES, "r", encoding="utf-8") as f:
                cola = json.load(f)
        else:
            cola = []

        # Agregar nuevo mensaje
        cola.append({
            "contacto": contacto,
            "mensaje": mensaje,
            "timestamp": datetime.now().isoformat(),
            "prioridad": prioridad,
            "enviado": False
        })

        # Guardar cola
        with open(COLA_MENSAJES, "w", encoding="utf-8") as f:
            json.dump(cola, f, indent=2, ensure_ascii=False)

        print(f"✅ Mensaje agregado a cola para {contacto}")
        print(f"💡 Di 'enviar mensajes pendientes' cuando estés listo")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def ver_cola_mensajes():
    """Ver mensajes pendientes de enviar"""
    try:
        if not os.path.exists(COLA_MENSAJES):
            return "No hay mensajes pendientes."

        with open(COLA_MENSAJES, "r", encoding="utf-8") as f:
            cola = json.load(f)

        pendientes = [m for m in cola if not m.get("enviado")]

        if not pendientes:
            return "No hay mensajes pendientes."

        texto = "📬 Mensajes pendientes:\n\n"
        for i, msg in enumerate(pendientes, 1):
            texto += f"{i}. Para: {msg['contacto']}\n"
            texto += f"   Mensaje: {msg['mensaje'][:50]}...\n"
            texto += f"   Hora: {msg['timestamp']}\n\n"

        return texto
    except Exception as e:
        return f"Error: {e}"


# ══════════════════════════════════════════════════════════════════════
# RECOMENDACIÓN DE USO
# ══════════════════════════════════════════════════════════════════════

def enviar_whatsapp_recomendado(contacto, mensaje, numero=None):
    """
    Método recomendado según disponibilidad

    Prioridad:
    1. pywhatkit con número (más automático)
    2. WhatsApp Web directo (semi-automático)
    3. Preparar mensaje (manual pero rápido)
    4. Cola (diferido)
    """

    # Si tiene número, usar pywhatkit
    if numero:
        print(f"📱 Enviando con pywhatkit a {numero}...")
        return enviar_whatsapp_inmediato(numero, mensaje)

    # Si no, usar WhatsApp Web directo
    print(f"🌐 Abriendo WhatsApp Web con mensaje listo...")
    return enviar_whatsapp_web_directo(contacto, mensaje)


# ══════════════════════════════════════════════════════════════════════
# INSTALACIÓN
# ══════════════════════════════════════════════════════════════════════

"""
Para instalar las dependencias:

pip install pywhatkit
pip install pyperclip

USO BÁSICO:
-----------

# Con número de teléfono (más automático):
enviar_whatsapp_recomendado("Juan", "Hola!", "+573001234567")

# Sin número (semi-automático):
enviar_whatsapp_recomendado("Juan", "Hola!")

# Preparar mensaje (manual):
preparar_mensaje_whatsapp("Juan", "Hola!")

# Agregar a cola (diferido):
agregar_a_cola("Juan", "Hola!")
"""

if __name__ == "__main__":
    print("=" * 70)
    print("📱 SISTEMA DE WHATSAPP EN SEGUNDO PLANO")
    print("=" * 70)
    print()
    print("Métodos disponibles:")
    print()
    print("1️⃣  pywhatkit (Automático)")
    print("    • Envía automáticamente")
    print("    • Necesita número con código (+57...)")
    print("    • Cierra pestaña solo")
    print()
    print("2️⃣  WhatsApp Web directo (Semi-automático)")
    print("    • Abre con mensaje listo")
    print("    • Solo presionas Enter")
    print("    • No necesita número")
    print()
    print("3️⃣  Preparar mensaje (Manual)")
    print("    • Copia mensaje al clipboard")
    print("    • Abre WhatsApp")
    print("    • Pegas y envías")
    print()
    print("4️⃣  Cola de mensajes (Diferido)")
    print("    • Guarda para después")
    print("    • No interrumpe nada")
    print("    • Envías cuando quieras")
    print()
    print("=" * 70)
