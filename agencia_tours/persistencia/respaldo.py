"""E14. Respaldo complementario con ``pickle``.

Referencias: persistencia02.py y persistencia03.py. Investigación del
estudiante: ``__getstate__``/``__setstate__`` (necesarios porque un
``threading.Lock`` no es serializable).
"""

import pickle
from pathlib import Path

from ..modelo.transaccion import Reserva


def respaldar(ruta: str | Path, reservas: list[Reserva]) -> int:
    """Serializa la lista completa; devuelve cuántas se guardaron."""
    with Path(ruta).open("wb") as archivo:
        pickle.dump(reservas, archivo)
    return len(reservas)


def restaurar(ruta: str | Path) -> list[Reserva]:
    """Lee un respaldo previo.

    Raises:
        TypeError: si el contenido no es una lista de Reserva.
    """
    with Path(ruta).open("rb") as archivo:
        contenido = pickle.load(archivo)
    if not isinstance(contenido, list) or not all(isinstance(item, Reserva) for item in contenido):
        raise TypeError("el respaldo debe contener una lista de Reserva")
    return contenido
