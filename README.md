# Agencia de tours

Miniproyecto de Tecnologías de Programación para gestionar una agencia de tours culturales, de aventura y gastronómicos.

## Descripción

La aplicación permite registrar, modificar y eliminar tours y viajeros, abrir reservas, agregar recorridos por número de días, calcular subtotales, descuentos y totales, cambiar el estado de las reservas y consultar reportes. No se pueden eliminar tours con líneas de reserva ni viajeros con reservas asociadas.

También cuenta con un monitor periódico que:

- cancela reservas abiertas sin líneas después de un día;
- genera una alerta única para reservas en curso con más de cinco días;
- publica eventos para que la interfaz los muestre.

## Funcionalidades principales

- Tours culturales (`CUL`), de aventura (`AVE`) y gastronómicos (`GAS`).
- Capacidades de transporte y guía mediante herencia múltiple.
- Viajeros con nivel `BASICO`, `PLATA` u `ORO`.
- Descuentos de 0 %, 5 % y 10 %, respectivamente.
- Reservas con estados `ABIERTA`, `EN_CURSO`, `CERRADA` y `CANCELADA`.
- Persistencia en SQLite mediante `datos.db`.
- Reportes de reservas por estado, ingresos por tipo, tours más utilizados y ticket promedio.
- Interfaz gráfica de escritorio con Tkinter.
- Gestión de tours y viajeros desde las pestañas correspondientes: selecciona una fila para modificar o eliminarla.

## Estructura del proyecto

| Carpeta o archivo | Responsabilidad |
|---|---|
| `agencia_tours/modelo/` | Entidades del dominio: tours, viajeros y reservas. |
| `agencia_tours/servicio/` | Fachada `ServicioTours`, monitor y casos de uso. |
| `agencia_tours/persistencia/` | Conexión SQLite y repositorios. |
| `agencia_tours/app/` | Controlador y datos de demostración. |
| `agencia_tours/ui/` | Interfaz gráfica Tkinter. |
| `pruebas_modelo.py` | Pruebas de aceptación del modelo. |
| `BITACORA_IA.md` | Registro del uso de asistentes y decisiones verificadas. |

## Instalación y ejecución

Se requiere Python 3.13 o una versión compatible con `pyproject.toml`.

En Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Para crear o actualizar los datos de demostración:

```powershell
python -m agencia_tours.app datos.db
```

Para iniciar la interfaz gráfica:

```powershell
python -m agencia_tours.ui.tkinter_app
```

Para ejecutar las pruebas:

```powershell
python -m pytest pruebas_modelo.py
```

Para revisar calidad estática:

```powershell
ruff check .
mypy
```

## Uso de la interfaz

1. En **Tours**, registra el tipo, nombre, precio por día y atributo del tour.
2. En **Viajeros**, registra nombre, correo y nivel.
3. En **Reservas**, abre una reserva usando la clave del viajero.
4. Agrega una o más líneas usando la clave del tour y el número de días.
5. Cambia el estado de la reserva siguiendo las transiciones válidas.
6. Consulta **Reportes** y el panel de eventos del monitor.

## Decisiones de diseño

- `Tour` es una clase abstracta para compartir validaciones y el cálculo general de tarifas.
- Las capacidades `ConTransporte` y `ConGuia` usan una cadena cooperativa de `super()` para acumular recargos.
- `Gastronomico` resuelve explícitamente la colisión de `recargo()` y conserva ambos recargos.
- `Nivel` implementa una instancia única por subclase para `BASICO`, `PLATA` y `ORO`.
- `Reserva.Linea` es una clase anidada porque representa una parte que pertenece a una reserva.
- La interfaz usa el controlador y la fachada; no accede directamente a SQL ni contiene reglas de negocio.
- El reloj del servicio se puede inyectar para hacer deterministas las pruebas del monitor.

## Persistencia y seguridad de datos

La información se guarda en SQLite. La ruta de la base de datos se recibe al iniciar el módulo de consola y la interfaz usa `datos.db` por defecto. Las claves se validan y se registran para evitar identidades duplicadas.

## Evidencias pendientes de entrega

- Video de demostración de máximo cinco minutos: **pendiente de agregar enlace**.
- Capturas de los cuatro estados de reserva y de una alerta del monitor: **pendientes de agregar**.
- Nombre, número de control y fecha de la declaración: completar en `BITACORA_IA.md`.

## Licencia académica

Proyecto académico individual para el TecNM, Instituto Tecnológico de Orizaba.
