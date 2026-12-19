import sqlite3

def agregar_cliente(nombre, telefono):
    conexion = sqlite3.connect("nutriologo.db")
    cursor = conexion.cursor()

    cursor.execute("""
    INSERT INTO clientes (nombre, telefono) VALUES (?,?)
    """, (nombre, telefono))

    conexion.commit()
    conexion.close()

def obtener_clientes():
    conexion = sqlite3.connect("nutriologo.db")
    cursor = conexion.cursor()

    cursor.execute("SELECT id, nombre, telefono FROM clientes")
    filas = cursor.fetchall()

    conexion.close()
    return filas
    
def crear_tablas():
    conexion = sqlite3.connect("nutriologo.db")
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS citas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER NOT NULL,
            fecha DATE NOT NULL,
            peso REAL,
            altura REAL,
            imc REAL,
            notas TEXT,

            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
        )
    """)

    conexion.commit()
    conexion.close()

def calcular_imc(peso, altura):
    return peso / altura ** 2

def agregar_cita(cliente_id, fecha, peso, altura, notas):

    if peso is None or altura is None:
        imc = None
    else:
        imc = calcular_imc(peso, altura)

    conexion = sqlite3.connect("nutriologo.db")
    cursor = conexion.cursor()

    cursor.execute("""
        INSERT INTO citas (cliente_id, fecha, peso, altura, imc, notas)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (cliente_id, fecha, peso, altura, imc, notas))

    conexion.commit()
    conexion.close()

def obtener_citas():
    conexion = sqlite3.connect("nutriologo.db")
    cursor = conexion.cursor()
    
    cursor.execute("""SELECT nombre, fecha, peso, altura, imc, notas 
    FROM citas
    JOIN clientes ON citas.cliente_id = clientes.id
    """)

    filas = cursor.fetchall()
    
    conexion.close()
    return filas


crear_tablas()
print("Tablas creadas")