#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
   PANEL DE PROTOCOLOS - Midnight v2.1.3
═══════════════════════════════════════════════════════════════════════════════

Panel de administración secreto para gestionar protocolos.
Acceso mediante código secreto.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import hashlib
import base64
from cryptography.fernet import Fernet
import protocolos as proto_mod


# Colores Midnight
NEGRO = "#000000"
MORADO_NEON = "#BB00FF"
MORADO_BRILLANTE = "#DD66FF"
FONDO = "#0a0014"
FONDO_OSCURO = "#05000a"


class PanelProtocolos:
    """Panel de administración de protocolos"""

    def __init__(self):
        self.ventana = None
        self.config_path = os.path.join(os.path.dirname(__file__), ".panel_config.json")

    def verificar_codigo(self, codigo_ingresado):
        """
        Verifica si el código ingresado es correcto

        Returns:
            bool: True si es correcto, False si no, None si no existe archivo de configuración
        """
        if not os.path.exists(self.config_path):
            # No existe el archivo - retornar None
            return None

        with open(self.config_path, "r") as f:
            config = json.load(f)

        # Hash del código ingresado
        hash_ingresado = hashlib.sha256(codigo_ingresado.encode()).hexdigest()

        return hash_ingresado == config.get("codigo_hash")

    def guardar_codigo(self, codigo):
        """Guarda el código de acceso (hasheado)"""
        hash_codigo = hashlib.sha256(codigo.encode()).hexdigest()

        config = {
            "codigo_hash": hash_codigo,
            "primera_vez": False
        }

        with open(self.config_path, "w") as f:
            json.dump(config, f)

    def solicitar_codigo(self, es_primera_vez=False):
        """
        Muestra ventana para ingresar código

        Returns:
            str: Código ingresado o None si canceló
        """
        ventana_codigo = tk.Toplevel()
        ventana_codigo.title("Acceso al Panel")
        ventana_codigo.configure(bg=FONDO)
        ventana_codigo.geometry("400x250")
        ventana_codigo.resizable(False, False)

        # Centrar ventana
        ventana_codigo.update_idletasks()
        x = (ventana_codigo.winfo_screenwidth() // 2) - (400 // 2)
        y = (ventana_codigo.winfo_screenheight() // 2) - (250 // 2)
        ventana_codigo.geometry(f"+{x}+{y}")

        ventana_codigo.transient()
        ventana_codigo.grab_set()

        # Frame principal
        frame = tk.Frame(ventana_codigo, bg=FONDO, padx=30, pady=30)
        frame.pack(fill="both", expand=True)

        # Título
        if es_primera_vez:
            titulo = "🔒 Configurar Código de Acceso"
            instruccion = "Elige un código de 4-8 caracteres\npara acceder al panel:"
        else:
            titulo = "🔒 Acceso al Panel"
            instruccion = "Ingresa tu código de acceso:\n(Código por defecto: midnight)"

        tk.Label(frame, text=titulo, bg=FONDO, fg=MORADO_NEON,
                 font=("Consolas", 14, "bold")).pack(pady=(0, 10))

        tk.Label(frame, text=instruccion, bg=FONDO, fg="#aaaaaa",
                 font=("Consolas", 9)).pack(pady=(0, 20))

        # Entry para código
        entry_codigo = tk.Entry(frame, show="●", bg="#1a0028", fg=MORADO_BRILLANTE,
                                font=("Consolas", 14), relief="flat", bd=10,
                                insertbackground=MORADO_NEON)
        entry_codigo.pack(fill="x", pady=(0, 20))
        entry_codigo.focus()

        resultado = {"codigo": None}

        def confirmar():
            codigo = entry_codigo.get().strip()

            if es_primera_vez:
                if len(codigo) < 4 or len(codigo) > 8:
                    messagebox.showwarning("Código inválido",
                                          "El código debe tener entre 4 y 8 caracteres")
                    return

            resultado["codigo"] = codigo
            ventana_codigo.destroy()

        def cancelar():
            ventana_codigo.destroy()

        # Botones
        frame_botones = tk.Frame(frame, bg=FONDO)
        frame_botones.pack()

        btn_ok = tk.Button(frame_botones, text="Aceptar", bg=MORADO_NEON, fg=NEGRO,
                          font=("Consolas", 10, "bold"), relief="flat",
                          cursor="hand2", command=confirmar, padx=20, pady=8)
        btn_ok.pack(side="left", padx=5)

        btn_cancel = tk.Button(frame_botones, text="Cancelar", bg="#440066", fg="#aaaaaa",
                               font=("Consolas", 10), relief="flat",
                               cursor="hand2", command=cancelar, padx=20, pady=8)
        btn_cancel.pack(side="left", padx=5)

        # Enter para confirmar
        entry_codigo.bind("<Return>", lambda e: confirmar())

        ventana_codigo.wait_window()
        return resultado["codigo"]

    def abrir_panel(self, codigo_ingresado=None):
        """
        Abre el panel de protocolos

        Args:
            codigo_ingresado: Código ya verificado (opcional)
        """
        # Verificar código si no fue proporcionado
        if codigo_ingresado is None:
            # Pedir código (si no existe, se crea automáticamente con "midnight")
            codigo = self.solicitar_codigo(es_primera_vez=False)
            if not codigo:
                return  # Canceló

            if not self.verificar_codigo(codigo):
                messagebox.showerror("Acceso denegado", "Código incorrecto")
                return

        # Crear ventana del panel
        self.ventana = tk.Toplevel()
        self.ventana.title("🌙 Midnight - Panel de Protocolos")
        self.ventana.configure(bg=FONDO)
        self.ventana.geometry("950x650")

        # Centrar ventana
        self.ventana.update_idletasks()
        x = (self.ventana.winfo_screenwidth() // 2) - (950 // 2)
        y = (self.ventana.winfo_screenheight() // 2) - (650 // 2)
        self.ventana.geometry(f"+{x}+{y}")

        self._crear_ui()
        self._cargar_protocolos()

    def _crear_ui(self):
        """Crea la interfaz del panel"""
        # Header
        header = tk.Frame(self.ventana, bg=FONDO_OSCURO, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(header, text="🌙 PANEL DE PROTOCOLOS",
                bg=FONDO_OSCURO, fg=MORADO_NEON,
                font=("Consolas", 16, "bold")).pack(side="left", padx=20, pady=15)

        # Frame principal
        frame_main = tk.Frame(self.ventana, bg=FONDO)
        frame_main.pack(fill="both", expand=True, padx=20, pady=20)

        # Lista de protocolos (Treeview)
        frame_lista = tk.Frame(frame_main, bg=FONDO)
        frame_lista.pack(fill="both", expand=True)

        tk.Label(frame_lista, text="📋 Protocolos:", bg=FONDO, fg=MORADO_BRILLANTE,
                font=("Consolas", 11, "bold")).pack(anchor="w", pady=(0, 10))

        # Scrollbar
        scrollbar = tk.Scrollbar(frame_lista)
        scrollbar.pack(side="right", fill="y")

        # Treeview
        self.tree = ttk.Treeview(frame_lista, columns=("Nombre", "Descripción", "Tipo", "Visible"),
                                 show="headings", yscrollcommand=scrollbar.set, height=15)

        self.tree.heading("Nombre", text="Nombre")
        self.tree.heading("Descripción", text="Descripción")
        self.tree.heading("Tipo", text="Tipo")
        self.tree.heading("Visible", text="Visible")

        self.tree.column("Nombre", width=120)
        self.tree.column("Descripción", width=300)
        self.tree.column("Tipo", width=150)
        self.tree.column("Visible", width=80)

        self.tree.pack(fill="both", expand=True)
        scrollbar.config(command=self.tree.yview)

        # Estilo del Treeview
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                       background="#1a0028",
                       foreground=MORADO_BRILLANTE,
                       fieldbackground="#1a0028",
                       borderwidth=0)
        style.configure("Treeview.Heading",
                       background="#2a0040",
                       foreground=MORADO_NEON,
                       font=("Consolas", 9, "bold"))
        style.map("Treeview",
                 background=[("selected", MORADO_NEON)],
                 foreground=[("selected", NEGRO)])

        # Botones de acción
        frame_botones = tk.Frame(frame_main, bg=FONDO)
        frame_botones.pack(fill="x", pady=(15, 0))

        botones = [
            ("+ Nuevo", self._nuevo_protocolo, MORADO_NEON),
            ("✏️ Editar", self._editar_protocolo, "#6600aa"),
            ("👁️ Visible/Oculto", self._toggle_visible, "#4400aa"),
            ("🗑️ Eliminar", self._eliminar_protocolo, "#aa0066"),
            ("📤 Exportar", self._exportar_protocolos, "#0066aa"),
            ("📥 Importar", self._importar_protocolos, "#00aa66"),
        ]

        for texto, comando, color in botones:
            btn = tk.Button(frame_botones, text=texto, bg=color, fg="#ffffff",
                           font=("Consolas", 9, "bold"), relief="flat",
                           cursor="hand2", command=comando, padx=15, pady=8)
            btn.pack(side="left", padx=5)

        # Footer - Configuración
        footer = tk.Frame(self.ventana, bg=FONDO_OSCURO, height=50)
        footer.pack(fill="x")
        footer.pack_propagate(False)

        btn_config = tk.Button(footer, text="⚙️ Cambiar Código", bg="#440066", fg="#aaaaaa",
                              font=("Consolas", 9), relief="flat",
                              cursor="hand2", command=self._cambiar_codigo, padx=15, pady=5)
        btn_config.pack(side="left", padx=20, pady=10)

        btn_cerrar = tk.Button(footer, text="❌ Cerrar", bg="#660044", fg="#aaaaaa",
                              font=("Consolas", 9), relief="flat",
                              cursor="hand2", command=self.ventana.destroy, padx=15, pady=5)
        btn_cerrar.pack(side="right", padx=20, pady=10)

    def _cargar_protocolos(self):
        """Carga los protocolos en el Treeview"""
        # Limpiar tree
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Cargar protocolos
        datos = proto_mod.cargar_protocolos_guardados()

        # Manejar ambos formatos: con o sin clave "protocolos"
        if "protocolos" in datos:
            protocolos = datos["protocolos"]
        else:
            # El archivo está en formato directo (sin clave "protocolos")
            protocolos = datos

        for nombre, info in protocolos.items():
            descripcion = info.get("descripcion", "")
            tipo = info.get("accion_tipo", "")
            oculto = info.get("oculto", False)
            visible_texto = "No" if oculto else "Sí"

            self.tree.insert("", "end", values=(nombre, descripcion, tipo, visible_texto))

    def _nuevo_protocolo(self):
        """Crear nuevo protocolo"""
        ventana = tk.Toplevel(self.ventana)
        ventana.title("Nuevo Protocolo")
        ventana.configure(bg=FONDO)
        ventana.geometry("650x600")

        # Centrar
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (650 // 2)
        y = (ventana.winfo_screenheight() // 2) - (600 // 2)
        ventana.geometry(f"+{x}+{y}")

        ventana.transient(self.ventana)
        ventana.grab_set()

        frame = tk.Frame(ventana, bg=FONDO, padx=30, pady=20)
        frame.pack(fill="both", expand=True)

        # Nombre
        tk.Label(frame, text="Nombre:", bg=FONDO, fg=MORADO_BRILLANTE,
                font=("Consolas", 10, "bold")).pack(anchor="w")
        entry_nombre = tk.Entry(frame, bg="#1a0028", fg=MORADO_BRILLANTE,
                               font=("Consolas", 10), relief="flat", bd=8)
        entry_nombre.pack(fill="x", pady=(5, 15))

        # Descripción
        tk.Label(frame, text="Descripción:", bg=FONDO, fg=MORADO_BRILLANTE,
                font=("Consolas", 10, "bold")).pack(anchor="w")
        entry_desc = tk.Entry(frame, bg="#1a0028", fg=MORADO_BRILLANTE,
                             font=("Consolas", 10), relief="flat", bd=8)
        entry_desc.pack(fill="x", pady=(5, 15))

        # Tipo
        tk.Label(frame, text="Tipo:", bg=FONDO, fg=MORADO_BRILLANTE,
                font=("Consolas", 10, "bold")).pack(anchor="w")
        combo_tipo = ttk.Combobox(frame, values=[
            "mensaje_whatsapp", "abrir_app", "buscar", "personalizado"
        ], state="readonly", font=("Consolas", 10))
        combo_tipo.set("personalizado")
        combo_tipo.pack(fill="x", pady=(5, 15))

        # Parámetros (JSON)
        tk.Label(frame, text="Parámetros (JSON):", bg=FONDO, fg=MORADO_BRILLANTE,
                font=("Consolas", 10, "bold")).pack(anchor="w")
        text_params = tk.Text(frame, bg="#1a0028", fg=MORADO_BRILLANTE,
                             font=("Consolas", 9), relief="flat", bd=8, height=10)
        text_params.insert("1.0", '{"ejemplo": "valor"}')
        text_params.pack(fill="both", expand=True, pady=(5, 15))

        # Oculto
        var_oculto = tk.BooleanVar(value=False)
        check_oculto = tk.Checkbutton(frame, text="Oculto (no aparece en 'lista protocolos')",
                                      variable=var_oculto, bg=FONDO, fg=MORADO_BRILLANTE,
                                      selectcolor="#1a0028", font=("Consolas", 9))
        check_oculto.pack(anchor="w", pady=(0, 15))

        def guardar():
            nombre = entry_nombre.get().strip()
            descripcion = entry_desc.get().strip()
            tipo = combo_tipo.get()

            if not nombre:
                messagebox.showwarning("Error", "El nombre es obligatorio")
                return

            try:
                parametros = json.loads(text_params.get("1.0", "end"))
            except:
                messagebox.showwarning("Error", "Los parámetros deben ser JSON válido")
                return

            # Crear protocolo
            exito = proto_mod.crear_protocolo(nombre, descripcion, tipo, parametros, var_oculto.get())

            if exito:
                messagebox.showinfo("Éxito", f"Protocolo '{nombre}' creado")
                self._cargar_protocolos()
                ventana.destroy()
            else:
                messagebox.showerror("Error", "No se pudo crear el protocolo")

        # Botones
        frame_btns = tk.Frame(frame, bg=FONDO)
        frame_btns.pack(fill="x")

        tk.Button(frame_btns, text="💾 Guardar", bg=MORADO_NEON, fg=NEGRO,
                 font=("Consolas", 10, "bold"), relief="flat",
                 cursor="hand2", command=guardar, padx=20, pady=8).pack(side="left", padx=5)

        tk.Button(frame_btns, text="❌ Cancelar", bg="#440066", fg="#aaaaaa",
                 font=("Consolas", 10), relief="flat",
                 cursor="hand2", command=ventana.destroy, padx=20, pady=8).pack(side="left", padx=5)

    def _editar_protocolo(self):
        """Editar protocolo seleccionado"""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un protocolo")
            return

        nombre = self.tree.item(seleccion[0])["values"][0]
        protocolo = proto_mod.obtener_protocolo(nombre)

        if not protocolo:
            messagebox.showerror("Error", "Protocolo no encontrado")
            return

        # VALIDAR CÓDIGO ANTES DE EDITAR
        codigo = self.solicitar_codigo(es_primera_vez=False)
        if not codigo:
            return  # Canceló

        if not self.verificar_codigo(codigo):
            messagebox.showerror("Acceso denegado", "Código incorrecto")
            return

        # Crear ventana de edición
        ventana = tk.Toplevel(self.ventana)
        ventana.title(f"Editar Protocolo: {nombre}")
        ventana.configure(bg=FONDO)
        ventana.geometry("650x600")

        # Centrar
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (650 // 2)
        y = (ventana.winfo_screenheight() // 2) - (600 // 2)
        ventana.geometry(f"+{x}+{y}")

        ventana.transient(self.ventana)
        ventana.grab_set()

        frame = tk.Frame(ventana, bg=FONDO, padx=30, pady=20)
        frame.pack(fill="both", expand=True)

        # Nombre (solo lectura)
        tk.Label(frame, text="Nombre:", bg=FONDO, fg=MORADO_BRILLANTE,
                font=("Consolas", 10, "bold")).pack(anchor="w")
        entry_nombre = tk.Entry(frame, bg="#1a0028", fg="#888888",
                               font=("Consolas", 10), relief="flat", bd=8, state="readonly")
        entry_nombre.insert(0, protocolo["nombre"])
        entry_nombre.pack(fill="x", pady=(5, 15))

        # Descripción
        tk.Label(frame, text="Descripción:", bg=FONDO, fg=MORADO_BRILLANTE,
                font=("Consolas", 10, "bold")).pack(anchor="w")
        entry_desc = tk.Entry(frame, bg="#1a0028", fg=MORADO_BRILLANTE,
                             font=("Consolas", 10), relief="flat", bd=8)
        entry_desc.insert(0, protocolo.get("descripcion", ""))
        entry_desc.pack(fill="x", pady=(5, 15))

        # Tipo
        tk.Label(frame, text="Tipo:", bg=FONDO, fg=MORADO_BRILLANTE,
                font=("Consolas", 10, "bold")).pack(anchor="w")
        combo_tipo = ttk.Combobox(frame, values=[
            "mensaje_whatsapp", "abrir_app", "buscar", "personalizado"
        ], state="readonly", font=("Consolas", 10))
        combo_tipo.set(protocolo.get("accion_tipo", "personalizado"))
        combo_tipo.pack(fill="x", pady=(5, 15))

        # Parámetros (JSON)
        tk.Label(frame, text="Parámetros (JSON):", bg=FONDO, fg=MORADO_BRILLANTE,
                font=("Consolas", 10, "bold")).pack(anchor="w")
        text_params = tk.Text(frame, bg="#1a0028", fg=MORADO_BRILLANTE,
                             font=("Consolas", 9), relief="flat", bd=8, height=10)
        text_params.insert("1.0", json.dumps(protocolo.get("parametros", {}), indent=2, ensure_ascii=False))
        text_params.pack(fill="both", expand=True, pady=(5, 15))

        # Oculto
        var_oculto = tk.BooleanVar(value=protocolo.get("oculto", False))
        check_oculto = tk.Checkbutton(frame, text="Oculto (no aparece en 'lista protocolos')",
                                      variable=var_oculto, bg=FONDO, fg=MORADO_BRILLANTE,
                                      selectcolor="#1a0028", font=("Consolas", 9))
        check_oculto.pack(anchor="w", pady=(0, 15))

        def guardar():
            descripcion = entry_desc.get().strip()
            tipo = combo_tipo.get()

            try:
                parametros = json.loads(text_params.get("1.0", "end"))
            except:
                messagebox.showwarning("Error", "Los parámetros deben ser JSON válido")
                return

            # Actualizar protocolo
            exito = proto_mod.crear_protocolo(nombre, descripcion, tipo, parametros, var_oculto.get())

            if exito:
                messagebox.showinfo("Éxito", f"Protocolo '{nombre}' actualizado")
                self._cargar_protocolos()
                ventana.destroy()
            else:
                messagebox.showerror("Error", "No se pudo actualizar el protocolo")

        # Botones
        frame_btns = tk.Frame(frame, bg=FONDO)
        frame_btns.pack(fill="x")

        tk.Button(frame_btns, text="💾 Guardar", bg=MORADO_NEON, fg=NEGRO,
                 font=("Consolas", 10, "bold"), relief="flat",
                 cursor="hand2", command=guardar, padx=20, pady=8).pack(side="left", padx=5)

        tk.Button(frame_btns, text="❌ Cancelar", bg="#440066", fg="#aaaaaa",
                 font=("Consolas", 10), relief="flat",
                 cursor="hand2", command=ventana.destroy, padx=20, pady=8).pack(side="left", padx=5)

    def _toggle_visible(self):
        """Cambiar visibilidad del protocolo"""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un protocolo")
            return

        nombre = self.tree.item(seleccion[0])["values"][0]
        protocolo = proto_mod.obtener_protocolo(nombre)

        if protocolo:
            # Toggle oculto
            protocolo["oculto"] = not protocolo.get("oculto", False)

            # Guardar - manejar ambos formatos
            datos = proto_mod.cargar_protocolos_guardados()
            if "protocolos" in datos:
                datos["protocolos"][nombre] = protocolo
            else:
                datos[nombre] = protocolo
            proto_mod.guardar_protocolos_guardados(datos)

            estado = "oculto" if protocolo["oculto"] else "visible"
            messagebox.showinfo("Éxito", f"Protocolo '{nombre}' ahora es {estado}")
            self._cargar_protocolos()

    def _eliminar_protocolo(self):
        """Eliminar protocolo seleccionado"""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Selecciona un protocolo")
            return

        nombre = self.tree.item(seleccion[0])["values"][0]

        if messagebox.askyesno("Confirmar", f"¿Eliminar protocolo '{nombre}'?"):
            if proto_mod.eliminar_protocolo(nombre):
                messagebox.showinfo("Éxito", f"Protocolo '{nombre}' eliminado")
                self._cargar_protocolos()

    def _exportar_protocolos(self):
        """Exportar protocolos a archivo"""
        archivo = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json"), ("Python", "*.py"), ("Todos", "*.*")]
        )

        if archivo:
            datos = proto_mod.cargar_protocolos_guardados()

            if archivo.endswith(".json"):
                with open(archivo, "w", encoding="utf-8") as f:
                    json.dump(datos, f, indent=2, ensure_ascii=False)
                messagebox.showinfo("Éxito", "Protocolos exportados a JSON")
            elif archivo.endswith(".py"):
                # Exportar como código Python
                with open(archivo, "w", encoding="utf-8") as f:
                    f.write("# Protocolos de Midnight\n")
                    f.write("# Importar con: python panel_protocolos.py import <archivo>\n\n")
                    f.write(f"protocolos = {json.dumps(datos, indent=2, ensure_ascii=False)}\n")
                messagebox.showinfo("Éxito", "Protocolos exportados a Python")

    def _importar_protocolos(self):
        """Importar protocolos desde archivo"""
        archivo = filedialog.askopenfilename(
            filetypes=[("JSON", "*.json"), ("Python", "*.py"), ("Todos", "*.*")]
        )

        if archivo:
            try:
                if archivo.endswith(".json"):
                    with open(archivo, "r", encoding="utf-8") as f:
                        datos_nuevos = json.load(f)
                elif archivo.endswith(".py"):
                    # Cargar desde Python
                    with open(archivo, "r", encoding="utf-8") as f:
                        contenido = f.read()
                        # Buscar el dict de protocolos
                        import ast
                        tree = ast.parse(contenido)
                        for node in ast.walk(tree):
                            if isinstance(node, ast.Assign):
                                for target in node.targets:
                                    if isinstance(target, ast.Name) and target.id == "protocolos":
                                        datos_nuevos = ast.literal_eval(node.value)
                                        break

                # Merge con protocolos existentes
                datos_actuales = proto_mod.cargar_protocolos_guardados()
                datos_actuales["protocolos"].update(datos_nuevos.get("protocolos", {}))
                proto_mod.guardar_protocolos_guardados(datos_actuales)

                messagebox.showinfo("Éxito", "Protocolos importados")
                self._cargar_protocolos()

            except Exception as e:
                messagebox.showerror("Error", f"No se pudo importar: {e}")

    def _cambiar_codigo(self):
        """Cambiar código de acceso"""
        # Pedir código actual
        codigo_actual = self.solicitar_codigo(es_primera_vez=False)
        if not codigo_actual:
            return

        if not self.verificar_codigo(codigo_actual):
            messagebox.showerror("Error", "Código actual incorrecto")
            return

        # Pedir nuevo código
        ventana = tk.Toplevel(self.ventana)
        ventana.title("Nuevo Código")
        ventana.configure(bg=FONDO)
        ventana.geometry("400x200")

        # Centrar
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (400 // 2)
        y = (ventana.winfo_screenheight() // 2) - (200 // 2)
        ventana.geometry(f"+{x}+{y}")

        ventana.transient(self.ventana)
        ventana.grab_set()

        frame = tk.Frame(ventana, bg=FONDO, padx=30, pady=30)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Ingresa el nuevo código:", bg=FONDO, fg=MORADO_BRILLANTE,
                font=("Consolas", 10, "bold")).pack(pady=(0, 15))

        entry = tk.Entry(frame, show="●", bg="#1a0028", fg=MORADO_BRILLANTE,
                        font=("Consolas", 12), relief="flat", bd=10)
        entry.pack(fill="x", pady=(0, 20))
        entry.focus()

        def guardar():
            nuevo_codigo = entry.get().strip()
            if len(nuevo_codigo) < 4 or len(nuevo_codigo) > 8:
                messagebox.showwarning("Error", "El código debe tener entre 4 y 8 caracteres")
                return

            self.guardar_codigo(nuevo_codigo)
            messagebox.showinfo("Éxito", "Código actualizado")
            ventana.destroy()

        frame_btns = tk.Frame(frame, bg=FONDO)
        frame_btns.pack()

        tk.Button(frame_btns, text="Guardar", bg=MORADO_NEON, fg=NEGRO,
                 font=("Consolas", 10, "bold"), relief="flat",
                 cursor="hand2", command=guardar, padx=20, pady=8).pack(side="left", padx=5)

        tk.Button(frame_btns, text="Cancelar", bg="#440066", fg="#aaaaaa",
                 font=("Consolas", 10), relief="flat",
                 cursor="hand2", command=ventana.destroy, padx=20, pady=8).pack(side="left", padx=5)

        entry.bind("<Return>", lambda e: guardar())


# ═══════════════════════════════════════════════════════════════════════════
# FUNCIÓN PÚBLICA PARA ABRIR EL PANEL
# ═══════════════════════════════════════════════════════════════════════════

def abrir_panel_protocolos(codigo=None):
    """
    Abre el panel de protocolos

    Args:
        codigo: Código de acceso (opcional, se pedirá si no se proporciona)

    Returns:
        bool: True si se abrió correctamente
    """
    try:
        panel = PanelProtocolos()

        if codigo:
            # Verificar código
            resultado = panel.verificar_codigo(codigo)
            if resultado is None:
                # Primera vez - crear código por defecto "midnight"
                panel.guardar_codigo("midnight")
                # Verificar si el código ingresado es "midnight"
                if codigo.lower() == "midnight":
                    panel.abrir_panel(codigo_ingresado=codigo)
                    return True
                else:
                    # Código incorrecto (no es midnight)
                    return False
            elif resultado:
                # Código correcto
                panel.abrir_panel(codigo_ingresado=codigo)
                return True
            else:
                return False
        else:
            # Pedir código
            panel.abrir_panel()
            return True

    except Exception as e:
        print(f"Error al abrir panel: {e}")
        return False


# ═══════════════════════════════════════════════════════════════════════════
# EJECUTAR DIRECTAMENTE
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()  # Ocultar ventana principal

    abrir_panel_protocolos()

    root.mainloop()
