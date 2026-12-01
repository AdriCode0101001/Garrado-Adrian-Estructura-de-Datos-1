from typing import Any

import flet as ft

ANCHO_TARJETA = 150


def tarjeta_dato(titulo: str, valor: Any, icono: ft.Icons,
                 color: ft.Colors) -> ft.Container:
    """Recuadro con un número grande y su nombre (una métrica del router)."""
    return ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [ft.Icon(icono, color=color, size=18),
                     ft.Text(titulo, size=13)],
                    spacing=6,
                ),
                ft.Text(str(valor), size=30, weight=ft.FontWeight.BOLD,
                        color=color),
            ],
            spacing=2,
        ),
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        border_radius=12,
        padding=12,
        width=ANCHO_TARJETA,
    )


def panel_estado(router: Any) -> ft.Row:
    """Estado del router en tarjetas: lo importante se ve de un vistazo."""
    modo = "QoS" if router.modo_qos else "FIFO"
    color_descartes = ft.Colors.GREY_500
    if router.descartados > 0:
        color_descartes = ft.Colors.RED_400
    color_sin_ruta = ft.Colors.GREY_500
    if router.sin_ruta > 0:
        color_sin_ruta = ft.Colors.AMBER_600
    return ft.Row(
        [
            tarjeta_dato("Modo", modo, ft.Icons.TUNE, ft.Colors.BLUE_300),
            tarjeta_dato("Ciclo", router.ciclo, ft.Icons.AUTORENEW,
                         ft.Colors.BLUE_300),
            tarjeta_dato("Enviados", router.enviados, ft.Icons.SEND,
                         ft.Colors.GREEN_400),
            tarjeta_dato("Descartados", router.descartados, ft.Icons.BLOCK,
                         color_descartes),
            tarjeta_dato("Sin ruta", router.sin_ruta, ft.Icons.ALT_ROUTE,
                         color_sin_ruta),
            tarjeta_dato("En el buffer", len(router.buffer), ft.Icons.INBOX,
                         ft.Colors.BLUE_300),
            tarjeta_dato("En clasificador", len(router.clasificador),
                         ft.Icons.LINEAR_SCALE, ft.Colors.BLUE_300),
        ],
        wrap=True,
        spacing=10,
        run_spacing=10,
    )
