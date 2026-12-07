# Bitácora de uso de IA y avance semanal — Agencia de tours

Esta bitácora registra las consultas realizadas a asistentes de IA, las decisiones aceptadas o rechazadas y la forma en que se verificó cada resultado. Debe mantenerse actualizada con las interacciones reales del proyecto.

## 1. Seguimiento semanal del proyecto

El calendario se organiza desde el lunes 9 de noviembre hasta el lunes 7 de diciembre de 2026, de acuerdo con la fecha de asignación indicada por el estudiante y el plan de cuatro semanas del documento del proyecto. El seguimiento distingue el plan de trabajo de la evidencia comprobable: el historial de Git no permite afirmar que una tarea se completó en una semana si no existe evidencia de esa fecha.

| Semana | Periodo | Enfoque indicado en el documento | Avance y evidencia comprobable |
|---:|---|---|---|
| 1 | 9–15 de noviembre | Asignación y análisis del problema; E01–E04: configuración, contrato, clave y clase base. | La asignación el lunes 9 es un dato proporcionado por el estudiante. El documento establece los grupos y las pruebas 01–03 como objetivo de la semana. El historial de Git no contiene commits en este periodo, así que no se registra como terminado ningún grupo. |
| 2 | 16–22 de noviembre | E05–E08: subtipos, capacidades, viajeros, reservas y totales. | El primer commit disponible es del 17 de noviembre (`ca1b969`, “Subir proyecto inicial”). Es evidencia del inicio del repositorio, no de que E05–E08 estuvieran terminados. |
| 3 | 23–29 de noviembre | E09–E12: catálogo, tipos anidados, reglas funcionales, concurrencia, monitor y prototipo de UI. | No hay commits registrados durante este periodo. El avance específico de la semana no puede verificarse con el historial disponible y debe completarse con evidencia propia si hubo trabajo fuera de Git. |
| 4 | 30 de noviembre–6 de diciembre; entrega el lunes 7 | E13–E16 y UI final: persistencia, respaldo, servicio, reportes, pruebas y entregables. | El 2 de diciembre se registraron commits para E02–E08, E09–E11, E12–E16, además de la UI Tkinter y los datos de demostración. Al 5 de diciembre, `python -m pytest pruebas_modelo.py` pasa 13 de 14 pruebas; `test_14_servicio_y_reportes` falla al comparar el sello esperado de ingresos por tipo. Quedan pendientes corregir y volver a verificar esa prueba, y completar las evidencias de entrega para el 7 de diciembre. |

> Las fechas de los commits documentan cuándo se guardaron cambios en Git, no necesariamente cuándo se trabajó en ellos. No se deben completar semanas pasadas con actividades o interacciones de IA que no puedan confirmarse.

## 2. Registro de interacciones

| # | Fecha | Grupo | Herramienta | Qué se pidió | Qué se aceptó, rechazó o modificó | Evidencia de verificación |
|---:|---|---|---|---|---|---|
| 1 | 2026-12-05 | Documentación | Asistente de IA | Identificar el comando para ejecutar el programa. | Se aceptó usar `python -m agencia_tours.ui.tkinter_app` para la interfaz y `python -m agencia_tours.app datos.db` para generar los datos demo. | Se revisaron `README.md`, `pyproject.toml` y `agencia_tours/app/__main__.py`. |
| 2 | 2026-12-05 | Documentación | Asistente de IA | Explicar de qué trata el programa. | Se aceptó una descripción centrada en tours, viajeros, reservas, SQLite, reportes y monitor. | Se contrastó con `agencia_tours/modelo/`, `agencia_tours/servicio/` y `agencia_tours/ui/tkinter_app.py`. |
| 3 | 2026-12-05 | E01–E16 | Asistente de IA | Completar el README y la bitácora a partir del código existente. | Se aceptó la reorganización documental. Se conservaron como pendientes el enlace del video, las capturas y los datos personales, porque no fueron proporcionados. | Revisión de la estructura del proyecto y de las clases principales. |
| 4 | 2026-12-07 | UI y casos de uso | Asistente de IA | Agregar modificación y eliminación de tours y viajeros desde la interfaz. | Se implementaron acciones en la UI, controlador, servicio y repositorios. Se valida antes de persistir y se rechaza eliminar registros relacionados con reservas. | `pruebas_crud.py`: 3 pruebas pasan; Ruff y Mypy pasan. `pruebas_modelo.py` sigue en 13/14 por el sello de ingresos de `test_14`, fallo ya registrado antes de este cambio. |

> Agrega aquí cada interacción adicional que haya contribuido al código. No declares como propia una decisión que no puedas explicar.

## 3. Contraejemplos y errores detectados

No se deben inventar errores del asistente. Completa esta tabla con errores reales, incluyendo la propuesta original y la corrección aplicada.

| # | Grupo | Lo que propuso el asistente | Por qué era incorrecto | Cómo se detectó | Corrección aplicada |
|---:|---|---|---|---|---|
| 1 | Pendiente | Completar con un caso real. | — | — | — |
| 2 | Pendiente | Completar con un caso real. | — | — | — |
| 3 | Pendiente | Completar con un caso real. | — | — | — |

## 4. Deducciones propias

Estas reglas se contrastaron con el código actual y deben complementarse con los ejemplos concretos de la especificación y las pruebas selladas.

| Elemento | Hipótesis o regla | Evidencia revisada | Resultado |
|---|---|---|---|
| Tarifas | `precio_base × días × factor × (1 + recargo)` | Método `_calcular()` de `modelo/elemento.py`. | Confirmada en la implementación. |
| Factores | Cultural usa `1 + sitios/10`; Aventura `1 + dificultad/5`; Gastronómico `1 + degustaciones/12`. | Clases `Cultural`, `Aventura` y `Gastronomico`. | Confirmada en el código; verificar contra ejemplos de la especificación. |
| Recargos | Transporte agrega 10 % y guía 6 %. | Constantes `RECARGO` de las capacidades. | Confirmada; gastronómico resuelve la colisión mediante transporte y la cadena cooperativa. |
| Descuentos | Básico 0 %, Plata 5 % y Oro 10 %. | Métodos `descuento()` de los niveles. | Confirmada en el modelo. |
| Transiciones | ABIERTA → EN_CURSO o CANCELADA; EN_CURSO → CERRADA o CANCELADA. | `Reserva.TRANSICIONES`. | Confirmada; una reserva en curso debe tener al menos una línea. |
| Monitor | Una reserva abierta sin líneas se cancela después de un día; una reserva en curso alerta después de cinco días. | `ServicioTours.revisar()` y `PLAZO = 5`. | Confirmada en la implementación; ejecutar pruebas con reloj controlado. |

## 5. Verificaciones realizadas

- Se revisaron los módulos de dominio, servicio, persistencia, aplicación e interfaz.
- Se identificó que la interfaz Tkinter delega las operaciones al controlador y al servicio.
- La ejecución general de `pytest` quedó pendiente de limpieza del entorno: Pytest intentó recolectar carpetas temporales protegidas (`_pytest_tmp` y `pytest-cache-files-*`) y terminó con `PermissionError` de Windows.
- El 5 de diciembre se ejecutó `python -m pytest pruebas_modelo.py`: 13 pruebas pasaron y `test_14_servicio_y_reportes` falló porque el sello calculado para los ingresos de tours culturales no coincide con el esperado. La corrección y una nueva ejecución quedan pendientes.
- El 7 de diciembre se ejecutó `python -m pytest -q pruebas_crud.py`: las 3 pruebas de modificación, eliminación y restricciones de integridad pasan. `python -m ruff check .` y `python -m mypy .` también pasan. Al repetir `python -m pytest -q pruebas_modelo.py`, persiste el mismo fallo preexistente de sello en `test_14`.

## 6. Declaración

Declaro que puedo explicar y modificar, sin asistencia, cada línea del repositorio y que las interacciones de IA usadas en el proyecto están registradas en esta bitácora.

Nombre: ______________________________

Número de control: ____________________

Fecha: _______________________________
