import sqlite3
from pathlib import Path

import pytest

from agencia_tours.modelo.actor import Viajero
from agencia_tours.modelo.elemento import Cultural
from agencia_tours.servicio.servicio import ServicioTours


def test_modificar_tour_y_viajero(tmp_path: Path) -> None:
    with ServicioTours(str(tmp_path / "crud.db")) as servicio:
        tour = Cultural("Centro", 350.0, 4)
        viajero = Viajero("Carlos", "carlos@ejemplo.mx")
        servicio.registrar_tour(tour)
        servicio.registrar_viajero(viajero)

        servicio.modificar_tour(tour.clave, "Centro actualizado", 500.0, 6)
        servicio.modificar_viajero(
            viajero.clave,
            "Carlos actualizado",
            "nuevo@ejemplo.mx",
            "ORO",
        )

        tour_actualizado = servicio.catalogo.obtener(tour.clave)
        viajero_actualizado = next(
            item for item in servicio.viajeros() if item.clave == viajero.clave
        )

        assert tour_actualizado.nombre == "Centro actualizado"
        assert tour_actualizado.precio_base == 500.0
        assert isinstance(tour_actualizado, Cultural)
        assert tour_actualizado.sitios == 6
        assert viajero_actualizado.nombre == "Carlos actualizado"
        assert str(viajero_actualizado.nivel) == "ORO"

        with pytest.raises(ValueError):
            servicio.modificar_tour(tour.clave, "Nombre inválido", 0.0, 6)
        with pytest.raises(ValueError):
            servicio.modificar_viajero(viajero.clave, "Nombre parcial", "correo-inválido", "BASICO")

        tour_sin_cambios = servicio.catalogo.obtener(tour.clave)
        viajero_sin_cambios = next(
            item for item in servicio.viajeros() if item.clave == viajero.clave
        )
        assert tour_sin_cambios.nombre == "Centro actualizado"
        assert tour_sin_cambios.precio_base == 500.0
        assert viajero_sin_cambios.nombre == "Carlos actualizado"

def test_eliminar_sin_asociaciones(tmp_path: Path) -> None:
    with ServicioTours(str(tmp_path / "crud.db")) as servicio:
        tour = Cultural("Centro", 350.0, 4)
        viajero = Viajero("Carlos", "carlos@ejemplo.mx")
        servicio.registrar_tour(tour)
        servicio.registrar_viajero(viajero)

        servicio.eliminar_tour(tour.clave)
        servicio.eliminar_viajero(viajero.clave)

        assert len(servicio.catalogo) == 0
        assert servicio.viajeros() == []


def test_no_eliminar_registros_asociados(tmp_path: Path) -> None:
    with ServicioTours(str(tmp_path / "crud.db")) as servicio:
        tour = Cultural("Centro", 350.0, 4)
        viajero = Viajero("Carlos", "carlos@ejemplo.mx")
        servicio.registrar_tour(tour)
        servicio.registrar_viajero(viajero)
        reserva = servicio.abrir(viajero.clave)
        servicio.agregar_linea(reserva.clave, tour.clave, 1)

        with pytest.raises(sqlite3.IntegrityError):
            servicio.eliminar_tour(tour.clave)
        with pytest.raises(sqlite3.IntegrityError):
            servicio.eliminar_viajero(viajero.clave)

        assert servicio.catalogo.obtener(tour.clave) is not None
        assert servicio.viajeros()[0].clave == viajero.clave
