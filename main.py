import sqlite3
import tkinter as tk
from pathlib import Path
from tkinter import messagebox
from tkinter import ttk


# ============================================================
# BASE DE DATOS
# ============================================================

RUTA_DB = Path(__file__).parent / "inventario.db"

conexion = sqlite3.connect(RUTA_DB)
cursor = conexion.cursor()

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        precio REAL NOT NULL,
        cantidad INTEGER NOT NULL
    )
    """
)

conexion.commit()


# ============================================================
# CONFIGURACIÓN DE LA VENTANA
# ============================================================

ventana = tk.Tk()
ventana.title("Sistema profesional de inventario")
ventana.geometry("900x720")
ventana.minsize(800, 650)
ventana.configure(bg="#f3f4f6")


# ============================================================
# COLORES
# ============================================================

COLOR_FONDO = "#f3f4f6"
COLOR_PRINCIPAL = "#4f46e5"
COLOR_PRINCIPAL_OSCURO = "#3730a3"
COLOR_VERDE = "#16a34a"
COLOR_ROJO = "#dc2626"
COLOR_GRIS = "#64748b"
COLOR_BLANCO = "#ffffff"
COLOR_TEXTO = "#111827"


# ============================================================
# VARIABLES DEL RESUMEN
# ============================================================

texto_productos = tk.StringVar(value="Productos registrados: 0")
texto_unidades = tk.StringVar(value="Unidades disponibles: 0")
texto_valor_total = tk.StringVar(value="Valor total: $0.00")
texto_estado = tk.StringVar(value="Sistema listo")


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def limpiar_campos():
    entrada_nombre.delete(0, tk.END)
    entrada_precio.delete(0, tk.END)
    entrada_cantidad.delete(0, tk.END)

    tabla.selection_remove(tabla.selection())
    entrada_nombre.focus()

    texto_estado.set("Campos limpiados")


def limpiar_busqueda():
    entrada_busqueda.delete(0, tk.END)
    cargar_productos()
    entrada_busqueda.focus()


def validar_datos_producto():
    nombre = entrada_nombre.get().strip()
    precio_texto = entrada_precio.get().strip()
    cantidad_texto = entrada_cantidad.get().strip()

    if nombre == "" or precio_texto == "" or cantidad_texto == "":
        messagebox.showwarning(
            "Campos incompletos",
            "Debes llenar el nombre, el precio y la cantidad."
        )
        return None

    try:
        precio = float(precio_texto)
    except ValueError:
        messagebox.showerror(
            "Precio incorrecto",
            "El precio debe ser un número válido."
        )
        entrada_precio.focus()
        return None

    try:
        cantidad = int(cantidad_texto)
    except ValueError:
        messagebox.showerror(
            "Cantidad incorrecta",
            "La cantidad debe ser un número entero."
        )
        entrada_cantidad.focus()
        return None

    if precio < 0:
        messagebox.showerror(
            "Precio incorrecto",
            "El precio no puede ser negativo."
        )
        entrada_precio.focus()
        return None

    if cantidad < 0:
        messagebox.showerror(
            "Cantidad incorrecta",
            "La cantidad no puede ser negativa."
        )
        entrada_cantidad.focus()
        return None

    return nombre, precio, cantidad


def obtener_producto_seleccionado():
    seleccion = tabla.selection()

    if not seleccion:
        messagebox.showwarning(
            "Producto no seleccionado",
            "Selecciona un producto de la tabla."
        )
        return None

    fila_seleccionada = seleccion[0]
    datos_producto = tabla.item(fila_seleccionada, "values")

    if not datos_producto:
        return None

    return datos_producto


def actualizar_resumen():
    cursor.execute(
        """
        SELECT
            COUNT(*),
            COALESCE(SUM(cantidad), 0),
            COALESCE(SUM(precio * cantidad), 0)
        FROM productos
        """
    )

    total_productos, total_unidades, valor_total = cursor.fetchone()

    texto_productos.set(
        f"Productos registrados: {total_productos}"
    )

    texto_unidades.set(
        f"Unidades disponibles: {total_unidades}"
    )

    texto_valor_total.set(
        f"Valor total: ${valor_total:,.2f}"
    )


def insertar_productos_en_tabla(productos):
    for fila in tabla.get_children():
        tabla.delete(fila)

    for producto in productos:
        producto_id, nombre, precio, cantidad = producto

        tabla.insert(
            "",
            tk.END,
            values=(
                producto_id,
                nombre,
                f"{precio:.2f}",
                cantidad,
                f"${precio * cantidad:,.2f}"
            )
        )


# ============================================================
# FUNCIONES PRINCIPALES
# ============================================================

def cargar_productos():
    cursor.execute(
        """
        SELECT id, nombre, precio, cantidad
        FROM productos
        ORDER BY id DESC
        """
    )

    productos = cursor.fetchall()

    insertar_productos_en_tabla(productos)
    actualizar_resumen()

    texto_estado.set(
        f"Mostrando {len(productos)} producto(s)"
    )


def buscar_producto(event=None):
    texto_busqueda = entrada_busqueda.get().strip()

    if texto_busqueda == "":
        cargar_productos()
        return

    cursor.execute(
        """
        SELECT id, nombre, precio, cantidad
        FROM productos
        WHERE nombre LIKE ?
        ORDER BY nombre
        """,
        (f"%{texto_busqueda}%",)
    )

    productos = cursor.fetchall()

    insertar_productos_en_tabla(productos)

    if productos:
        texto_estado.set(
            f"Se encontraron {len(productos)} resultado(s)"
        )
    else:
        texto_estado.set("No se encontraron productos")

        messagebox.showinfo(
            "Sin resultados",
            "No se encontró ningún producto con ese nombre."
        )


def guardar_producto():
    datos = validar_datos_producto()

    if datos is None:
        return

    nombre, precio, cantidad = datos

    cursor.execute(
        """
        INSERT INTO productos (nombre, precio, cantidad)
        VALUES (?, ?, ?)
        """,
        (nombre, precio, cantidad)
    )

    conexion.commit()

    cargar_productos()
    limpiar_campos()

    texto_estado.set(
        f"Producto guardado: {nombre}"
    )

    messagebox.showinfo(
        "Producto guardado",
        "El producto se guardó correctamente."
    )


def seleccionar_producto(event=None):
    seleccion = tabla.selection()

    if not seleccion:
        return

    fila_seleccionada = seleccion[0]
    datos_producto = tabla.item(
        fila_seleccionada,
        "values"
    )

    entrada_nombre.delete(0, tk.END)
    entrada_precio.delete(0, tk.END)
    entrada_cantidad.delete(0, tk.END)

    entrada_nombre.insert(0, datos_producto[1])
    entrada_precio.insert(0, datos_producto[2])
    entrada_cantidad.insert(0, datos_producto[3])

    texto_estado.set(
        f"Producto seleccionado: {datos_producto[1]}"
    )


def actualizar_producto():
    datos_producto = obtener_producto_seleccionado()

    if datos_producto is None:
        return

    datos_nuevos = validar_datos_producto()

    if datos_nuevos is None:
        return

    producto_id = datos_producto[0]
    nombre, precio, cantidad = datos_nuevos

    cursor.execute(
        """
        UPDATE productos
        SET nombre = ?, precio = ?, cantidad = ?
        WHERE id = ?
        """,
        (nombre, precio, cantidad, producto_id)
    )

    conexion.commit()

    cargar_productos()
    limpiar_campos()

    texto_estado.set(
        f"Producto actualizado: {nombre}"
    )

    messagebox.showinfo(
        "Producto actualizado",
        "El producto se actualizó correctamente."
    )


def eliminar_producto():
    datos_producto = obtener_producto_seleccionado()

    if datos_producto is None:
        return

    producto_id = datos_producto[0]
    nombre_producto = datos_producto[1]

    confirmar = messagebox.askyesno(
        "Confirmar eliminación",
        f"¿Seguro que quieres eliminar el producto "
        f"«{nombre_producto}»?"
    )

    if not confirmar:
        texto_estado.set("Eliminación cancelada")
        return

    cursor.execute(
        """
        DELETE FROM productos
        WHERE id = ?
        """,
        (producto_id,)
    )

    conexion.commit()

    cargar_productos()
    limpiar_campos()

    texto_estado.set(
        f"Producto eliminado: {nombre_producto}"
    )

    messagebox.showinfo(
        "Producto eliminado",
        "El producto se eliminó correctamente."
    )


def cerrar_aplicacion():
    confirmar = messagebox.askyesno(
        "Cerrar aplicación",
        "¿Quieres cerrar el sistema de inventario?"
    )

    if confirmar:
        conexion.close()
        ventana.destroy()


# ============================================================
# ESTILOS
# ============================================================

estilo = ttk.Style()

try:
    estilo.theme_use("clam")
except tk.TclError:
    pass

estilo.configure(
    "Treeview",
    background=COLOR_BLANCO,
    foreground=COLOR_TEXTO,
    rowheight=30,
    fieldbackground=COLOR_BLANCO,
    font=("Segoe UI", 10)
)

estilo.configure(
    "Treeview.Heading",
    background=COLOR_PRINCIPAL,
    foreground=COLOR_BLANCO,
    font=("Segoe UI", 10, "bold"),
    padding=8
)

estilo.map(
    "Treeview",
    background=[
        ("selected", COLOR_PRINCIPAL)
    ],
    foreground=[
        ("selected", COLOR_BLANCO)
    ]
)


# ============================================================
# ENCABEZADO
# ============================================================

marco_encabezado = tk.Frame(
    ventana,
    bg=COLOR_PRINCIPAL,
    height=90
)

marco_encabezado.pack(
    fill="x"
)

marco_encabezado.pack_propagate(False)

titulo = tk.Label(
    marco_encabezado,
    text="Sistema de inventario",
    font=("Segoe UI", 24, "bold"),
    bg=COLOR_PRINCIPAL,
    fg=COLOR_BLANCO
)

titulo.pack(pady=(16, 0))

subtitulo = tk.Label(
    marco_encabezado,
    text="Administración de productos con Python, Tkinter y SQLite",
    font=("Segoe UI", 10),
    bg=COLOR_PRINCIPAL,
    fg="#e0e7ff"
)

subtitulo.pack()


# ============================================================
# CONTENEDOR PRINCIPAL
# ============================================================

contenedor = tk.Frame(
    ventana,
    bg=COLOR_FONDO
)

contenedor.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=15
)


# ============================================================
# RESUMEN DEL INVENTARIO
# ============================================================

marco_resumen = tk.Frame(
    contenedor,
    bg=COLOR_FONDO
)

marco_resumen.pack(
    fill="x",
    pady=(0, 15)
)

for columna in range(3):
    marco_resumen.grid_columnconfigure(
        columna,
        weight=1
    )


def crear_tarjeta_resumen(
    columna,
    variable_texto,
    color
):
    tarjeta = tk.Frame(
        marco_resumen,
        bg=COLOR_BLANCO,
        highlightbackground="#d1d5db",
        highlightthickness=1
    )

    tarjeta.grid(
        row=0,
        column=columna,
        padx=6,
        sticky="ew"
    )

    indicador = tk.Frame(
        tarjeta,
        bg=color,
        width=7
    )

    indicador.pack(
        side="left",
        fill="y"
    )

    etiqueta = tk.Label(
        tarjeta,
        textvariable=variable_texto,
        font=("Segoe UI", 11, "bold"),
        bg=COLOR_BLANCO,
        fg=COLOR_TEXTO,
        pady=18
    )

    etiqueta.pack()


crear_tarjeta_resumen(
    0,
    texto_productos,
    COLOR_PRINCIPAL
)

crear_tarjeta_resumen(
    1,
    texto_unidades,
    COLOR_VERDE
)

crear_tarjeta_resumen(
    2,
    texto_valor_total,
    "#ea580c"
)


# ============================================================
# FORMULARIO
# ============================================================

marco_formulario = tk.LabelFrame(
    contenedor,
    text=" Datos del producto ",
    font=("Segoe UI", 11, "bold"),
    bg=COLOR_BLANCO,
    fg=COLOR_TEXTO,
    padx=20,
    pady=12
)

marco_formulario.pack(
    fill="x",
    pady=(0, 12)
)

marco_formulario.grid_columnconfigure(
    1,
    weight=1
)


def crear_etiqueta_formulario(texto, fila):
    etiqueta = tk.Label(
        marco_formulario,
        text=texto,
        font=("Segoe UI", 10),
        bg=COLOR_BLANCO,
        fg=COLOR_TEXTO
    )

    etiqueta.grid(
        row=fila,
        column=0,
        padx=(0, 15),
        pady=6,
        sticky="w"
    )


crear_etiqueta_formulario(
    "Nombre del producto:",
    0
)

crear_etiqueta_formulario(
    "Precio:",
    1
)

crear_etiqueta_formulario(
    "Cantidad:",
    2
)


entrada_nombre = ttk.Entry(
    marco_formulario,
    font=("Segoe UI", 10)
)

entrada_nombre.grid(
    row=0,
    column=1,
    padx=5,
    pady=6,
    sticky="ew"
)


entrada_precio = ttk.Entry(
    marco_formulario,
    font=("Segoe UI", 10)
)

entrada_precio.grid(
    row=1,
    column=1,
    padx=5,
    pady=6,
    sticky="ew"
)


entrada_cantidad = ttk.Entry(
    marco_formulario,
    font=("Segoe UI", 10)
)

entrada_cantidad.grid(
    row=2,
    column=1,
    padx=5,
    pady=6,
    sticky="ew"
)


# ============================================================
# BOTONES DEL FORMULARIO
# ============================================================

marco_botones = tk.Frame(
    marco_formulario,
    bg=COLOR_BLANCO
)

marco_botones.grid(
    row=0,
    column=2,
    rowspan=3,
    padx=(20, 0)
)


def crear_boton(
    texto,
    comando,
    color
):
    return tk.Button(
        marco_botones,
        text=texto,
        command=comando,
        width=18,
        bg=color,
        fg=COLOR_BLANCO,
        activebackground=color,
        activeforeground=COLOR_BLANCO,
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        cursor="hand2",
        pady=6
    )


boton_guardar = crear_boton(
    "Guardar producto",
    guardar_producto,
    COLOR_VERDE
)

boton_guardar.pack(
    pady=3
)


boton_actualizar = crear_boton(
    "Actualizar producto",
    actualizar_producto,
    COLOR_PRINCIPAL
)

boton_actualizar.pack(
    pady=3
)


boton_eliminar = crear_boton(
    "Eliminar producto",
    eliminar_producto,
    COLOR_ROJO
)

boton_eliminar.pack(
    pady=3
)


boton_limpiar = crear_boton(
    "Limpiar campos",
    limpiar_campos,
    COLOR_GRIS
)

boton_limpiar.pack(
    pady=3
)


# ============================================================
# BÚSQUEDA
# ============================================================

marco_busqueda = tk.LabelFrame(
    contenedor,
    text=" Buscar productos ",
    font=("Segoe UI", 11, "bold"),
    bg=COLOR_BLANCO,
    fg=COLOR_TEXTO,
    padx=15,
    pady=10
)

marco_busqueda.pack(
    fill="x",
    pady=(0, 12)
)

marco_busqueda.grid_columnconfigure(
    1,
    weight=1
)

etiqueta_busqueda = tk.Label(
    marco_busqueda,
    text="Nombre:",
    font=("Segoe UI", 10),
    bg=COLOR_BLANCO,
    fg=COLOR_TEXTO
)

etiqueta_busqueda.grid(
    row=0,
    column=0,
    padx=(0, 10)
)


entrada_busqueda = ttk.Entry(
    marco_busqueda,
    font=("Segoe UI", 10)
)

entrada_busqueda.grid(
    row=0,
    column=1,
    padx=5,
    sticky="ew"
)


boton_buscar = tk.Button(
    marco_busqueda,
    text="Buscar",
    command=buscar_producto,
    bg=COLOR_PRINCIPAL,
    fg=COLOR_BLANCO,
    activebackground=COLOR_PRINCIPAL_OSCURO,
    activeforeground=COLOR_BLANCO,
    font=("Segoe UI", 9, "bold"),
    relief="flat",
    cursor="hand2",
    width=12,
    pady=5
)

boton_buscar.grid(
    row=0,
    column=2,
    padx=5
)


boton_mostrar_todos = tk.Button(
    marco_busqueda,
    text="Mostrar todos",
    command=limpiar_busqueda,
    bg=COLOR_GRIS,
    fg=COLOR_BLANCO,
    activebackground=COLOR_GRIS,
    activeforeground=COLOR_BLANCO,
    font=("Segoe UI", 9, "bold"),
    relief="flat",
    cursor="hand2",
    width=12,
    pady=5
)

boton_mostrar_todos.grid(
    row=0,
    column=3,
    padx=5
)


# ============================================================
# TABLA
# ============================================================

marco_tabla = tk.Frame(
    contenedor,
    bg=COLOR_BLANCO
)

marco_tabla.pack(
    fill="both",
    expand=True
)


barra_vertical = ttk.Scrollbar(
    marco_tabla,
    orient="vertical"
)


tabla = ttk.Treeview(
    marco_tabla,
    columns=(
        "id",
        "nombre",
        "precio",
        "cantidad",
        "subtotal"
    ),
    show="headings",
    height=10,
    yscrollcommand=barra_vertical.set
)

barra_vertical.config(
    command=tabla.yview
)

barra_vertical.pack(
    side="right",
    fill="y"
)

tabla.pack(
    fill="both",
    expand=True
)


tabla.heading(
    "id",
    text="ID"
)

tabla.heading(
    "nombre",
    text="Nombre"
)

tabla.heading(
    "precio",
    text="Precio"
)

tabla.heading(
    "cantidad",
    text="Cantidad"
)

tabla.heading(
    "subtotal",
    text="Valor en inventario"
)


tabla.column(
    "id",
    width=60,
    anchor="center",
    stretch=False
)

tabla.column(
    "nombre",
    width=260,
    anchor="w"
)

tabla.column(
    "precio",
    width=110,
    anchor="center"
)

tabla.column(
    "cantidad",
    width=100,
    anchor="center"
)

tabla.column(
    "subtotal",
    width=150,
    anchor="center"
)


# ============================================================
# BARRA DE ESTADO
# ============================================================

barra_estado = tk.Label(
    ventana,
    textvariable=texto_estado,
    bg="#e5e7eb",
    fg=COLOR_GRIS,
    font=("Segoe UI", 9),
    anchor="w",
    padx=15,
    pady=6
)

barra_estado.pack(
    fill="x",
    side="bottom"
)


# ============================================================
# EVENTOS
# ============================================================

tabla.bind(
    "<<TreeviewSelect>>",
    seleccionar_producto
)

entrada_busqueda.bind(
    "<Return>",
    buscar_producto
)

ventana.protocol(
    "WM_DELETE_WINDOW",
    cerrar_aplicacion
)


# ============================================================
# INICIO
# ============================================================

cargar_productos()
entrada_nombre.focus()

ventana.mainloop()