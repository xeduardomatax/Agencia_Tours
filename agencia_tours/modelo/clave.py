"""E03. Identidad de los objetos: claves ``PPP-0000``.

Referencias: construccion03.py (contador como atributo de clase),
construccion09.py (@classmethod / @staticmethod), thread07.py (sincronización).
"""

import threading
from typing import ClassVar


class Clave:
    """Generador y validador de claves con prefijo de 3 letras y 4 dígitos."""

    _contadores: ClassVar[dict[str, int]] = {}
    _candado: ClassVar[threading.Lock] = threading.Lock()

    @staticmethod
    def es_valida(texto: str) -> bool:
        """``True`` si ``texto`` tiene la forma ``ABC-0001``."""
        if len(texto) != 8 or texto[3] != "-":
            return False
        prefijo, secuencia = texto[:3], texto[4:]
        return (
            prefijo.isascii()
            and prefijo.isalpha()
            and prefijo.isupper()
            and secuencia.isascii()
            and secuencia.isdigit()
        )

    @classmethod
    def siguiente(cls, prefijo: str) -> str:
        """Devuelve la siguiente clave del prefijo; segura entre hilos.

        Raises:
            ValueError: si el prefijo no son 3 letras mayúsculas.
        """
        if len(prefijo) != 3 or not prefijo.isascii() or not prefijo.isalpha() or not prefijo.isupper():
            raise ValueError("el prefijo debe tener 3 letras mayúsculas")
        with cls._candado:
            siguiente = cls._contadores.get(prefijo, 0) + 1
            if siguiente > 9999:
                raise ValueError("se agotaron las claves disponibles para este prefijo")
            cls._contadores[prefijo] = siguiente
            return f"{prefijo}-{siguiente:04d}"

    @classmethod
    def registrar(cls, clave: str) -> None:
        """Informa una clave existente (p. ej. leída de SQLite) para no repetirla."""
        if not cls.es_valida(clave):
            raise ValueError("clave inválida")
        prefijo = clave[:3]
        secuencia = int(clave[4:])
        with cls._candado:
            cls._contadores[prefijo] = max(cls._contadores.get(prefijo, 0), secuencia)

    @classmethod
    def reiniciar(cls) -> None:
        """Reinicia todos los contadores (uso en pruebas)."""
        with cls._candado:
            cls._contadores.clear()
