
import os
from datetime import datetime

import requests
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px


# ============================================================
# CONFIGURACIÓN
# ============================================================

st.set_page_config(
    page_title="Uptime Guard | Disk Intelligence",
    page_icon="💽",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:5000"
).rstrip("/")


# ============================================================
# ESTILOS CSS
# ============================================================

st.markdown("""
<style>

header[data-testid="stHeader"] {
    display: none;
}

div[data-testid="stToolbar"] {
    display: none;
}

/* ----------- CONFIGURACIÓN GENERAL ----------- */

.stApp {
    background:
        radial-gradient(circle at 10% 0%, #102b45 0%, transparent 35%),
        radial-gradient(circle at 90% 15%, #102c37 0%, transparent 30%),
        #07111f;
    color: #e8f1fa;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1b2c, #091522);
    border-right: 1px solid rgba(95, 190, 220, 0.15);
}

[data-testid="stSidebar"] * {
    color: #dceaf5;
}

/* ----------- TIPOGRAFÍA ----------- */

h1, h2, h3 {
    color: #f3f8ff !important;
    letter-spacing: -0.5px;
}

p, label {
    color: #b7c8d8;
}

.eyebrow {
    color: #36d9d0;
    font-size: 0.76rem;
    font-weight: 800;
    letter-spacing: 3px;
    text-transform: uppercase;
}

.hero-title {
    font-size: clamp(2.2rem, 5vw, 4rem);
    font-weight: 850;
    line-height: 1.05;
    color: #f4faff;
    margin-bottom: 0.5rem;
}

.hero-subtitle {
    color: #9cb4c9;
    font-size: 1.05rem;
    max-width: 700px;
    line-height: 1.7;
}

/* ----------- TARJETAS ----------- */

.panel {
    background: linear-gradient(
        145deg,
        rgba(22, 43, 64, 0.95),
        rgba(11, 25, 40, 0.95)
    );
    border: 1px solid rgba(105, 190, 220, 0.16);
    border-radius: 18px;
    padding: 22px;
    box-shadow: 0 12px 35px rgba(0,0,0,0.18);
}

.panel-label {
    color: #8fa9bd;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

.panel-value {
    color: #f2f8ff;
    font-size: 1.7rem;
    font-weight: 800;
    margin-top: 8px;
}

.panel-description {
    color: #8fa9bd;
    font-size: 0.85rem;
    margin-top: 5px;
}

/* ----------- CABECERA ----------- */

.brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 0 25px 0;
}

.brand-icon {
    width: 43px;
    height: 43px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #18c8d0, #2875ee);
    border-radius: 13px;
    font-size: 23px;
    box-shadow: 0 0 25px rgba(24, 200, 208, 0.25);
}

.brand-name {
    font-size: 1.2rem;
    font-weight: 850;
    color: white;
    letter-spacing: 1px;
}

.brand-caption {
    font-size: 0.68rem;
    color: #7e9aaf;
    letter-spacing: 2px;
}

/* ----------- ESTADO ----------- */

.status-dot {
    display: inline-block;
    height: 9px;
    width: 9px;
    background: #27d6a0;
    border-radius: 50%;
    box-shadow: 0 0 12px #27d6a0;
    margin-right: 8px;
}

.status-dot-off {
    display: inline-block;
    height: 9px;
    width: 9px;
    background: #ff5964;
    border-radius: 50%;
    box-shadow: 0 0 12px #ff5964;
    margin-right: 8px;
}

/* ----------- FORMULARIOS ----------- */

.stTextInput input,
.stNumberInput input {
    background: #10243a !important;
    color: white !important;
    border: 1px solid #28465e !important;
    border-radius: 10px !important;
}

.stButton button,
.stFormSubmitButton button {
    background: linear-gradient(100deg, #087eae, #14b8a6);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 800;
    padding: 0.65rem 1rem;
    transition: all 0.2s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    box-shadow: 0 0 22px rgba(20, 184, 166, 0.35);
    border: none;
    transform: translateY(-2px);
}

/* ----------- SEPARADORES ----------- */

hr {
    border-color: rgba(130, 180, 210, 0.15);
}

/* ----------- TEXTO SECUNDARIO ----------- */

.small-muted {
    color: #829bb0;
    font-size: 0.8rem;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def consultar_api():
    """Comprueba si la API Flask está disponible."""

    try:
        respuesta = requests.get(
            f"{API_URL}/health",
            timeout=5
        )

        return respuesta.status_code == 200

    except requests.RequestException:
        return False


def crear_grafico_riesgo(riesgo):
    """Genera un indicador circular del riesgo de fallo."""

    porcentaje = riesgo * 100

    if riesgo < 0.20:
        color = "#27d6a0"
        texto = "RIESGO BAJO"

    elif riesgo < 0.55:
        color = "#f5b942"
        texto = "RIESGO MODERADO"

    else:
        color = "#ff5964"
        texto = "RIESGO ALTO"

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=porcentaje,
            number={
                "suffix": "%",
                "font": {
                    "size": 48,
                    "color": "#f4faff"
                }
            },
            title={
                "text": texto,
                "font": {
                    "size": 16,
                    "color": color
                }
            },
            gauge={
                "axis": {
                    "range": [0, 100],
                    "tickwidth": 1,
                    "tickcolor": "#68839b",
                    "tickfont": {"color": "#91a9bd"}
                },
                "bar": {
                    "color": color,
                    "thickness": 0.25
                },
                "bgcolor": "#10243a",
                "borderwidth": 0,
                "steps": [
                    {
                        "range": [0, 20],
                        "color": "rgba(39,214,160,0.13)"
                    },
                    {
                        "range": [20, 55],
                        "color": "rgba(245,185,66,0.13)"
                    },
                    {
                        "range": [55, 100],
                        "color": "rgba(255,89,100,0.13)"
                    }
                ],
                "threshold": {
                    "line": {
                        "color": "#ffffff",
                        "width": 3
                    },
                    "thickness": 0.8,
                    "value": porcentaje
                }
            }
        )
    )

    fig.update_layout(
        height=290,
        margin=dict(l=25, r=25, t=55, b=15),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#f4faff"}
    )

    return fig


def guardar_historial(resultado, fabricante):
    """Guarda el resultado de un análisis en la sesión."""

    if "historial" not in st.session_state:
        st.session_state.historial = []

    st.session_state.historial.insert(
        0,
        {
            "fecha": datetime.now().strftime("%H:%M:%S"),
            "fabricante": fabricante,
            "riesgo": resultado["riesgo"] * 100,
            "decision": resultado["decision"]
        }
    )


# ============================================================
# BARRA LATERAL
# ============================================================

with st.sidebar:

    st.markdown("""
    <div class="brand">
        <div class="brand-icon">💽</div>
        <div>
            <div class="brand-name">UPTIME GUARD</div>
            <div class="brand-caption">DISK INTELLIGENCE</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### NAVEGACIÓN")

    seccion = st.radio(
        "Selecciona una sección",
        [
            "Dashboard",
            "Analizar disco",
            "Historial",
            "Información del sistema"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    api_online = consultar_api()

    if api_online:
        st.markdown(
            '<span class="status-dot"></span> API ONLINE',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<span class="status-dot-off"></span> API OFFLINE',
            unsafe_allow_html=True
        )

    st.caption("Versión 1.0.0")
    st.caption("Machine Learning · Random Forest")


# ============================================================
# CABECERA GENERAL
# ============================================================

st.markdown(
    '<div class="eyebrow">INTELLIGENT DISK MONITORING SYSTEM</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-title">Uptime Guard<span style="color:#21c9cf">.</span></div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-subtitle">'
    'Monitoriza la salud de tus discos duros y anticipa posibles fallos '
    'mediante inteligencia artificial.'
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# ============================================================
# DASHBOARD
# ============================================================

if seccion == "Dashboard":

    st.markdown("## Centro de operaciones")

    col1, col2, col3 = st.columns(3)

    
    with col1:
        if api_online:
            st.markdown("""
            <div class="panel">
                <div class="panel-label">ESTADO DE LA API</div>
                <div class="panel-value" style="color:#27d6a0">
                    ONLINE
                </div>
                <div class="panel-description">
                    Servicio de predicción disponible
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="panel">
                <div class="panel-label">ESTADO DE LA API</div>
                <div class="panel-value" style="color:#ff5964">
                    OFFLINE
                </div>
                <div class="panel-description">
                    Servicio no disponible
                </div>
            </div>
            """, unsafe_allow_html=True)


    with col2:
        total = len(st.session_state.get("historial", []))

        st.markdown(f"""
        <div class="panel">
            <div class="panel-label">ANÁLISIS REALIZADOS</div>
            <div class="panel-value">{total}</div>
            <div class="panel-description">
                Análisis durante esta sesión
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="panel">
            <div class="panel-label">MODELO PREDICTIVO</div>
            <div class="panel-value">RANDOM FOREST</div>
            <div class="panel-description">
                Clasificación mediante Machine Learning
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.divider()

    st.markdown("### Actividad reciente")

    historial = st.session_state.get("historial", [])

    if historial:

        df_historial = pd.DataFrame(historial)

        fig = px.bar(
            df_historial,
            x="fecha",
            y="riesgo",
            color="decision",
            hover_data=["fabricante"],
            labels={
                "fecha": "Hora del análisis",
                "riesgo": "Riesgo (%)",
                "decision": "Diagnóstico"
            },
            color_discrete_map={
                "OK": "#27d6a0",
                "Vigilar": "#f5b942",
                "Sustituir": "#ff5964"
            }
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#dceaf5",
            yaxis_range=[0, 100],
            height=330
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            df_historial,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.markdown("""
        <div class="panel">
            <div class="panel-value">Sin actividad todavía</div>
            <div class="panel-description">
                Realiza tu primer análisis para comenzar a generar
                información sobre tus discos.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        st.info("Accede a «Analizar disco» para realizar tu primera predicción.")


# ============================================================
# ANALIZAR DISCO
# ============================================================

elif seccion == "Analizar disco":

    st.markdown("## Diagnóstico inteligente")

    st.markdown(
        "Introduce los parámetros SMART del disco que quieres analizar. "
        "El modelo estimará su probabilidad de fallo durante los próximos 30 días."
    )

    st.write("")

    with st.form("formulario_disco"):

        st.markdown("### Identificación del dispositivo")

        fabricante = st.text_input(
            "Fabricante",
            value="Seagate",
            placeholder="Ej. Seagate"
        )

        st.divider()

        st.markdown("### Parámetros SMART")

        col1, col2 = st.columns(2)

        with col1:
            reasignados = st.number_input(
                "SMART 5 · Sectores reasignados",
                min_value=0,
                value=0,
                step=1,
                help="Sectores que el disco ha tenido que reasignar."
            )

        with col2:
            pendientes = st.number_input(
                "SMART 197 · Sectores pendientes",
                min_value=0,
                value=0,
                step=1,
                help="Sectores inestables pendientes de reasignación."
            )

        st.write("")

        analizar = st.form_submit_button(
            "⚡ EJECUTAR DIAGNÓSTICO",
            use_container_width=True
        )

    if analizar:

        if not fabricante.strip():

            st.error("Debes introducir un fabricante.")

        elif not api_online:

            st.error("No se puede conectar con la API Flask.")

        else:

            datos = {
                "fabricante": fabricante.strip(),
                "smart_5_raw": int(reasignados),
                "smart_197_raw": int(pendientes)
            }

            with st.spinner("Analizando parámetros del disco..."):

                try:

                    respuesta = requests.post(
                        f"{API_URL}/predict",
                        json=datos,
                        timeout=30
                    )

                    if respuesta.status_code == 200:

                        resultado = respuesta.json()

                        riesgo = float(resultado["riesgo"])
                        decision = resultado["decision"]

                        if not 0 <= riesgo <= 1:
                            raise ValueError("La API ha devuelto un riesgo fuera del intervalo esperado.")

                        if decision not in ["OK", "Vigilar", "Sustituir"]:
                            raise ValueError("La API ha devuelto un diagnóstico desconocido.")

                        guardar_historial(resultado, fabricante)

                        st.session_state.ultimo_resultado = {
                            "resultado": resultado,
                            "fabricante": fabricante
                        }

                    else:

                        try:
                            mensaje = respuesta.json().get(
                                "error",
                                "Error desconocido"
                            )
                        except ValueError:
                            mensaje = "Respuesta no válida de la API"

                        st.error(
                            f"Error {respuesta.status_code}: {mensaje}"
                        )

                except (requests.RequestException, ValueError, KeyError, TypeError) as error:

                    st.error(f"No se ha podido completar el análisis: {error}")

    # Mostrar el último resultado incluso después de un rerun.

    ultimo = st.session_state.get("ultimo_resultado")

    if ultimo:

        resultado = ultimo["resultado"]
        fabricante_resultado = ultimo["fabricante"]

        riesgo = float(resultado["riesgo"])
        decision = resultado["decision"]

        st.divider()

        st.markdown("## Resultado del diagnóstico")

        col_grafico, col_info = st.columns([1.1, 1])

        with col_grafico:

            st.plotly_chart(
                crear_grafico_riesgo(riesgo),
                use_container_width=True
            )

        with col_info:

            st.markdown("### Evaluación del dispositivo")

            st.markdown(f"""
            <div class="panel">
                <div class="panel-label">FABRICANTE</div>
                <div class="panel-value">{fabricante_resultado}</div>
                <div class="panel-description">
                    Dispositivo analizado
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.write("")

            if decision == "OK":

                st.success("ESTADO: OK")
                st.markdown("El modelo clasifica el riesgo como bajo.")

            elif decision == "Vigilar":

                st.warning("ESTADO: VIGILAR")
                st.markdown("Conviene realizar un seguimiento del dispositivo.")

            else:

                st.error("ESTADO: SUSTITUIR")
                st.markdown(
                    "El modelo clasifica el riesgo como alto. "
                    "Conviene revisar el dispositivo y valorar su sustitución."
                )

        st.markdown("### Interpretación del riesgo")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""
            <div class="panel">
                <div style="color:#27d6a0;font-weight:800">0–19,9 %</div>
                <div class="panel-value">OK</div>
                <div class="panel-description">Riesgo bajo</div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div class="panel">
                <div style="color:#f5b942;font-weight:800">20–54,9 %</div>
                <div class="panel-value">Vigilar</div>
                <div class="panel-description">Riesgo moderado</div>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown("""
            <div class="panel">
                <div style="color:#ff5964;font-weight:800">55–100 %</div>
                <div class="panel-value">Sustituir</div>
                <div class="panel-description">Riesgo alto</div>
            </div>
            """, unsafe_allow_html=True)

        st.caption(
            "La probabilidad es una estimación del modelo, no una garantía "
            "de que el disco vaya a fallar o a permanecer operativo."
        )

        with st.expander("Consultar datos utilizados por el modelo"):

            st.json(
                resultado.get(
                    "datos_usados",
                    resultado
                )
            )


# ============================================================
# HISTORIAL
# ============================================================

elif seccion == "Historial":

    st.markdown("## Historial de diagnósticos")

    historial = st.session_state.get("historial", [])

    if historial:

        df = pd.DataFrame(historial)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Análisis", len(df))

        with col2:
            st.metric(
                "Riesgo medio",
                f"{df['riesgo'].mean():.1f}%"
            )

        with col3:
            st.metric(
                "Riesgos altos",
                int((df["decision"] == "Sustituir").sum())
            )

        st.write("")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "riesgo": st.column_config.ProgressColumn(
                    "Riesgo estimado",
                    min_value=0,
                    max_value=100,
                    format="%.1f%%"
                )
            }
        )

        if st.button("Borrar historial de esta sesión"):

            st.session_state.historial = []
            st.rerun()

    else:

        st.info("Todavía no hay diagnósticos registrados.")


# ============================================================
# INFORMACIÓN DEL SISTEMA
# ============================================================

elif seccion == "Información del sistema":

    st.markdown("## Información del sistema")

    st.markdown("""
    Uptime Guard es un sistema de predicción de fallos de discos duros
    basado en Machine Learning.

    El objetivo es estimar el riesgo de fallo durante los próximos
    30 días a partir de atributos SMART del dispositivo.
    """)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
        <div class="panel">
            <div class="panel-label">MODELO</div>
            <div class="panel-value">Random Forest</div>
            <div class="panel-description">
                Modelo de clasificación supervisada
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <div class="panel">
            <div class="panel-label">PREDICCIÓN</div>
            <div class="panel-value">30 días</div>
            <div class="panel-description">
                Horizonte temporal del objetivo predictivo
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    st.markdown("### Variables principales del formulario")

    st.markdown("""
    | Variable | Descripción |
    |---|---|
    | Fabricante | Fabricante del disco |
    | SMART 5 | Sectores reasignados |
    | SMART 197 | Sectores pendientes |
    """)

    st.markdown("### Arquitectura")

    st.code(
        "Streamlit → API Flask → Pipeline Random Forest → Predicción",
        language="text"
    )


# ============================================================
# PIE DE PÁGINA
# ============================================================

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        color:#607d94;
        font-size:0.78rem;
        padding:15px;
        letter-spacing:1px;
    ">
        UPTIME GUARD · DISK INTELLIGENCE SYSTEM<br>
        POWERED BY MACHINE LEARNING
    </div>
    """,
    unsafe_allow_html=True
)