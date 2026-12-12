
import sys

if getattr(sys, "frozen", False):
    sys.path.insert(0, sys._MEIPASS)

import streamlit as st
import pandas as pd
import joblib
import altair as alt
from conexion import conectar

from crud_estudiantes import (
    registrar_estudiante,
    consultar_estudiante,
    actualizar_estudiante,
    eliminar_estudiante
)

from gestionar_dataset import (
    leer_dataset,
    validar_dataset,
    preparar_dataset,
    entrenar_modelos,
    guardar_dataset
)

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.tree import export_graphviz
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# ==========================================
# 1. CONFIGURACION GENERAL
# ==========================================

st.set_page_config(
    page_title="EduData | ULEAM",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE = Path(__file__).resolve().parent

# ==========================================
# 2. ESTILOS VISUALES
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #f1f5f9;
    color: #172b4d;
}

[data-testid="stHeader"] {
    background-color: #f1f5f9;
}

[data-testid="stSidebar"] {
    background-color: #142b49;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #ffffff !important;
}

[data-testid="stSidebar"] [data-testid="stImage"] {
    background-color: white;
    padding: 8px;
    border-radius: 10px;
    width: 100%;
}

[data-testid="stSidebar"] [data-testid="stImage"] img {
    width: 100%;
    height: 95px;
    object-fit: cover;
    object-position: center;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 22px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 3px 8px rgba(0,0,0,0.05);
}

[data-testid="stMetricValue"] {
    color: #142b49;
}

h1, h2, h3 {
    color: #142b49;
}

.stButton > button,
.stFormSubmitButton > button {
    background-color: #1d4ed8;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
}

.tarjeta {
    background-color: white;
    border-radius: 12px;
    padding: 22px;
    box-shadow: 0 3px 8px rgba(0,0,0,0.06);
    border-left: 5px solid;
    margin-bottom: 15px;
}

.tarjeta-titulo {
    color: #64748b;
    font-size: 15px;
}

.tarjeta-valor {
    font-size: 36px;
    font-weight: bold;
    margin-top: 8px;
}

.encabezado {
    background: linear-gradient(110deg, #142b49, #2563eb);
    color: white;
    padding: 30px;
    border-radius: 15px;
    margin-bottom: 25px;
}

.encabezado h1 {
    color: white !important;
    margin: 0;
    font-size: 32px;
}

.encabezado p {
    color: #dbeafe;
    margin-top: 10px;
}
/* Traducir únicamente el botón de carga */

[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"] {
    font-size: 0 !important;
    display: flex !important;
    justify-content: center !important;
    align-items: center !important;
    gap: 0 !important;
    padding: 10px 20px !important;
}

[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"] * {
    display: none !important;
}

[data-testid="stFileUploaderDropzone"] button[data-testid="stBaseButton-secondary"]::after {
    content: "Cargar archivo";
    font-size: 14px !important;
}

/* Traducir las instrucciones de carga */

[data-testid="stFileUploaderDropzoneInstructions"] {
    font-size: 0 !important;
}

[data-testid="stFileUploaderDropzoneInstructions"] * {
    display: none !important;
}

[data-testid="stFileUploaderDropzoneInstructions"]::after {
    content: "Máximo 200 MB por archivo • CSV";
    font-size: 14px !important;
    color: #64748b;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. CONEXION CON MARIADB
# ==========================================

@st.cache_data
def cargar_datos():

    conexion = conectar()

    try:

        consulta = """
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

            ORDER BY e.id_estudiante
        """

        with conexion.cursor() as cursor:

            cursor.execute(consulta)

            registros = cursor.fetchall()

            columnas = [
                campo[0] for campo in cursor.description
            ]

        datos = pd.DataFrame(
            registros,
            columns=columnas
        )

        datos["promedio"] = datos["promedio"].astype(float)

        return datos

    finally:

        conexion.close()


@st.cache_resource
def cargar_modelos():
    inicial = joblib.load(
        BASE / "Datos" / "modelo.pkl"
    )

    optimizado = joblib.load(
        BASE / "Datos" / "modelo_optimizado.pkl"
    )

    return inicial, optimizado


datos = cargar_datos()
modelo_inicial, modelo = cargar_modelos()

# ==========================================
# 4. VARIABLES Y COLORES
# ==========================================

colores = {
    "Graduado": "#16a34a",
    "Abandono": "#dc2626",
    "Matriculado": "#d97706"
}

nombres = {
    "id_estudiante": "ID estudiante",
    "edad": "Edad",
    "becario": "Becario",
    "pagos_al_dia": "Pagos al día",
    "deudor": "Deudor",
    "materias_matriculadas": "Materias matriculadas",
    "materias_aprobadas": "Materias aprobadas",
    "evaluaciones": "Evaluaciones",
    "promedio": "Promedio académico",
    "resultado_academico": "Resultado académico"
}

# ==========================================
# 5. EVALUACION DE LOS MODELOS
# ==========================================

X = datos[list(modelo.feature_names_in_)]
y = datos["resultado_academico"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

predicciones = modelo.predict(X_test)

predicciones_inicial = modelo_inicial.predict(
    X_test[list(modelo_inicial.feature_names_in_)]
)

accuracy = accuracy_score(y_test, predicciones)

accuracy_inicial = accuracy_score(
    y_test,
    predicciones_inicial
)

reporte = classification_report(
    y_test,
    predicciones,
    output_dict=True,
    zero_division=0
)

reporte_inicial = classification_report(
    y_test,
    predicciones_inicial,
    output_dict=True,
    zero_division=0
)

# ==========================================
# 6. FUNCIONES VISUALES
# ==========================================

def tarjeta(titulo, valor, color):
    st.markdown(
        f"""
        <div class="tarjeta"
             style="border-color:{color}">
            <div class="tarjeta-titulo">
                {titulo}
            </div>
            <div class="tarjeta-valor"
                 style="color:{color}">
                {valor}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def encabezado(titulo, descripcion):
    st.markdown(
        f"""
        <div class="encabezado">
            <h1>{titulo}</h1>
            <p>{descripcion}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

# ==========================================
# 7. MENU LATERAL Y LOGO ULEAM
# ==========================================

ruta_logo = BASE / "imagenes" / "uleamlogo.png"

if ruta_logo.exists():
    st.sidebar.image(
        str(ruta_logo),
        width="stretch"
    )
else:
    st.sidebar.warning("Logo ULEAM no encontrado")

st.sidebar.title("EduData")

st.sidebar.markdown(
    "**Universidad Laica Eloy Alfaro de Manabí**"
)

st.sidebar.caption("Extensión El Carmen")
st.sidebar.caption("Carrera de Software")

st.sidebar.divider()

menu = st.sidebar.radio(
    "MENÚ PRINCIPAL",
    [
        "🏠 Inicio",
        "📊 Panel académico",
        "👥 Estudiantes",
        "🧠 Minería de datos",
        "📊 Predicción",
        "📂 Gestión de datasets"
    ]
)

st.sidebar.divider()
st.sidebar.markdown("""
<div style="
    background-color:#1b4332;
    color:#86efac;
    padding:12px;
    border-radius:8px;
    margin-bottom:10px;
    font-size:14px;
">
    🟢 Base de datos conectada
</div>

<div style="
    background-color:#284e78;
    color:#ffffff;
    padding:12px;
    border-radius:8px;
    font-size:14px;
">
    💻 Sistema local · MariaDB
</div>
""", unsafe_allow_html=True)
st.sidebar.caption("Proyecto de Minería de Datos")

# ==========================================
# 8. MODULO INICIO
# ==========================================

if menu == "🏠 Inicio":

    encabezado(
        "Bienvenido a EduData",
        "Sistema de análisis y predicción del abandono "
        "universitario y éxito académico."
    )

    st.markdown("""
<style>

.portada-edu {
    text-align: center;
    padding: 8px;
    color: #142b49;
}

.portada-edu h2 {
    color: #142b49;
    font-size: 24px;
    margin: 5px 0;
    padding: 0;
}

.portada-edu h3 {
    color: #2563eb;
    font-size: 20px;
    margin: 6px 0;
    padding: 0;
}

.portada-edu p {
    margin: 4px 0;
    font-size: 16px;
}

.portada-edu hr {
    margin: 12px 0;
}

.grupo-edu {
    display: flex;
    justify-content: center;
    gap: 100px;
    margin: 10px 0;
    flex-wrap: wrap;
}

.grupo-edu p {
    font-size: 16px;
    margin: 4px 0;
}

.barras-edu {
    display: flex;
    justify-content: center;
    align-items: flex-end;
    gap: 12px;
    height: 90px;
    margin: 8px 0;
}

.barra-edu {
    width: 24px;
    max-height: 85px;
    border-radius: 6px 6px 2px 2px;
    transform-origin: bottom;
    animation: movimiento-edu 2.5s ease-in-out infinite;
}

@keyframes movimiento-edu {
    0%, 100% { transform: scaleY(0.4); }
    50% { transform: scaleY(1); }
}

@media (prefers-reduced-motion: reduce) {
    .barra-edu { animation: none; }
}
</style>

<div class="portada-edu">
    <div style="font-size:35px;">🎓</div>
    <h2>Universidad Laica Eloy Alfaro de Manabí</h2>
    <p>Extensión El Carmen – Carrera de Software</p>
    <h3>Proyecto de Minería de Datos</h3>
    <hr>
    <div class="grupo-edu">
        <div>
            <h3>Integrantes</h3>
            <p>Henry Ortega</p>
            <p>Maria Espinoza</p>
            <p>Damian Gonzales</p>
            <p>Lenin Caguana</p>
        </div>
        <div>
            <h3>Docente</h3>
            <p>Ing. Saed Reasco</p>
            <h3>Período académico</h3>
            <p>2026-2</p>
            <p>Quinto semestre</p>
        </div>
    </div>
    <hr>
    <div class="barras-edu" aria-hidden="true">
        <div class="barra-edu" style="height:30px;background:#93b4ed;"></div>
        <div class="barra-edu" style="height:55px;background:#5485da;animation-delay:-0.8s;"></div>
        <div class="barra-edu" style="height:40px;background:#2563eb;animation-delay:-1.2s;"></div>
        <div class="barra-edu" style="height:70px;background:#19428a;animation-delay:-1.6s;"></div>
        <div class="barra-edu" style="height:55px;background:#16a34a;animation-delay:-0.7s;"></div>
        <div class="barra-edu" style="height:85px;background:#19428a;animation-delay:-1s;"></div>
        <div class="barra-edu" style="height:65px;background:#2563eb;animation-delay:-1.8s;"></div>
        <div class="barra-edu" style="height:45px;background:#5485da;animation-delay:-0.5s;"></div>
        <div class="barra-edu" style="height:30px;background:#93b4ed;animation-delay:-1.4s;"></div>
    </div>
    <p style="color:#64748b;font-size:14px;">
        Selecciona una opción del menú principal para comenzar.
    </p>

</div>
""", unsafe_allow_html=True)

elif menu == "📊 Panel académico":

    encabezado(
        "Panel académico",
        "Sistema de análisis y predicción del abandono "
        "universitario y éxito académico."
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        tarjeta(
            "Total de estudiantes",
            len(datos),
            "#2563eb"
        )

    with c2:
        tarjeta(
            "Graduados",
            int(
                (datos["resultado_academico"]
                 == "Graduado").sum()
            ),
            "#16a34a"
        )

    with c3:
        tarjeta(
            "Abandono",
            int(
                (datos["resultado_academico"]
                 == "Abandono").sum()
            ),
            "#dc2626"
        )

    with c4:
        tarjeta(
            "Matriculados",
            int(
                (datos["resultado_academico"]
                 == "Matriculado").sum()
            ),
            "#d97706"
        )

    distribucion = (
        datos["resultado_academico"]
        .value_counts()
        .rename_axis("Resultado")
        .reset_index(name="Estudiantes")
    )

    st.subheader("Distribución de resultados académicos")

    grafico = alt.Chart(distribucion).mark_bar(
        cornerRadiusTopLeft=6,
        cornerRadiusTopRight=6
    ).encode(
        x=alt.X(
            "Resultado:N",
            title=None,
            axis=alt.Axis(labelAngle=0)
        ),
        y=alt.Y("Estudiantes:Q"),
        color=alt.Color(
            "Resultado:N",
            scale=alt.Scale(
                domain=list(colores.keys()),
                range=list(colores.values())
            ),
            legend=None
        ),
        tooltip=["Resultado", "Estudiantes"]
    ).properties(height=320)

    st.altair_chart(grafico, width="stretch")

    st.subheader("Indicadores académicos")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Edad promedio",
        f"{datos['edad'].mean():.2f} años"
    )

    c2.metric(
        "Promedio académico",
        f"{datos['promedio'].mean():.2f}/20"
    )

    c3.metric(
        "Materias aprobadas",
        f"{datos['materias_aprobadas'].mean():.2f}"
    )

    c4.metric(
        "Exactitud del modelo",
        f"{accuracy:.2%}"
    )

    st.info(
    f"Dataset activo: {len(datos)} estudiantes. "
    "Información almacenada en MariaDB."
)

# ==========================================
# 9. MODULO ESTUDIANTES
# ==========================================
elif menu == "👥 Estudiantes":

    encabezado(
        "Gestión de estudiantes",
        "Administración de registros académicos y "
        "financieros almacenados en MariaDB."
    )

    if "mensaje_crud" in st.session_state:
        st.success(st.session_state.pop("mensaje_crud"))

    st.caption(
        "Los cambios del CRUD actualizan la base de datos. "
        "El modelo predictivo requiere un reentrenamiento "
        "para incorporar estos cambios."
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "🔍 Consultar",
        "➕ Registrar",
        "✏️ Editar",
        "🗑️ Eliminar"
    ])

    # FORMULARIO REUTILIZABLE

    def formulario_estudiante(prefijo, registro=None):

        registro = registro or {}

        st.subheader("Información general")

        c1, c2 = st.columns(2)

        with c1:
            edad = st.number_input(
                "Edad",
                min_value=1,
                max_value=100,
                value=int(registro.get("edad", 20)),
                step=1,
                key=f"{prefijo}_edad"
            )

        with c2:
            becario = st.selectbox(
                "¿Es becario?",
                ["No", "Sí"],
                index=int(registro.get("becario", 0)),
                key=f"{prefijo}_becario"
            )

        st.subheader("Información financiera")

        c3, c4 = st.columns(2)

        with c3:
            pagos = st.selectbox(
                "¿Pagos al día?",
                ["No", "Sí"],
                index=int(registro.get("pagos_al_dia", 1)),
                key=f"{prefijo}_pagos"
            )

        with c4:
            deudor = st.selectbox(
                "¿Es deudor?",
                ["No", "Sí"],
                index=int(registro.get("deudor", 0)),
                key=f"{prefijo}_deudor"
            )

        st.subheader("Información académica")

        c5, c6 = st.columns(2)

        with c5:
            matriculadas = st.number_input(
                "Materias matriculadas",
                min_value=0,
                value=int(
                    registro.get("materias_matriculadas", 6)
                ),
                step=1,
                key=f"{prefijo}_matriculadas"
            )

            evaluaciones = st.number_input(
                "Evaluaciones",
                min_value=0,
                value=int(registro.get("evaluaciones", 10)),
                step=1,
                key=f"{prefijo}_evaluaciones"
            )

        with c6:
            aprobadas = st.number_input(
                "Materias aprobadas",
                min_value=0,
                value=int(
                    registro.get("materias_aprobadas", 5)
                ),
                step=1,
                key=f"{prefijo}_aprobadas"
            )

            promedio = st.number_input(
                "Promedio académico",
                min_value=0.0,
                max_value=20.0,
                value=float(registro.get("promedio", 15.0)),
                step=0.01,
                format="%.6f",
                key=f"{prefijo}_promedio"
            )

        opciones = [
            "Graduado",
            "Abandono",
            "Matriculado"
        ]

        estado = registro.get(
            "resultado_academico",
            "Matriculado"
        )

        resultado = st.selectbox(
            "Resultado académico",
            opciones,
            index=opciones.index(estado),
            key=f"{prefijo}_resultado"
        )

        return {
            "edad": edad,
            "becario": int(becario == "Sí"),
            "pagos_al_dia": int(pagos == "Sí"),
            "deudor": int(deudor == "Sí"),
            "materias_matriculadas": matriculadas,
            "materias_aprobadas": aprobadas,
            "evaluaciones": evaluaciones,
            "promedio": promedio,
            "resultado_academico": resultado
        }

    # ======================================
    # CONSULTAR ESTUDIANTES
    # ======================================

    with tab1:

        st.subheader("Consultar estudiantes")

        c1, c2 = st.columns(2)

        with c1:
            filtro = st.selectbox(
                "Resultado académico",
                [
                    "Todos",
                    "Graduado",
                    "Abandono",
                    "Matriculado"
                ]
            )

        with c2:
            buscar = st.text_input(
                "Buscar por ID del estudiante",
                placeholder="Ejemplo: 25"
            )

        resultado = datos.copy()

        if filtro != "Todos":

            resultado = resultado[
                resultado["resultado_academico"] == filtro
            ]

        if buscar.strip():

            resultado = resultado[
                resultado["id_estudiante"].astype(str)
                == buscar.strip()
            ]

        st.metric(
            "Registros encontrados",
            len(resultado)
        )

        tabla = resultado.copy()

        for columna in [
            "becario",
            "pagos_al_dia",
            "deudor"
        ]:

            tabla[columna] = tabla[columna].map({
                0: "No",
                1: "Sí"
            })

        tabla["promedio"] = tabla["promedio"].round(2)

        tabla = tabla.rename(columns=nombres)

        st.dataframe(
            tabla,
            width="stretch",
            hide_index=True,
            height=450
        )

        st.download_button(
            "Descargar registros consultados",
            data=tabla.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="consulta_estudiantes.csv",
            mime="text/csv"
        )

    # ======================================
    # REGISTRAR ESTUDIANTES
    # ======================================

    with tab2:

        st.subheader("Registrar nuevo estudiante")

        st.info(
            "El identificador del estudiante se "
            "generará automáticamente."
        )

        with st.form("formulario_registro"):

            nuevo = formulario_estudiante("nuevo")

            guardar = st.form_submit_button(
                "Guardar estudiante",
                type="primary"
            )

            if guardar:

                try:

                    id_nuevo = registrar_estudiante(nuevo)

                except Exception as error:

                    st.error(f"No se pudo registrar: {error}")

                else:

                    cargar_datos.clear()

                    st.session_state["mensaje_crud"] = (
                        f"Estudiante registrado correctamente. "
                        f"ID: {id_nuevo}"
                    )

                    st.rerun()

    # ======================================
    # EDITAR ESTUDIANTES
    # ======================================

    with tab3:

        st.subheader("Editar estudiante")

        identificadores = (
            datos["id_estudiante"].astype(int).tolist()
        )

        if not identificadores:

            st.info("No existen estudiantes registrados.")

        else:

            id_editar = st.selectbox(
                "Selecciona el ID del estudiante",
                identificadores,
                key="seleccionar_editar"
            )

            registro = consultar_estudiante(id_editar)

            if registro:

                with st.form(f"formulario_editar_{id_editar}"):

                    actualizado = formulario_estudiante(
                        f"editar_{id_editar}",
                        registro
                    )

                    guardar_cambios = st.form_submit_button(
                        "Guardar modificaciones",
                        type="primary"
                    )

                    if guardar_cambios:

                        try:

                            actualizar_estudiante(
                                id_editar,
                                actualizado
                            )

                        except Exception as error:

                            st.error(
                                f"No se pudo actualizar: {error}"
                            )

                        else:

                            cargar_datos.clear()

                            st.session_state["mensaje_crud"] = (
                                f"Estudiante {id_editar} "
                                "actualizado correctamente."
                            )

                            st.rerun()

            else:

                st.warning("Estudiante no encontrado.")

    # ======================================
    # ELIMINAR ESTUDIANTES
    # ======================================

    with tab4:

        st.subheader("Eliminar estudiante")

        if not identificadores:

            st.info("No existen estudiantes registrados.")

        else:

            id_eliminar = st.selectbox(
                "Selecciona el ID que deseas eliminar",
                identificadores,
                key="seleccionar_eliminar"
            )

            registro = consultar_estudiante(id_eliminar)

            if registro:

                st.dataframe(
                    pd.DataFrame([registro]),
                    hide_index=True,
                    width="stretch"
                )

                st.warning(
                    "Esta operación eliminará el estudiante "
                    "y toda su información financiera "
                    "y académica relacionada."
                )

                confirmar = st.checkbox(
                    f"Confirmo eliminar al estudiante {id_eliminar}",
                    key=f"confirmar_eliminar_{id_eliminar}"
                )

                if st.button(
                    "Eliminar estudiante",
                    disabled=not confirmar,
                    key="boton_eliminar",
                    type="primary"
                ):

                    try:

                        eliminar_estudiante(id_eliminar)

                    except Exception as error:

                        st.error(
                            f"No se pudo eliminar: {error}"
                        )

                    else:

                        cargar_datos.clear()

                        st.session_state["mensaje_crud"] = (
                            f"Estudiante {id_eliminar} "
                            "eliminado correctamente."
                        )

                        st.rerun()

# ==========================================
# 10. MODULO MINERIA DE DATOS
# ==========================================

elif menu == "🧠 Minería de datos":

    encabezado(
        "Minería de datos",
        "Clasificación supervisada mediante "
        "un árbol de decisión optimizado."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Accuracy",
        f"{accuracy:.2%}",
        f"{(accuracy - accuracy_inicial)*100:.2f} pp"
    )

    c2.metric(
        "Precision macro",
        f"{reporte['macro avg']['precision']:.2%}"
    )

    c3.metric(
        "Recall macro",
        f"{reporte['macro avg']['recall']:.2%}"
    )

    c4.metric(
        "F1-Score macro",
        f"{reporte['macro avg']['f1-score']:.2%}"
    )

    st.caption(
    f"Evaluación realizada sobre {len(X_test)} estudiantes. "
    f"Los otros {len(X_train)} se utilizaron para "
    "entrenamiento y validación cruzada."
    )

    pestana1, pestana2, pestana3, pestana4 = st.tabs([
        "Comparación",
        "Matriz de confusión",
        "Variables",
        "Árbol de decisión"
    ])

    # COMPARACION DE MODELOS

    with pestana1:

        st.subheader("Modelo inicial vs. optimizado")

        comparacion = pd.DataFrame({
            "Métrica": [
                "Accuracy",
                "Precision macro",
                "Recall macro",
                "F1-Score macro"
            ],
            "Modelo inicial": [
                accuracy_inicial,
                reporte_inicial["macro avg"]["precision"],
                reporte_inicial["macro avg"]["recall"],
                reporte_inicial["macro avg"]["f1-score"]
            ],
            "Modelo optimizado": [
                accuracy,
                reporte["macro avg"]["precision"],
                reporte["macro avg"]["recall"],
                reporte["macro avg"]["f1-score"]
            ]
        })

        tabla_comparacion = comparacion.copy()

        for columna in [
            "Modelo inicial",
            "Modelo optimizado"
        ]:
            tabla_comparacion[columna] = (
                tabla_comparacion[columna]
                .map(lambda v: f"{v:.2%}")
            )

        st.dataframe(
            tabla_comparacion,
            hide_index=True,
            width="stretch"
        )

        comparacion_larga = comparacion.melt(
            id_vars="Métrica",
            var_name="Modelo",
            value_name="Valor"
        )

        grafico = alt.Chart(
            comparacion_larga
        ).mark_bar().encode(
            x=alt.X(
                "Métrica:N",
                axis=alt.Axis(labelAngle=0)
            ),
            xOffset="Modelo:N",
            y=alt.Y(
                "Valor:Q",
                axis=alt.Axis(format="%"),
                scale=alt.Scale(domain=[0, 1])
            ),
            color=alt.Color(
                "Modelo:N",
                scale=alt.Scale(
                    domain=[
                        "Modelo inicial",
                        "Modelo optimizado"
                    ],
                    range=["#94a3b8", "#2563eb"]
                )
            ),
            tooltip=[
                "Modelo",
                "Métrica",
                alt.Tooltip("Valor:Q", format=".2%")
            ]
        ).properties(height=330)

        st.altair_chart(grafico, width="stretch")

    # MATRIZ DE CONFUSION

    with pestana2:

        st.subheader("Matriz de confusión")

        matriz = confusion_matrix(
            y_test,
            predicciones,
            labels=modelo.classes_
        )

        registros = []

        for i, real in enumerate(modelo.classes_):
            for j, predicho in enumerate(modelo.classes_):
                registros.append({
                    "Real": real,
                    "Predicho": predicho,
                    "Cantidad": int(matriz[i][j])
                })

        matriz_df = pd.DataFrame(registros)

        base_grafico = alt.Chart(matriz_df).encode(
            x=alt.X(
                "Predicho:N",
                title="Resultado predicho",
                axis=alt.Axis(labelAngle=0)
            ),
            y=alt.Y(
                "Real:N",
                title="Resultado real"
            )
        )

        mapa = base_grafico.mark_rect().encode(
            color=alt.Color(
                "Cantidad:Q",
                scale=alt.Scale(scheme="blues")
            ),
            tooltip=["Real", "Predicho", "Cantidad"]
        )

        etiquetas = base_grafico.mark_text(
            fontSize=22,
            fontWeight="bold"
        ).encode(
            text="Cantidad:Q",
            color=alt.condition(
                alt.datum.Cantidad > 45,
                alt.value("white"),
                alt.value("#142b49")
            )
        )

        st.altair_chart(
            (mapa + etiquetas).properties(height=330),
            width="stretch"
        )

        st.caption(
            "Los valores de la diagonal representan "
            "las predicciones correctas."
        )

        st.subheader("Reporte de clasificación")

        reporte_df = pd.DataFrame(reporte).transpose()

        reporte_df = reporte_df.drop(
            index="accuracy",
            errors="ignore"
        )

        reporte_df = reporte_df.rename(
            index={
                "macro avg": "Promedio macro",
                "weighted avg": "Promedio ponderado"
            },
            columns={
                "precision": "Precisión",
                "recall": "Recall",
                "f1-score": "F1-Score",
                "support": "Estudiantes"
            }
        )

        st.dataframe(
            reporte_df.round(3),
            width="stretch"
        )

    # IMPORTANCIA DE VARIABLES

    with pestana3:

        st.subheader("Importancia de las variables")

        importancia = pd.DataFrame({
            "Variable": [
                nombres[v]
                for v in modelo.feature_names_in_
            ],
            "Importancia": (
                modelo.feature_importances_ * 100
            )
        }).sort_values(
            "Importancia",
            ascending=False
        )

        grafico = alt.Chart(importancia).mark_bar(
            color="#2563eb",
            cornerRadiusTopRight=5,
            cornerRadiusBottomRight=5
        ).encode(
            x=alt.X(
                "Importancia:Q",
                title="Importancia (%)"
            ),
            y=alt.Y(
                "Variable:N",
                sort="-x",
                title=None
            ),
            tooltip=[
                "Variable",
                alt.Tooltip(
                    "Importancia:Q",
                    format=".2f"
                )
            ]
        ).properties(height=350)

        st.altair_chart(grafico, width="stretch")

        principal = importancia.iloc[0]

        st.success(
            f"Variable más importante: "
            f"{principal['Variable']} "
            f"({principal['Importancia']:.2f}%)"
        )

        st.caption(
            "La importancia predictiva de una variable "
            "no demuestra una relación de causa y efecto."
        )

    # REPRESENTACION DEL ARBOL

    with pestana4:

        st.subheader("Árbol de decisión entrenado")

        nivel = st.slider(
            "Profundidad que desea visualizar",
            min_value=1,
            max_value=int(modelo.get_depth()),
            value=min(3, int(modelo.get_depth()))
        )

        arbol = export_graphviz(
            modelo,
            out_file=None,
            feature_names=[
                nombres[v]
                for v in modelo.feature_names_in_
            ],
            class_names=[
                str(c) for c in modelo.classes_
            ],
            filled=True,
            rounded=True,
            special_characters=True,
            impurity=False,
            max_depth=nivel
        )

        st.graphviz_chart(arbol, width="stretch")

        st.caption(
            "Representación del árbol real aprendido "
            "por el algoritmo durante el entrenamiento."
        )

        st.subheader("Configuración del modelo")

        parametros = modelo.get_params()

        configuracion = pd.DataFrame({
            "Parámetro": [
                "Criterio de división",
                "Profundidad máxima",
                "Muestras mínimas por hoja",
                "Muestras mínimas para dividir",
                "Semilla aleatoria"
            ],
            "Valor": [
                str(parametros["criterion"]),
                str(parametros["max_depth"]),
                str(parametros["min_samples_leaf"]),
                str(parametros["min_samples_split"]),
                str(parametros["random_state"])
            ]
        })

        st.dataframe(
            configuracion,
            hide_index=True,
            width="stretch"
        )

        st.info(
            "Optimización mediante GridSearchCV "
            "y validación cruzada de 5 particiones."
        )

# ==========================================
# 11. MODULO PREDICCION
# ==========================================

elif menu == "📊 Predicción":

    encabezado(
        "Predicción académica",
        "Ingrese la información del primer semestre "
        "para estimar el posible resultado académico."
    )

    with st.form("formulario_prediccion"):

        c1, c2 = st.columns(2)

        with c1:

            st.subheader("Información personal")

            edad = st.number_input(
                "Edad al matricularse",
                17, 70, 21
            )

            becario = st.selectbox(
                "Tiene beca",
                ["No", "Sí"]
            )

            pagos = st.selectbox(
                "Pagos al día",
                ["Sí", "No"]
            )

            deudor = st.selectbox(
                "Tiene deudas",
                ["No", "Sí"]
            )

        with c2:

            st.subheader("Información académica")

            matriculadas = st.number_input(
                "Materias matriculadas",
                0, 30, 6
            )

            aprobadas = st.number_input(
                "Materias aprobadas",
                0, 30, 2
            )

            evaluaciones = st.number_input(
                "Evaluaciones realizadas",
                0, 50, 5
            )

            promedio = st.number_input(
                "Promedio académico (sobre 20)",
                0.0, 20.0, 8.5,
                step=0.1
            )

        boton = st.form_submit_button(
            "Analizar estudiante",
            type="primary"
        )

    if boton:

        if aprobadas > matriculadas:

            st.error(
                "Las materias aprobadas no pueden "
                "superar las matriculadas."
            )

        else:

            estudiante = pd.DataFrame({
                "edad": [edad],
                "becario": [
                    1 if becario == "Sí" else 0
                ],
                "pagos_al_dia": [
                    1 if pagos == "Sí" else 0
                ],
                "deudor": [
                    1 if deudor == "Sí" else 0
                ],
                "materias_matriculadas": [matriculadas],
                "materias_aprobadas": [aprobadas],
                "evaluaciones": [evaluaciones],
                "promedio": [promedio]
            })

            estudiante = estudiante[
                list(modelo.feature_names_in_)
            ]

            prediccion = modelo.predict(estudiante)[0]

            probabilidades = modelo.predict_proba(
                estudiante
            )[0]

            st.divider()
            st.subheader("Resultado del análisis")

            if prediccion == "Abandono":

                st.error(
                    "⚠️ Posible riesgo de abandono académico"
                )

                st.write(
                    "Se recomienda seguimiento académico "
                    "preventivo y acompañamiento estudiantil."
                )

            elif prediccion == "Graduado":

                st.success(
                    "🎓 Pronóstico académico favorable"
                )

            else:

                st.warning(
                    "📚 Pronóstico: Matriculado"
                )

            st.subheader("Probabilidades estimadas")

            columnas = st.columns(3)

            for columna, categoria, probabilidad in zip(
                columnas,
                modelo.classes_,
                probabilidades
            ):

                with columna:
                    tarjeta(
                        categoria,
                        f"{probabilidad:.2%}",
                        colores[categoria]
                    )

            probabilidades_df = pd.DataFrame({
                "Resultado": modelo.classes_,
                "Probabilidad": probabilidades
            })

            grafico = alt.Chart(
                probabilidades_df
            ).mark_bar(
                cornerRadiusTopRight=6,
                cornerRadiusBottomRight=6
            ).encode(
                x=alt.X(
                    "Probabilidad:Q",
                    scale=alt.Scale(domain=[0, 1]),
                    axis=alt.Axis(format="%")
                ),
                y=alt.Y(
                    "Resultado:N",
                    title=None
                ),
                color=alt.Color(
                    "Resultado:N",
                    scale=alt.Scale(
                        domain=list(colores.keys()),
                        range=list(colores.values())
                    ),
                    legend=None
                ),
                tooltip=[
                    "Resultado",
                    alt.Tooltip(
                        "Probabilidad:Q",
                        format=".2%"
                    )
                ]
            ).properties(height=220)

            st.altair_chart(grafico, width="stretch")

            st.caption(
                "Modelo académico experimental. "
                "Las probabilidades no están calibradas "
                "y no garantizan resultados futuros. "
                "El modelo no ha sido validado con "
                "estudiantes ecuatorianos."
            )


# ==========================================
# MODULO GESTION DE DATASETS
# ==========================================

elif menu == "📂 Gestión de datasets":

    encabezado(
        "Gestión de datasets",
        "Carga, preparación, almacenamiento y "
        "entrenamiento de datos educativos."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        tarjeta(
            "Estudiantes actuales",
            len(datos),
            "#2563eb"
        )

    with c2:
        tarjeta(
            "Variables predictoras",
            len(modelo.feature_names_in_),
            "#16a34a"
        )

    with c3:
        tarjeta(
            "Exactitud actual",
            f"{accuracy:.2%}",
            "#d97706"
        )

    st.divider()

    st.subheader("1. Cargar nuevo dataset")

    archivo = st.file_uploader(
        "Seleccione un archivo CSV",
        type=["csv"]
    )

    st.caption(
        "Compatible con datasets educativos "
        "en inglés o español."
    )

    if archivo is not None:

        try:

            datos_originales = leer_dataset(archivo)

            st.success(
                "Archivo cargado correctamente."
            )

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Registros originales",
                len(datos_originales)
            )

            c2.metric(
                "Columnas",
                len(datos_originales.columns)
            )

            c3.metric(
                "Valores nulos",
                int(datos_originales.isnull().sum().sum())
            )

            st.subheader("2. Vista previa del dataset")

            st.dataframe(
                datos_originales.head(10),
                width="stretch"
            )

            st.subheader("3. Validación y limpieza")

            datos_validos, eliminados = validar_dataset(
                datos_originales
            )

            st.success(
                "Dataset compatible con EduData."
            )

            c1, c2 = st.columns(2)

            c1.metric(
                "Registros válidos",
                len(datos_validos)
            )

            c2.metric(
                "Registros eliminados",
                eliminados
            )

            st.subheader("Distribución de categorías")

            distribucion = (
                datos_validos["resultado_academico"]
                .value_counts()
                .rename_axis("Resultado")
                .reset_index(name="Estudiantes")
            )

            grafico = alt.Chart(distribucion).mark_bar(
                cornerRadiusTopLeft=5,
                cornerRadiusTopRight=5
            ).encode(
                x=alt.X(
                    "Resultado:N",
                    axis=alt.Axis(labelAngle=0)
                ),
                y="Estudiantes:Q",
                color=alt.Color(
                    "Resultado:N",
                    scale=alt.Scale(
                        domain=list(colores.keys()),
                        range=list(colores.values())
                    ),
                    legend=None
                ),
                tooltip=["Resultado", "Estudiantes"]
            ).properties(height=280)

            st.altair_chart(
                grafico,
                width="stretch"
            )

            st.subheader("4. Selección de estudiantes")

            cantidad = st.number_input(
                "Cantidad de estudiantes a procesar",
                min_value=100,
                max_value=len(datos_validos),
                value=min(1000, len(datos_validos)),
                step=1
            )

            muestra = preparar_dataset(
                datos_validos,
                int(cantidad)
            )

            st.write("Vista previa de los datos preparados")

            st.dataframe(
                muestra.head(10).rename(columns=nombres),
                width="stretch",
                hide_index=True
            )

            st.subheader("5. Importación y entrenamiento")

            st.warning(
                "Esta operación reemplazará el dataset "
                "y los modelos activos. Se creará "
                "una copia de seguridad automática."
            )

            confirmar = st.checkbox(
                "Confirmo que deseo actualizar "
                "los datos y entrenar los modelos."
            )

            boton = st.button(
                "Importar y entrenar modelos",
                type="primary",
                disabled=not confirmar
            )

            if boton:

                with st.spinner(
                    "Entrenando y optimizando los modelos..."
                ):

                    resultados = entrenar_modelos(muestra)

                    respaldo = guardar_dataset(
                        muestra,
                        resultados
                    )

                # Limpiar la cache
                cargar_datos.clear()
                cargar_modelos.clear()

                st.session_state["importacion_exitosa"] = {
                    "estudiantes": len(muestra),
                    "accuracy": resultados["accuracy_optimizado"],
                    "respaldo": str(respaldo)
                }

                st.rerun()

        except Exception as error:

            st.error(
                f"No se pudo procesar el dataset: {error}"
            )

    if "importacion_exitosa" in st.session_state:

        resultado = st.session_state["importacion_exitosa"]

        st.success(
            "Dataset importado y modelos "
            "entrenados correctamente."
        )

        c1, c2 = st.columns(2)

        c1.metric(
            "Estudiantes importados",
            resultado["estudiantes"]
        )

        c2.metric(
            "Nueva exactitud",
            f"{resultado['accuracy']:.2%}"
        )

        st.write("Copia de seguridad guardada en:")

        st.code(resultado["respaldo"])

        st.info(
            "Puedes ingresar a Inicio, Estudiantes, "
            "Minería de datos o Predicción para "
            "consultar los nuevos resultados."
        )


# ==========================================
# 12. PIE DE PAGINA
# ==========================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#64748b;
    padding:15px;
    font-size:13px;
">
    <strong>EduData</strong><br>
    Universidad Laica Eloy Alfaro de Manabí<br>
    Extensión El Carmen · Carrera de Software<br>
    Proyecto universitario de Minería de Datos
</div>
""", unsafe_allow_html=True)
