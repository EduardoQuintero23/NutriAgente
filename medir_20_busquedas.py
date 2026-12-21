# medir_20_busquedas.py
# NutriAgente - medicion de 20 busquedas sobre clientes y citas
# Compatible con Windows y Python 3.9+
#
# Estructura esperada:
# clientes(id, nombre, telefono)
# citas(id, cliente_id, fecha, peso, altura, imc, notas)

from pathlib import Path
import sqlite3
import time
import json
import math
import sys
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "nutriologo.db"
EVIDENCIAS_DIR = BASE_DIR / "evidencias"
TXT_PATH = EVIDENCIAS_DIR / "busquedas_20.txt"
JSON_PATH = EVIDENCIAS_DIR / "rendimiento.json"

LIMITE_MS = 5000.0
TOTAL_BUSQUEDAS = 20


def percentil_95(valores):
    """Calcula el percentil 95 usando interpolacion lineal."""
    ordenados = sorted(valores)
    if not ordenados:
        return 0.0
    posicion = (len(ordenados) - 1) * 0.95
    inferior = math.floor(posicion)
    superior = math.ceil(posicion)
    if inferior == superior:
        return ordenados[inferior]
    fraccion = posicion - inferior
    return ordenados[inferior] * (1 - fraccion) + ordenados[superior] * fraccion


def main():
    if not DB_PATH.exists():
        print(f"ERROR: No se encontro la base de datos: {DB_PATH}")
        print("Coloca este script en la misma carpeta que nutriologo.db.")
        sys.exit(1)

    EVIDENCIAS_DIR.mkdir(exist_ok=True)

    try:
        # Modo de solo lectura: no modifica la base de datos.
        conexion = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)
        conexion.row_factory = sqlite3.Row
    except sqlite3.Error as error:
        print(f"ERROR al abrir la base de datos: {error}")
        sys.exit(1)

    try:
        tablas = {
            fila["name"]
            for fila in conexion.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }

        if not {"clientes", "citas"}.issubset(tablas):
            print("ERROR: No se encontraron las tablas 'clientes' y 'citas'.")
            print("Tablas detectadas:", ", ".join(sorted(tablas)) or "(ninguna)")
            sys.exit(1)

        columnas_clientes = {
            fila["name"] for fila in conexion.execute("PRAGMA table_info(clientes)")
        }
        columnas_citas = {
            fila["name"] for fila in conexion.execute("PRAGMA table_info(citas)")
        }

        requeridas_clientes = {"id", "nombre", "telefono"}
        requeridas_citas = {"id", "cliente_id", "fecha", "peso", "altura", "imc", "notas"}

        if not requeridas_clientes.issubset(columnas_clientes):
            faltan = requeridas_clientes - columnas_clientes
            print("ERROR: Faltan columnas en clientes:", ", ".join(sorted(faltan)))
            sys.exit(1)

        if not requeridas_citas.issubset(columnas_citas):
            faltan = requeridas_citas - columnas_citas
            print("ERROR: Faltan columnas en citas:", ", ".join(sorted(faltan)))
            sys.exit(1)

        clientes = conexion.execute(
            "SELECT id, nombre FROM clientes ORDER BY id LIMIT 3"
        ).fetchall()

        if len(clientes) < 1:
            print("ERROR: La tabla clientes no contiene registros.")
            sys.exit(1)

        # Consulta preparada: obtiene el cliente y sus citas asociadas.
        consulta = """
            SELECT
                clientes.id,
                clientes.nombre,
                clientes.telefono,
                citas.id AS cita_id,
                citas.fecha,
                citas.peso,
                citas.altura,
                citas.imc,
                citas.notas
            FROM clientes
            LEFT JOIN citas ON citas.cliente_id = clientes.id
            WHERE clientes.id = ?
            ORDER BY citas.fecha DESC, citas.id DESC
        """

        # Una ejecución inicial de calentamiento no se contabiliza.
        conexion.execute(consulta, (clientes[0]["id"],)).fetchall()

        tiempos = []
        registros = []

        for numero in range(1, TOTAL_BUSQUEDAS + 1):
            cliente = clientes[(numero - 1) % len(clientes)]
            inicio = time.perf_counter_ns()
            filas = conexion.execute(consulta, (cliente["id"],)).fetchall()
            fin = time.perf_counter_ns()

            tiempo_ms = (fin - inicio) / 1_000_000
            tiempos.append(tiempo_ms)

            citas_encontradas = sum(1 for fila in filas if fila["cita_id"] is not None)
            registros.append({
                "numero": numero,
                "cliente_id": cliente["id"],
                "tiempo_ms": round(tiempo_ms, 6),
                "citas_encontradas": citas_encontradas,
                "filas_devuelta": len(filas)
            })

        promedio = sum(tiempos) / len(tiempos)
        maximo = max(tiempos)
        minimo = min(tiempos)
        p95 = percentil_95(tiempos)
        aprobadas = sum(1 for tiempo in tiempos if tiempo <= LIMITE_MS)
        cumplimiento = (aprobadas / TOTAL_BUSQUEDAS) * 100

        fecha_generacion = datetime.now().astimezone().isoformat(timespec="seconds")

        lineas = [
            "NUTRIAGENTE - MEDICION DE 20 BUSQUEDAS",
            "=" * 48,
            f"Fecha de medicion: {fecha_generacion}",
            f"Base de datos: {DB_PATH.name}",
            "Tablas consultadas: clientes y citas",
            f"Clientes de prueba utilizados: {len(clientes)}",
            "Tipo de medicion: consulta SQLite con relacion clientes-citas",
            "Modo de acceso: solo lectura",
            f"Limite de aceptacion: {LIMITE_MS:.3f} ms",
            "",
            "RESULTADOS INDIVIDUALES",
            "-" * 48,
        ]

        for registro in registros:
            lineas.append(
                f"Busqueda {registro['numero']:02d} | "
                f"Cliente ID {registro['cliente_id']} | "
                f"{registro['tiempo_ms']:.6f} ms | "
                f"Citas encontradas: {registro['citas_encontradas']}"
            )

        lineas.extend([
            "",
            "RESUMEN",
            "-" * 48,
            f"Total de busquedas: {TOTAL_BUSQUEDAS}",
            f"Tiempo promedio: {promedio:.6f} ms",
            f"Tiempo minimo: {minimo:.6f} ms",
            f"Tiempo maximo: {maximo:.6f} ms",
            f"Percentil 95 (P95): {p95:.6f} ms",
            f"Busquedas dentro del limite: {aprobadas}/{TOTAL_BUSQUEDAS}",
            f"Tasa de cumplimiento: {cumplimiento:.2f} %",
            "",
            "NOTA: Los tiempos corresponden a la ejecucion de la consulta SQL",
            "en este equipo. No representan el tiempo de respuesta visual de la interfaz.",
        ])

        TXT_PATH.write_text("\n".join(lineas) + "\n", encoding="utf-8")

        resultado_json = {
            "sistema": "NutriAgente",
            "fecha_medicion": fecha_generacion,
            "base_datos": DB_PATH.name,
            "tablas": ["clientes", "citas"],
            "clientes_de_prueba_utilizados": len(clientes),
            "total_busquedas": TOTAL_BUSQUEDAS,
            "limite_aceptacion_ms": LIMITE_MS,
            "tiempo_promedio_ms": round(promedio, 6),
            "tiempo_minimo_ms": round(minimo, 6),
            "tiempo_maximo_ms": round(maximo, 6),
            "percentil_95_ms": round(p95, 6),
            "busquedas_dentro_del_limite": aprobadas,
            "tasa_cumplimiento_porcentaje": round(cumplimiento, 2),
            "tipo_medicion": "consulta SQL SQLite con LEFT JOIN entre clientes y citas",
            "nota": "Mide la consulta SQL, no el tiempo de respuesta visual de la interfaz.",
            "resultados": registros
        }

        JSON_PATH.write_text(
            json.dumps(resultado_json, ensure_ascii=False, indent=4),
            encoding="utf-8"
        )

        print("\nMedicion terminada correctamente.")
        print(f"Clientes utilizados: {len(clientes)}")
        print(f"Busquedas realizadas: {TOTAL_BUSQUEDAS}")
        print(f"Promedio: {promedio:.6f} ms")
        print(f"Percentil 95: {p95:.6f} ms")
        print(f"Maximo: {maximo:.6f} ms")
        print(f"Cumplimiento: {aprobadas}/{TOTAL_BUSQUEDAS} ({cumplimiento:.2f} %)")
        print(f"\nArchivos generados:\n- {TXT_PATH}\n- {JSON_PATH}")

    except sqlite3.Error as error:
        print(f"ERROR durante la medicion: {error}")
        sys.exit(1)
    finally:
        conexion.close()


if __name__ == "__main__":
    main()
