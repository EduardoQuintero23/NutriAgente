import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import date

import db

ventana = tk.Tk()
ventana.title("NutriAgente")
ventana.geometry("700x450")

notebook = ttk.Notebook(ventana)
notebook.pack(fill="both", expand=True)

tab_clientes = ttk.Frame(notebook)
tab_citas = ttk.Frame(notebook)
tab_resumen = ttk.Frame(notebook)

notebook.add(tab_clientes, text="Clientes")
notebook.add(tab_citas, text="Citas")
notebook.add(tab_resumen, text="Resumen")

ttk.Label(tab_clientes, text="Nombre:").grid(row=0, column=0, padx=10, pady=10, sticky="e")
entrada_nombre = ttk.Entry(tab_clientes)
entrada_nombre.grid(row=0, column=1, padx=10, pady=10)
ttk.Label(tab_clientes, text="Teléfono:").grid(row=1, column=0, padx=10, pady=10, sticky="e")
entrada_telefono = ttk.Entry(tab_clientes)
entrada_telefono.grid(row=1, column=1, padx=10, pady=10)


tabla_clientes = ttk.Treeview(tab_clientes, columns=("id", "nombre", "telefono"), show="headings", height=10)
tabla_clientes.heading("id", text="ID")
tabla_clientes.heading("nombre", text="Nombre")
tabla_clientes.heading("telefono", text="Teléfono")
tabla_clientes.column("id", width=50)
tabla_clientes.grid(row=3, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")
tab_clientes.rowconfigure(3, weight=1)
tab_clientes.columnconfigure(1, weight=1)

def cargar_clientes():
    for fila in tabla_clientes.get_children():
        tabla_clientes.delete(fila)

    for cliente in db.obtener_clientes():
        tabla_clientes.insert("", "end", values=cliente)
cargar_clientes()


def guardar_cliente():
    nombre = entrada_nombre.get().strip()
    telefono = entrada_telefono.get().strip()

    if nombre == "":
        messagebox.showwarning("Falta el nombre", "Escribe el nombre del cliente")
        return

    db.agregar_cliente(nombre, telefono)
    entrada_nombre.delete(0, "end")
    entrada_telefono.delete(0, "end")
    cargar_clientes()
    actualizar_combo()

ttk.Button(tab_clientes, text="Agregar", command=guardar_cliente).grid(row=2, column=0, columnspan=2, pady=10)


ttk.Label(tab_citas, text="Cliente:").grid(row=0, column=0, padx=10, pady=5, sticky="e")
combo_cliente = ttk.Combobox(tab_citas, state="readonly", width=30)
combo_cliente.grid(row=0, column=1, padx=10, pady=5, sticky="w")
ttk.Label(tab_citas, text="Notas:").grid(row=4, column=0, padx=10, pady=5, sticky="ne")
texto_notas = tk.Text(tab_citas, height=4, width=30)
texto_notas.grid(row=4, column=1, padx=10, pady=5, sticky="w")
ttk.Label(tab_citas, text="Fecha:").grid(row=1, column=0, padx=10, pady=5, sticky="e")
entrada_fecha = DateEntry(tab_citas, date_pattern="yyyy-mm-dd", state="readonly", width=12)
entrada_fecha.grid(row=1, column=1, padx=10, pady=5, sticky="w")
ttk.Label(tab_citas, text="Peso (kg):").grid(row=2, column=0, padx=10, pady=5, sticky="e")
entrada_peso = ttk.Entry(tab_citas)
entrada_peso.grid(row=2, column=1, padx=10, pady=5, sticky="w")
ttk.Label(tab_citas, text="Altura (m):").grid(row=3, column=0, padx=10, pady=5, sticky="e")
entrada_altura = ttk.Entry(tab_citas)
entrada_altura.grid(row=3, column=1, padx=10, pady=5, sticky="w")


def actualizar_combo():
    opciones = []
    for cliente in db.obtener_clientes():
        opciones.append(f"{cliente[0]} - {cliente[1]}")
    combo_cliente["values"] = opciones
actualizar_combo()

def convertir_numero(texto):
    if texto =="":
        return None
    return float(texto.replace(",", "."))

def guardar_cita():

    fecha = entrada_fecha.get()
    seleccion = combo_cliente.get()
    if seleccion == "":
        messagebox.showwarning("Falta el cliente", "Elige un cliente")
        return

    cliente_id = int(seleccion.split(" - ")[0])

    try:
        peso = convertir_numero(entrada_peso.get().strip())
        altura = convertir_numero(entrada_altura.get().strip())
    except ValueError:
        messagebox.showwarning("Dato invalido", "Peso y altura deben ser números")
        return

    if peso is not None and peso <= 0:
        messagebox.showwarning("Dato inválido", "El peso debe ser mayor que cero")
        return

    if altura is not None and (altura <= 0 or altura > 3):
        messagebox.showwarning("Dato inválido", "Escribe la altura en metros, por ejemplo 1.70")
        return

    notas = texto_notas.get("1.0", "end").strip()

    db.agregar_cita(cliente_id, fecha, peso, altura, notas)

    messagebox.showinfo("Listo", "Cita guardada")
    entrada_fecha.set_date(date.today())
    entrada_peso.delete(0, "end")
    entrada_altura.delete(0, "end")
    texto_notas.delete("1.0", "end")
    cargar_resumen()

ttk.Button(tab_citas, text="Guardar cita", command=guardar_cita).grid(row=6, column=0, columnspan=2, pady=10)

tabla_resumen = ttk.Treeview(tab_resumen, columns=("cliente", "fecha", "peso", "altura", "imc", "notas"), show="headings")
tabla_resumen.heading("cliente", text="Cliente")
tabla_resumen.heading("fecha", text="Fecha")
tabla_resumen.heading("peso", text="Peso (kg)")
tabla_resumen.heading("altura", text="Altura (m)")
tabla_resumen.heading("imc", text="IMC")
tabla_resumen.heading("notas", text="Notas")
tabla_resumen.column("cliente", width=120)
tabla_resumen.column("fecha", width=90)
tabla_resumen.column("peso", width=80)
tabla_resumen.column("altura", width=80)
tabla_resumen.column("imc", width=60)
tabla_resumen.column("notas", width=200)
tabla_resumen.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
tab_resumen.rowconfigure(0, weight=1)
tab_resumen.columnconfigure(0, weight=1)

def texto(valor):
    if valor is None:
        return ""
    return valor

def cargar_resumen():
    for fila in tabla_resumen.get_children():
        tabla_resumen.delete(fila)

    for cita in db.obtener_citas():
        nombre, fecha, peso, altura, imc, notas = cita
        if imc is not None:
            imc = round(imc, 1)
        tabla_resumen.insert("", "end", values=(nombre, fecha, texto(peso), texto(altura), texto(imc), notas))
cargar_resumen()





ventana.mainloop()