"""Interfaz Tkinter de Agencia de tours.

La interfaz sólo conoce el puerto de aplicación ``agencia_tours.app.controlador``;
no contiene SQL ni reglas de negocio.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from ..app.controlador import Controlador, ServicioTours, poblar_demo, reloj_demo


class Aplicacion:
    """Ventana principal de escritorio para demostrar todos los casos de uso."""

    def __init__(self, ruta_bd: str = "datos.db") -> None:
        self.raiz = tk.Tk()
        self.raiz.title("Agencia de tours")
        self.raiz.geometry("1100x700")
        self.raiz.minsize(900, 560)

        self.servicio = ServicioTours(ruta_bd, reloj=reloj_demo)
        self.servicio.__enter__()
        poblar_demo(self.servicio)
        self.controlador = Controlador(self.servicio)
        self.servicio.iniciar_monitor(periodo=1.0)
        self._columnas: dict[ttk.Treeview, tuple[str, ...]] = {}

        self._construir_estilos()
        self._construir_interfaz()
        self.raiz.protocol("WM_DELETE_WINDOW", self.cerrar)
        self.actualizar()

    def _construir_estilos(self) -> None:
        estilo = ttk.Style(self.raiz)
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass
        estilo.configure("Titulo.TLabel", font=("Segoe UI", 18, "bold"))
        estilo.configure("Subtitulo.TLabel", font=("Segoe UI", 10))
        estilo.configure("Encabezado.TLabel", font=("Segoe UI", 11, "bold"))

    def _construir_interfaz(self) -> None:
        contenedor = ttk.Frame(self.raiz, padding=12)
        contenedor.pack(fill="both", expand=True)

        cabecera = ttk.Frame(contenedor)
        cabecera.pack(fill="x", pady=(0, 10))
        ttk.Label(cabecera, text="Agencia de tours", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(
            cabecera,
            text="Gestión de tours, viajeros, reservas y alertas del monitor",
            style="Subtitulo.TLabel",
        ).pack(anchor="w")

        self.pestanas = ttk.Notebook(contenedor)
        self.pestanas.pack(fill="both", expand=True)
        self._crear_pestana_tours()
        self._crear_pestana_viajeros()
        self._crear_pestana_reservas()
        self._crear_pestana_reportes()

        pie = ttk.Frame(contenedor)
        pie.pack(fill="x", pady=(10, 0))
        ttk.Label(pie, text="Eventos del monitor:").pack(side="left")
        self.eventos = tk.Listbox(pie, height=3)
        self.eventos.pack(side="left", fill="x", expand=True, padx=(8, 0))

    def _crear_pestana_tours(self) -> None:
        pestana = ttk.Frame(self.pestanas, padding=8)
        self.pestanas.add(pestana, text="Tours")
        formulario = ttk.LabelFrame(pestana, text="Registrar tour", padding=8)
        formulario.pack(fill="x", pady=(0, 8))
        self.tipo_tour = tk.StringVar(value="CUL")
        self.nombre_tour = tk.StringVar()
        self.precio_tour = tk.StringVar()
        self.atributo_tour = tk.StringVar(value="1")
        self._campo(formulario, "Tipo", self.tipo_tour, 0, opciones=("CUL", "AVE", "GAS"))
        self._campo(formulario, "Nombre", self.nombre_tour, 1)
        self._campo(formulario, "Precio por día", self.precio_tour, 2)
        self._campo(formulario, "Atributo", self.atributo_tour, 3)
        ttk.Button(formulario, text="Registrar", command=self.registrar_tour).grid(
            row=0, column=4, rowspan=2, padx=8
        )
        self.tours = self._tabla(pestana, ("clave", "tipo", "nombre", "precio", "atributo"))

    def _crear_pestana_viajeros(self) -> None:
        pestana = ttk.Frame(self.pestanas, padding=8)
        self.pestanas.add(pestana, text="Viajeros")
        formulario = ttk.LabelFrame(pestana, text="Registrar viajero", padding=8)
        formulario.pack(fill="x", pady=(0, 8))
        self.nombre_viajero = tk.StringVar()
        self.correo_viajero = tk.StringVar()
        self.nivel_viajero = tk.StringVar(value="BASICO")
        self._campo(formulario, "Nombre", self.nombre_viajero, 0)
        self._campo(formulario, "Correo", self.correo_viajero, 1)
        self._campo(formulario, "Nivel", self.nivel_viajero, 2, opciones=("BASICO", "PLATA", "ORO"))
        ttk.Button(formulario, text="Registrar", command=self.registrar_viajero).grid(
            row=0, column=3, rowspan=2, padx=8
        )
        self.viajeros = self._tabla(pestana, ("clave", "nombre", "correo", "nivel"))

    def _crear_pestana_reservas(self) -> None:
        pestana = ttk.Frame(self.pestanas, padding=8)
        self.pestanas.add(pestana, text="Reservas")
        acciones = ttk.LabelFrame(pestana, text="Operaciones", padding=8)
        acciones.pack(fill="x", pady=(0, 8))
        self.viajero_reserva = tk.StringVar()
        self.reserva_seleccionada = tk.StringVar()
        self.tour_linea = tk.StringVar()
        self.dias_linea = tk.StringVar(value="1")
        self.estado_reserva = tk.StringVar(value="EN_CURSO")
        self._campo(acciones, "Clave viajero", self.viajero_reserva, 0)
        ttk.Button(acciones, text="Abrir reserva", command=self.abrir_reserva).grid(row=0, column=2, padx=5)
        self._campo(acciones, "Clave reserva", self.reserva_seleccionada, 1)
        self._campo(acciones, "Clave tour", self.tour_linea, 2)
        self._campo(acciones, "Días", self.dias_linea, 3)
        ttk.Button(acciones, text="Agregar línea", command=self.agregar_linea).grid(row=1, column=4, padx=5)
        ttk.Label(acciones, text="Nuevo estado").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Combobox(
            acciones,
            textvariable=self.estado_reserva,
            values=("EN_CURSO", "CERRADA", "CANCELADA"),
            width=14,
            state="readonly",
        ).grid(row=2, column=1, sticky="w")
        ttk.Button(acciones, text="Cambiar estado", command=self.cambiar_estado).grid(row=2, column=2, padx=5)
        self.reservas = self._tabla(pestana, ("clave", "viajero", "fecha", "estado", "lineas", "total"))
        self.reservas.bind("<<TreeviewSelect>>", self.seleccionar_reserva)

    def _crear_pestana_reportes(self) -> None:
        pestana = ttk.Frame(self.pestanas, padding=8)
        self.pestanas.add(pestana, text="Reportes")
        ttk.Button(pestana, text="Actualizar reportes", command=self.refrescar).pack(anchor="w", pady=(0, 8))
        self.reporte = tk.Text(pestana, height=18, state="disabled", wrap="word")
        self.reporte.pack(fill="both", expand=True)

    def _campo(
        self,
        padre: tk.Misc,
        etiqueta: str,
        variable: tk.StringVar,
        columna: int,
        opciones: tuple[str, ...] | None = None,
    ) -> None:
        ttk.Label(padre, text=etiqueta).grid(row=0, column=columna, sticky="w", padx=(0, 4))
        if opciones is None:
            ttk.Entry(padre, textvariable=variable, width=18).grid(
                row=1, column=columna, sticky="w", padx=(0, 8)
            )
        else:
            ttk.Combobox(padre, textvariable=variable, values=opciones, width=15, state="readonly").grid(
                row=1, column=columna, sticky="w", padx=(0, 8)
            )

    def _tabla(self, padre: ttk.Frame, columnas: tuple[str, ...]) -> ttk.Treeview:
        marco = ttk.Frame(padre)
        marco.pack(fill="both", expand=True)
        tabla = ttk.Treeview(marco, columns=columnas, show="headings")
        self._columnas[tabla] = columnas
        for columna in columnas:
            tabla.heading(columna, text=columna.capitalize())
            tabla.column(columna, width=130, anchor="w")
        tabla.pack(side="left", fill="both", expand=True)
        ttk.Scrollbar(marco, orient="vertical", command=tabla.yview).pack(side="right", fill="y")
        tabla.configure(yscrollcommand=lambda first, last: None)
        return tabla

    def registrar_tour(self) -> None:
        try:
            self.controlador.alta_tour(
                self.tipo_tour.get(),
                self.nombre_tour.get(),
                float(self.precio_tour.get()),
                int(self.atributo_tour.get()),
            )
            self.refrescar()
        except (ValueError, TypeError) as error:
            messagebox.showerror("No se pudo registrar el tour", str(error))

    def registrar_viajero(self) -> None:
        try:
            self.controlador.alta_viajero(
                self.nombre_viajero.get(), self.correo_viajero.get(), self.nivel_viajero.get()
            )
            self.refrescar()
        except (ValueError, TypeError) as error:
            messagebox.showerror("No se pudo registrar el viajero", str(error))

    def abrir_reserva(self) -> None:
        try:
            clave = self.controlador.abrir(self.viajero_reserva.get())
            self.reserva_seleccionada.set(clave)
            self.refrescar()
        except ValueError as error:
            messagebox.showerror("No se pudo abrir la reserva", str(error))

    def agregar_linea(self) -> None:
        try:
            self.controlador.agregar(
                self.reserva_seleccionada.get(), self.tour_linea.get(), int(self.dias_linea.get())
            )
            self.refrescar()
        except (ValueError, TypeError) as error:
            messagebox.showerror("No se pudo agregar la línea", str(error))

    def cambiar_estado(self) -> None:
        try:
            self.controlador.cambiar(self.reserva_seleccionada.get(), self.estado_reserva.get())
            self.refrescar()
        except ValueError as error:
            messagebox.showerror("No se pudo cambiar el estado", str(error))

    def seleccionar_reserva(self, _evento: tk.Event[tk.Misc]) -> None:
        seleccion = self.reservas.selection()
        if seleccion:
            self.reserva_seleccionada.set(self.reservas.item(seleccion[0], "values")[0])

    def refrescar(self) -> None:
        self._llenar(self.tours, self.controlador.tours())
        self._llenar(self.viajeros, self.controlador.viajeros())
        self._llenar(self.reservas, self.controlador.reservas())
        self.reporte.configure(state="normal")
        self.reporte.delete("1.0", "end")
        for nombre, valor in self.controlador.reportes().items():
            self.reporte.insert("end", f"{nombre}: {valor}\n\n")
        self.reporte.configure(state="disabled")

    def _llenar(self, tabla: ttk.Treeview, filas: list[dict[str, str]]) -> None:
        columnas = self._columnas[tabla]
        tabla.delete(*tabla.get_children())
        for fila in filas:
            tabla.insert("", "end", values=tuple(fila.get(columna, "") for columna in columnas))

    def actualizar(self) -> None:
        for evento in self.controlador.pendientes():
            self.eventos.insert("end", evento)
        self.refrescar()
        self.raiz.after(1000, self.actualizar)

    def cerrar(self) -> None:
        self.servicio.__exit__(None, None, None)
        self.raiz.destroy()

    def ejecutar(self) -> None:
        self.raiz.mainloop()


def main() -> None:
    Aplicacion().ejecutar()


if __name__ == "__main__":
    main()
