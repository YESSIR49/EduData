from .conexion import conectar


# 1. VALIDACION DE DATOS

def validar_estudiante(datos):

    if not 1 <= datos["edad"] <= 100:
        raise ValueError("La edad debe estar entre 1 y 100.")

    for campo in ["becario", "pagos_al_dia", "deudor"]:

        if datos[campo] not in (0, 1):
            raise ValueError(f"Valor incorrecto en {campo}.")

    if datos["materias_matriculadas"] < 0:
        raise ValueError("Las materias matriculadas no pueden ser negativas.")

    if not 0 <= datos["materias_aprobadas"] <= datos["materias_matriculadas"]:
        raise ValueError("Cantidad de materias aprobadas incorrecta.")

    if datos["evaluaciones"] < 0:
        raise ValueError("Las evaluaciones no pueden ser negativas.")

    if not 0 <= datos["promedio"] <= 20:
        raise ValueError("El promedio debe estar entre 0 y 20.")

    if datos["resultado_academico"] not in (
        "Graduado",
        "Abandono",
        "Matriculado"
    ):
        raise ValueError("Resultado academico incorrecto.")


# 2. REGISTRAR ESTUDIANTE (CREATE)

def registrar_estudiante(datos):

    validar_estudiante(datos)

    conexion = conectar()

    try:

        conexion.begin()

        with conexion.cursor() as cursor:

            # INFORMACION GENERAL

            cursor.execute("""
                INSERT INTO estudiantes (
                    edad,
                    becario
                )
                VALUES (%s, %s)
            """, (
                datos["edad"],
                datos["becario"]
            ))

            id_estudiante = cursor.lastrowid

            # INFORMACION FINANCIERA

            cursor.execute("""
                INSERT INTO situacion_financiera (
                    id_estudiante,
                    pagos_al_dia,
                    deudor
                )
                VALUES (%s, %s, %s)
            """, (
                id_estudiante,
                datos["pagos_al_dia"],
                datos["deudor"]
            ))

            # INFORMACION ACADEMICA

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
                datos["materias_matriculadas"],
                datos["materias_aprobadas"],
                datos["evaluaciones"],
                datos["promedio"],
                datos["resultado_academico"]
            ))

        conexion.commit()

        return id_estudiante

    except Exception:

        conexion.rollback()
        raise

    finally:

        conexion.close()

# 3. CONSULTAR ESTUDIANTE (READ)

def consultar_estudiante(id_estudiante):

    conexion = conectar()

    try:

        with conexion.cursor() as cursor:

            cursor.execute("""
                SELECT
                    e.id_estudiante,
                    e.edad,
                    e.becario,
                    f.pagos_al_dia,
                    f.deudor,
                    r.materias_matriculadas,
                    r.materias_aprobadas,
                    r.evaluaciones,
                    r.promedio,
                    r.resultado_academico

                FROM estudiantes AS e

                INNER JOIN situacion_financiera AS f
                    ON e.id_estudiante = f.id_estudiante

                INNER JOIN rendimiento_academico AS r
                    ON e.id_estudiante = r.id_estudiante

                WHERE e.id_estudiante = %s
            """, (id_estudiante,))

            registro = cursor.fetchone()

            if registro is None:
                return None

            columnas = [
                campo[0] for campo in cursor.description
            ]

            return dict(zip(columnas, registro))

    finally:

        conexion.close()


# 4. ACTUALIZAR ESTUDIANTE (UPDATE)

def actualizar_estudiante(id_estudiante, datos):

    validar_estudiante(datos)

    conexion = conectar()

    try:

        conexion.begin()

        with conexion.cursor() as cursor:

            cursor.execute("""
                SELECT id_estudiante
                FROM estudiantes
                WHERE id_estudiante = %s
                FOR UPDATE
            """, (id_estudiante,))

            if cursor.fetchone() is None:
                raise ValueError("El estudiante no existe.")

            cursor.execute("""
                UPDATE estudiantes
                SET edad = %s,
                    becario = %s
                WHERE id_estudiante = %s
            """, (
                datos["edad"],
                datos["becario"],
                id_estudiante
            ))

            cursor.execute("""
                UPDATE situacion_financiera
                SET pagos_al_dia = %s,
                    deudor = %s
                WHERE id_estudiante = %s
            """, (
                datos["pagos_al_dia"],
                datos["deudor"],
                id_estudiante
            ))

            cursor.execute("""
                UPDATE rendimiento_academico
                SET materias_matriculadas = %s,
                    materias_aprobadas = %s,
                    evaluaciones = %s,
                    promedio = %s,
                    resultado_academico = %s
                WHERE id_estudiante = %s
            """, (
                datos["materias_matriculadas"],
                datos["materias_aprobadas"],
                datos["evaluaciones"],
                datos["promedio"],
                datos["resultado_academico"],
                id_estudiante
            ))

        conexion.commit()

        return True

    except Exception:

        conexion.rollback()
        raise

    finally:

        conexion.close()


# 5. ELIMINAR ESTUDIANTE (DELETE)

def eliminar_estudiante(id_estudiante):

    conexion = conectar()

    try:

        conexion.begin()

        with conexion.cursor() as cursor:

            cursor.execute("""
                DELETE FROM estudiantes
                WHERE id_estudiante = %s
            """, (id_estudiante,))

            if cursor.rowcount == 0:
                raise ValueError("El estudiante no existe.")

        conexion.commit()

        return True

    except Exception:

        conexion.rollback()
        raise

    finally:

        conexion.close()


# 6. COMPROBACION DEL MODULO

if __name__ == "__main__":

    print("EduData - Modulo CRUD")
    print("Modulo cargado correctamente.")

    estudiante = consultar_estudiante(1)

    if estudiante:
        print("Consulta exitosa.")
        print(estudiante)
    else:
        print("Estudiante no encontrado.")