"""
📱 CONFIGURADOR DE CONTACTOS PARA WHATSAPP AUTOMÁTICO
Agrega tus contactos fácilmente
"""

import json
import os

CONTACTOS_FILE = os.path.join(os.path.dirname(__file__), "contactos.json")

def cargar_contactos():
    """Carga contactos existentes"""
    if os.path.exists(CONTACTOS_FILE):
        try:
            with open(CONTACTOS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {}

def guardar_contactos(contactos):
    """Guarda contactos"""
    try:
        with open(CONTACTOS_FILE, "w", encoding="utf-8") as f:
            json.dump(contactos, f, indent=2, ensure_ascii=False)
        return True
    except:
        return False

def normalizar_numero(numero):
    """
    Normaliza número de teléfono
    - Quita espacios, guiones, paréntesis
    - Agrega +57 si falta
    """
    # Quitar espacios, guiones, paréntesis
    numero = numero.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")

    # Si no empieza con +, agregar +57 (Colombia)
    if not numero.startswith("+"):
        # Si empieza con 57, agregar solo +
        if numero.startswith("57"):
            numero = "+" + numero
        # Si no, agregar +57
        else:
            numero = "+57" + numero

    return numero

def agregar_contacto():
    """Agregar un nuevo contacto"""
    contactos = cargar_contactos()

    print("\n📱 AGREGAR NUEVO CONTACTO")
    print("-" * 50)

    nombre = input("Nombre del contacto: ").strip().lower()
    if not nombre:
        print("❌ Nombre no puede estar vacío")
        return False

    print("\nEjemplos de número:")
    print("  • 3001234567")
    print("  • +573001234567")
    print("  • 573001234567")
    print("  • 300 123 4567")

    numero = input("\nNúmero de teléfono: ").strip()
    if not numero:
        print("❌ Número no puede estar vacío")
        return False

    # Normalizar número
    numero = normalizar_numero(numero)

    # Guardar
    contactos[nombre] = numero

    if guardar_contactos(contactos):
        print(f"\n✅ Contacto guardado:")
        print(f"   Nombre: {nombre}")
        print(f"   Número: {numero}")
        return True
    else:
        print("❌ Error al guardar")
        return False

def listar_contactos():
    """Lista todos los contactos"""
    contactos = cargar_contactos()

    if not contactos:
        print("\n📭 No hay contactos guardados")
        return

    print("\n📋 CONTACTOS GUARDADOS")
    print("-" * 50)
    for nombre, numero in contactos.items():
        print(f"  • {nombre:20} → {numero}")
    print(f"\nTotal: {len(contactos)} contactos")

def eliminar_contacto():
    """Eliminar un contacto"""
    contactos = cargar_contactos()

    if not contactos:
        print("\n📭 No hay contactos para eliminar")
        return

    listar_contactos()

    nombre = input("\n¿Qué contacto eliminar? ").strip().lower()

    if nombre in contactos:
        del contactos[nombre]
        if guardar_contactos(contactos):
            print(f"✅ Contacto '{nombre}' eliminado")
        else:
            print("❌ Error al eliminar")
    else:
        print(f"❌ Contacto '{nombre}' no encontrado")

def menu():
    """Menú principal"""
    while True:
        print("\n" + "=" * 50)
        print("📱 CONFIGURADOR DE CONTACTOS")
        print("=" * 50)
        print("\n1. Agregar contacto")
        print("2. Listar contactos")
        print("3. Eliminar contacto")
        print("4. Salir")

        opcion = input("\nOpción: ").strip()

        if opcion == "1":
            agregar_contacto()
        elif opcion == "2":
            listar_contactos()
        elif opcion == "3":
            eliminar_contacto()
        elif opcion == "4":
            print("\n👋 ¡Hasta luego!")
            break
        else:
            print("❌ Opción inválida")

if __name__ == "__main__":
    print("=" * 50)
    print("   CONFIGURADOR DE CONTACTOS PARA MIDNIGHT")
    print("=" * 50)

    menu()
