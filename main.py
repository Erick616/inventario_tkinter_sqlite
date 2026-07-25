import sqlite3
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from pathlib import Path


ruta_db = Path(__file__).parent / "inventario.db"

conexion = sqlite3.connect(ruta_db)
cursor = conexion.cursor()


cursor.execute("""
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    precio REAL NOT NULL,
    cantidad INTEGER NOT NULL
)
""")

conexion.commit()


ventana = tk.Tk()
ventana.title("Sistema de inventario")
ventana.geometry("700x560")


titulo = tk.Label(
    ventana,
    text="Sistema de inventario",
    font=("Arial", 22, "bold")
)

titulo.pack(pady=20)


marco_formulario = tk.Frame(ventana)
marco_formulario.pack(pady=20)

marco_busqueda = tk.Frame(ventana)
marco_busqueda.pack(pady=5)

tk.Label(
    marco_busqueda,
    text="Buscar producto:"
).grid(
    row=0,
    column=0,
    padx=10
)

entrada_busqueda = tk.Entry(
    marco_busqueda,
    width=30
)

entrada_busqueda.grid(
    row=0,
    column=1,
    padx=10
)
boton_buscar = tk.Button(
    marco_busqueda,
    text="Buscar",
    width=12,
    command=lambda: buscar_producto()
)
boton_buscar.grid(
    row=0,
    column=2,
    padx=10
)
tk.Label(
    marco_formulario,
    text="Nombre del producto:"
).grid(
    row=0,
    column=0,
    padx=10,
    pady=8
)

entrada_nombre = tk.Entry(
    marco_formulario,
    width=30
)

entrada_nombre.grid(
    row=0,
    column=1,
    padx=10,
    pady=8
)


tk.Label(
    marco_formulario,
    text="Precio:"
).grid(
    row=1,
    column=0,
    padx=10,
    pady=8
)

entrada_precio = tk.Entry(
    marco_formulario,
    width=30
)

entrada_precio.grid(
    row=1,
    column=1,
    padx=10,
    pady=8
)


tk.Label(
    marco_formulario,
    text="Cantidad:"
).grid(
    row=2,
    column=0,
    padx=10,
    pady=8
)

entrada_cantidad = tk.Entry(
    marco_formulario,
    width=30
)

entrada_cantidad.grid(
    row=2,
    column=1,
    padx=10,
    pady=8
)


def cargar_productos():
    for fila in tabla.get_children():
        tabla.delete(fila)

    cursor.execute(
        "SELECT id, nombre, precio, cantidad FROM productos"
    )

    productos = cursor.fetchall()

    for producto in productos:
        tabla.insert(
            "",
            tk.END,
            values=producto
        )
def buscar_producto():
    texto_busqueda = entrada_busqueda.get().strip()
    if texto_busqueda == "":
        cargar_productos()
        return
    for fila in tabla.get_children():
        tabla.delete(fila)

    cursor.execute(
        """
        SELECT id, nombre, precio, cantidad
        FROM productos
        WHERE nombre LIKE ?
        """,
        (f"%{texto_busqueda}%",)
    )

    productos = cursor.fetchall()

    for producto in productos:
        tabla.insert(
            "",
            tk.END,
            values=producto
        )

def guardar_producto():
    nombre = entrada_nombre.get().strip()
    precio = entrada_precio.get().strip()
    cantidad = entrada_cantidad.get().strip()

    if nombre == "" or precio == "" or cantidad == "":
        messagebox.showwarning(
            "Campos incompletos",
            "Debes llenar todos los campos"
        )
        return
    try:
        precio = float(precio)
        cantidad = int(cantidad)
    except ValueError:
        messagebox.showerror(
            "Datos incorrectos",
            "El precio debe ser un número y la cantidad debe ser un número entero"
        )
        return
        
    cursor.execute(
        """
        INSERT INTO productos (nombre, precio, cantidad)
        VALUES (?, ?, ?)
        """,
        (nombre, precio, cantidad)
    )

    conexion.commit()
    cargar_productos()

    messagebox.showinfo(
        "Éxito",
        "Producto guardado correctamente"
    )

    entrada_nombre.delete(0, tk.END)
    entrada_precio.delete(0, tk.END)
    entrada_cantidad.delete(0, tk.END)

    entrada_nombre.focus()


def eliminar_producto():
    seleccion = tabla.selection()

    if not seleccion:
        messagebox.showwarning(
            "Producto no seleccionado",
            "Selecciona un producto de la tabla"
        )
        return

    producto_seleccionado = seleccion[0]

    datos_producto = tabla.item(
        producto_seleccionado,
        "values"
    )

    producto_id = datos_producto[0]

    confirmar = messagebox.askyesno(
        "Confirmar eliminación",
        "¿Seguro que quieres eliminar este producto?"
    )

    if not confirmar:
        return

    cursor.execute(
        "DELETE FROM productos WHERE id = ?",
        (producto_id,)
    )

    conexion.commit()
    cargar_productos()

    entrada_nombre.delete(0, tk.END)
    entrada_precio.delete(0, tk.END)
    entrada_cantidad.delete(0, tk.END)

    messagebox.showinfo(
        "Producto eliminado",
        "El producto se eliminó correctamente"
    )


def seleccionar_producto(event):
    seleccion = tabla.selection()

    if not seleccion:
        return

    producto_seleccionado = seleccion[0]

    datos_producto = tabla.item(
        producto_seleccionado,
        "values"
    )

    entrada_nombre.delete(0, tk.END)
    entrada_precio.delete(0, tk.END)
    entrada_cantidad.delete(0, tk.END)

    entrada_nombre.insert(0, datos_producto[1])
    entrada_precio.insert(0, datos_producto[2])
    entrada_cantidad.insert(0, datos_producto[3])


def actualizar_producto():
    seleccion = tabla.selection()

    if not seleccion:
        messagebox.showwarning(
            "Producto no seleccionado",
            "Selecciona un producto de la tabla"
        )
        return

    nombre = entrada_nombre.get().strip()
    precio = entrada_precio.get().strip()
    cantidad = entrada_cantidad.get().strip()

    if nombre == "" or precio == "" or cantidad == "":
        messagebox.showwarning(
            "Campos incompletos",
            "Debes llenar todos los campos"
        )
        return

    try:
        precio = float(precio)
        cantidad = int(cantidad)
    except ValueError:
        messagebox.showerror(
            "Datos incorrectos",
            "El precio debe ser un número y la cantidad debe ser un número entero"
        )
        return

    producto_seleccionado = seleccion[0]

    datos_producto = tabla.item(
        producto_seleccionado,
        "values"
    )

    producto_id = datos_producto[0]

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

    entrada_nombre.delete(0, tk.END)
    entrada_precio.delete(0, tk.END)
    entrada_cantidad.delete(0, tk.END)

    messagebox.showinfo(
    "Producto actualizado",
    "El producto se actualizó correctamente"
    )   

    

boton_guardar = tk.Button(
    ventana,
    text="Guardar producto",
    width=20,
    command=guardar_producto
)

boton_guardar.pack(pady=10)


boton_eliminar = tk.Button(
    ventana,
    text="Eliminar producto",
    width=20,
    command=eliminar_producto
)

boton_eliminar.pack(pady=5)


boton_actualizar = tk.Button(
    ventana,
    text="Actualizar producto",
    width=20,
    command=actualizar_producto
)

boton_actualizar.pack(pady=5)


tabla = ttk.Treeview(
    ventana,
    columns=("id", "nombre", "precio", "cantidad"),
    show="headings",
    height=8
)

tabla.heading("id", text="ID")
tabla.heading("nombre", text="Nombre")
tabla.heading("precio", text="Precio")
tabla.heading("cantidad", text="Cantidad")

tabla.column(
    "id",
    width=50,
    anchor="center"
)

tabla.column(
    "nombre",
    width=220
)

tabla.column(
    "precio",
    width=100,
    anchor="center"
)

tabla.column(
    "cantidad",
    width=100,
    anchor="center"
)

tabla.pack(pady=20)


tabla.bind(
    "<<TreeviewSelect>>",
    seleccionar_producto
)
def cerrar_aplicacion():
    conexion.close()
    ventana.destroy()
ventana.protocol(
    "WM_DELETE_WINDOW",
    cerrar_aplicacion
)
cargar_productos()

ventana.mainloop()