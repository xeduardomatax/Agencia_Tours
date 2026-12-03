"""E12. Tarea periódica con detención cooperativa.

Referencias: thread07.py (subclase de ``threading.Thread`` con ``run``),
thread04.py (``threading.Event``), thread01.py (``join``).
"""

import threading
from abc import ABC, abstractmethod


class TareaPeriodica(threading.Thread, ABC):
    """Hilo que ejecuta ``ejecutar()`` cada ``periodo`` segundos hasta ``detener()``."""

    def __init__(self, periodo: float, nombre: str = "tarea") -> None:
        if periodo <= 0:
            raise ValueError("el periodo debe ser positivo")
        super().__init__(name=nombre, daemon=True)
        self.periodo = periodo
        self._alto = threading.Event()

    def run(self) -> None:
        """Ciclo: mientras el evento no esté activo, ejecutar y esperar."""
        while not self._alto.is_set():
            self.ejecutar()
            self._alto.wait(self.periodo)

    def detener(self, espera: float = 2.0) -> None:
        """Detención cooperativa: activa el evento y espera con ``join``."""
        self._alto.set()
        if self.is_alive() and threading.current_thread() is not self:
            self.join(espera)

    @abstractmethod
    def ejecutar(self) -> None:
        """Trabajo de cada ciclo."""
