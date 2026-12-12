import pandas as pd
from pathlib import Path
from edudata.conexion import conectar

BASE = Path(__file__).resolve().parent.parent

# 1. CARGAR DATASET DEPURADO

datos = pd.read_csv(BASE / "Datos" / "estudiantes.csv")

# 2. CONECTAR CON MARIADB

conexion = conectar()
cursor = conexion.cursor()

try:

    # 3. VERIFICAR QUE LAS TABLAS ESTEN VACIAS

    for tabla in (
        "estudiantes",
        "situacion_financiera",
        "rendimiento_academico"
    ):
        cursor.execute(f"SELECT COUNT(*) FROM {tabla}")

        if cursor.fetchone()[0] > 0:
            raise ValueError(
                f"La tabla {tabla} ya contiene registros."
            )

    # 4. IMPORTAR LOS REGISTROS

    for _, fila in datos.iterrows():

        id_estudiante = int(fila["id_estudiante"])

        # TABLA ESTUDIANTES

        cursor.execute("""
            INSERT INTO estudiantes (
                id_estudiante,
                edad,
                becario
            )
            VALUES (%s, %s, %s)
        """, (
            id_estudiante,
            int(fila["edad"]),
            int(fila["becario"])
        ))

        # TABLA SITUACION FINANCIERA

        cursor.execute("""
            INSERT INTO situacion_financiera (
                id_estudiante,
                pagos_al_dia,
                deudor
            )
            VALUES (%s, %s, %s)
        """, (
            id_estudiante,
            int(fila["pagos_al_dia"]),
            int(fila["deudor"])
        ))

        # TABLA RENDIMIENTO ACADEMICO

        cursor.execute("""
            INSERT INTO rendimiento_academico (
                id_estudiante,
                materias_matriculadas,
                materias_aprobadas,
                evaluaciones,
                promedio,
                resultado_academico
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            id_estudiante,
            int(fila["materias_matriculadas"]),
            int(fila["materias_aprobadas"]),
            int(fila["evaluaciones"]),
            float(fila["promedio"]),
            str(fila["resultado_academico"])
        ))

    # 5. GUARDAR LOS CAMBIOS

    conexion.commit()

    print("Migracion completada correctamente.")
    print(f"Estudiantes importados: {len(datos)}")

except Exception as error:

    conexion.rollback()
    print("Error durante la migracion:", error)

finally:

    cursor.close()
    conexion.close()

    print("Conexion cerrada.")