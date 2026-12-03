"""E07–E08 y E14. Transacción con estados, composición de líneas y totales.

Referencias: demo.py y jerarquia13.py (clase anidada), construccion13.py
(la parte la crea el todo), thread07.py (sección crítica), persistencia03.py
(pickle de objetos).
"""

import threading
from datetime import date
from typing import ClassVar

from .actor import Viajero
from .clave import Clave
from .contrato import Tarifable
from .elemento import Tour


class Reserva:
    """Transacción del dominio: reserva de tours."""

    PREFIJO: ClassVar[str] = "RSV"
    ABIERTA: ClassVar[str] = "ABIERTA"
    EN_CURSO: ClassVar[str] = "EN_CURSO"
    CERRADA: ClassVar[str] = "CERRADA"
    CANCELADA: ClassVar[str] = "CANCELADA"
    TRANSICIONES: ClassVar[dict[str, tuple[str, ...]]] = {
        ABIERTA: (EN_CURSO, CANCELADA),
        EN_CURSO: (CERRADA, CANCELADA),
        CERRADA: (),
        CANCELADA: (),
    }

    class Linea:
        """Parte de la composición: sólo existe dentro de su transacción."""

        def __init__(self, contenedora: "Reserva", tour: Tour, dias: int) -> None:
            if not isinstance(dias, int) or isinstance(dias, bool) or dias < 1:
                raise ValueError("los días deben ser un entero mayor o igual a 1")
            self.__contenedora = contenedora
            self.__tour = tour
            self.__dias = dias

        @property
        def contenedora(self) -> "Reserva":
            """Referencia explícita al todo."""
            return self.__contenedora

        @property
        def tour(self) -> Tour:
            return self.__tour

        @property
        def dias(self) -> int:
            return self.__dias

        def importe(self) -> float:
            """Importe de la línea = cotización polimórfica del tour."""
            return self.__tour.cotizar(self.__dias)

    def __init__(
        self,
        viajero: Viajero,
        fecha: date,
        clave: str | None = None,
        estado: str = "ABIERTA",
        alertada: bool = False,
    ) -> None:
        if not isinstance(fecha, date):
            raise ValueError("la fecha debe ser una fecha válida")
        if estado not in self.TRANSICIONES:
            raise ValueError("estado inválido")
        self.__viajero = viajero
        self.__fecha = fecha
        self.__estado = estado
        self.__lineas: list[Reserva.Linea] = []
        self.alertada = bool(alertada)
        self._candado = threading.Lock()
        if clave is None:
            self.__clave = Clave.siguiente(self.PREFIJO)
        else:
            if not Clave.es_valida(clave) or not clave.startswith(f"{self.PREFIJO}-"):
                raise ValueError("clave inválida para reserva")
            Clave.registrar(clave)
            self.__clave = clave

    @property
    def clave(self) -> str:
        return self.__clave

    @property
    def viajero(self) -> Viajero:
        return self.__viajero

    @property
    def fecha(self) -> date:
        return self.__fecha

    @property
    def estado(self) -> str:
        return self.__estado

    @property
    def lineas(self) -> tuple["Reserva.Linea", ...]:
        """Vista inmutable de las líneas."""
        with self._candado:
            return tuple(self.__lineas)

    def agregar(self, tour: Tour, dias: int) -> "Reserva.Linea":
        """Crea y posee una línea; sólo en estado ABIERTA. Sección crítica."""
        with self._candado:
            if self.__estado != self.ABIERTA:
                raise ValueError("sólo se pueden agregar líneas a una reserva ABIERTA")
            linea = self.Linea(self, tour, dias)
            self.__lineas.append(linea)
            return linea

    def _restaurar_linea(self, tour: Tour, dias: int) -> None:
        """Uso exclusivo de persistencia: agrega sin validar el estado."""
        with self._candado:
            self.__lineas.append(self.Linea(self, tour, dias))

    def cambiar_estado(self, nuevo: str) -> None:
        """Aplica una transición válida de TRANSICIONES.

        Raises:
            ValueError: transición no permitida o EN_CURSO sin líneas.
        """
        with self._candado:
            if nuevo not in self.TRANSICIONES:
                raise ValueError("estado inválido")
            if nuevo not in self.TRANSICIONES[self.__estado]:
                raise ValueError(f"transición no permitida: {self.__estado} -> {nuevo}")
            if nuevo == self.EN_CURSO and not self.__lineas:
                raise ValueError("una reserva EN_CURSO debe tener al menos una línea")
            self.__estado = nuevo

    def antiguedad(self, hoy: date) -> int:
        """Días transcurridos desde la apertura."""
        return (hoy - self.__fecha).days

    def subtotal(self) -> float:
        """Suma de importes de las líneas."""
        return Tarifable.redondear(sum(linea.importe() for linea in self.lineas))

    def descuento(self) -> float:
        """Monto de descuento según el nivel del viajero."""
        return Tarifable.redondear(self.subtotal() * self.viajero.descuento())

    def total(self) -> float:
        """Total = subtotal - descuento."""
        return Tarifable.redondear(self.subtotal() - self.descuento())

    def __getstate__(self) -> dict[str, object]:
        """Excluye el candado (no serializable), equivalente a ``transient``."""
        return {key: value for key, value in self.__dict__.items() if key != "_candado"}

    def __setstate__(self, estado: dict[str, object]) -> None:
        """Restaura atributos y crea un candado nuevo."""
        self.__dict__.update(estado)
        self._candado = threading.Lock()

    def __str__(self) -> str:
        return f"{self.clave} {self.viajero.nombre} [{self.estado}]"
