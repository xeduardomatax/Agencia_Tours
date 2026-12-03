"""E04–E05. Clase base abstracta, capacidades (mixins) y subtipos.

Referencias: jerarquia05.py (especialización), jerarquia06.py (ABC),
jerarquia11.py y jerarquia12.py (herencia múltiple y colisión de métodos),
encapsulacion03.py (propiedad calculada), persona03.py (name mangling),
p10_match.py (``match``).
"""

from abc import abstractmethod
from math import isfinite
from typing import ClassVar

from .clave import Clave
from .contrato import Tarifable


class Tour(Tarifable):
    """Abstracción central: recorrido turístico."""

    PREFIJO: ClassVar[str] = ""

    def __init__(self, nombre: str, precio_base: float, clave: str | None = None) -> None:
        """Inicializa nombre, precio base y clave (se genera si es ``None``)."""
        self.nombre = nombre
        self.precio_base = precio_base
        if clave is None:
            self.__clave = Clave.siguiente(self.PREFIJO)
        else:
            if not Clave.es_valida(clave):
                raise ValueError("clave inválida")
            if clave[:3] != self.PREFIJO:
                raise ValueError("la clave no corresponde al tipo de tour")
            Clave.registrar(clave)
            self.__clave = clave

    @property
    def clave(self) -> str:
        """Identidad inmutable (solo lectura)."""
        return self.__clave

    @property
    def nombre(self) -> str:
        """Nombre descriptivo, no vacío."""
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not isinstance(valor, str):
            raise ValueError("el nombre debe ser texto")
        nombre = valor.strip()
        if not nombre:
            raise ValueError("el nombre no puede estar vacío")
        self.__nombre = nombre

    @property
    def precio_base(self) -> float:
        """Precio base por día, estrictamente positivo."""
        return self.__precio_base

    @precio_base.setter
    def precio_base(self, valor: float) -> None:
        if (
            not isinstance(valor, (int, float))
            or isinstance(valor, bool)
            or not isfinite(valor)
            or valor <= 0
        ):
            raise ValueError("el precio base debe ser un número finito estrictamente positivo")
        self.__precio_base = float(valor)

    @property
    def tipo(self) -> str:
        """Prefijo del subtipo (propiedad calculada)."""
        return self.PREFIJO

    def recargo(self) -> float:
        """Recargo por capacidades; la base no tiene ninguno."""
        return 0.0

    @abstractmethod
    def factor(self) -> float:
        """Factor multiplicativo propio del subtipo."""

    @abstractmethod
    def valor_atributo(self) -> int:
        """Valor del atributo distintivo del subtipo (para persistencia)."""

    def _calcular(self, dias: int) -> float:
        """Tarifa del subtipo por ``dias`` (fórmula: §6 del DOCX, por deducir)."""
        return self.precio_base * dias * self.factor() * (1.0 + self.recargo())

    def copiar(self) -> "Tour":
        """Crea un objeto equivalente con clave NUEVA (identidad distinta)."""
        return Tour.crear(self.PREFIJO, self.nombre, self.precio_base, self.valor_atributo())

    @staticmethod
    def crear(prefijo: str, nombre: str, precio_base: float, valor: int, clave: str | None = None) -> "Tour":
        """Fábrica polimórfica: reconstruye el subtipo correcto según el prefijo.

        Raises:
            ValueError: si el prefijo no corresponde a ningún subtipo.
        """
        match prefijo:
            case Cultural.PREFIJO:
                return Cultural(nombre, precio_base, valor, clave)
            case Aventura.PREFIJO:
                return Aventura(nombre, precio_base, valor, clave)
            case Gastronomico.PREFIJO:
                return Gastronomico(nombre, precio_base, valor, clave)
            case _:
                raise ValueError(f"prefijo de tour desconocido: {prefijo}")

    def __str__(self) -> str:
        return f"{self.clave} {self.nombre} (${self.precio_base:.2f}/día)"


class Capacidad:
    """Raíz de las capacidades: termina la cadena cooperativa de ``super()``."""

    def recargo(self) -> float:
        """Recargo neutro."""
        return 0.0

    def etiquetas(self) -> list[str]:
        """Etiquetas acumuladas por la cadena de ``super()``."""
        return []


class ConTransporte(Capacidad):
    """Capacidad: incluye transporte."""

    RECARGO: ClassVar[float] = 0.10

    def recargo(self) -> float:
        return ConTransporte.RECARGO + super().recargo()

    def etiquetas(self) -> list[str]:
        return ["con_transporte", *super().etiquetas()]


class ConGuia(Capacidad):
    """Capacidad: incluye guía certificado."""

    RECARGO: ClassVar[float] = 0.06

    def recargo(self) -> float:
        return ConGuia.RECARGO + super().recargo()

    def etiquetas(self) -> list[str]:
        return ["con_guia", *super().etiquetas()]


class Cultural(ConTransporte, Tour):
    """Recorrido histórico. Atributo ``sitios`` (sitios visitados) entre 1 y 10."""

    PREFIJO: ClassVar[str] = "CUL"
    MINIMO: ClassVar[int] = 1
    MAXIMO: ClassVar[int] = 10
    ESCALA: ClassVar[int] = 10

    def __init__(self, nombre: str, precio_base: float, sitios: int, clave: str | None = None) -> None:
        super().__init__(nombre, precio_base, clave)
        self.sitios = sitios

    @property
    def sitios(self) -> int:
        """sitios visitados."""
        return self.__sitios

    @sitios.setter
    def sitios(self, valor: int) -> None:
        self.__sitios = self._validar_atributo(valor)

    def factor(self) -> float:
        """Factor propio del subtipo; depende de ``sitios`` y de ``ESCALA``."""
        return 1.0 + self.sitios / self.ESCALA

    def valor_atributo(self) -> int:
        return self.sitios

    @classmethod
    def _validar_atributo(cls, valor: int) -> int:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError("el atributo debe ser un entero")
        if not cls.MINIMO <= valor <= cls.MAXIMO:
            raise ValueError(f"el atributo debe estar entre {cls.MINIMO} y {cls.MAXIMO}")
        return valor


class Aventura(ConGuia, Tour):
    """Recorrido de aventura. Atributo ``dificultad`` (nivel 1–5) entre 1 y 5."""

    PREFIJO: ClassVar[str] = "AVE"
    MINIMO: ClassVar[int] = 1
    MAXIMO: ClassVar[int] = 5
    ESCALA: ClassVar[int] = 5

    def __init__(self, nombre: str, precio_base: float, dificultad: int, clave: str | None = None) -> None:
        super().__init__(nombre, precio_base, clave)
        self.dificultad = dificultad

    @property
    def dificultad(self) -> int:
        """nivel 1–5."""
        return self.__dificultad

    @dificultad.setter
    def dificultad(self, valor: int) -> None:
        self.__dificultad = self._validar_atributo(valor)

    def factor(self) -> float:
        """Factor propio del subtipo; depende de ``dificultad`` y de ``ESCALA``."""
        return 1.0 + self.dificultad / self.ESCALA

    def valor_atributo(self) -> int:
        return self.dificultad

    @classmethod
    def _validar_atributo(cls, valor: int) -> int:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError("el atributo debe ser un entero")
        if not cls.MINIMO <= valor <= cls.MAXIMO:
            raise ValueError(f"el atributo debe estar entre {cls.MINIMO} y {cls.MAXIMO}")
        return valor


class Gastronomico(ConTransporte, ConGuia, Tour):
    """Ruta gastronómica. Atributo ``degustaciones`` (degustaciones) entre 1 y 12."""

    PREFIJO: ClassVar[str] = "GAS"
    MINIMO: ClassVar[int] = 1
    MAXIMO: ClassVar[int] = 12
    ESCALA: ClassVar[int] = 12

    def __init__(self, nombre: str, precio_base: float, degustaciones: int, clave: str | None = None) -> None:
        super().__init__(nombre, precio_base, clave)
        self.degustaciones = degustaciones

    @property
    def degustaciones(self) -> int:
        """degustaciones."""
        return self.__degustaciones

    @degustaciones.setter
    def degustaciones(self, valor: int) -> None:
        self.__degustaciones = self._validar_atributo(valor)

    def factor(self) -> float:
        """Factor propio del subtipo; depende de ``degustaciones`` y de ``ESCALA``."""
        return 1.0 + self.degustaciones / self.ESCALA

    def valor_atributo(self) -> int:
        return self.degustaciones

    @classmethod
    def _validar_atributo(cls, valor: int) -> int:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError("el atributo debe ser un entero")
        if not cls.MINIMO <= valor <= cls.MAXIMO:
            raise ValueError(f"el atributo debe estar entre {cls.MINIMO} y {cls.MAXIMO}")
        return valor

    def recargo(self) -> float:
        """Colisión: ambas capacidades definen recargo(); resuélvela de forma explícita (regla: §6)."""
        return ConTransporte.recargo(self)
