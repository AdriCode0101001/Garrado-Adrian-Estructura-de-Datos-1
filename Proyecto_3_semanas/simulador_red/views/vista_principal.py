from typing import Any

import flet as ft

from views.anillo_visual import AnilloVisual
from views.componentes import (color_de, panel_buffer, panel_historial,
                               panel_osi, panel_paquetes, panel_tabla,
                               seccion)
from views.panel_busqueda import panel_busqueda, panel_consulta
from views.panel_comparacion import panel_comparacion
from views.panel_estado import panel_estado
from views.panel_metricas import panel_metricas
from views.topologia import Topologia

ANCHO_MOVIL = 700
RAFAGA = 10


def boton(texto: str, accion: Any, principal: bool = False,
          icono: Any = None, color: Any = None) -> ft.Button:
    """Botón alto (48 px) para que sea cómodo de tocar con el dedo.

    icono: ícono a la izquierda del texto.
    color: color de fondo (texto blanco), por ejemplo el del tipo de tráfico.
    """
    if principal:
        return ft.FilledButton(texto, icon=icono, height=48,
                               on_click=lambda e: accion())
    if color is not None:
        return ft.Button(texto, icon=icono, height=48, bgcolor=color,
                         color=ft.Colors.WHITE, icon_color=ft.Colors.WHITE,
                         on_click=lambda e: accion())
    return ft.Button(texto, icon=icono, height=48,
                     on_click=lambda e: accion())


def boton_tipo(texto: str, tipo: str, accion: Any) -> ft.Button:
    """Botón de enviar tráfico: del mismo color que las tarjetas del tipo."""
    iconos = {"voz": ft.Icons.PHONE_IN_TALK, "video": ft.Icons.VIDEOCAM,
              "datos": ft.Icons.INSERT_DRIVE_FILE}
    return boton(texto, accion, icono=iconos[tipo], color=color_de(tipo))


class VistaPrincipal:
    """Pantalla principal: muestra el estado y reenvía las órdenes."""

    def __init__(self, page: ft.Page, controlador: Any) -> None:
        self.page: ft.Page = page
        self.controlador: Any = controlador
        self.page.scroll = ft.ScrollMode.AUTO
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.theme = ft.Theme(color_scheme_seed=ft.Colors.BLUE)
        self.page.dark_theme = ft.Theme(color_scheme_seed=ft.Colors.BLUE)
        self.texto_modo = ft.Text("QoS", weight=ft.FontWeight.BOLD)
        self.boton_tema = ft.IconButton(
            icon=ft.Icons.LIGHT_MODE, tooltip="Cambiar tema claro/oscuro",
            on_click=lambda e: self._cambiar_tema())
        self.interruptor = ft.Switch(
            label="Modo QoS (apagado = FIFO)",
            value=True,
            on_change=lambda e: self.controlador.alternar_modo(),
        )
        self.destino_paquete = ft.Dropdown(label="Destino del paquete",
                                           value="LAN", width=200)
        self.campo_destino = ft.TextField(
            label="Destino de la ruta", value="WAN2", width=170,
            helper="Red nueva o existente")
        self.interfaz = ft.Dropdown(label="Interfaz", value="eth0",
                                    width=130)
        self.campo_metrica = ft.TextField(label="Métrica", value="3",
                                          width=100)
        self.boton_deshacer = boton("Deshacer", self.controlador.deshacer,
                                    icono=ft.Icons.UNDO)
        self.boton_rehacer = boton("Rehacer", self.controlador.rehacer,
                                   icono=ft.Icons.REDO)
        self.estado = ft.Container()
        self.interfaces = ft.Text(size=16)
        self.anillo = ft.Text(size=16)
        self.aviso = ft.Text(size=16, color=ft.Colors.RED)
        self.panel_buffer = ft.Container()
        self.panel_cola = ft.Container()
        self.panel_salida = ft.Container()
        self.boton_osi = boton("Ver encapsulamiento paso a paso",
                               self._paso_osi, icono=ft.Icons.LAYERS)
        self.panel_osi = ft.Container()
        self.panel_metricas = ft.Container()
        self.panel_comparacion = ft.Container(
            content=panel_comparacion(None))
        self.campo_id = ft.TextField(label="ID del paquete", value="1",
                                     width=150)
        self.panel_consulta = ft.Container(content=panel_consulta(None))
        self.panel_busqueda = ft.Container(content=panel_busqueda(None))
        self.aviso_indexar = ft.Text(size=15, weight=ft.FontWeight.BOLD)
        self.panel_tabla = ft.Container()
        self.panel_historial = ft.Container()
        self.anillo_visual = AnilloVisual()
        self.topologia = Topologia()
        self.paquete_osi: Any = None
        self.capas_visibles: Any = None
        self.router_visto: Any = None
        self.sin_ruta_visto: int = 0
        self._armar()

    def _armar(self) -> None:
        """Coloca los controles en la página, agrupados en secciones."""
        trafico = ft.Row(
            [
                self.destino_paquete,
                boton_tipo("Enviar voz", "voz",
                           lambda: self._enviar("voz")),
                boton_tipo("Enviar video", "video",
                           lambda: self._enviar("video")),
                boton_tipo("Enviar datos", "datos",
                           lambda: self._enviar("datos")),
                boton("Siguiente ciclo", self._ciclo, principal=True,
                      icono=ft.Icons.PLAY_ARROW),
                boton("Pasar token", self._pasar_token,
                      icono=ft.Icons.SYNC),
                boton(f"Congestión ({RAFAGA} paquetes)", self._congestion,
                      icono=ft.Icons.WARNING_AMBER),
            ],
            wrap=True,
        )
        configuracion = ft.Row(
            [
                self.campo_destino,
                self.interfaz,
                self.campo_metrica,
                boton("Agregar ruta", self._agregar_ruta,
                      icono=ft.Icons.ADD_ROAD),
                boton("Caer/levantar interfaz", self._alternar_interfaz,
                      icono=ft.Icons.POWER_SETTINGS_NEW),
                self.boton_deshacer,
                self.boton_rehacer,
            ],
            wrap=True,
        )
        self.grupo_controles = ft.Column([
            seccion("Controles", [
                trafico,
                self.interruptor,
                configuracion,
                self.aviso,
            ]),
            seccion("Estado", [
                self.estado,
                self.interfaces,
                self.anillo,
            ]),
        ])
        self.grupo_trafico = ft.Container(
            content=seccion("Tráfico", [
                self.panel_buffer,
                self.panel_cola,
                self.panel_salida,
                self.panel_metricas,
                boton("Comparar FIFO vs QoS", self._comparar,
                      icono=ft.Icons.COMPARE_ARROWS),
                self.panel_comparacion,
                self.boton_osi,
                self.panel_osi,
            ]),
            col={"sm": 12, "md": 6},
        )
        self.grupo_indexar = ft.Container(
            content=seccion("Búsqueda indexada", [
                ft.Row([self.campo_id,
                        boton("Buscar paquete", self._buscar_paquete,
                              icono=ft.Icons.SEARCH)],
                       wrap=True),
                self.panel_consulta,
                ft.Row([
                    boton("Pasar 10.000 paquetes por el router",
                          self._trafico_masivo, principal=True,
                          icono=ft.Icons.ROUTER),
                    boton("Comparar en el registro del router",
                          self._comparar_real, icono=ft.Icons.SPEED),
                    boton("Comparar con 10.000 de prueba",
                          self._comparar_busqueda,
                          icono=ft.Icons.SCIENCE),
                ], wrap=True),
                self.aviso_indexar,
                self.panel_busqueda,
            ]),
        )
        self.grupo_red = ft.Container(
            content=seccion("Red y configuración", [
                self.anillo_visual.control,
                boton("Pasar token", self._pasar_token,
                      icono=ft.Icons.SYNC),
                self.panel_tabla,
                self.panel_historial,
            ]),
            col={"sm": 12, "md": 6},
        )
        acciones = ft.Row(
            [
                boton_tipo("Enviar voz", "voz",
                           lambda: self._enviar("voz")),
                boton_tipo("Enviar video", "video",
                           lambda: self._enviar("video")),
                boton_tipo("Enviar datos", "datos",
                           lambda: self._enviar("datos")),
                boton("Siguiente ciclo", self._ciclo, principal=True,
                      icono=ft.Icons.PLAY_ARROW),
                boton("Pasar token", self._pasar_token,
                      icono=ft.Icons.SYNC),
            ],
            wrap=True,
        )
        self.grupo_topologia = ft.Container(
            content=seccion("Topología (modo simulación)", [
                acciones,
                self.topologia.control,
            ]),
        )
        self.navegacion = ft.NavigationBar(
            destinations=[
                ft.NavigationBarDestination(icon=ft.Icons.DASHBOARD,
                                            label="Todo"),
                ft.NavigationBarDestination(icon=ft.Icons.TUNE,
                                            label="Controles"),
                ft.NavigationBarDestination(icon=ft.Icons.SWAP_HORIZ,
                                            label="Tráfico"),
                ft.NavigationBarDestination(icon=ft.Icons.HUB,
                                            label="Red"),
                ft.NavigationBarDestination(icon=ft.Icons.LAN,
                                            label="Topología"),
                ft.NavigationBarDestination(icon=ft.Icons.MANAGE_SEARCH,
                                            label="Indexar"),
            ],
            selected_index=0,
            on_change=lambda e: self._mostrar(
                self.navegacion.selected_index),
        )
        self.page.navigation_bar = self.navegacion
        self.page.on_resize = lambda e: self._ajustar_ancho()
        self.page.appbar = ft.AppBar(
            leading=ft.Icon(ft.Icons.ROUTER),
            title=ft.Text("Simulador de Red con QoS",
                          weight=ft.FontWeight.BOLD),
            bgcolor=ft.Colors.SURFACE_CONTAINER,
            actions=[
                ft.Container(
                    content=ft.Row([ft.Icon(ft.Icons.TUNE, size=16),
                                    self.texto_modo], spacing=4),
                    border=ft.Border.all(1, ft.Colors.OUTLINE),
                    border_radius=16,
                    padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                ),
                self.boton_tema,
                ft.Container(width=8),
            ],
        )
        self.page.add(
            self.grupo_controles,
            self.grupo_topologia,
            ft.ResponsiveRow([self.grupo_trafico, self.grupo_red]),
            self.grupo_indexar,
        )
        self._ajustar_ancho()

    def _cambiar_tema(self) -> None:
        """Alterna entre tema oscuro y claro."""
        if self.page.theme_mode == ft.ThemeMode.DARK:
            self.page.theme_mode = ft.ThemeMode.LIGHT
            self.boton_tema.icon = ft.Icons.DARK_MODE
        else:
            self.page.theme_mode = ft.ThemeMode.DARK
            self.boton_tema.icon = ft.Icons.LIGHT_MODE
        self.page.update()

    def _mostrar(self, pestana: int) -> None:
        """Muestra todo (0) o solo una sección (1 a 5)."""
        self.navegacion.selected_index = pestana
        self.grupo_controles.visible = pestana in (0, 1)
        self.grupo_trafico.visible = pestana in (0, 2)
        self.grupo_red.visible = pestana in (0, 3)
        self.grupo_topologia.visible = pestana in (0, 4)
        self.grupo_indexar.visible = pestana in (0, 5)
        self.page.update()

    def _ajustar_ancho(self) -> None:
        """En pantallas angostas, cambia de 'Todo' a una sola sección."""
        ancho = self.page.width or ANCHO_MOVIL
        if ancho < ANCHO_MOVIL and self.navegacion.selected_index == 0:
            self._mostrar(1)

    def _enviar(self, tipo: str) -> None:
        destino = self.destino_paquete.value or "LAN"
        origen = self.controlador.token_actual() or ""
        recibido = self.controlador.enviar_paquete(tipo, destino)
        self.page.run_task(self.topologia.animar_envio, origen, tipo,
                           recibido, self._ciclo_actual())
        if recibido:
            self.aviso.value = ""
        else:
            self.aviso.value = "Buffer lleno: paquete descartado"
        self.page.update()

    def _congestion(self) -> None:
        """Manda una ráfaga de paquetes de golpe para llenar el buffer."""
        origen = self.controlador.token_actual() or ""
        aceptados = self.controlador.simular_congestion(RAFAGA)
        perdidos = RAFAGA - aceptados
        tipos = ("datos", "video", "voz")
        for numero in range(RAFAGA):
            self.page.run_task(self.topologia.animar_envio, origen,
                               tipos[numero % 3], numero < aceptados,
                               self._ciclo_actual(), numero * 0.15)
        self.aviso.value = (
            f"Congestión: entraron {aceptados} de {RAFAGA}; "
            f"{perdidos} descartados por buffer lleno"
        )
        self.page.update()

    def _ciclo_actual(self) -> int:
        """Número de ciclo que se está mostrando (0 al inicio)."""
        if self.router_visto is None:
            return 0
        return self.router_visto.ciclo

    def _ciclo(self) -> None:
        """Procesa un ciclo y anima por dónde salió cada paquete."""
        sin_ruta_antes = self.sin_ruta_visto
        self.controlador.procesar_ciclo()
        router = self.router_visto
        viajes = [(p.id, p.tipo, p.salida, p.destino)
                  for p in router.ultima_salida]
        perdidos = router.sin_ruta - sin_ruta_antes
        self.page.run_task(self.topologia.animar_ciclo, viajes, perdidos,
                           router.ciclo)

    def _pasar_token(self) -> None:
        self.controlador.avanzar_token()

    def _agregar_ruta(self) -> None:
        """Lee el formulario y pide al controlador agregar la ruta."""
        destino = (self.campo_destino.value or "").strip()
        metrica = (self.campo_metrica.value or "").strip()
        interfaz = self.interfaz.value or "eth0"
        if destino == "" or not metrica.isdigit() or int(metrica) < 1:
            self.aviso.value = "Escribe un destino y una métrica entera >= 1"
            self.page.update()
            return
        if not self.controlador.agregar_ruta(destino, interfaz,
                                             int(metrica)):
            self.aviso.value = f"Ya existe una ruta a {destino} por {interfaz}"
            self.page.update()

    def _alternar_interfaz(self) -> None:
        self.controlador.alternar_interfaz(self.interfaz.value or "eth0")

    def _comparar(self) -> None:
        """Pide la comparación al controlador y la muestra en la tabla."""
        comparacion = self.controlador.comparar_modos()
        self.panel_comparacion.content = panel_comparacion(comparacion)
        self.page.update()

    def _buscar_paquete(self) -> None:
        """Busca un paquete enviado por su id y muestra los dos costos."""
        texto = (self.campo_id.value or "").strip()
        if not texto.isdigit():
            self.panel_consulta.content = panel_consulta(
                None, "Escribe un id de paquete (número entero)")
        else:
            consulta = self.controlador.buscar_paquete(int(texto))
            self.panel_consulta.content = panel_consulta(consulta)
        self.page.update()

    def _comparar_busqueda(self) -> None:
        """Pide la comparación sin índice vs con índice y la muestra."""
        comparacion = self.controlador.comparar_busquedas()
        self.panel_busqueda.content = panel_busqueda(comparacion)
        self.page.update()

    def _trafico_masivo(self) -> None:
        """Hace pasar 10.000 paquetes reales por el router (sin animación)."""
        salieron = self.controlador.trafico_masivo()
        self.aviso_indexar.value = (
            f"Salieron {salieron} paquetes del router. Ya puedes buscar "
            "uno por su id o comparar en el registro del router.")
        self.page.update()

    def _comparar_real(self) -> None:
        """Compara las dos búsquedas sobre el registro del router real."""
        comparacion = self.controlador.comparar_registro_real()
        if comparacion is None:
            self.aviso_indexar.value = (
                "El registro está vacío: envía paquetes y procesa ciclos.")
        else:
            self.aviso_indexar.value = ""
            self.panel_busqueda.content = panel_busqueda(comparacion)
        self.page.update()

    def _paso_osi(self) -> None:
        """Muestra una capa más de la pila OSI (solo es un efecto visual)."""
        if self.paquete_osi is None:
            return
        total = len(self.paquete_osi.capas)
        if self.capas_visibles is None or self.capas_visibles >= total:
            self.capas_visibles = 1
        else:
            self.capas_visibles += 1
        self.panel_osi.content = panel_osi(self.paquete_osi,
                                           self.capas_visibles)
        self.page.update()

    def _actualizar_opciones(self, router: Any) -> None:
        """Llena los menús con los destinos y las interfaces actuales."""
        destinos = []
        for ruta in router.tabla:
            if ruta.destino not in destinos:
                destinos.append(ruta.destino)
        destinos.append("Internet")
        self.destino_paquete.options = [
            ft.DropdownOption(d) for d in destinos]
        if self.destino_paquete.value not in destinos:
            self.destino_paquete.value = destinos[0]
        nombres = [i.nombre for i in router.interfaces]
        self.interfaz.options = [ft.DropdownOption(n) for n in nombres]

    def actualizar(self, router: Any, anillo: Any) -> None:
        """Redibuja la pantalla con el estado actual (solo lectura)."""
        self.router_visto = router
        self.sin_ruta_visto = router.sin_ruta
        self.aviso.value = ""
        self._actualizar_opciones(router)
        modo = "QoS" if router.modo_qos else "FIFO"
        self.interruptor.value = router.modo_qos
        self.texto_modo.value = modo
        self.estado.content = panel_estado(router)
        puertos = ", ".join(str(i) for i in router.interfaces)
        self.interfaces.value = f"Interfaces: {puertos}"
        self.panel_buffer.content = panel_buffer(router.buffer)
        self.panel_cola.content = panel_paquetes(
            "Clasificador (sale primero el de la izquierda)",
            router.clasificador)
        self.panel_salida.content = panel_paquetes(
            "Salieron en el último ciclo", router.ultima_salida)
        self.panel_metricas.content = panel_metricas(router)
        ultimo = None
        for paquete in router.ultima_salida:
            ultimo = paquete
        self.paquete_osi = ultimo
        self.capas_visibles = None
        self.panel_osi.content = panel_osi(ultimo)
        self.panel_tabla.content = panel_tabla(router.tabla)
        self.panel_historial.content = panel_historial(
            self.controlador.acciones_deshacer(),
            self.controlador.acciones_rehacer())
        self.boton_deshacer.disabled = not self.controlador.puede_deshacer()
        self.boton_rehacer.disabled = not self.controlador.puede_rehacer()
        equipos = " ⟳ ".join(str(e) for e in anillo)
        dueno = self.controlador.token_actual()
        self.anillo_visual.actualizar(anillo, dueno)
        self.topologia.actualizar(router, anillo, dueno)
        self.anillo.value = (
            f"Anillo: {equipos or 'vacío'} | "
            f"Token (envía): {dueno or 'nadie'}"
        )
        self.page.update()
