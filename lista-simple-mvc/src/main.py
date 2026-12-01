# filepath: /ferreteria-mvc/src/main.py
"""Punto de entrada: Inventario de Ferreteria con eliminacion logica y fisica."""

import tkinter as tk

from views.view import View
from controllers.controller import Controller
from models.model import FerreteriaModel as Model


def main() -> None:
    root = tk.Tk()

    model = Model()
    view = View(root)
    controller = Controller(model, view)

    controller.actualizar_vista()

    root.mainloop()


if __name__ == "__main__":
    main()