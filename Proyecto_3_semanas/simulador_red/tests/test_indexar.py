import unittest

from controllers.app_controller import AppController
from models.comparador_busqueda import ComparacionBusqueda
from models.network_engine import Interfaz, Paquete, Router, Ruta
from models.registro_trafico import RegistroTrafico
from models.tabla_hash import TablaHash


class PruebasTablaHash(unittest.TestCase):

    def test_insertar_y_buscar(self):
        tabla = TablaHash()
        tabla.insertar(10, "diez")
        tabla.insertar(20, "veinte")
        self.assertEqual(tabla.buscar(10), "diez")
        self.assertEqual(tabla.buscar(20), "veinte")
        self.assertEqual(len(tabla), 2)

    def test_clave_inexistente_devuelve_none(self):
        self.assertIsNone(TablaHash().buscar(99))

    def test_misma_clave_reemplaza_sin_duplicar(self):
        tabla = TablaHash()
        tabla.insertar(5, "viejo")
        tabla.insertar(5, "nuevo")
        self.assertEqual(tabla.buscar(5), "nuevo")
        self.assertEqual(len(tabla), 1)

    def test_colisiones_quedan_en_el_mismo_balde(self):
        tabla = TablaHash(capacidad=4)
        tabla.insertar(1, "a")
        tabla.insertar(5, "b")   # 5 % 4 = 1, choca con el 1
        self.assertEqual(tabla.buscar(1), "a")
        self.assertEqual(tabla.buscar(5), "b")

    def test_eliminar(self):
        tabla = TablaHash()
        tabla.insertar(7, "siete")
        self.assertTrue(tabla.eliminar(7))
        self.assertFalse(tabla.eliminar(7))
        self.assertNotIn(7, tabla)
        self.assertEqual(len(tabla), 0)

    def test_crece_para_mantener_baldes_cortos(self):
        tabla = TablaHash(capacidad=4)
        for clave in range(100):
            tabla.insertar(clave, clave * 2)
        self.assertGreater(tabla.capacidad, 4)
        self.assertLessEqual(tabla.factor_carga(), 0.75)
        self.assertEqual(tabla.buscar(99), 198)

    def test_llave_de_texto(self):
        tabla = TablaHash()
        self.assertEqual(TablaHash._codigo("AB"), 65 * 31 + 66)
        tabla.insertar("PC1", "computadora 1")
        self.assertEqual(tabla.buscar("PC1"), "computadora 1")

    def test_capacidad_invalida(self):
        with self.assertRaises(ValueError):
            TablaHash(0)


class PruebasRegistro(unittest.TestCase):

    def crear_registro(self, cantidad):
        registro = RegistroTrafico()
        paquetes = [Paquete("datos") for _ in range(cantidad)]
        for paquete in paquetes:
            registro.registrar(paquete)
        return registro, paquetes

    def test_los_dos_metodos_encuentran_el_mismo_paquete(self):
        registro, paquetes = self.crear_registro(50)
        buscado = paquetes[30]
        lineal, _ = registro.buscar_lineal(buscado.id)
        indexado, _ = registro.buscar_indexado(buscado.id)
        self.assertIs(lineal, buscado)
        self.assertIs(indexado, buscado)

    def test_lineal_compara_hasta_la_posicion(self):
        registro, paquetes = self.crear_registro(50)
        _, pasos = registro.buscar_lineal(paquetes[30].id)
        self.assertEqual(pasos, 31)

    def test_indexado_compara_poco(self):
        registro, paquetes = self.crear_registro(1000)
        _, pasos = registro.buscar_indexado(paquetes[-1].id)
        self.assertLessEqual(pasos, 2)

    def test_consulta_de_id_inexistente(self):
        registro, _ = self.crear_registro(20)
        consulta = registro.consultar(0)
        self.assertIsNone(consulta.paquete)
        self.assertEqual(consulta.pasos_lineal, 20)


class PruebasRouterIndexado(unittest.TestCase):

    def test_router_registra_lo_que_envia(self):
        router = Router(capacidad_buffer=6)
        router.agregar_interfaz(Interfaz("eth0", 3))
        router.agregar_ruta(Ruta("LAN", "eth0"))
        enviados = [Paquete(tipo) for tipo in ("voz", "video", "datos")]
        for paquete in enviados:
            router.recibir(paquete)
        router.procesar_ciclo()
        self.assertEqual(len(router.registro), router.enviados)
        consulta = router.registro.consultar(enviados[1].id)
        self.assertIs(consulta.paquete, enviados[1])
        self.assertEqual(consulta.paquete.salida, "eth0")


class PruebasComparacion(unittest.TestCase):

    def test_con_indice_compara_mucho_menos(self):
        comparacion = ComparacionBusqueda(cantidad=2000, consultas=50)
        self.assertEqual(comparacion.lineal.encontrados, 50)
        self.assertEqual(comparacion.indexado.encontrados, 50)
        self.assertGreater(comparacion.lineal.promedio(),
                           comparacion.indexado.promedio() * 100)

    def test_casos_fijos(self):
        casos = ComparacionBusqueda(cantidad=1000, consultas=10).casos
        self.assertEqual(casos[0].pasos_lineal, 1)
        self.assertEqual(casos[2].pasos_lineal, 1000)
        self.assertFalse(casos[3].encontrado)

    def test_no_cambia_los_ids_de_los_paquetes_reales(self):
        antes = Paquete._contador
        ComparacionBusqueda(cantidad=500, consultas=5)
        self.assertEqual(Paquete._contador, antes)


class PruebasTraficoMasivo(unittest.TestCase):

    def crear_controlador(self):
        router = Router(capacidad_buffer=6)
        router.agregar_interfaz(Interfaz("eth0", 2))
        router.agregar_interfaz(Interfaz("eth1", 1))
        router.agregar_ruta(Ruta("LAN", "eth0"))
        router.agregar_ruta(Ruta("WAN", "eth1", 2))
        return AppController(router)

    def test_pasan_todos_y_quedan_registrados(self):
        controlador = self.crear_controlador()
        self.assertEqual(controlador.trafico_masivo(300), 300)
        self.assertEqual(len(controlador.router.registro), 300)
        self.assertEqual(controlador.router.descartados, 0)

    def test_comparar_en_el_registro_real(self):
        controlador = self.crear_controlador()
        self.assertIsNone(controlador.comparar_registro_real())
        controlador.trafico_masivo(300)
        comparacion = controlador.comparar_registro_real()
        self.assertEqual(comparacion.origen, "del router")
        self.assertEqual(comparacion.cantidad, 300)
        self.assertEqual(comparacion.casos[2].pasos_lineal, 300)

    def test_sin_interfaces_activas_no_se_cuelga(self):
        controlador = self.crear_controlador()
        controlador.alternar_interfaz("eth0")
        controlador.alternar_interfaz("eth1")
        self.assertEqual(controlador.trafico_masivo(50), 0)
