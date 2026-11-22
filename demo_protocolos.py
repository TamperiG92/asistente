"""
🎯 DEMO DEL SISTEMA DE PROTOCOLOS DINÁMICOS - MIDNIGHT

Este script demuestra cómo funciona el nuevo sistema de protocolos.
"""

import sys
import os

# Añadir directorio al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import protocolos as proto_mod

print("=" * 70)
print("🎯 SISTEMA DE PROTOCOLOS DINÁMICOS - MIDNIGHT")
print("=" * 70)
print()

# ══════════════════════════════════════════════════════════════════════
# EJEMPLO 1: Crear protocolo de mensaje
# ══════════════════════════════════════════════════════════════════════

print("📝 EJEMPLO 1: Crear protocolo 'iter' (enviar mensaje)")
print("-" * 70)

# Simular la conversación:
print("\n🧑 Usuario: crea el protocolo iter")
print("🤖 Midnight: Ok, creando protocolo 'iter'. ¿En qué consiste? ¿Qué debe hacer?")

print("\n🧑 Usuario: enviar un mensaje por whatsapp")
print("🤖 Midnight: Entendido. El protocolo 'iter' enviará un mensaje. ¿A quién se lo envío?")

print("\n🧑 Usuario: midnight")
print("🤖 Midnight: Protocolo 'iter' creado. Cuando digas 'iter', enviaré un mensaje a Midnight.")

# Crear el protocolo programáticamente
resultado = proto_mod.crear_protocolo(
    "iter",
    "enviar un mensaje por whatsapp",
    "mensaje_whatsapp",
    {"contacto": "Midnight", "mensaje": "Hola"}
)

if resultado:
    print("\n✅ Protocolo 'iter' guardado correctamente")
else:
    print("\n❌ Error al guardar el protocolo")

# ══════════════════════════════════════════════════════════════════════
# EJEMPLO 2: Crear protocolo de abrir app
# ══════════════════════════════════════════════════════════════════════

print("\n" + "=" * 70)
print("📝 EJEMPLO 2: Crear protocolo 'musica' (abrir Spotify)")
print("-" * 70)

print("\n🧑 Usuario: crea el protocolo musica")
print("🤖 Midnight: Ok, creando protocolo 'musica'. ¿En qué consiste? ¿Qué debe hacer?")

print("\n🧑 Usuario: abrir spotify")
print("🤖 Midnight: Ok. ¿Qué aplicación debo abrir?")

print("\n🧑 Usuario: spotify")
print("🤖 Midnight: Protocolo 'musica' creado. Di 'musica' para abrir spotify.")

# Crear el protocolo
proto_mod.crear_protocolo(
    "musica",
    "abrir spotify",
    "abrir_app",
    {"app": "spotify"}
)

print("\n✅ Protocolo 'musica' guardado correctamente")

# ══════════════════════════════════════════════════════════════════════
# EJEMPLO 3: Crear protocolo de búsqueda
# ══════════════════════════════════════════════════════════════════════

print("\n" + "=" * 70)
print("📝 EJEMPLO 3: Crear protocolo 'noticias' (buscar noticias)")
print("-" * 70)

proto_mod.crear_protocolo(
    "noticias",
    "buscar noticias del día",
    "buscar",
    {"query": "noticias de hoy"}
)

print("\n✅ Protocolo 'noticias' guardado correctamente")

# ══════════════════════════════════════════════════════════════════════
# LISTAR PROTOCOLOS GUARDADOS
# ══════════════════════════════════════════════════════════════════════

print("\n" + "=" * 70)
print("📋 PROTOCOLOS GUARDADOS")
print("=" * 70)

protocolos = proto_mod.listar_protocolos_guardados()

if protocolos:
    print()
    for nombre, descripcion in protocolos.items():
        print(f"   • {nombre:15} → {descripcion}")
    print()
    print(f"📊 Total: {len(protocolos)} protocolos")
else:
    print("\n   No hay protocolos guardados")

# ══════════════════════════════════════════════════════════════════════
# VERIFICAR EXISTENCIA
# ══════════════════════════════════════════════════════════════════════

print("\n" + "=" * 70)
print("🔍 VERIFICAR EXISTENCIA DE PROTOCOLOS")
print("-" * 70)

protocolos_a_verificar = ["iter", "musica", "noticias", "inexistente"]

for nombre in protocolos_a_verificar:
    existe = proto_mod.protocolo_existe(nombre)
    icono = "✅" if existe else "❌"
    print(f"   {icono} Protocolo '{nombre}': {'Existe' if existe else 'No existe'}")

# ══════════════════════════════════════════════════════════════════════
# OBTENER INFORMACIÓN DETALLADA
# ══════════════════════════════════════════════════════════════════════

print("\n" + "=" * 70)
print("📄 INFORMACIÓN DETALLADA DEL PROTOCOLO 'iter'")
print("-" * 70)

info = proto_mod.obtener_protocolo("iter")
if info:
    print(f"\n   Nombre:       {info['nombre']}")
    print(f"   Descripción:  {info['descripcion']}")
    print(f"   Tipo:         {info['accion_tipo']}")
    print(f"   Parámetros:   {info['parametros']}")
    print(f"   Creado:       {'Sí' if info.get('creado') else 'No'}")
else:
    print("\n   ❌ Protocolo no encontrado")

# ══════════════════════════════════════════════════════════════════════
# CÓMO USAR EN MIDNIGHT
# ══════════════════════════════════════════════════════════════════════

print("\n" + "=" * 70)
print("💡 CÓMO USAR EN MIDNIGHT")
print("=" * 70)

print("""
1️⃣  CREAR UN PROTOCOLO:
   🧑 "crea el protocolo [nombre]"
   🤖 "¿En qué consiste? ¿Qué debe hacer?"
   🧑 [Explicar la acción]
   🤖 [Preguntas adicionales si es necesario]
   🤖 "Protocolo creado!"

2️⃣  EJECUTAR UN PROTOCOLO:
   🧑 "[nombre del protocolo]"
   🤖 [Ejecuta la acción guardada]

3️⃣  LISTAR PROTOCOLOS:
   🧑 "lista los protocolos" o "mis protocolos"
   🤖 [Muestra todos los protocolos guardados]

EJEMPLOS DE PROTOCOLOS:
   • "crea el protocolo iter" → Enviar mensaje a contacto
   • "crea el protocolo musica" → Abrir Spotify
   • "crea el protocolo noticias" → Buscar noticias
   • "crea el protocolo trabajo" → Abrir apps de trabajo
   • "crea el protocolo estudiar" → Acción personalizada
""")

# ══════════════════════════════════════════════════════════════════════
# TIPOS DE ACCIONES SOPORTADAS
# ══════════════════════════════════════════════════════════════════════

print("=" * 70)
print("🎨 TIPOS DE ACCIONES SOPORTADAS")
print("=" * 70)

acciones = [
    ("mensaje_whatsapp", "Enviar mensaje por WhatsApp", "enviar mensaje a [contacto]"),
    ("abrir_app", "Abrir una aplicación", "abrir [app]"),
    ("buscar", "Buscar en internet", "buscar [tema]"),
    ("personalizado", "Acción personalizada", "cualquier otra acción"),
]

print()
for tipo, descripcion, ejemplo in acciones:
    print(f"   📌 {tipo:20} → {descripcion:30} (ej: '{ejemplo}')")

print("\n" + "=" * 70)
print("✅ SISTEMA DE PROTOCOLOS LISTO PARA USAR")
print("=" * 70)
print()
print("🎯 Prueba creando un protocolo en Midnight:")
print("   'crea el protocolo iter'")
print()
