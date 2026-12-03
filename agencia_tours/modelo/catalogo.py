"""E09–E10. Catálogo (agregación) y tipos anidados/locales.

Referencias: construccion05.py (``*args`` y ``**kwargs``), demo.py (el todo
referencia partes que existen por sí mismas), jerarquia13.py (clase anidada),
p10_match.py (``match``).
"""

from .elemento import Tour


class Folleto:
    """Agregación de tours: los contiene, pero no los crea ni los destruye."""

    def __init__(self, *tours: Tour) -> None:
        self.__tours: dict[str, Tour] = {}
        self.agregar(*tours)

    def agregar(self, *tours: Tour) -> int:
        """Agrega uno o varios; rechaza claves repetidas. Devuelve cuántos agregó."""
        nuevos = 0
        for tour in tours:
            if tour.clave in self.__tours:
                raise ValueError(f"ya existe el tour {tour.clave}")
            self.__tours[tour.clave] = tour
            nuevos += 1
        return nuevos

    def obtener(self, clave: str) -> Tour:
        """Raises: KeyError si no existe."""
        try:
            return self.__tours[clave]
        except KeyError:
            raise KeyError(f"tour no encontrado: {clave}") from None

    def quitar(self, clave: str) -> Tour:
        return self.__tours.pop(clave)

    def todos(self) -> tuple[Tour, ...]:
        """Vista inmutable en orden de inserción."""
        return tuple(self.__tours.values())

    def __len__(self) -> int:
        return len(self.__tours)

    def buscar(self, **criterios: object) -> list[Tour]:
        """Filtra por ``tipo=``, ``texto=`` (en el nombre) y ``precio_max=``.

        Raises:
            ValueError: criterio desconocido.
        """
        desconocidos = set(criterios) - {"tipo", "texto", "precio_max"}
        if desconocidos:
            raise ValueError(f"criterios desconocidos: {sorted(desconocidos)}")
        tipo = criterios.get("tipo")
        texto = criterios.get("texto")
        precio_max = criterios.get("precio_max")
        if tipo is not None and not isinstance(tipo, str):
            raise ValueError("tipo debe ser texto")
        if texto is not None and not isinstance(texto, str):
            raise ValueError("texto debe ser texto")
        if precio_max is not None and not isinstance(precio_max, (int, float)):
            raise ValueError("precio_max debe ser numérico")
        return [
            tour
            for tour in self.__tours.values()
            if (tipo is None or tour.tipo == tipo)
            and (texto is None or texto.lower() in tour.nombre.lower())
            and (precio_max is None or tour.precio_base <= precio_max)
        ]

    def ordenados(self, por: str = "nombre", descendente: bool = False) -> list[Tour]:
        """Ordena por ``"nombre"``, ``"precio"`` o ``"clave"`` usando ``key=lambda``."""
        claves = {
            "nombre": lambda tour: tour.nombre,
            "precio": lambda tour: tour.precio_base,
            "clave": lambda tour: tour.clave,
        }
        try:
            clave = claves[por]
        except KeyError:
            raise ValueError(f"criterio de orden desconocido: {por}") from None
        return sorted(self.__tours.values(), key=clave, reverse=descendente)

    def resumen_por_tipo(self) -> dict[str, int]:
        """Cuenta tours por tipo usando una CLASE LOCAL como acumulador."""

        class Acumulador:
            """Clase local: sólo existe dentro de este método."""

            def __init__(self) -> None:
                self.cuentas: dict[str, int] = {}

            def sumar(self, tipo: str) -> None:
                self.cuentas[tipo] = self.cuentas.get(tipo, 0) + 1

        acumulador = Acumulador()
        for tour in self.__tours.values():
            acumulador.sumar(tour.tipo)
        return acumulador.cuentas
