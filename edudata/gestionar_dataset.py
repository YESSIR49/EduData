
import pandas as pd
import sqlite3
import joblib
import shutil
import tempfile
from .conexion import conectar
from pathlib import Path
from datetime import datetime

from sklearn.model_selection import (
    train_test_split,
    GridSearchCV,
    StratifiedKFold
)

from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score


BASE = Path(__file__).resolve().parent.parent
CARPETA_DATOS = BASE / "Datos"


# ==========================================
# 1. VARIABLES COMPATIBLES
# ==========================================

COLUMNAS = {
    "Age at enrollment": "edad",
    "Scholarship holder": "becario",
    "Tuition fees up to date": "pagos_al_dia",
    "Debtor": "deudor",
    "Curricular units 1st sem (enrolled)": "materias_matriculadas",
    "Curricular units 1st sem (approved)": "materias_aprobadas",
    "Curricular units 1st sem (evaluations)": "evaluaciones",
    "Curricular units 1st sem (grade)": "promedio",
    "Target": "resultado_academico"
}

VARIABLES = list(COLUMNAS.values())

CATEGORIAS = [
    "Graduado",
    "Abandono",
    "Matriculado"
]


# ==========================================
# 2. LEER EL DATASET
# ==========================================

def leer_dataset(archivo):

    archivo.seek(0)

    datos = pd.read_csv(
        archivo,
        sep=None,
        engine="python",
        encoding="utf-8-sig"
    )

    datos.columns = datos.columns.str.strip()

    return datos


# ==========================================
# 3. VALIDAR Y LIMPIAR LOS DATOS
# ==========================================

def validar_dataset(datos):

    datos = datos.copy()

    datos = datos.rename(columns=COLUMNAS)

    if datos.columns.duplicated().any():
        raise ValueError(
            "El dataset contiene columnas duplicadas."
        )

    faltantes = [
        columna for columna in VARIABLES
        if columna not in datos.columns
    ]

    if faltantes:
        raise ValueError(
            "Faltan las siguientes columnas: "
            + ", ".join(faltantes)
        )

    datos = datos[VARIABLES].copy()

    # Convertir las variables a valores numericos
    for columna in VARIABLES[:-1]:

        datos[columna] = pd.to_numeric(
            datos[columna],
            errors="coerce"
        )

    # Traducir los resultados academicos
    datos["resultado_academico"] = (
        datos["resultado_academico"]
        .astype("string")
        .str.strip()
        .str.lower()
        .map({
            "graduate": "Graduado",
            "dropout": "Abandono",
            "enrolled": "Matriculado",
            "graduado": "Graduado",
            "abandono": "Abandono",
            "matriculado": "Matriculado"
        })
    )

    total_original = len(datos)

    datos = datos.replace(
        [float("inf"), float("-inf")],
        float("nan")
    )

    # Eliminar registros incompletos o invalidos
    datos = datos.dropna()

    for columna in ["becario", "pagos_al_dia", "deudor"]:
        datos = datos[datos[columna].isin([0, 1])]

    for columna in [
        "edad",
        "materias_matriculadas",
        "materias_aprobadas",
        "evaluaciones"
    ]:
        datos = datos[
            (datos[columna] >= 0) &
            (datos[columna] % 1 == 0)
        ]

    datos = datos[datos["edad"].between(1, 100)]

    datos = datos[
        datos["promedio"].between(0, 20)
    ]

    datos = datos[
        datos["materias_aprobadas"]
        <= datos["materias_matriculadas"]
    ]

    eliminados = total_original - len(datos)

    if len(datos) < 100:
        raise ValueError(
            "Se necesitan al menos 100 registros validos."
        )

    frecuencias = datos["resultado_academico"].value_counts()

    for categoria in CATEGORIAS:

        if frecuencias.get(categoria, 0) < 10:

            raise ValueError(
                f"Se necesitan al menos 10 registros "
                f"de la categoria {categoria}."
            )

    return datos.reset_index(drop=True), eliminados


# ==========================================
# 4. SELECCIONAR LA CANTIDAD DE ESTUDIANTES
# ==========================================

def preparar_dataset(datos, cantidad):

    if cantidad < 100 or cantidad > len(datos):
        raise ValueError(
            "Cantidad de estudiantes no valida."
        )

    if cantidad == len(datos):

        muestra = datos.copy()

    else:

        muestra, _ = train_test_split(
            datos,
            train_size=cantidad,
            random_state=42,
            stratify=datos["resultado_academico"]
        )

    muestra = muestra.reset_index(drop=True)

    muestra.insert(
        0,
        "id_estudiante",
        range(1, len(muestra) + 1)
    )

    return muestra


# ==========================================
# 5. ENTRENAR LOS MODELOS
# ==========================================

def entrenar_modelos(datos):

    X = datos[VARIABLES[:-1]]
    y = datos["resultado_academico"]

    X_train, X_test, y_train, y_test = (
        train_test_split(
            X,
            y,
            test_size=0.20,
            random_state=42,
            stratify=y
        )
    )

    if (
        len(y_train.value_counts()) != 3
        or y_train.value_counts().min() < 5
        or y_test.nunique() != 3
    ):
        raise ValueError(
            "La muestra seleccionada no contiene "
            "suficientes ejemplos de cada categoria. "
            "Seleccione una cantidad mayor."
        )

    # Modelo inicial
    inicial = DecisionTreeClassifier(
        criterion="gini",
        max_depth=5,
        random_state=42
    )

    inicial.fit(X_train, y_train)

    # Parametros de optimizacion
    parametros = {
        "criterion": ["gini", "entropy"],
        "max_depth": [3, 4, 5, 6, 8, 10],
        "min_samples_split": [2, 5, 10],
        "min_samples_leaf": [1, 3, 5],
        "class_weight": [None, "balanced"]
    }

    validacion = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    busqueda = GridSearchCV(
        DecisionTreeClassifier(random_state=42),
        parametros,
        cv=validacion,
        scoring="f1_macro",
        n_jobs=-1
    )

    busqueda.fit(X_train, y_train)

    optimizado = busqueda.best_estimator_

    accuracy_inicial = accuracy_score(
        y_test,
        inicial.predict(X_test)
    )

    accuracy_optimizado = accuracy_score(
        y_test,
        optimizado.predict(X_test)
    )

    return {
        "inicial": inicial,
        "optimizado": optimizado,
        "accuracy_inicial": accuracy_inicial,
        "accuracy_optimizado": accuracy_optimizado,
        "f1_validacion": busqueda.best_score_,
        "parametros": busqueda.best_params_
    }


# ==========================================
# 6. RESPALDAR LOS ARCHIVOS ACTUALES
# ==========================================

def crear_respaldo():

    fecha = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    carpeta = BASE / "Respaldos" / fecha

    carpeta.mkdir(parents=True, exist_ok=True)

    archivos = [
        "estudiantes.csv",
        "estudiantes.db",
        "modelo.pkl",
        "modelo_optimizado.pkl"
    ]

    for nombre in archivos:

        origen = CARPETA_DATOS / nombre

        if origen.exists():

            shutil.copy2(
                origen,
                carpeta / nombre
            )

    return carpeta


# ==========================================
# 7. GUARDAR DATOS Y MODELOS
# ==========================================

def guardar_dataset(datos, resultados):

    archivos = [
        "estudiantes.csv",
        "modelo.pkl",
        "modelo_optimizado.pkl"
    ]

    # 1. PREPARAR LOS NUEVOS ARCHIVOS

    with tempfile.TemporaryDirectory(
        dir=CARPETA_DATOS
    ) as temporal:

        temporal = Path(temporal)

        datos.to_csv(
            temporal / "estudiantes.csv",
            index=False
        )

        joblib.dump(
            resultados["inicial"],
            temporal / "modelo.pkl"
        )

        joblib.dump(
            resultados["optimizado"],
            temporal / "modelo_optimizado.pkl"
        )

        # 2. CREAR RESPALDO DE SEGURIDAD

        respaldo = crear_respaldo()

        reemplazados = []

        conexion = conectar()

        try:

            conexion.begin()

            with conexion.cursor() as cursor:

                # 3. RESPALDAR LOS DATOS DE MARIADB

                for tabla in (
                    "estudiantes",
                    "situacion_financiera",
                    "rendimiento_academico"
                ):

                    cursor.execute(
                        f"SELECT * FROM {tabla}"
                    )

                    registros = cursor.fetchall()

                    columnas = [
                        campo[0]
                        for campo in cursor.description
                    ]

                    pd.DataFrame(
                        registros,
                        columns=columnas
                    ).to_csv(
                        respaldo / f"{tabla}_mariadb.csv",
                        index=False
                    )

                # 4. ELIMINAR LOS REGISTROS ANTERIORES

                cursor.execute(
                    "DELETE FROM rendimiento_academico"
                )

                cursor.execute(
                    "DELETE FROM situacion_financiera"
                )

                cursor.execute(
                    "DELETE FROM estudiantes"
                )

                # 5. INSERTAR LOS NUEVOS ESTUDIANTES

                for _, fila in datos.iterrows():

                    id_estudiante = int(
                        fila["id_estudiante"]
                    )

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

                    # SITUACION FINANCIERA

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

                    # RENDIMIENTO ACADEMICO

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

            # 6. ACTUALIZAR ARCHIVOS DEL PROYECTO

            for nombre in archivos:

                (temporal / nombre).replace(
                    CARPETA_DATOS / nombre
                )

                reemplazados.append(nombre)

            # 7. CONFIRMAR TRANSACCION

            conexion.commit()

        except Exception:

            # REVERTIR CAMBIOS EN MARIADB

            conexion.rollback()

            # RECUPERAR ARCHIVOS ANTERIORES

            for nombre in reemplazados:

                anterior = respaldo / nombre

                if anterior.exists():

                    shutil.copy2(
                        anterior,
                        CARPETA_DATOS / nombre
                    )

                else:

                    (CARPETA_DATOS / nombre).unlink(
                        missing_ok=True
                    )

            raise

        finally:

            conexion.close()

    return respaldo


# ==========================================
# 8. COMPROBACION DEL MODULO
# ==========================================

if __name__ == "__main__":

    print("EduData - Gestion de datasets")
    print("Modulo cargado correctamente")
    print("Variables requeridas:")

    for variable in VARIABLES:
        print("-", variable)
