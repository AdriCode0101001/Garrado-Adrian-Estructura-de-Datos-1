import random
import time
from typing import Callable, Optional

from models.network_engine import Paquete
from models.registro_trafico import RegistroTrafico

CANTIDAD = 10000
CONSULTAS = 200
TIPOS = ("voz", "video", "datos")
DESTINOS = ("LAN", "WAN")


def llenar_registro(cantidad: int) -> RegistroTrafico:
    """Registro con 'cantidad' paquetes de prueba (ids consecutivos)."""
    contador = Paquete._contador
    registro = RegistroTrafico()
    for numero in range(cantidad):
        paquete = Paquete(TIPOS[numero % 3], destino=DESTINOS[numero % 2])
        registro.registrar(paquete)
    # Devuelve el contador para no cambiar los ids de los paquetes reales.
    Paquete._contador = contador
    return registro


class Medicion:
    """Totales de un método de búsqueda sobre varias consultas."""

    def __init__(self, nombre: str) -> None:
        self.nombre: str = nombre
        self.consultas: int = 0
        self.comparaciones: int = 0
        self.encontrados: int = 0
        self.milisegundos: float = 0.0

    def promedio(self) -> float:
        """Comparaciones promedio por búsqueda."""
        if self.consultas == 0:
            return 0.0
        return self.comparaciones / self.consultas


def medir(nombre: str, buscar: Callable, ids: list[int]) -> Medicion:
    """Busca todos los ids con 'buscar' y cronometra el total."""
    medicion = Medicion(nombre)
    inicio = time.perf_counter()
    for id_paquete in ids:
        paquete, comparaciones = buscar(id_paquete)
        medicion.consultas += 1
        medicion.comparaciones += comparaciones
        if paquete is not None:
            medicion.encontrados += 1
    medicion.milisegundos = (time.perf_counter() - inicio) * 1000
    return medicion


class CasoBusqueda:
    """Un id concreto buscado con los dos métodos."""

    def __init__(self, descripcion: str, id_paquete: int,
                 registro: RegistroTrafico) -> None:
        consulta = registro.consultar(id_paquete)
        self.descripcion: str = descripcion
        self.id_paquete: int = id_paquete
        self.encontrado: bool = consulta.paquete is not None
        self.pasos_lineal: int = consulta.pasos_lineal
        self.pasos_indexado: int = consulta.pasos_indexado


class ComparacionBusqueda:
    """Mismas búsquedas sobre los mismos paquetes: sin índice vs con índice.

    Si no recibe un registro, crea uno de prueba con 'cantidad' paquetes.
    Si recibe uno (el del router real), compara sobre esos paquetes.
    """

    def __init__(self, cantidad: int = CANTIDAD,
                 consultas: int = CONSULTAS, semilla: int = 7,
                 registro: Optional[RegistroTrafico] = None) -> None:
        self.origen: str = "del router"
        if registro is None:
            registro = llenar_registro(cantidad)
            self.origen = "de prueba"
        ids = [paquete.id for paquete in registro.paquetes]
        if not ids:
            raise ValueError("El registro está vacío")
        self.registro: RegistroTrafico = registro
        self.cantidad: int = len(ids)
        azar = random.Random(semilla)
        buscados = [ids[azar.randint(0, len(ids) - 1)]
                    for _ in range(consultas)]
        self.lineal: Medicion = medir("Sin índice (ListaDoble)",
                                      registro.buscar_lineal, buscados)
        self.indexado: Medicion = medir("Con índice (TablaHash)",
                                        registro.buscar_indexado, buscados)
        self.casos: list[CasoBusqueda] = [
            CasoBusqueda("Primer paquete", ids[0], registro),
            CasoBusqueda("Paquete del medio", ids[len(ids) // 2], registro),
            CasoBusqueda("Último paquete", ids[-1], registro),
            CasoBusqueda("ID que no existe", 0, registro),
        ]

    def veces_mas_rapido(self) -> float:
        """Cuántas veces menos tiempo tardó la búsqueda con índice."""
        if self.indexado.milisegundos == 0:
            return 0.0
        return self.lineal.milisegundos / self.indexado.milisegundos
