# Protocolos personalizados de Midnight
# Este archivo es generado y modificado automáticamente

import os
import json

protocolos = {}
PROTOCOLOS_DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "protocolos_data.json")

def registrar(nombre, funcion):
    """Registra un protocolo con su función asociada"""
    protocolos[nombre.lower()] = funcion

def ejecutar_protocolo(nombre):
    """Ejecuta un protocolo si existe"""
    nombre_lower = nombre.lower()
    for key in protocolos:
        if key in nombre_lower or nombre_lower in key:
            protocolos[key]()
            return True
    return False

def listar_protocolos():
    """Lista todos los protocolos disponibles"""
    return list(protocolos.keys())

# ══════════════════════════════════════════════════════════════════════
# SISTEMA DE PROTOCOLOS DINÁMICOS
# ══════════════════════════════════════════════════════════════════════

def cargar_protocolos_guardados():
    """Carga protocolos guardados desde el archivo JSON"""
    if not os.path.exists(PROTOCOLOS_DATA_PATH):
        return {}
    try:
        with open(PROTOCOLOS_DATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def guardar_protocolos_guardados(datos):
    """Guarda protocolos en el archivo JSON"""
    try:
        with open(PROTOCOLOS_DATA_PATH, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=2, ensure_ascii=False)
        return True
    except:
        return False

def crear_protocolo(nombre, descripcion, accion_tipo, parametros=None, oculto=False):
    """
    Crea un nuevo protocolo dinámico

    Args:
        nombre: Nombre del protocolo (ej: "iter")
        descripcion: Qué hace el protocolo (ej: "enviar mensaje a midnight")
        accion_tipo: Tipo de acción (ej: "mensaje_whatsapp", "abrir_app", "buscar")
        parametros: Parámetros específicos (ej: {"contacto": "midnight", "mensaje": "..."})
        oculto: Si es True, no aparece en "lista protocolos" (default: False)
    """
    protocolos_guardados = cargar_protocolos_guardados()

    # Si existe y no especifican oculto, mantener el valor actual
    if nombre.lower() in protocolos_guardados and oculto is None:
        oculto = protocolos_guardados[nombre.lower()].get("oculto", False)

    protocolos_guardados[nombre.lower()] = {
        "nombre": nombre,
        "descripcion": descripcion,
        "accion_tipo": accion_tipo,
        "parametros": parametros or {},
        "oculto": oculto,
        "creado": True
    }

    return guardar_protocolos_guardados(protocolos_guardados)

def obtener_protocolo(nombre):
    """Obtiene información de un protocolo guardado"""
    protocolos_guardados = cargar_protocolos_guardados()
    return protocolos_guardados.get(nombre.lower())

def eliminar_protocolo(nombre):
    """Elimina un protocolo guardado"""
    protocolos_guardados = cargar_protocolos_guardados()
    if nombre.lower() in protocolos_guardados:
        del protocolos_guardados[nombre.lower()]
        return guardar_protocolos_guardados(protocolos_guardados)
    return False

def listar_protocolos_guardados(solo_visibles=False):
    """
    Lista protocolos guardados con sus descripciones

    Args:
        solo_visibles: Si es True, solo lista protocolos no ocultos (default: False)

    Returns:
        dict: {nombre: descripcion}
    """
    protocolos_guardados = cargar_protocolos_guardados()

    if solo_visibles:
        # Filtrar solo los no ocultos
        return {nombre: info["descripcion"]
                for nombre, info in protocolos_guardados.items()
                if not info.get("oculto", False)}
    else:
        # Todos los protocolos
        return {nombre: info["descripcion"] for nombre, info in protocolos_guardados.items()}

def protocolo_existe(nombre):
    """Verifica si un protocolo existe"""
    protocolos_guardados = cargar_protocolos_guardados()
    return nombre.lower() in protocolos_guardados