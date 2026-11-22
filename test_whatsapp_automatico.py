"""
🧪 TEST: WhatsApp 100% Automático
"""

import pywhatkit as kit
from datetime import datetime, timedelta
import json
import os

print("=" * 70)
print("🧪 TEST DE WHATSAPP 100% AUTOMÁTICO")
print("=" * 70)
print()

# Cargar contactos
contactos_file = "contactos.json"
with open(contactos_file, "r", encoding="utf-8") as f:
    contactos = json.load(f)

print("📋 Tus contactos:")
for nombre, numero in contactos.items():
    print(f"  • {nombre}: {numero}")
print()

# Seleccionar contacto
nombre = input("¿A quién enviar? (massiel/david felipe): ").strip().lower()
mensaje = input("Mensaje: ").strip()

if nombre in contactos:
    numero = contactos[nombre]

    print()
    print("📱 Enviando con pywhatkit...")
    print(f"   Contacto: {nombre} ({numero})")
    print(f"   Mensaje: {mensaje}")
    print()

    # Enviar en 1 minuto
    ahora = datetime.now()
    en_un_minuto = ahora + timedelta(minutes=1)

    print(f"⏰ Se enviará a las {en_un_minuto.strftime('%H:%M')}")
    print(f"💡 NO toques nada, se envía SOLO")
    print()

    try:
        kit.sendwhatmsg(
            numero,
            mensaje,
            en_un_minuto.hour,
            en_un_minuto.minute,
            wait_time=15,
            tab_close=True,
            close_time=2
        )

        print()
        print("✅ ¡Mensaje enviado automáticamente!")
        print("💡 La pestaña se cerró sola")

    except Exception as e:
        print(f"❌ Error: {e}")
else:
    print(f"❌ Contacto '{nombre}' no encontrado")
