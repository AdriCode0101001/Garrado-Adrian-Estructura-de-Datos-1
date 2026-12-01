from models.comparador_busqueda import ComparacionBusqueda

TAMANOS = (1000, 2000, 5000, 10000, 20000)
CONSULTAS = 200


def main():
    print(f"Buscar {CONSULTAS} paquetes al azar por su id\n")
    print(f"{'n':>6} | {'Sin índice':>22} | {'Con índice':>22} | "
          f"{'Veces':>6}")
    print(f"{'':>6} | {'comparac.':>10} {'ms':>11} | "
          f"{'comparac.':>10} {'ms':>11} | {'':>6}")
    print("-" * 66)
    for n in TAMANOS:
        r = ComparacionBusqueda(n, CONSULTAS)
        print(f"{n:>6} | {r.lineal.promedio():>10.1f} "
              f"{r.lineal.milisegundos:>11.2f} | "
              f"{r.indexado.promedio():>10.1f} "
              f"{r.indexado.milisegundos:>11.2f} | "
              f"{r.veces_mas_rapido():>5.0f}x")
    print("\nSin índice: n doble = comparaciones dobles: O(n).")
    print("Con índice: quedan en ~1 aunque n crezca: O(1).")


if __name__ == "__main__":
    main()
