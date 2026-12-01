from typing import Any, Optional

import flet as ft

from views.componentes import color_de

ANCHO_BARRA = 260


def celda(texto: str, negrita: bool = False) -> ft.DataCell:
    """Una celda de la tabla con texto."""
    peso = ft.FontWeight.BOLD if negrita else None
    return ft.DataCell(ft.Text(texto, weight=peso))


def barra(nombre: str, valor: float, maximo: float,
          color: ft.Colors) -> ft.Column:
    """Barra horizontal de largo proporcional al valor."""
    ancho = 4.0
    if maximo > 0:
        ancho = max(4.0, ANCHO_BARRA * valor / maximo)
    return ft.Column(
        [
            ft.Text(f"{nombre}: {valor:.2f} ms", size=13),
            ft.Container(width=ancho, height=14, bgcolor=color,
                         border_radius=4),
        ],
        spacing=2,
    )


def panel_consulta(consulta: Optional[Any], error: str = "") -> ft.Column:
    """Resultado de buscar un paquete real del router por su id."""
    if error:
        return ft.Column([ft.Text(error, color=ft.Colors.RED)])
    if consulta is None:
        return ft.Column([ft.Text(
            "Envía paquetes, procesa ciclos y busca uno por su id.",
            italic=True)])
    if consulta.paquete is None:
        resumen = ft.Text(
            f"El paquete #{consulta.id_paquete} no está en el registro. "
            f"El router ha enviado {consulta.pasos_lineal} paquetes: "
            "solo se registran los que salen con 'Siguiente ciclo'.")
    else:
        p = consulta.paquete
        resumen = ft.Text(
            f"#{p.id} {p.tipo} → {p.destino}, salió por {p.salida}, "
            f"esperó {p.ciclos_esperados} ciclos",
            color=color_de(p.tipo), weight=ft.FontWeight.BOLD)
    return ft.Column(
        [
            resumen,
            ft.Text(f"Sin índice: {consulta.pasos_lineal} comparaciones | "
                    f"Con índice: {consulta.pasos_indexado} comparaciones",
                    size=14),
        ],
        spacing=4,
    )


def fila_caso(caso: Any) -> ft.DataRow:
    """Fila con un id concreto buscado de las dos formas."""
    return ft.DataRow(cells=[
        celda(f"{caso.descripcion} (#{caso.id_paquete})"),
        celda(f"{caso.pasos_lineal:,}".replace(",", ".")),
        celda(str(caso.pasos_indexado), True),
    ])


def panel_busqueda(comparacion: Optional[Any]) -> ft.Column:
    """Tabla y barras: búsqueda sin índice vs con índice."""
    if comparacion is None:
        return ft.Column([ft.Text(
            "Aprieta un botón de comparar para ver la tabla.",
            italic=True)])
    lineal = comparacion.lineal
    indexado = comparacion.indexado
    filas = [fila_caso(caso) for caso in comparacion.casos]
    filas.append(ft.DataRow(cells=[
        celda(f"Promedio de {lineal.consultas} búsquedas al azar", True),
        celda(f"{lineal.promedio():.1f}"),
        celda(f"{indexado.promedio():.1f}", True),
    ]))
    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Comparaciones")),
            ft.DataColumn(ft.Text("Sin índice"), numeric=True),
            ft.DataColumn(ft.Text("Con índice"), numeric=True),
        ],
        rows=filas,
    )
    maximo = lineal.milisegundos
    indice = comparacion.registro.indice
    cantidad = f"{comparacion.cantidad:,}".replace(",", ".")
    return ft.Column(
        [
            ft.Text(f"Búsqueda por id entre {cantidad} paquetes "
                    f"{comparacion.origen}", size=18,
                    weight=ft.FontWeight.BOLD),
            tabla,
            barra("Sin índice", lineal.milisegundos, maximo,
                  ft.Colors.RED_400),
            barra("Con índice", indexado.milisegundos, maximo,
                  ft.Colors.GREEN_600),
            ft.Text(f"Con índice fue {comparacion.veces_mas_rapido():.0f} "
                    "veces más rápido.", size=15,
                    weight=ft.FontWeight.BOLD),
            ft.Text("Sin índice se recorre la ListaDoble nodo por nodo: "
                    "O(n). Con índice se calcula id % capacidad y se salta "
                    "al balde de la TablaHash: O(1) promedio.", size=13),
            ft.Text(f"Índice: {indice.capacidad} baldes, factor de carga "
                    f"{indice.factor_carga():.2f}", size=13, italic=True),
        ],
        spacing=8,
    )
