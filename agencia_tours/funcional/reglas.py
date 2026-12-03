"""E11. Programación funcional: reglas invocables y combinables.

Referencias: construccion15.py (objetos invocables con ``__call__``),
jerarquia10b.py (funciones como valores), uso de ``lambda`` en los ejemplos.
"""

from collections.abc import Callable, Iterable

from ..modelo.elemento import Tour

Predicado = Callable[[Tour], bool]


class Regla:
    """Predicado con nombre; se usa como función: ``regla(tour)``."""

    def __init__(self, predicado: Predicado, nombre: str = "regla") -> None:
        self._predicado = predicado
        self.nombre = nombre

    def __call__(self, tour: Tour) -> bool:
        """Evalúa la regla (construccion15.py)."""
        return self._predicado(tour)

    def y(self, otra: "Regla") -> "Regla":
        """Conjunción: nueva regla con lambda que captura self y otra."""
        return Regla(lambda tour: self(tour) and otra(tour), f"({self}) y ({otra})")

    def o(self, otra: "Regla") -> "Regla":
        """Disyunción."""
        return Regla(lambda tour: self(tour) or otra(tour), f"({self}) o ({otra})")

    def negar(self) -> "Regla":
        """Negación."""
        return Regla(lambda tour: not self(tour), f"no ({self})")

    def __str__(self) -> str:
        return self.nombre


def precio_maximo(limite: float) -> Regla:
    """Fábrica de reglas: la lambda captura ``limite``."""
    return Regla(lambda tour: tour.precio_base <= limite, f"precio <= {limite}")


def de_tipo(prefijo: str) -> Regla:
    """Fábrica de reglas por prefijo de subtipo."""
    return Regla(lambda tour: tour.tipo == prefijo, f"tipo = {prefijo}")


def filtrar(tours: Iterable[Tour], regla: Callable[[Tour], bool]) -> list[Tour]:
    """Función de orden superior: recibe la regla como argumento."""
    return [tour for tour in tours if regla(tour)]


def aplicar(tours: Iterable[Tour], funcion: Callable[[Tour], float]) -> list[float]:
    """Función de orden superior: transforma cada tour con ``funcion``."""
    return [funcion(tour) for tour in tours]
