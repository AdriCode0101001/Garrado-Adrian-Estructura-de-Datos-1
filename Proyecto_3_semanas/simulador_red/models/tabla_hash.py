from typing import Any, Iterator, Optional

from models.listas import ListaSimple

FACTOR_CARGA_MAXIMO = 0.75


class Entrada:
    """Par clave-valor que se guarda dentro de un balde."""

    def __init__(self, clave: Any, valor: Any) -> None:
        self.clave: Any = clave
        self.valor: Any = valor

    def __str__(self) -> str:
        return f"{self.clave}: {self.valor}"


class TablaHash:
    """Índice clave -> valor con encadenamiento.

    El arreglo de baldes es estático (tamaño fijo) y cada balde es una
    ListaSimple dinámica donde caen las claves que chocan (colisiones).
    """

    def __init__(self, capacidad: int = 16) -> None:
        if capacidad <= 0:
            raise ValueError("La capacidad debe ser mayor que cero")
        self._capacidad: int = capacidad
        self._baldes: list[ListaSimple] = self._crear_baldes(capacidad)
        self._cantidad: int = 0

    @staticmethod
    def _crear_baldes(capacidad: int) -> list[ListaSimple]:
        """Arreglo de 'capacidad' baldes vacíos."""
        return [ListaSimple() for _ in range(capacidad)]

    @staticmethod
    def _codigo(clave: Any) -> int:
        """Paso 1: convierte la llave en un número entero (hecho a mano).

        Un número se queda igual. Un texto se convierte letra por letra:
        codigo = codigo * 31 + código ASCII de la letra.
        """
        if isinstance(clave, int):
            return clave
        codigo = 0
        for letra in str(clave):
            codigo = codigo * 31 + ord(letra)
        return codigo

    def _posicion(self, clave: Any) -> int:
        """Paso 2, función hash (método de la división): número de balde."""
        return self._codigo(clave) % self._capacidad

    def _buscar_entrada(self, clave: Any) -> tuple[Optional[Entrada], int]:
        """Busca la entrada en su balde. Devuelve (entrada, comparaciones)."""
        balde = self._baldes[self._posicion(clave)]
        comparaciones = 0
        for entrada in balde:
            comparaciones += 1
            if entrada.clave == clave:
                return entrada, comparaciones
        return None, comparaciones

    def insertar(self, clave: Any, valor: Any) -> None:
        """Guarda el valor. Si la clave ya existe, lo reemplaza."""
        entrada, _ = self._buscar_entrada(clave)
        if entrada is not None:
            entrada.valor = valor
            return
        self._baldes[self._posicion(clave)].insertar_inicio(
            Entrada(clave, valor))
        self._cantidad += 1
        if self.factor_carga() > FACTOR_CARGA_MAXIMO:
            self._redimensionar()

    def buscar(self, clave: Any) -> Optional[Any]:
        """Valor guardado con esa clave, o None si no existe. O(1) promedio."""
        valor, _ = self.buscar_contando(clave)
        return valor

    def buscar_contando(self, clave: Any) -> tuple[Optional[Any], int]:
        """Como buscar, pero también dice cuántas claves comparó."""
        entrada, comparaciones = self._buscar_entrada(clave)
        if entrada is None:
            return None, comparaciones
        return entrada.valor, comparaciones

    def eliminar(self, clave: Any) -> bool:
        """Quita la clave del índice. Devuelve si existía."""
        entrada, _ = self._buscar_entrada(clave)
        if entrada is None:
            return False
        self._baldes[self._posicion(clave)].eliminar_valor(entrada)
        self._cantidad -= 1
        return True

    def _redimensionar(self) -> None:
        """Duplica los baldes y reubica todo para que sigan siendo cortos."""
        viejos = self._baldes
        self._capacidad *= 2
        self._baldes = self._crear_baldes(self._capacidad)
        self._cantidad = 0
        for balde in viejos:
            for entrada in balde:
                self.insertar(entrada.clave, entrada.valor)

    def factor_carga(self) -> float:
        """Claves guardadas por cada balde (promedio)."""
        return self._cantidad / self._capacidad

    @property
    def capacidad(self) -> int:
        return self._capacidad

    def __len__(self) -> int:
        return self._cantidad

    def __contains__(self, clave: Any) -> bool:
        entrada, _ = self._buscar_entrada(clave)
        return entrada is not None

    def __iter__(self) -> Iterator[Entrada]:
        for balde in self._baldes:
            yield from balde
