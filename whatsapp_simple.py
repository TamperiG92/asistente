"""
📱 WHATSAPP SIMPLE CON PYWHATKIT
La solución MÁS FÁCIL - 100% automático
"""

import pywhatkit as kit
import time
from datetime import datetime, timedelta

def enviar_whatsapp_simple(numero, mensaje):
    """
    Envía WhatsApp AUTOMÁTICAMENTE

    Args:
        numero: Número con código (+573001234567)
        mensaje: Texto del mensaje

    Returns:
        bool: True si se envió
    """
    try:
        # Enviar AHORA (en 2 minutos, mínimo de pywhatkit)
        ahora = datetime.now()
        en_dos_min = ahora + timedelta(minutes=2)

        print(f"📱 Enviando mensaje a {numero}...")
        print(f"⏰ Se enviará a las {en_dos_min.strftime('%H:%M')}")

        kit.sendwhatmsg(
            numero,
            mensaje,
            en_dos_min.hour,
            en_dos_min.minute,
            wait_time=20,      # Espera 20s a que cargue WhatsApp Web
            tab_close=True,    # Cierra pestaña automáticamente
            close_time=3       # Cierra en 3s después de enviar
        )

        print("✅ Mensaje enviado automáticamente")
        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def enviar_whatsapp_inmediato(numero, mensaje):
    """
    Versión más rápida - envía casi instantáneamente
    """
    try:
        print(f"📱 Enviando mensaje AHORA a {numero}...")

        kit.sendwhatmsg_instantly(
            numero,
            mensaje,
            wait_time=15,
            tab_close=True,
            close_time=2
        )

        print("✅ Mensaje enviado")
        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


# Base de datos de contactos con números
CONTACTOS = {
    # Agrega tus contactos aquí:
    # "midnight": "+573001234567",
    # "mama": "+573009876543",
}

def guardar_contacto(nombre, numero):
    """Guarda un contacto en la base de datos"""
    import json
    import os

    contactos_file = os.path.join(os.path.dirname(__file__), "contactos.json")

    try:
        if os.path.exists(contactos_file):
            with open(contactos_file, "r", encoding="utf-8") as f:
                contactos = json.load(f)
        else:
            contactos = {}

        contactos[nombre.lower()] = numero

        with open(contactos_file, "w", encoding="utf-8") as f:
            json.dump(contactos, f, indent=2, ensure_ascii=False)

        return True
    except:
        return False


def cargar_contactos():
    """Carga contactos de la base de datos"""
    import json
    import os

    contactos_file = os.path.join(os.path.dirname(__file__), "contactos.json")

    if os.path.exists(contactos_file):
        try:
            with open(contactos_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass

    return {}


def obtener_numero(nombre):
    """Obtiene número de un contacto"""
    contactos = cargar_contactos()
    return contactos.get(nombre.lower())


def enviar_a_contacto(nombre, mensaje):
    """
    Envía mensaje usando el nombre del contacto
    (Busca el número en la base de datos)
    """
    numero = obtener_numero(nombre)

    if not numero:
        print(f"❌ No tengo el número de {nombre}")
        print(f"💡 Guárdalo primero:")
        print(f'   guardar_contacto("{nombre}", "+573001234567")')
        return False

    return enviar_whatsapp_inmediato(numero, mensaje)


# ══════════════════════════════════════════════════════════════════════
# INSTALACIÓN
# ══════════════════════════════════════════════════════════════════════

"""
PASO 1: Instalar pywhatkit
---------------------------
pip install pywhatkit

PASO 2: Guardar números de contactos
-------------------------------------
# Opción A: En el código
CONTACTOS = {
    "midnight": "+573001234567",
    "mama": "+573009876543",
}

# Opción B: Con función
guardar_contacto("midnight", "+573001234567")

PASO 3: Usar
------------
enviar_a_contacto("midnight", "Hola!")

¡ESO ES TODO! 100% automático, sin configuración compleja.
"""


if __name__ == "__main__":
    print("=" * 70)
    print("📱 WHATSAPP SIMPLE - pywhatkit")
    print("=" * 70)
    print()
    print("Esta es la solución MÁS FÁCIL:")
    print("  1. Instala: pip install pywhatkit")
    print("  2. Guarda números de contactos")
    print("  3. ¡Listo!")
    print()
    print("Ventajas:")
    print("  ✅ 100% automático")
    print("  ✅ No requiere Selenium")
    print("  ✅ No requiere escanear QR")
    print("  ✅ Solo necesitas el número")
    print()
    print("Desventaja:")
    print("  ⚠️  Necesitas el número de teléfono con código (+57...)")
    print()
    print("=" * 70)

    # Test
    opcion = input("\n¿Quieres hacer un test? (s/n): ")

    if opcion.lower() == "s":
        print("\n📱 CONFIGURAR CONTACTO DE PRUEBA")
        nombre = input("Nombre del contacto: ")
        numero = input("Número (+57...): ")

        if guardar_contacto(nombre, numero):
            print(f"✅ Contacto '{nombre}' guardado")

            mensaje = input("Mensaje de prueba: ")

            if enviar_a_contacto(nombre, mensaje):
                print("\n✅ ¡Mensaje enviado automáticamente!")
            else:
                print("\n❌ Error al enviar")
        else:
            print("❌ Error al guardar contacto")
