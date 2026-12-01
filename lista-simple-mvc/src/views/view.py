# filepath: /ferreteria-mvc/src/views/view.py
"""Vista (V de MVC): ventana con 3 paneles (Todos, Disponibles, Descontinuados)."""

from tkinter import Tk, Frame, Label, Entry, Button, Listbox, LabelFrame


class View:
    def __init__(self, master: Tk):
        self.master = master
        master.title("Inventario de Ferreteria - Lista Enlazada (3 Paneles)")

        # --- Fila superior: agregar producto ---
        frame_top = Frame(master, padx=15, pady=10)
        frame_top.pack(fill="x")

        Label(frame_top, text="Producto:").grid(row=0, column=0, sticky="w")
        self.entry_nombre = Entry(frame_top, width=22)
        self.entry_nombre.grid(row=0, column=1, padx=(4, 12))

        Label(frame_top, text="Precio (Bs):").grid(row=0, column=2, sticky="w")
        self.entry_precio = Entry(frame_top, width=10)
        self.entry_precio.grid(row=0, column=3, padx=(4, 12))

        Label(frame_top, text="Cantidad:").grid(row=0, column=4, sticky="w")
        self.entry_cantidad = Entry(frame_top, width=8)
        self.entry_cantidad.grid(row=0, column=5, padx=(4, 12))

        self.boton_agregar = Button(frame_top, text="Agregar Producto")
        self.boton_agregar.grid(row=0, column=6)

        # --- 3 paneles ---
        frame_paneles = Frame(master, padx=15)
        frame_paneles.pack(fill="both", expand=True)

        panel_todos = LabelFrame(frame_paneles, text="1. Todos los Productos")
        panel_todos.grid(row=0, column=0, padx=5, sticky="nsew")
        self.listbox_todos = Listbox(panel_todos, width=38, height=15)
        self.listbox_todos.pack(padx=5, pady=5)

        panel_disponibles = LabelFrame(frame_paneles, text="2. Disponibles")
        panel_disponibles.grid(row=0, column=1, padx=5, sticky="nsew")
        self.listbox_disponibles = Listbox(panel_disponibles, width=38, height=15)
        self.listbox_disponibles.pack(padx=5, pady=5)

        panel_descontinuados = LabelFrame(frame_paneles, text="3. Descontinuados")
        panel_descontinuados.grid(row=0, column=2, padx=5, sticky="nsew")
        self.listbox_descontinuados = Listbox(panel_descontinuados, width=38, height=15)
        self.listbox_descontinuados.pack(padx=5, pady=5)

        # --- Fila inferior: acciones (sobre lo seleccionado en panel 1) ---
        frame_bottom = Frame(master, padx=15, pady=10)
        frame_bottom.pack(fill="x")

        self.boton_dar_baja = Button(frame_bottom, text="Dar de Baja (logica)")
        self.boton_dar_baja.pack(side="left", padx=5)

        self.boton_eliminar_fisico = Button(frame_bottom, text="Eliminar Fisicamente")
        self.boton_eliminar_fisico.pack(side="left", padx=5)

        self.label_mensaje = Label(master, text="", fg="red")
        self.label_mensaje.pack(pady=(0, 8))

        self._ids_todos: list[int] = []

    # --- entrada ---
    def obtener_datos_producto(self) -> tuple[str, str, str]:
        """Devuelve (nombre, precio_texto, cantidad_texto) tal cual el usuario los escribio."""
        return (
            self.entry_nombre.get(),
            self.entry_precio.get(),
            self.entry_cantidad.get(),
        )

    def limpiar_entradas(self) -> None:
        self.entry_nombre.delete(0, "end")
        self.entry_precio.delete(0, "end")
        self.entry_cantidad.delete(0, "end")

    def obtener_id_seleccionado(self) -> int | None:
        seleccion = self.listbox_todos.curselection()
        if not seleccion:
            return None
        return self._ids_todos[seleccion[0]]

    # --- refresco de los 3 paneles ---
    def actualizar_todos(self, productos: list[tuple[int, str, float, int, bool]]) -> None:
        self.listbox_todos.delete(0, "end")
        self._ids_todos = []
        for i, (id_p, nombre, precio, cantidad, activo) in enumerate(productos, start=1):
            marca = "[Disponible]" if activo else "[Descontinuado]"
            self.listbox_todos.insert(
                "end", f"{i}. {marca} {nombre} - Bs {precio:.2f} (stock: {cantidad})"
            )
            self._ids_todos.append(id_p)

    def actualizar_disponibles(self, productos: list[tuple[int, str, float, int]]) -> None:
        self.listbox_disponibles.delete(0, "end")
        for i, (_, nombre, precio, cantidad) in enumerate(productos, start=1):
            self.listbox_disponibles.insert(
                "end", f"{i}. {nombre} - Bs {precio:.2f} (stock: {cantidad})"
            )

    def actualizar_descontinuados(self, productos: list[tuple[int, str, float, int]]) -> None:
        self.listbox_descontinuados.delete(0, "end")
        for i, (_, nombre, precio, cantidad) in enumerate(productos, start=1):
            self.listbox_descontinuados.insert(
                "end", f"{i}. {nombre} - Bs {precio:.2f} (stock: {cantidad})"
            )

    def mostrar_mensaje(self, texto: str, es_error: bool = True) -> None:
        self.label_mensaje.config(text=texto, fg="red" if es_error else "green")