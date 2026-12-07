"""E13. Repositorios SQLite con SQL explícito y mapeo de filas.

Referencias: jerarquia06.py (contrato abstracto), elemento.py
(reconstrucción polimórfica con ``Tour.crear``).
"""

import sqlite3
from abc import ABC, abstractmethod
from datetime import date

from ..modelo.actor import Nivel, Viajero
from ..modelo.elemento import Tour
from ..modelo.transaccion import Reserva
from .conexion import transaccion


class Repositorio[T](ABC):
    """Contrato genérico de repositorio (la anotación ``[T]`` es sólo de tipos)."""

    def __init__(self, con: sqlite3.Connection) -> None:
        self._con = con

    @abstractmethod
    def guardar(self, objeto: T) -> None:
        """Inserta o actualiza (upsert)."""

    @abstractmethod
    def obtener(self, clave: str) -> T | None:
        """Busca por clave."""

    @abstractmethod
    def todos(self) -> list[T]:
        """Recupera todos."""

    @abstractmethod
    def _mapear(self, fila: sqlite3.Row) -> T:
        """Convierte una fila en objeto."""


class RepositorioTour(Repositorio[Tour]):
    """Persistencia de tours (los tres subtipos en una tabla)."""

    _UPSERT = (
        "INSERT INTO tours (clave, tipo, nombre, precio_base, atributo) "
        "VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT(clave) DO UPDATE SET nombre = excluded.nombre, "
        "precio_base = excluded.precio_base, atributo = excluded.atributo"
    )

    @staticmethod
    def _parametros(e: Tour) -> tuple[str, str, str, float, int]:
        return (e.clave, e.tipo, e.nombre, e.precio_base, e.valor_atributo())

    def guardar(self, objeto: Tour) -> None:
        with transaccion(self._con) as con:
            con.execute(self._UPSERT, self._parametros(objeto))

    def guardar_varios(self, objetos: list[Tour]) -> None:
        """Inserción masiva con ``executemany``."""
        with transaccion(self._con) as con:
            con.executemany(self._UPSERT, (self._parametros(objeto) for objeto in objetos))

    def obtener(self, clave: str) -> Tour | None:
        fila = self._con.execute("SELECT * FROM tours WHERE clave = ?", (clave,)).fetchone()
        return None if fila is None else self._mapear(fila)

    def todos(self) -> list[Tour]:
        return [self._mapear(fila) for fila in self._con.execute("SELECT * FROM tours ORDER BY rowid")]

    def eliminar(self, clave: str) -> bool:
        with transaccion(self._con) as con:
            cursor = con.execute("DELETE FROM tours WHERE clave = ?", (clave,))
            return cursor.rowcount > 0

    def _mapear(self, fila: sqlite3.Row) -> Tour:
        """Reconstrucción polimórfica por la columna ``tipo``."""
        return Tour.crear(fila["tipo"], fila["nombre"], fila["precio_base"], fila["atributo"], fila["clave"])


class RepositorioViajero(Repositorio[Viajero]):
    """Persistencia de viajeros."""

    def guardar(self, objeto: Viajero) -> None:
        with transaccion(self._con) as con:
            con.execute(
                "INSERT INTO viajeros (clave, nombre, correo, nivel) VALUES (?, ?, ?, ?) "
                "ON CONFLICT(clave) DO UPDATE SET nombre=excluded.nombre, "
                "correo=excluded.correo, nivel=excluded.nivel",
                (objeto.clave, objeto.nombre, objeto.correo, str(objeto.nivel)),
            )

    def obtener(self, clave: str) -> Viajero | None:
        fila = self._con.execute("SELECT * FROM viajeros WHERE clave = ?", (clave,)).fetchone()
        return None if fila is None else self._mapear(fila)

    def todos(self) -> list[Viajero]:
        return [self._mapear(fila) for fila in self._con.execute("SELECT * FROM viajeros ORDER BY rowid")]

    def eliminar(self, clave: str) -> bool:
        with transaccion(self._con) as con:
            cursor = con.execute("DELETE FROM viajeros WHERE clave = ?", (clave,))
            return cursor.rowcount > 0

    def _mapear(self, fila: sqlite3.Row) -> Viajero:
        return Viajero(
            fila["nombre"], fila["correo"], Nivel.desde_nombre(fila["nivel"]), fila["clave"]
        )


class RepositorioReserva(Repositorio[Reserva]):
    """Persistencia de reservas y sus líneas (composición)."""

    def __init__(
        self,
        con: sqlite3.Connection,
        repo_tours: RepositorioTour,
        repo_viajeros: RepositorioViajero,
    ) -> None:
        super().__init__(con)
        self._repo_tours = repo_tours
        self._repo_viajeros = repo_viajeros

    def guardar(self, objeto: Reserva) -> None:
        """Upsert de la transacción y reemplazo de sus líneas en UNA transacción."""
        with transaccion(self._con) as con:
            con.execute(
                "INSERT INTO reservas (clave, viajero, fecha, estado, alertada) VALUES (?, ?, ?, ?, ?) "
                "ON CONFLICT(clave) DO UPDATE SET viajero=excluded.viajero, fecha=excluded.fecha, "
                "estado=excluded.estado, alertada=excluded.alertada",
                (
                    objeto.clave,
                    objeto.viajero.clave,
                    objeto.fecha.isoformat(),
                    objeto.estado,
                    int(objeto.alertada),
                ),
            )
            con.execute("DELETE FROM lineas WHERE reserva = ?", (objeto.clave,))
            con.executemany(
                "INSERT INTO lineas (reserva, tour, dias) VALUES (?, ?, ?)",
                ((objeto.clave, linea.tour.clave, linea.dias) for linea in objeto.lineas),
            )

    def obtener(self, clave: str) -> Reserva | None:
        fila = self._con.execute("SELECT * FROM reservas WHERE clave = ?", (clave,)).fetchone()
        return None if fila is None else self._mapear(fila)

    def todos(self) -> list[Reserva]:
        return [self._mapear(fila) for fila in self._con.execute("SELECT * FROM reservas ORDER BY rowid")]

    def _mapear(self, fila: sqlite3.Row) -> Reserva:
        """Reconstruye la transacción, su viajero y sus líneas."""
        viajero = self._repo_viajeros.obtener(fila["viajero"])
        if viajero is None:
            raise ValueError(f"viajero no encontrado: {fila['viajero']}")
        reserva = Reserva(
            viajero,
            date.fromisoformat(fila["fecha"]),
            clave=fila["clave"],
            estado=fila["estado"],
            alertada=bool(fila["alertada"]),
        )
        filas = self._con.execute(
            "SELECT tour, dias FROM lineas WHERE reserva = ? ORDER BY rowid", (reserva.clave,)
        )
        for linea in filas:
            tour = self._repo_tours.obtener(linea["tour"])
            if tour is None:
                raise ValueError(f"tour no encontrado: {linea['tour']}")
            reserva._restaurar_linea(tour, linea["dias"])
        return reserva
