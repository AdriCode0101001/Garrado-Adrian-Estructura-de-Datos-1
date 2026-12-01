"""Controlador (C de MVC) del inventario de ferreteria."""

from models.model import FerreteriaModel
from views.view import View


class Controller:
    def __init__(self, model: FerreteriaModel, view: View):
        self.model = model
        self.view = view

        self.view.boton_agregar.config(command=self.agregar_producto)
        self.view.boton_dar_baja.config(command=self.dar_de_baja)
        self.view.boton_eliminar_fisico.config(command=self.eliminar_fisico)

    def agregar_producto(self) -> None:
        nombre, precio_texto, cantidad_texto = self.view.obtener_datos_producto()
        nombre = nombre.strip()
        if not nombre:
            self.view.mostrar_mensaje("Escribe el nombre del producto.")
            return

        try:
            precio = float(precio_texto)
            cantidad = int(cantidad_texto)
        except ValueError:
            self.view.mostrar_mensaje("El precio y la cantidad deben ser numericos.")
            return

        if precio < 0 or cantidad < 0:
            self.view.mostrar_mensaje("El precio y la cantidad no pueden ser negativos.")
            return

        self.model.agregar_producto(nombre, precio, cantidad)
        self.view.limpiar_entradas()
        self.view.mostrar_mensaje(f"'{nombre}' agregado.", es_error=False)
        self.actualizar_vista()

    def dar_de_baja(self) -> None:
        id_producto = self.view.obtener_id_seleccionado()
        if id_producto is None:
            self.view.mostrar_mensaje("Selecciona un producto en 'Todos los Productos'.")
            return

        if self.model.dar_de_baja(id_producto):
            self.view.mostrar_mensaje("Producto descontinuado.", es_error=False)
            self.actualizar_vista()

    def eliminar_fisico(self) -> None:
        id_producto = self.view.obtener_id_seleccionado()
        if id_producto is None:
            self.view.mostrar_mensaje("Selecciona un producto en 'Todos los Productos'.")
            return

        if self.model.eliminar_fisico(id_producto):
            self.view.mostrar_mensaje("Producto eliminado fisicamente.", es_error=False)
            self.actualizar_vista()

    def actualizar_vista(self) -> None:
        self.view.actualizar_todos(self.model.listar_todos())
        self.view.actualizar_disponibles(self.model.listar_disponibles())
        self.view.actualizar_descontinuados(self.model.listar_descontinuados())