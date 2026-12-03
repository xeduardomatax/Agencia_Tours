"""Agencia de tours — miniproyecto de Tecnologías de Programación (TecNM, IT Orizaba).

Paquetes: modelo, funcional, eventos, concurrencia, persistencia, servicio, app, ui.
Dependencias permitidas: ui → app → servicio → {modelo, funcional, eventos,
concurrencia, persistencia}; persistencia → modelo; modelo no depende de nadie.
"""

PROYECTO = "Agencia de tours"


def info() -> dict[str, str]:
    """Metadatos del proyecto mostrados por la UI y el README."""
    return {
        "proyecto": PROYECTO,
        "version": "0.1.0",
        "autor": "José Eduardo Mata Hermenegildo",
        "correo": "M21010993@orizaba.tecnm.mx",
        "curso": "Tecnologías de Programación",
        "institucion": "TecNM - Instituto Tecnológico de Orizaba",
        "interfaz": "Tkinter",
    }
