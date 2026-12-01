# filepath: /ferreteria-mvc/src/models/ferreteria_model.py
"""Modelo (M de MVC) del Inventario de una Ferreteria.

Lista enlazada donde cada nodo es un producto (nombre, precio,
cantidad en stock). Implementa las 2 formas de eliminacion:

- dar_de_baja(): eliminacion LOGICA. El producto sigue en la
  lista, solo se marca 'activo = False' (se descontinua, pero
  queda el registro de que existio).
- eliminar_fisico(): eliminacion FISICA. El nodo se saca por
  completo de la lista enlazada.
"""

from typing import Optional


class _NodoProducto:
    def __init__(
        self,
        id_producto: int,
        nombre: str,
        precio: float,
        cantidad: int,
        activo: bool = True,
    ):
        self.id = id_producto
        self.nombre = nombre
        self.precio = precio
        self.cantidad = cantidad
        self.activo = activo
        self.siguiente: Optional["_NodoProducto"] = None


class FerreteriaModel:
    def __init__(self):
        self._cabeza: Optional[_NodoProducto] = None
        self._siguiente_id = 1

    def agregar_producto(self, nombre: str, precio: float, cantidad: int) -> None:
        """Agrega un producto nuevo al final de la lista, activo por defecto."""
        nuevo = _NodoProducto(self._siguiente_id, nombre, precio, cantidad)
        self._siguiente_id += 1

        if self._cabeza is None:
            self._cabeza = nuevo
            return

        actual = self._cabeza
        while actual.siguiente is not None:
            actual = actual.siguiente
        actual.siguiente = nuevo

    def dar_de_baja(self, id_producto: int) -> bool:
        """Eliminacion LOGICA: marca el producto como descontinuado,
        sin sacarlo de la lista.
        """
        actual = self._cabeza
        while actual is not None:
            if actual.id == id_producto:
                actual.activo = False
                return True
            actual = actual.siguiente
        return False

    def eliminar_fisico(self, id_producto: int) -> bool:
        """Eliminacion FISICA: saca el nodo completo de la lista enlazada."""
        if self._cabeza is None:
            return False

        if self._cabeza.id == id_producto:
            self._cabeza = self._cabeza.siguiente
            return True

        anterior = self._cabeza
        actual = self._cabeza.siguiente
        while actual is not None:
            if actual.id == id_producto:
                anterior.siguiente = actual.siguiente
                return True
            anterior = actual
            actual = actual.siguiente
        return False

    def listar_todos(self) -> list[tuple[int, str, float, int, bool]]:
        """Devuelve (id, nombre, precio, cantidad, activo) de cada producto."""
        resultado = []
        actual = self._cabeza
        while actual is not None:
            resultado.append(
                (actual.id, actual.nombre, actual.precio, actual.cantidad, actual.activo)
            )
            actual = actual.siguiente
        return resultado

    def listar_disponibles(self) -> list[tuple[int, str, float, int]]:
        return [(i, n, p, c) for i, n, p, c, activo in self.listar_todos() if activo]

    def listar_descontinuados(self) -> list[tuple[int, str, float, int]]:
        return [(i, n, p, c) for i, n, p, c, activo in self.listar_todos() if not activo]