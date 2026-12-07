"""E15–E16 y E12. Fachada única del dominio Agencia de tours.

Referencias: p23_contexto3.py (``__enter__``/``__exit__``), jerarquia13.py
(clase anidada ``Monitor``), thread07.py (hilo como clase), construccion09.py.
"""

import sqlite3
import threading
from collections.abc import Callable
from datetime import date
from pathlib import Path
from types import TracebackType
from typing import ClassVar

from ..concurrencia.tarea import TareaPeriodica
from ..eventos.oyentes import Oyente
from ..modelo.actor import Nivel, Viajero
from ..modelo.catalogo import Folleto
from ..modelo.elemento import Tour
from ..modelo.transaccion import Reserva
from ..persistencia import respaldo
from ..persistencia.conexion import abrir
from ..persistencia.repositorios import (
    RepositorioReserva,
    RepositorioTour,
    RepositorioViajero,
)


class ServicioTours:
    """Fachada: casos de uso, eventos, monitor y reportes."""

    PLAZO: ClassVar[int] = 5
    """Días máximos que una reserva puede permanecer EN_CURSO."""

    class Monitor(TareaPeriodica):
        """Hilo vigilante: clase anidada con referencia explícita a su servicio."""

        def __init__(self, servicio: "ServicioTours", periodo: float) -> None:
            super().__init__(periodo, "monitor-tours")
            self.servicio = servicio
            self.ejecuciones = 0

        def ejecutar(self) -> None:
            self.servicio.revisar()
            self.ejecuciones += 1

    def __init__(
        self,
        ruta_bd: str = ":memory:",
        reloj: Callable[[], date] = date.today,
    ) -> None:
        """``reloj`` inyectable para pruebas deterministas."""
        self._ruta_bd = ruta_bd
        self._reloj = reloj
        self._oyentes: list[Oyente] = []
        self._candado = threading.Lock()
        self._monitor: ServicioTours.Monitor | None = None
        self.catalogo = Folleto()
        self._con: sqlite3.Connection | None = None
        self._repo_tours: RepositorioTour | None = None
        self._repo_viajeros: RepositorioViajero | None = None
        self._repo_reservas: RepositorioReserva | None = None

    # ---------------------------------------------------------------- ciclo de vida
    def __enter__(self) -> "ServicioTours":
        self._con = abrir(self._ruta_bd)
        self._repo_tours = RepositorioTour(self._con)
        self._repo_viajeros = RepositorioViajero(self._con)
        self._repo_reservas = RepositorioReserva(self._con, self._repo_tours, self._repo_viajeros)
        self.catalogo = Folleto(*self._repo_tours.todos())
        return self

    def __exit__(
        self,
        tipo: type[BaseException] | None,
        valor: BaseException | None,
        traza: TracebackType | None,
    ) -> None:
        self.detener_monitor()
        if self._con is not None:
            self._con.close()
            self._con = None

    # ---------------------------------------------------------------- eventos
    def suscribir(self, oyente: Oyente) -> None:
        with self._candado:
            self._oyentes.append(oyente)

    def _emitir(self, evento: str, detalle: str) -> None:
        with self._candado:
            oyentes = tuple(self._oyentes)
        for oyente in oyentes:
            oyente.notificar(evento, detalle)

    # ---------------------------------------------------------------- casos de uso
    def registrar_tour(self, tour: Tour) -> None:
        self._requerir_conexion().guardar(tour)
        self.catalogo.agregar(tour)
        self._emitir("ALTA", tour.clave)

    def registrar_viajero(self, viajero: Viajero) -> None:
        self._requerir_viajeros().guardar(viajero)
        self._emitir("ALTA", viajero.clave)

    def modificar_tour(self, clave: str, nombre: str, precio: float, valor: int) -> Tour:
        tour = self.catalogo.obtener(clave)
        actualizado = Tour.crear(tour.tipo, nombre, precio, valor, clave)
        self._requerir_conexion().guardar(actualizado)
        self.catalogo.quitar(clave)
        self.catalogo.agregar(actualizado)
        self._emitir("MODIFICACION", actualizado.clave)
        return actualizado

    def modificar_viajero(self, clave: str, nombre: str, correo: str, nivel: str) -> Viajero:
        if self._requerir_viajeros().obtener(clave) is None:
            raise KeyError(f"viajero no encontrado: {clave}")
        actualizado = Viajero(nombre, correo, Nivel.desde_nombre(nivel), clave)
        self._requerir_viajeros().guardar(actualizado)
        self._emitir("MODIFICACION", actualizado.clave)
        return actualizado

    def eliminar_tour(self, clave: str) -> None:
        if not self._requerir_conexion().eliminar(clave):
            raise KeyError(f"tour no encontrado: {clave}")
        self.catalogo.quitar(clave)
        self._emitir("ELIMINACION", clave)

    def eliminar_viajero(self, clave: str) -> None:
        if not self._requerir_viajeros().eliminar(clave):
            raise KeyError(f"viajero no encontrado: {clave}")
        self._emitir("ELIMINACION", clave)

    def viajeros(self) -> list[Viajero]:
        return self._requerir_viajeros().todos()

    def abrir(self, clave_viajero: str) -> Reserva:
        """Abre una reserva con la fecha del reloj inyectado."""
        viajero = self._requerir_viajeros().obtener(clave_viajero)
        if viajero is None:
            raise ValueError(f"viajero no encontrado: {clave_viajero}")
        reserva = Reserva(viajero, self._reloj())
        self._requerir_reservas().guardar(reserva)
        self._emitir("ALTA", reserva.clave)
        return reserva

    def agregar_linea(self, clave_reserva: str, clave_tour: str, dias: int) -> Reserva:
        reserva = self._requerir(clave_reserva)
        tour = self.catalogo.obtener(clave_tour)
        reserva.agregar(tour, dias)
        self._requerir_reservas().guardar(reserva)
        self._emitir("LINEA", reserva.clave)
        return reserva

    def cambiar_estado(self, clave_reserva: str, nuevo: str) -> Reserva:
        reserva = self._requerir(clave_reserva)
        reserva.cambiar_estado(nuevo)
        self._requerir_reservas().guardar(reserva)
        self._emitir("ESTADO", reserva.clave)
        return reserva

    def reservas(self, estado: str | None = None) -> list[Reserva]:
        """Todas o sólo las del estado indicado."""
        reservas = self._requerir_reservas().todos()
        return reservas if estado is None else [reserva for reserva in reservas if reserva.estado == estado]

    def _requerir(self, clave: str) -> Reserva:
        reserva = self._requerir_reservas().obtener(clave)
        if reserva is None:
            raise ValueError(f"reserva no encontrada: {clave}")
        return reserva

    def _requerir_conexion(self) -> RepositorioTour:
        if self._repo_tours is None:
            raise RuntimeError("el servicio debe usarse dentro de un contexto")
        return self._repo_tours

    def _requerir_viajeros(self) -> RepositorioViajero:
        if self._repo_viajeros is None:
            raise RuntimeError("el servicio debe usarse dentro de un contexto")
        return self._repo_viajeros

    def _requerir_reservas(self) -> RepositorioReserva:
        if self._repo_reservas is None:
            raise RuntimeError("el servicio debe usarse dentro de un contexto")
        return self._repo_reservas

    # ---------------------------------------------------------------- monitor
    def revisar(self) -> tuple[int, int]:
        """Reglas del monitor; devuelve (canceladas, alertas emitidas).

        1. ABIERTA sin líneas con antigüedad >= 1 día → CANCELADA.
        2. EN_CURSO con antigüedad > PLAZO y sin alerta previa → alerta ÚNICA
           (el indicador ``alertada`` se persiste).
        """
        canceladas = 0
        alertas = 0
        for reserva in self.reservas():
            if (
                reserva.estado == Reserva.ABIERTA
                and not reserva.lineas
                and reserva.antiguedad(self._reloj()) >= 1
            ):
                reserva.cambiar_estado(Reserva.CANCELADA)
                self._requerir_reservas().guardar(reserva)
                self._emitir("CANCELACION", reserva.clave)
                canceladas += 1
            elif (
                reserva.estado == Reserva.EN_CURSO
                and reserva.antiguedad(self._reloj()) > self.PLAZO
                and not reserva.alertada
            ):
                reserva.alertada = True
                self._requerir_reservas().guardar(reserva)
                self._emitir("ALERTA", reserva.clave)
                alertas += 1
        return canceladas, alertas

    def iniciar_monitor(self, periodo: float = 60.0) -> None:
        if self._monitor is None or not self._monitor.is_alive():
            self._monitor = self.Monitor(self, periodo)
            self._monitor.start()

    def detener_monitor(self) -> None:
        if self._monitor is not None:
            self._monitor.detener()

    @property
    def monitor(self) -> "ServicioTours.Monitor | None":
        return self._monitor

    # ---------------------------------------------------------------- respaldo
    def respaldar(self, ruta: str | Path) -> int:
        return respaldo.respaldar(ruta, self.reservas())

    # ---------------------------------------------------------------- reportes
    def conteo_por_estado(self) -> dict[str, int]:
        """Número de reservas por estado (los 4 estados siempre presentes)."""
        conteo = {estado: 0 for estado in Reserva.TRANSICIONES}
        for reserva in self.reservas():
            conteo[reserva.estado] += 1
        return conteo

    def ingresos_por_tipo(self) -> dict[str, float]:
        """Suma de importes de reservas CERRADAS agrupada por tipo de tour."""
        ingresos: dict[str, float] = {}
        for reserva in self.reservas(Reserva.CERRADA):
            for linea in reserva.lineas:
                ingresos[linea.tour.tipo] = ingresos.get(linea.tour.tipo, 0.0) + linea.importe()
        return {tipo: round(total, 2) for tipo, total in ingresos.items()}

    def top_tours(self, n: int = 3) -> list[tuple[str, int]]:
        """Los ``n`` tours más usados (clave, días acumulados), descendente."""
        usos: dict[str, int] = {}
        for reserva in self.reservas():
            for linea in reserva.lineas:
                usos[linea.tour.clave] = usos.get(linea.tour.clave, 0) + linea.dias
        return sorted(usos.items(), key=lambda par: (-par[1], par[0]))[:n]

    def ticket_promedio(self) -> float:
        """Promedio del total de las reservas CERRADAS (0.0 si no hay)."""
        cerradas = self.reservas(Reserva.CERRADA)
        return 0.0 if not cerradas else round(sum(reserva.total() for reserva in cerradas) / len(cerradas), 2)
