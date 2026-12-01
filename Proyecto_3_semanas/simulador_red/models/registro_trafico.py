from typing import Any, Optional

from models.listas import ListaDoble
from models.tabla_hash import TablaHash


class Consulta:
    """Resultado de buscar un paquete por id con los dos métodos."""

    def __init__(self, id_paquete: int, paquete: Optional[Any],
                 pasos_lineal: int, pasos_indexado: int) -> None:
        self.id_paquete: int = id_paquete
        self.paquete: Optional[Any] = paquete
        self.pasos_lineal: int = pasos_lineal
        self.pasos_indexado: int = pasos_indexado


class RegistroTrafico:
    """Bitácora de los paquetes enviados por el router.

    Guarda cada paquete dos veces:
    - en una ListaDoble, en orden de llegada (para recorrer el historial);
    - en una TablaHash id -> paquete (el ÍNDICE, para buscar rápido).
    """

    def __init__(self) -> None:
        self.paquetes: ListaDoble = ListaDoble()
        self.indice: TablaHash = TablaHash()

    def registrar(self, paquete: Any) -> None:
        """Anota el paquete en la lista y en el índice. O(1)."""
        self.paquetes.insertar_final(paquete)
        self.indice.insertar(paquete.id, paquete)

    def buscar_lineal(self, id_paquete: int) -> tuple[Optional[Any], int]:
        """SIN índice: recorre la lista nodo por nodo. O(n)."""
        comparaciones = 0
        for paquete in self.paquetes:
            comparaciones += 1
            if paquete.id == id_paquete:
                return paquete, comparaciones
        return None, comparaciones

    def buscar_indexado(self, id_paquete: int) -> tuple[Optional[Any], int]:
        """CON índice: salta directo al balde del id. O(1) promedio."""
        return self.indice.buscar_contando(id_paquete)

    def consultar(self, id_paquete: int) -> Consulta:
        """Busca el mismo id con los dos métodos para compararlos."""
        paquete, pasos_lineal = self.buscar_lineal(id_paquete)
        _, pasos_indexado = self.buscar_indexado(id_paquete)
        return Consulta(id_paquete, paquete, pasos_lineal, pasos_indexado)

    def __len__(self) -> int:
        return len(self.paquetes)
