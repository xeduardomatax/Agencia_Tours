"""E06. Actor del dominio y jerarquía de niveles.

Referencias: construccion08.py (Singleton con ``__new__``), jerarquia07.py
(polimorfismo sobre una ABC), construccion09.py (constructor alternativo con
@classmethod), persona04.py (privado + propiedad de solo lectura).
"""

from abc import ABC, abstractmethod
from typing import ClassVar

from .clave import Clave


class Nivel(ABC):
    """Nivel del viajero; cada subclase es un Singleton con su descuento."""

    NOMBRE: ClassVar[str] = ""
    _instancia: ClassVar["Nivel | None"] = None

    def __new__(cls) -> "Nivel":
        """Devuelve siempre la misma instancia por subclase (construccion08.py)."""
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
        return cls._instancia

    @abstractmethod
    def descuento(self) -> float:
        """Fracción de descuento (0.0 a 1.0)."""

    @staticmethod
    def desde_nombre(nombre: str) -> "Nivel":
        """Fábrica: ``"BASICO"``, ``"PLATA"`` u ``"ORO"`` → instancia única."""
        match nombre.strip().upper():
            case Basico.NOMBRE:
                return Basico()
            case Plata.NOMBRE:
                return Plata()
            case Oro.NOMBRE:
                return Oro()
            case _:
                raise ValueError(f"nivel desconocido: {nombre}")

    def __str__(self) -> str:
        return self.NOMBRE


class Basico(Nivel):
    """Sin descuento."""

    NOMBRE = "BASICO"
    _instancia = None

    def descuento(self) -> float:
        return 0.0


class Plata(Nivel):
    """Nivel intermedio."""

    NOMBRE = "PLATA"
    _instancia = None

    def descuento(self) -> float:
        return 0.05


class Oro(Nivel):
    """Nivel superior."""

    NOMBRE = "ORO"
    _instancia = None

    def descuento(self) -> float:
        return 0.10


class Viajero:
    """Actor del dominio: cliente de la agencia."""

    PREFIJO: ClassVar[str] = "VIA"

    def __init__(
        self, nombre: str, correo: str, nivel: Nivel | None = None, clave: str | None = None
    ) -> None:
        """Nivel por omisión: ``Basico()``."""
        self.nombre = nombre
        self.correo = correo
        self.nivel = Basico() if nivel is None else nivel
        if clave is None:
            self.__clave = Clave.siguiente(self.PREFIJO)
        else:
            if not Clave.es_valida(clave) or not clave.startswith(f"{self.PREFIJO}-"):
                raise ValueError("clave inválida para viajero")
            Clave.registrar(clave)
            self.__clave = clave

    @classmethod
    def desde_texto(cls, texto: str) -> "Viajero":
        """Constructor alternativo: ``"Nombre;correo;NIVEL"``."""
        partes = texto.split(";")
        if len(partes) != 3:
            raise ValueError("el texto debe tener nombre, correo y nivel separados por ';'")
        nombre, correo, nivel = (parte.strip() for parte in partes)
        return cls(nombre, correo, Nivel.desde_nombre(nivel))

    @property
    def clave(self) -> str:
        return self.__clave

    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("el nombre no puede estar vacío")
        self.__nombre = valor.strip()

    @property
    def correo(self) -> str:
        return self.__correo

    @correo.setter
    def correo(self, valor: str) -> None:
        correo = valor.strip() if isinstance(valor, str) else ""
        if correo.count("@") != 1:
            raise ValueError("el correo debe contener exactamente una '@'")
        usuario, dominio = correo.split("@")
        if not usuario or not dominio:
            raise ValueError("el correo debe tener texto antes y después de '@'")
        self.__correo = correo

    @property
    def nivel(self) -> Nivel:
        return self.__nivel

    @nivel.setter
    def nivel(self, valor: Nivel) -> None:
        if not isinstance(valor, Nivel):
            raise ValueError("el nivel debe ser una instancia de Nivel")
        self.__nivel = valor

    def descuento(self) -> float:
        """Delegación en el nivel (polimorfismo)."""
        return self.nivel.descuento()

    def __str__(self) -> str:
        return f"{self.clave} {self.nombre} [{self.nivel}]"
