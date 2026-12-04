import json
import streamlit as st 
import pandas as pd
import io
from streamlit.components.v1 import html  
from reglas import reglas_ruteo, MAPA_ORIGENES, PREGUNTAS_FRECUENTES
from supabase import create_client

st.set_page_config(page_title="Monitor Logístico - Liliana García", layout="wide", initial_sidebar_state="expanded")


# ==========================================
# CONEXIÓN A SUPABASE (TABLA NOTAS_SVC_2)
# ==========================================
@st.cache_resource
def init_supabase():
    try:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]
        return create_client(url, key)
    except Exception:
        return None

supabase = init_supabase()

def obtener_notas_svc_2():
    if not supabase:
        return []
    try:
        response = supabase.table("notas_svc_2").select("*").execute()
        return response.data if response.data else []
    except Exception as e:
        st.error(f"Error Supabase: {e}")
        return []


# 🟢 PRUEBA DE CONEXIÓN Y LECTURA DIRECTA
notas_test = obtener_notas_svc_2()
st.sidebar.write("🔍 **Prueba BD Supabase:**", notas_test)


def guardar_nota_bd(svc, contenido):
    if not supabase:
        return False
    try:
        supabase.table("notas_svc_2").upsert({
            "svc": svc.upper().strip(), 
            "contenido": contenido.strip()
        }, on_conflict="svc").execute()
        return True
    except Exception:
        return False

# 🟢 DIÁLOGO NATIVO DE STREAMLIT (SEGURIDAD Y CONEXIÓN DIRECTA)
@st.dialog("📝 AGREGAR INFORMACIÓN DE SVC")
def abrir_modal_notas():
    st.write("Escribe el SVC y la nota adicional que debe considerar el asistente.")
    input_svc = st.text_input("SVC / Tema:", placeholder="Ej. SJA1")
    input_nota = st.text_area("Información Adicional:", placeholder="Escribe la información aquí...")
    
    if st.button("💾 GUARDAR EN BASE DE DATOS", use_container_width=True):
        if not input_svc or not input_nota:
            st.warning("⚠️ Completa todos los campos antes de guardar.")
        else:
            exito = guardar_nota_bd(input_svc, input_nota)
            if exito:
                st.success(f"✅ ¡Guardado exitosamente para {input_svc.upper()}!")
                st.rerun()
            else:
                st.error("❌ Error al conectar con Supabase.")



# ==========================================
# ESTADO Y CONTROL DEL MODO FLOTANTE
# ==========================================
if "flotar_activo" not in st.session_state:
    st.session_state.flotar_activo = False

def toggle_flotar():
    st.session_state.flotar_activo = not st.session_state.flotar_activo

if st.session_state.flotar_activo:
    st.markdown("""
        <style>
            div[data-testid="stHorizontalBlock"]:has(> div:has(h3)), 
            div.element-container:has(div.stMetric),
            div.element-container:has(text),
            div[data-testid="stHorizontalBlock"] button:not(:has(p:contains("FLOTAR"))),
            .row-widget.stButton:not(:has(button:contains("FLOTAR"))) {
                display: none !important;
            }

            table, div[data-testid="stTable"], .js-plotly-plot {
                max-height: 380px !important;
                overflow-y: auto !important;
                display: block !important;
            }
        </style>
    """, unsafe_allow_html=True)





# ==========================================
# CSS GENERAL + ESTILO DE VENTANA FLOTANTE
# ==========================================

st.markdown("""
<style>


.block-container {
    padding: 0rem !important;
}

footer,
#MainMenu,
header {
    visibility: hidden;
}

body {
    background-color: #25282b;
}

.poligono-bloque {
    letter-spacing: -0.2px;
    white-space: nowrap;
    zoom: 0.95;
}

#contenedor-padre {
    display: flex;
    flex-direction: column;
}

.delta {
    display: none !important;
}

#visor {
    padding-right: 210px !important;
    box-sizing: border-box;
}

.tabla-flota-reducida {
    max-width: 80% !important;
    margin-left: 0 !important;
    margin-right: auto;
}

table {
    table-layout: fixed;
    width: 100%;
    word-wrap: break-word;
}

@media (max-width: 1200px) {
    .calc-row td,
    .calc-row select,
    .calc-row span {
        font-size: 12px !important;
    }
}

@media screen and (-webkit-min-device-pixel-ratio:0) {
    .poligono-bloque {
        zoom: 0.95;
    }
}

/* Ocultar barra de scroll en el contenedor de celdas */
#contenedor-celdas-2pct::-webkit-scrollbar {
    display: none;
}
#contenedor-celdas-2pct {
    -ms-overflow-style: none;  /* IE and Edge */
    scrollbar-width: none;  /* Firefox */
}



/* 🟢 TAMAÑO MÁS PEQUEÑO ÚNICAMENTE PARA EL PLACEHOLDER DE LA CALCULADORA */
#calc-div-num1::placeholder,
#calc-div-num2::placeholder {
    font-size: 15px !important;
    font-weight: 600 !important;
    color: #94a3b8 !important;
}



.in-unidad-nombre {
    width: 100% !important;
    box-sizing: border-box !important;
    padding: 8px 10px !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    color: #0f172a !important;
    border: none !important;
    border-bottom: 2px solid #cbd5e1 !important;
    background: #f8fafc !important;
    outline: none !important;
    border-radius: 4px !important;
    height: 38px !important;
}


/* ============================================================
   🟨 ASISTENTE DE RUTEO — ESTILO CONTRASTE GRAFITO / MELI PRO (RESPONSIVE)
   ============================================================ */

/* 🟢 FIX DE VISIBILIDAD DE TEXTO EN CAMPOS DE ENTRADA (text_input) DEL ASISTENTE */
div[data-testid="stExpander"] div[data-testid="stTextInput"] input {
    color: #ffffff !important;                   /* Color del texto mientras escribes */
    -webkit-text-fill-color: #ffffff !important; /* Fuerza el color en navegadores WebKit */
    background-color: #121417 !important;        /* Fondo oscuro de alto contraste */
    border: 1.5px solid #0f766e !important;      /* Borde turquesa legible */
    border-radius: 8px !important;
    font-weight: 700 !important;
}

/* Color del texto de la etiqueta superior (Label) */
div[data-testid="stExpander"] div[data-testid="stTextInput"] label {
    color: #cbd5e1 !important;
    -webkit-text-fill-color: #cbd5e1 !important;
    font-weight: 700 !important;
}

/* Color del texto sugerido (Placeholder) */
div[data-testid="stExpander"] div[data-testid="stTextInput"] input::placeholder {
    color: #94a3b8 !important;
    -webkit-text-fill-color: #94a3b8 !important;
}


/* Contenedor Flotante Adaptable */
div[data-testid="stExpander"] {
    position: fixed !important;
    bottom: 10px !important;
    right: 10px !important;
    
    /* 🟢 ANCHO FLUIDO: Se adapta automáticamente si achicas la pantalla */
    width: calc(100% - 20px) !important;
    max-width: 560px !important;
    
    margin: 0 !important;
    z-index: 999999 !important;
    border-radius: 18px !important;
    overflow: hidden !important;
    background: #1e2022 !important;
    border: 1.5px solid #34383d !important;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.45), 0 4px 12px rgba(0, 0, 0, 0.25) !important;
    box-sizing: border-box !important;
}

/* Fondo del cuerpo interno del Expander */
div[data-testid="stExpander"] > div[role="group"] {
    background: #1e2022 !important;
    max-height: calc(85vh - 60px) !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
    padding: 10px !important;
    box-sizing: border-box !important;
}

/* Header Estilo Mercado Libre (Amarillo Brillante) */
div[data-testid="stExpander"] summary {
    background: linear-gradient(135deg, #FFE600 0%, #FFCC00 100%) !important;
    padding: 12px 18px !important;
    border-radius: 16px !important;
    min-height: 52px !important;
    border: none !important;
    box-shadow: 0 3px 10px rgba(0, 0, 0, 0.3) !important;
}

/* Texto del Header */
div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary p,
div[data-testid="stExpander"] summary span {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    font-weight: 900 !important;
    font-size: 1.05rem !important;
    letter-spacing: 0.3px !important;
}

/* Icono del expander */
div[data-testid="stExpander"] summary svg {
    color: #000000 !important;
    fill: #000000 !important;
}

/* Tarjeta Neomórfica de Presentación Adaptable */
.meli-asistente-card {
    background: #282c30;
    border-radius: 14px;
    padding: 12px;
    border: 1px solid #3e444b;
    box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    margin-bottom: 12px;
    width: 100% !important;
    box-sizing: border-box !important;
}

.meli-pill-tag {
    background: #fff3e0;
    color: #e65100;
    font-size: 10px;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 12px;
    display: inline-block;
}

.meli-stat-box {
    background: #181a1b;
    border: 1px solid #34383d;
    border-radius: 8px;
    padding: 6px 10px;
    text-align: center;
}

/* 🟢 BOTONES FLEXIBLES: Permiten salto de línea para no cortarse al estrechar */
div[data-testid="stExpander"] div[data-testid="stButton"] button {
    white-space: normal !important;
    word-break: break-word !important;
    height: auto !important;
    min-height: 42px !important;
    padding: 8px 12px !important;
    font-size: 13px !important;
    line-height: 1.3 !important;
}

/* Globos de Chat */
div[data-testid="stChatMessage"]:has(div[aria-label="user"]),
div[data-testid="stChatMessage"]:has([data-testid*="User"]) {
    background-color: #2D3277 !important; /* Azul Meli */
    border-radius: 12px 12px 2px 12px !important;
    padding: 10px 14px !important;
    margin: 6px 0 !important;
}

div[data-testid="stChatMessage"]:has(div[aria-label="user"]) *,
div[data-testid="stChatMessage"]:has([data-testid*="User"]) * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

div[data-testid="stChatMessage"]:has(div[aria-label="assistant"]),
div[data-testid="stChatMessage"]:has([data-testid*="Assistant"]) {
    background: #ffffff !important;
    color: #1e293b !important;
    border: 1.5px solid #FFE600 !important;
    border-radius: 12px 12px 12px 2px !important;
    padding: 12px !important;
    margin: 8px 0 !important;
    box-shadow: 0 3px 10px rgba(0, 0, 0, 0.15) !important;
}

div[data-testid="stChatMessage"]:has(div[aria-label="assistant"]) *,
div[data-testid="stChatMessage"]:has([data-testid*="Assistant"]) * {
    color: #1e293b !important;
    -webkit-text-fill-color: #1e293b !important;
}

/* 🟢 AJUSTE DE MÁXIMA COMPRESIÓN EN PANTALLAS O PANELES MUY ESTRECHOS */
@media (max-width: 600px) {
    div[data-testid="stExpander"] {
        right: 5px !important;
        bottom: 5px !important;
        width: calc(100% - 10px) !important;
    }
    .meli-stat-box {
        display: none !important;
    }
}



    /* ========================================================
       🔒 IMPORTANTE:
       VOLVEMOS A FIJAR EL GLOBO DEL ASISTENTE
       ======================================================== */

    div[data-testid="stChatMessage"]:has(div[aria-label="assistant"]),
    div[data-testid="stChatMessage"]:has([data-testid*="Assistant"]) {

        background: #ffffff !important;
        color: #334155 !important;
        color-scheme: light !important;
    }


    div[data-testid="stChatMessage"]:has(div[aria-label="assistant"]) p,
    div[data-testid="stChatMessage"]:has(div[aria-label="assistant"]) span,
    div[data-testid="stChatMessage"]:has(div[aria-label="assistant"]) div,
    div[data-testid="stChatMessage"]:has(div[aria-label="assistant"]) li,
    div[data-testid="stChatMessage"]:has(div[aria-label="assistant"]) label,

    div[data-testid="stChatMessage"]:has([data-testid*="Assistant"]) p,
    div[data-testid="stChatMessage"]:has([data-testid*="Assistant"]) span,
    div[data-testid="stChatMessage"]:has([data-testid*="Assistant"]) div,
    div[data-testid="stChatMessage"]:has([data-testid*="Assistant"]) li,
    div[data-testid="stChatMessage"]:has([data-testid*="Assistant"]) label {

        color: #334155 !important;

        -webkit-text-fill-color: #334155 !important;
    }


    div[data-testid="stChatMessage"]:has(div[aria-label="assistant"]) strong,
    div[data-testid="stChatMessage"]:has(div[aria-label="assistant"]) b,
    div[data-testid="stChatMessage"]:has([data-testid*="Assistant"]) strong,
    div[data-testid="stChatMessage"]:has([data-testid*="Assistant"]) b {

        color: #1e293b !important;

        -webkit-text-fill-color: #1e293b !important;
    }


    /* Botones también siguen grises */

    div[data-testid="stExpander"] div[data-testid="stButton"] button,
    div[data-testid="stExpander"] div[data-testid="stButton"] button * {

        color: #475569 !important;

        -webkit-text-fill-color: #475569 !important;
    }


    /* Checkboxes */

    div[data-testid="stExpander"] div[data-testid="stCheckbox"] label,
    div[data-testid="stExpander"] div[data-testid="stCheckbox"] label * {

        color: #475569 !important;

        -webkit-text-fill-color: #475569 !important;
    }
}


/* ============================================================
   ☀️ MODO CLARO
   ============================================================ */

@media (prefers-color-scheme: light) {

    div[data-testid="stExpander"] {

        background: #f8fafc !important;

        border: 1px solid #cbd5e1 !important;
    }


    div[data-testid="stExpander"] > div[role="group"] {

        background: #f8fafc !important;
    }


    .asistente-card {

        background: linear-gradient(
            135deg,
            #ffffff,
            #f0fdfa
        ) !important;

        border: 1px solid #99f6e4 !important;

        box-shadow:
            0 6px 18px rgba(15, 118, 110, 0.08) !important;
    }


    .asistente-card-title {

        color: #134e4a !important;
    }


    .asistente-card-subtitle {

        color: #64748b !important;
    }
}


/* ============================================================
   🚛 OCULTAR CONTROLES CUANDO EL PANEL ESTÁ FLOTANDO
   ============================================================ */

.fleet-floating .vista-excel-btn,
.fleet-floating .autocalcular-btn,
.fleet-floating .activas-btn,
.fleet-floating .todas-btn,
.fleet-floating .pestanas-container {

    display: none !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 🤖 ASISTENTE DE PRIORIDADES Y RESUMEN
# ==========================================
with st.expander("🤖 ¿INDICACIONES DE RUTEO? Te ayudo", expanded=False):

    # ==========================================
    # 🟨 TARJETA DE PRESENTACIÓN ESTILO ROUTING LM
    # ==========================================
    st.html("""
    <div class="meli-asistente-card">
        <!-- Banner informativo estilo avisos de plataforma -->
        <div style="background: #eef2ff; border-left: 4px solid #2D3277; padding: 8px 12px; border-radius: 6px; font-size: 11px; color: #1e1b4b; font-weight: 700; margin-bottom: 10px; display: flex; align-items: center; justify-content: space-between;">
            <span>ℹ️ <b>Monitor Logístico Active:</b> Generación de Cierre & prioridades SVC</span>
            <span class="meli-pill-tag">ROUTING 2026</span>
        </div>

        <div style="display: flex; align-items: center; justify-content: space-between;">
            <div style="display: flex; align-items: center; gap: 12px;">
                <div style="
                    width: 44px;
                    height: 44px;
                    border-radius: 10px;
                    background: #FFE600;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 22px;
                    box-shadow: 0 2px 6px rgba(0,0,0,0.1);
                ">
                    🤝
                </div>
                <div>
                    <div style="font-size: 15px; font-weight: 900; color: #2D3277; line-height: 1.1;">
                        Asistente de Ruteo
                    </div>
                    <div style="font-size: 11px; color: #64748b; font-weight: 700; margin-top: 3px;">
                        Planificación & Resúmenes de Turno
                    </div>
                </div>
            </div>

            <!-- Métricas miniatura inspiradas en el panel superior -->
            <div style="display: flex; gap: 6px;">
                <div class="meli-stat-box">
                    <span style="font-size: 9px; color: #64748b; display: block; font-weight: 800;">ESTADO</span>
                    <span style="font-size: 11px; color: #16a34a; font-weight: 900;">Online</span>
                </div>
                <div class="meli-stat-box">
                    <span style="font-size: 9px; color: #64748b; display: block; font-weight: 800;">LOGIS</span>
                    <span style="font-size: 11px; color: #2D3277; font-weight: 900;">MLM</span>
                </div>
            </div>
        </div>
    </div>
    """)
    

    st.markdown(
        "<div style='font-size:13px; color:#475569; font-weight:600; margin-bottom:8px;'>"
        "🔎 Consulta un SVC o escribe una indicación"
        "</div>",
        unsafe_allow_html=True
    )

    # Inicialización de Estados
    if "main_chat_messages" not in st.session_state:
        st.session_state.main_chat_messages = []
    if "esperando_subtipo_smx5" not in st.session_state:
        st.session_state.esperando_subtipo_smx5 = False
    if "esperando_subtipo_smx2" not in st.session_state:
        st.session_state.esperando_subtipo_smx2 = False
    if "flujo_resumen" not in st.session_state:
        st.session_state.flujo_resumen = False
    if "paso_resumen" not in st.session_state:
        st.session_state.paso_resumen = 0
    if "paso_historial" not in st.session_state:
        st.session_state.paso_historial = []
    if "data_resumen" not in st.session_state:
        st.session_state.data_resumen = {}

    with st.container(height=480):
        # 1. MOSTRAR HISTORIAL DE MENSAJES
        for idx, msg in enumerate(st.session_state.main_chat_messages):
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"], unsafe_allow_html=True)
                
                # CUESTIONARIO INTERACTIVO DENTRO DEL ÚLTIMO GLOBO DEL BOT
                if st.session_state.flujo_resumen and idx == len(st.session_state.main_chat_messages) - 1:
                    paso = st.session_state.paso_resumen

                    # PASO 1: Ciclo
                    if paso == 1:
                        st.write("👇 **¿Qué tipo de ciclo fue?:**")
                        col1, col2 = st.columns(2)
                        if col1.button("1️⃣ Uniciclo", key="btn_resumen_uniciclo", use_container_width=True):
                            st.session_state.data_resumen["ciclo"] = "Uniciclo"
                            st.session_state.paso_historial.append(1)
                            st.session_state.paso_resumen = 1.5
                            st.rerun()
                        if col2.button("2️⃣ Ciclo 1", key="btn_resumen_c1", use_container_width=True):
                            st.session_state.data_resumen["ciclo"] = "C1"
                            st.session_state.paso_historial.append(1)
                            st.session_state.paso_resumen = 1.5
                            st.rerun()

                    # PASO 1.5: Rentals e Híbridas
                    elif paso == 1.5:
                        st.write("👇 **¿Cómo se procesaron las Rentals en Centro?**")
                        if st.button("1️⃣ Se cargaron Rentals como híbridas (el sistema NO consideró todas como híbridas)", use_container_width=True):
                            st.session_state.data_resumen["rentals_hibridas"] = "parcial"
                            st.session_state.paso_historial.append(1.5)
                            st.session_state.paso_resumen = 2
                            st.rerun()
                        if st.button("2️⃣ Se cargaron Rentals como híbridas (el sistema tomó TODAS correctamente)", use_container_width=True):
                            st.session_state.data_resumen["rentals_hibridas"] = "todas"
                            st.session_state.paso_historial.append(1.5)
                            st.session_state.paso_resumen = 2
                            st.rerun()
                        if st.button("3️⃣ No aplica / Sin Rentals híbridas", use_container_width=True):
                            st.session_state.data_resumen["rentals_hibridas"] = "na"
                            st.session_state.paso_historial.append(1.5)
                            st.session_state.paso_resumen = 2
                            st.rerun()

                    # PASO 2: Unidades Dedicadas para Nodos
                    elif paso == 2:
                        st.write("👇 **Unidades dedicadas para nodos (selecciona las casillas que apliquen):**")
                        
                        u1 = st.checkbox("3.5 tons", key="chk_35")
                        u2 = st.checkbox("Delivery Cell", key="chk_del")
                        
                        unidades_elegidas = []
                        if u1:
                            unidades_elegidas.append("3.5 tons")
                        if u2:
                            unidades_elegidas.append("Delivery Cell")
                        
                        st.write("¿Logis tomó todas?")
                        col_s, col_n = st.columns(2)
                        if col_s.button("1️⃣ Sí (tomó todas)", use_container_width=True):
                            st.session_state.data_resumen["unidades_centro"] = unidades_elegidas
                            st.session_state.data_resumen["logis_tomo_todas"] = True
                            st.session_state.paso_historial.append(2)
                            st.session_state.paso_resumen = 2.5
                            st.rerun()
                        if col_n.button("2️⃣ No (dejó fuera)", use_container_width=True):
                            st.session_state.data_resumen["unidades_centro"] = unidades_elegidas
                            st.session_state.data_resumen["logis_tomo_todas"] = False
                            st.session_state.paso_historial.append(2)
                            st.session_state.paso_resumen = 2.2
                            st.rerun()

                    # PASO 2.2: Preguntar cuáles dejó fuera Logis
                    elif paso == 2.2:
                        st.write("👇 **¿Cuál o cuáles unidades dejó fuera Logis?**")
                        unis_pre = st.session_state.data_resumen.get("unidades_centro", [])
                        
                        fuera_elegidas = []
                        for i_idx, u in enumerate(unis_pre):
                            if st.checkbox(f"Dejó fuera: {u}", key=f"chk_fuera_{i_idx}"):
                                fuera_elegidas.append(u)
                        
                        if st.button("Continuar ➡️", use_container_width=True):
                            st.session_state.data_resumen["unidades_fuera"] = fuera_elegidas
                            st.session_state.paso_historial.append(2.2)
                            st.session_state.paso_resumen = 2.5
                            st.rerun()

                    # PASO 2.5: Bulk (H&B)
                    elif paso == 2.5:
                        st.write("👇 **¿Hubo Bulk (H&B)?**")
                        c1, c2 = st.columns(2)
                        if c1.button("1️⃣ Sí", use_container_width=True):
                            st.session_state.data_resumen["hubo_bulk"] = True
                            st.session_state.paso_historial.append(2.5)
                            st.session_state.paso_resumen = 3
                            st.rerun()
                        if c2.button("2️⃣ No", use_container_width=True):
                            st.session_state.data_resumen["hubo_bulk"] = False
                            st.session_state.paso_historial.append(2.5)
                            st.session_state.paso_resumen = 3
                            st.rerun()

                    # PASO 3: Dropeo de Nodos
                    elif paso == 3:
                        st.write("👇 **¿Hubo dropeo de nodos?**")
                        c1, c2 = st.columns(2)
                        if c1.button("1️⃣ Sí", use_container_width=True):
                            st.session_state.data_resumen["dropeo_nodos"] = True
                            st.session_state.paso_historial.append(3)
                            st.session_state.paso_resumen = 3.5
                            st.rerun()
                        if c2.button("2️⃣ No", use_container_width=True):
                            st.session_state.data_resumen["dropeo_nodos"] = False
                            st.session_state.data_resumen["dropeo_restriccion"] = False
                            st.session_state.paso_historial.append(3)
                            st.session_state.paso_resumen = 4
                            st.rerun()

                    # PASO 3.5: Dropeo por Restricción
                    elif paso == 3.5:
                        st.write("👇 **¿En la contingencia hubo dropeo de IDs por restricción?**")
                        c1, c2 = st.columns(2)
                        if c1.button("1️⃣ Sí", use_container_width=True):
                            st.session_state.data_resumen["dropeo_restriccion"] = True
                            st.session_state.paso_historial.append(3.5)
                            st.session_state.paso_resumen = 4
                            st.rerun()
                        if c2.button("2️⃣ No", use_container_width=True):
                            st.session_state.data_resumen["dropeo_restriccion"] = False
                            st.session_state.paso_historial.append(3.5)
                            st.session_state.paso_resumen = 4
                            st.rerun()

                    # PASO 4: Alchichica AM0
                    elif paso == 4:
                        st.write("👇 **¿Se cargó Alchichica ND en AM0?**")
                        c1, c2 = st.columns(2)
                        if c1.button("1️⃣ Sí", use_container_width=True):
                            st.session_state.data_resumen["alchichica"] = True
                            st.session_state.paso_historial.append(4)
                            st.session_state.paso_resumen = 4.5
                            st.rerun()
                        if c2.button("2️⃣ No", use_container_width=True):
                            st.session_state.data_resumen["alchichica"] = False
                            st.session_state.paso_historial.append(4)
                            st.session_state.paso_resumen = 4.6
                            st.rerun()

                    # PASO 4.5: Unidades Alchichica
                    elif paso == 4.5:
                        st.write("👇 **¿Con qué unidades se cargó Alchichica ND en AM0?**")
                        if st.button("1️⃣ Con 2 Small Van MLP", use_container_width=True):
                            st.session_state.data_resumen["alchichica_tipo"] = "2sv"
                            st.session_state.paso_historial.append(4.5)
                            st.session_state.paso_resumen = 4.6
                            st.rerun()
                        if st.button("2️⃣ Con 2 Large Van MLP", use_container_width=True):
                            st.session_state.data_resumen["alchichica_tipo"] = "2lv"
                            st.session_state.paso_historial.append(4.5)
                            st.session_state.paso_resumen = 4.6
                            st.rerun()
                        if st.button("3️⃣ Otra configuración", use_container_width=True):
                            st.session_state.data_resumen["alchichica_tipo"] = "otra"
                            st.session_state.paso_historial.append(4.5)
                            st.session_state.paso_resumen = 4.6
                            st.rerun()

                    # PASO 4.6: Asignaciones Incorrectas a Polígonos (CON PREFIJO DE HERRAMIENTA)
                    elif paso == 4.6:
                        st.write("👇 **¿La herramienta asignó unidades a polígonos que no corresponden?**")
                        
                        # 1. Casilla rápida Rentals
                        chk_rentals_err = st.checkbox("👉 De nuevo la herramienta asignó Rentals a polígonos foráneos.", key="chk_rentals_foraneos")
                        
                        # 2. Casilla y selector para Media Milla
                        chk_mm_err = st.checkbox("👉 De nuevo la herramienta asignó Media Milla a un plan específico:", key="chk_mm_especifico")
                        plan_mm_sel = ""
                        if chk_mm_err:
                            plan_mm_sel = st.selectbox(
                                "Selecciona el plan donde se asignó la Media Milla:",
                                [
                                    "ACTOPAN", "CENTRO 1", "CENTRO 2", "EJA1 SP", "MISANTLA", "NAOLINCO", 
                                    "PEROTE", "TEZUITLAN", "TLALTETELA", "TRAPICHE", "TUZAMAPA", "XICO",
                                    "OTRO PLAN"
                                ],
                                key="sel_plan_mm"
                            )
                            if plan_mm_sel == "OTRO PLAN":
                                plan_mm_sel = st.text_input("Escribe el nombre del plan:", key="in_plan_mm_custom")

                        # 3. Campo de texto para otro error cualquiera
                        txt_custom_err = st.text_input("✍️ Escribe otra unidad/error adicional (opcional):", key="in_error_custom")
                        
                        if st.button("Continuar a uso de flota ➡️️", use_container_width=True):
                            errores_asig = []
                            
                            if chk_rentals_err:
                                errores_asig.append("👉 De nuevo la herramienta asignó Rentals a polígonos foráneos.")
                                
                            if chk_mm_err and plan_mm_sel:
                                errores_asig.append(f"👉 De nuevo la herramienta asignó Media Milla al plan {plan_mm_sel.upper().strip()}.")
                                
                            if txt_custom_err.strip():
                                msg_custom = txt_custom_err.strip() if txt_custom_err.strip().startswith("👉") else f"👉 {txt_custom_err.strip()}"
                                errores_asig.append(msg_custom)
                                
                            st.session_state.data_resumen["lista_errores_asig"] = errores_asig
                            st.session_state.paso_historial.append(4.6)
                            st.session_state.paso_resumen = 4.8
                            st.rerun()


                    
                    # PASO 4.8: Flotas utilizadas en su totalidad (NUEVA LÓGICA CON CHECKBOXES)
                    elif paso == 4.8:
                        st.write("👇 **¿Qué unidades se usaron en su totalidad? (selecciona las casillas que apliquen):**")
                        
                        chk_mlp = st.checkbox("🚛 MLP", key="chk_flota_mlp")
                        chk_rental = st.checkbox("🚙 Rentals", key="chk_flota_rental")
                        chk_crowd = st.checkbox("🚗 Crowd / Cars", key="chk_flota_crowd")
                        
                        flotas_completas = []
                        if chk_mlp:
                            flotas_completas.append("MLP")
                        if chk_rental:
                            flotas_completas.append("Rentals")
                        if chk_crowd:
                            flotas_completas.append("Crowd")
                        
                        if st.button("Continuar al día del ruteo ➡️", use_container_width=True):
                            st.session_state.data_resumen["flotas_completas"] = flotas_completas
                            st.session_state.paso_historial.append(4.8)
                            st.session_state.paso_resumen = 5
                            st.rerun()

                    # PASO 5: Día y Generación Final
                    elif paso == 5:
                        st.write("👇 **Día del ruteo:**")
                        dia_sel = st.selectbox(
                            "Selecciona:",
                            ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"],
                            index=3
                        )
                        
                        if st.button("🚀 Generar Resumen", use_container_width=True):
                            d = st.session_state.data_resumen
                            ciclo_txt = d.get("ciclo", "C1")
                            
                            unis = d.get("unidades_centro", [])
                            logis_tomo_todas = d.get("logis_tomo_todas", True)
                            unis_fuera = d.get("unidades_fuera", [])

                            # 1. Rentals Híbridas
                            rentals_mode = d.get("rentals_hibridas", "na")
                            if rentals_mode == "parcial":
                                texto_rentals = "📌 Se cargaron las Rentals como híbridas en Centro, pero el sistema no las consideró todas como híbridas."
                            elif rentals_mode == "todas":
                                texto_rentals = "📌 Se cargaron las Rentals como híbridas en Centro correctamente."
                            else:
                                texto_rentals = ""

                            # 2. Construcción del texto de unidades
                            if not unis:
                                texto_unidades = ""
                            elif logis_tomo_todas or not unis_fuera:
                                texto_unidades = "👉 Unidades 3.5 tons y Delivery Cell: se asignaron al polígono de Centro, logis tomó ambas."
                            elif len(unis_fuera) == len(unis):
                                texto_unidades = "👉 Unidades 3.5 tons y Delivery Cell: se asignaron al polígono de Centro, logis dejó fuera ambas."
                            else:
                                fuera_str = " y ".join([", ".join(unis_fuera[:-1]), unis_fuera[-1]]) if len(unis_fuera) > 1 else unis_fuera[0]
                                texto_unidades = f"👉 Unidades 3.5 tons y Delivery Cell: se asignaron al polígono de Centro, logis dejó fuera la {fuera_str}."

                            # 3. Construcción del texto de dropeo
                            if d.get("dropeo_nodos", False):
                                if d.get("dropeo_restriccion", False):
                                    texto_dropeo = "👉 Hubo dropeo de nodo y se cargó en contingencia (logis nos dejó fuera ids por zona de restricción)."
                                else:
                                    texto_dropeo = "👉 Hubo dropeo de nodo y se cargó en contingencia."
                            else:
                                texto_dropeo = "👉 No hubo dropeo de nodo."

                            # 4. Construcción del texto de Alchichica
                            if d.get("alchichica", False):
                                tipo_al = d.get("alchichica_tipo", "2sv")
                                if tipo_al == "2sv":
                                    texto_alchichica = "🚛 Se cargó plan de Alchichica ND en AM0 con 2 unidades Small Van MLP."
                                elif tipo_al == "2lv":
                                    texto_alchichica = "🚛 Se cargó plan de Alchichica ND en AM0 con 2 unidades Large Van MLP."
                                else:
                                    texto_alchichica = "🚛 Se cargó plan de Alchichica ND en AM0."
                            else:
                                texto_alchichica = ""

                            # 5. Errores de asignación de la herramienta (Lectura de lista)
                            errores_asig_lista = d.get("lista_errores_asig", [])

                            # 6. Bulk y Flota Usada en su totalidad (LÓGICA ACTUALIZADA)
                            texto_bulk = "📦 Se asignó H&B para el volumen Bulk." if d.get("hubo_bulk", False) else ""
                            
                            flotas_sel = d.get("flotas_completas", [])
                            if flotas_sel:
                                if len(flotas_sel) == 3:
                                    texto_flota = "🚨🚛 Usamos la flota en su totalidad (MLP, Rentals y Crowd)."
                                elif len(flotas_sel) == 2:
                                    texto_flota = f"🚨🚛 Usamos la flota de {flotas_sel[0]} y {flotas_sel[1]} en su totalidad."
                                else:
                                    texto_flota = f"🚨🚛 Usamos la flota de {flotas_sel[0]} en su totalidad."
                            else:
                                texto_flota = ""

                            # Ensamble del reporte final (SE QUEDA EXACTAMENTE IGUAL)
                            lineas_html = [
                                f"Resumen de ruteo team:<br><br>",
                                "📌 Se trabajó con el volumen disponible al momento de iniciar el ruteo.<br>"
                            ]
                            
                            if texto_rentals:
                                lineas_html.append(f"{texto_rentals}<br>")
                            if texto_unidades:
                                lineas_html.append(f"{texto_unidades}<br>")
                            if texto_bulk:
                                lineas_html.append(f"{texto_bulk}<br>")
                            if texto_dropeo:
                                lineas_html.append(f"{texto_dropeo}<br>")
                            if texto_alchichica:
                                lineas_html.append(f"{texto_alchichica}<br>")
                            if errores_asig_lista:
                                for err_item in errores_asig_lista:
                                    lineas_html.append(f"{err_item}<br>")
                            if texto_flota:
                                lineas_html.append(f"{texto_flota}<br>")

                            lineas_html.append(f"📌 Se usaron los parámetros establecidos para {ciclo_txt} del día {dia_sel}.<br><br>")
                            lineas_html.append("<b>¡Excelente turno! 👋</b>")

                            resumen_final = "".join(lineas_html)

                            # Resetear flujo
                            st.session_state.flujo_resumen = False
                            st.session_state.paso_resumen = 0
                            st.session_state.paso_historial = []
                            st.session_state.main_chat_messages.append({"role": "assistant", "content": resumen_final})
                            st.rerun()

                    # 🔙 BOTÓN DE VOLVER / CORREGIR PASO ANTERIOR
                    if len(st.session_state.paso_historial) > 0 and paso > 1:
                        st.markdown("---")
                        if st.button("↩️ Volver al paso anterior / Corregir", key="btn_atras_resumen"):
                            st.session_state.paso_resumen = st.session_state.paso_historial.pop()
                            st.rerun()


        # 2. OPCIONES INTERACTIVAS SMX5
        if st.session_state.esperando_subtipo_smx5:
            with st.chat_message("assistant"):
                st.write("👇 **Selecciona una opción o escribe 1 ó 2:**")
                col1, col2 = st.columns(2)
                eleccion_btn = None
                with col1:
                    if st.button("1️⃣ Extendido", key="btn_smx5_1", use_container_width=True):
                        eleccion_btn = "1"
                with col2:
                    if st.button("2️⃣ Precarga", key="btn_smx5_2", use_container_width=True):
                        eleccion_btn = "2"

                if eleccion_btn:
                    st.session_state.esperando_subtipo_smx5 = False
                    if eleccion_btn == "1":
                        st.session_state.main_chat_messages.append({"role": "user", "content": "1️⃣ Extendido"})
                        st.session_state.main_chat_messages.append({"role": "assistant", "content": reglas_ruteo["smx5_extendido"]})
                    else:
                        st.session_state.main_chat_messages.append({"role": "user", "content": "2️⃣ Precarga"})
                        st.session_state.main_chat_messages.append({"role": "assistant", "content": reglas_ruteo["smx5_precarga"]})
                    st.rerun()

        # 2.1 OPCIONES INTERACTIVAS SMX2
        if st.session_state.esperando_subtipo_smx2:
            with st.chat_message("assistant"):
                st.write("👇 **Selecciona una opción o escribe 1 ó 2:**")
                col1, col2 = st.columns(2)
                eleccion_btn_smx2 = None
                with col1:
                    if st.button("1️⃣ Extendido", key="btn_smx2_1", use_container_width=True):
                        eleccion_btn_smx2 = "1"
                with col2:
                    if st.button("2️⃣ Precarga", key="btn_smx2_2", use_container_width=True):
                        eleccion_btn_smx2 = "2"

                if eleccion_btn_smx2:
                    st.session_state.esperando_subtipo_smx2 = False
                    if eleccion_btn_smx2 == "1":
                        st.session_state.main_chat_messages.append({"role": "user", "content": "1️⃣ Extendido"})
                        st.session_state.main_chat_messages.append({"role": "assistant", "content": reglas_ruteo.get("smx2_extendido", "Sin información para SMX2 Extendido.")})
                    else:
                        st.session_state.main_chat_messages.append({"role": "user", "content": "2️⃣ Precarga"})
                        st.session_state.main_chat_messages.append({"role": "assistant", "content": reglas_ruteo.get("smx2_precarga", "Sin información para SMX2 Precarga.")})
                    st.rerun()

        # 3. CAMPO DE ENTRADA AL FINAL
        if query_main := st.chat_input("✏️ Escribe tu consulta...", key="main_chat_input"):
            st.session_state.main_chat_messages.append({"role": "user", "content": query_main})
            query_lower = query_main.lower().strip()

            # A) RESUMEN O CIERRE
            if "resumen" in query_lower or "cierre" in query_lower or "ciere" in query_lower:
                st.session_state.flujo_resumen = True
                st.session_state.paso_resumen = 1
                st.session_state.paso_historial = []
                st.session_state.data_resumen = {}
                st.session_state.main_chat_messages.append({
                    "role": "assistant", 
                    "content": "📋 **Generador de Cierre.** Responde seleccionando las opciones de abajo:"
                })
                st.rerun()

            # B) FLUJO INTERACTIVO SMX5
            elif st.session_state.esperando_subtipo_smx5:
                st.session_state.esperando_subtipo_smx5 = False
                if "extendido" in query_lower or "1" in query_lower:
                    respuesta_main = reglas_ruteo["smx5_extendido"]
                elif "precarga" in query_lower or "2" in query_lower:
                    respuesta_main = reglas_ruteo["smx5_precarga"]
                else:
                    respuesta_main = "⚠️ Opción no válida. Consulta escribiendo **SMX5** nuevamente."

            # B.1) FLUJO INTERACTIVO SMX2
            elif st.session_state.esperando_subtipo_smx2:
                st.session_state.esperando_subtipo_smx2 = False
                if "extendido" in query_lower or "1" in query_lower:
                    respuesta_main = reglas_ruteo.get("smx2_extendido", "Sin información para SMX2 Extendido.")
                elif "precarga" in query_lower or "2" in query_lower:
                    respuesta_main = reglas_ruteo.get("smx2_precarga", "Sin información para SMX2 Precarga.")
                else:
                    respuesta_main = "⚠️ Opción no válida. Consulta escribiendo **SMX2** nuevamente."

            # C) DETECCION ESPECIFICA SMX5
            elif query_lower == "smx5":
                st.session_state.esperando_subtipo_smx5 = True
                respuesta_main = "🔍 Detecté **SMX5**. ¿De cuál requieres las prioridades?\n\n1️⃣ **Extendido**\n2️⃣ **Precarga**\n\n*(Elige dando clic en los botones superiores o escribe 1 ó 2)*"

            # C.1) DETECCION ESPECIFICA SMX2
            elif query_lower == "smx2":
                st.session_state.esperando_subtipo_smx2 = True
                respuesta_main = "🔍 Detecté **SMX2**. ¿De cuál requieres las prioridades?\n\n1️⃣ **Extendido**\n2️⃣ **Precarga**\n\n*(Elige dando clic en los botones superiores o escribe 1 ó 2)*"

            # D) BUSCADOR INTELIGENTE LOCAL CON NOTAS DE SUPABASE
            else:
                partes_respuesta = []

                # 🟢 1. CONSULTA A SUPABASE (TABLA NOTAS_SVC_2)
                notas_bd = obtener_notas_svc_2()
                if notas_bd:
                    notas_encontradas = []
                    for n in notas_bd:
                        svc_raw = n.get("svc", "") or ""
                        svc_bd = str(svc_raw).strip().lower()
                        contenido_bd = str(n.get("contenido", "") or "").strip()
                        
                        if svc_bd and (svc_bd in query_lower or query_lower in svc_bd):
                            svc_nombre = str(svc_raw).upper()
                            contenido_formateado = contenido_bd.replace("\n", "<br>")
                            texto_nota = f"• **{svc_nombre}:**<br>{contenido_formateado}"
                            notas_encontradas.append(texto_nota)
                    
                    if notas_encontradas:
                        bloque_notas = "📝 **Notas adicionales registradas en BD:**<br><br>" + "<br><br>".join(notas_encontradas)
                        partes_respuesta.append(bloque_notas)

                # 2. BÚSQUEDA EN MAPA OPERATIVO (ORIGEN Y VALIDACIÓN)
                svc_mapa = None
                for key in MAPA_ORIGENES.keys():
                    if key in query_lower:
                        svc_mapa = key
                        break

                if svc_mapa:
                    info = MAPA_ORIGENES[svc_mapa]
                    origen_tag = f"<span style='background-color: #e2e8f0; color: #0f172a; padding: 2px 8px; border-radius: 4px; font-weight: bold; font-family: monospace;'>{info['origen']}</span>"
                    
                    bloque_mapa = (
                        f"📍 **Origen y Validación para {svc_mapa.upper()}:**\n\n"
                        f"* 🗺️ **Región:** Región {info['region']}\n"
                        f"* 🏢 **Origen(es) On Way:** {origen_tag}\n"
                        f"* ✅ **Validación requerida:** {info['val']}\n\n"
                        f"*(Nota: Si el SVC solicita agregar blancos, se anexan)*"
                    )
                    partes_respuesta.append(bloque_mapa)

                # 3. BÚSQUEDA EN PREGUNTAS FRECUENTES
                coincidencias_faq = []

                if any(w in query_lower for w in ["golden rules", "golden rule", "golden", "reglas de oro", "reglas oro"]):
                    url_imagen_golden = "https://drive.google.com/thumbnail?id=1qGgyPVp5_t0Kd69ut9oIQEt0CmuFzjY7&sz=w1000"
                    texto_golden = (
                        "📜 **GOLDEN RULES DE ROUTING LM**<br><br>"
                        "1. **Horario:** Iniciar el ruteo únicamente con el *Routing Clock*. No esperar autorizaciones ni 'GO'.<br>"
                        "2. **Volumen:** Rutear solo volumen de *Logistics* y *Forms* hasta 1 min antes. Cero fuentes externas (WhatsApp).<br>"
                        "3. **Flota:** Usar exclusivamente la flota cargada en *Schedule* (o del mismo día de la semana pasada si está vacío).<br>"
                        "4. **Capacidad:** No superar la capacidad de *OUTR*. Si falta:<br>"
                        "   • **OTR** $\\rightarrow$ *sideline* con fecha futura.<br>"
                        "   • **UTR** $\\rightarrow$ descartar un *Linehaul*.<br>"
                        "5. **Bitácora:** Llenar la bitácora inmediatamente después de cada ruteo.<br>"
                        "6. **Comunicación:** Notificar inicio y fin únicamente por el grupo de Google Chat del SVC.<br>"
                        "7. **Playbook:** Cumplir siempre parámetros, restricciones, polígonos y prioridades.<br>"
                        "8. **Callouts:** Avisar de inmediato al supervisor directo si surge un problema.<br><br>"
                        f"<div style='text-align: center; margin-top: 10px;'>"
                        f"  <a href='{url_imagen_golden}' target='_blank' title='Clic para ver en tamaño completo'>"
                        f"      <img src='{url_imagen_golden}' style='width: 100%; max-width: 450px; border-radius: 10px; border: 1px solid #ccc;' />"
                        f"  </a>"
                        f"  <div style='margin-top: 5px;'>"
                        f"      <a href='{url_imagen_golden}' target='_blank' style='font-size: 12px; color: #008B8B; font-weight: bold; text-decoration: none;'>"
                        f"          🔍 Ver o ampliar imagen en pantalla completa ↗"
                        f"      </a>"
                        f"  </div>"
                        f"</div>"
                    )
                    coincidencias_faq.append(texto_golden)

                if any(w in query_lower for w in ["ruteo manual", "sistémico ruteo manual", "reglas ruteo manual"]):
                    url_imagen_manual = "https://drive.google.com/thumbnail?id=1zo-BPUx1_7Pa-gxldX3Z714iIHwSpDb5&sz=w1000"
                    texto_manual = (
                        "📜 **SISTÉMICO: RUTEO MANUAL**<br><br>"
                        f"<div style='text-align: center; margin-top: 10px;'>"
                        f"  <a href='{url_imagen_manual}' target='_blank' title='Clic para ver en tamaño completo'>"
                        f"      <img src='{url_imagen_manual}' style='width: 100%; max-width: 450px; border-radius: 10px; border: 1px solid #ccc;' />"
                        f"  </a>"
                        f"  <div style='margin-top: 5px;'>"
                        f"      <a href='{url_imagen_manual}' target='_blank' style='font-size: 12px; color: #008B8B; font-weight: bold; text-decoration: none;'>"
                        f"          🔍 Ver o ampliar imagen en pantalla completa ↗"
                        f"      </a>"
                        f"  </div>"
                        f"</div>"
                    )
                    coincidencias_faq.append(texto_manual)

                if any(w in query_lower for w in ["large van sdd", "sdd"]):
                    coincidencias_faq.append(PREGUNTAS_FRECUENTES["large_van_sdd"])
                
                if "bulk" in query_lower:
                    if "sja1" in query_lower or "centro 1" in query_lower or "centro 2" in query_lower:
                        coincidencias_faq.append(PREGUNTAS_FRECUENTES["bulk_sja1"])
                    else:
                        coincidencias_faq.append(PREGUNTAS_FRECUENTES["bulk_general"])
                
                if "alchichica" in query_lower: 
                    coincidencias_faq.append(PREGUNTAS_FRECUENTES["alchichica"])
                
                if any(w in query_lower for w in ["xico", "tuzamapa"]):
                    coincidencias_faq.append(PREGUNTAS_FRECUENTES["tuzamapa_xico"])
                
                if "dropeo" in query_lower or "drop" in query_lower:
                    coincidencias_faq.append(PREGUNTAS_FRECUENTES["dropeo_nodos_sja1"])
                
                if "prioridad" in query_lower or "prioridades" in query_lower or "asignacion" in query_lower or "asignación" in query_lower:
                    if "sja1" in query_lower and any(w in query_lower for w in ["foraneo", "foráneo", "foraneos", "foráneos"]):
                        coincidencias_faq.append(PREGUNTAS_FRECUENTES["prioridades_foraneos_sja1"])
                    elif "sja1" in query_lower:
                        coincidencias_faq.append(PREGUNTAS_FRECUENTES["prioridades_centro_sja1"])
                        coincidencias_faq.append(PREGUNTAS_FRECUENTES["prioridades_foraneos_sja1"])
                    elif "smd1" in query_lower:
                        coincidencias_faq.append(PREGUNTAS_FRECUENTES["smd1_prioridad"])

                if any(w in query_lower for w in ["quitar", "quitar unidades", "ciclo 2", "pasar a ciclo 2", "orh"]):
                    if "scp1" in query_lower or not svc_mapa:
                        coincidencias_faq.append(PREGUNTAS_FRECUENTES["scp1_cambios"])

                if coincidencias_faq:
                    partes_respuesta.append("\n\n---\n\n".join(coincidencias_faq))

                # 4. BÚSQUEDA EN REGLAS DE RUTEO TRADICIONALES
                if not coincidencias_faq:
                    mapeo_centros = {
                        "smx9": "smx9_extendido", "sgd2": "sgd2_extendido", "smx4": "smx4_extendido",
                        "smx2": "smx2_precarga" if "precarga" in query_lower else "smx2_extendido",
                        "smt2": "smt2_extendido", "scp1": "scp1",
                        "smd1": "smd1", "sch1": "sch1", "sja1": "sja1"
                    }

                    centro_encontrado = None
                    clave_regla = None

                    if "smx5" in query_lower:
                        centro_encontrado = "SMX5"
                        clave_regla = "smx5_precarga" if "precarga" in query_lower else "smx5_extendido"
                    elif "smx2" in query_lower:
                        centro_encontrado = "SMX2"
                        clave_regla = "smx2_precarga" if "precarga" in query_lower else "smx2_extendido"
                    else:
                        for termino, clave in mapeo_centros.items():
                            if termino in query_lower:
                                centro_encontrado = termino.upper()
                                clave_regla = clave
                                break

                    busqueda_origen = any(w in query_lower for w in ["origen", "origenes", "orígenes", "de donde", "de dónde", "sale"])
                    busqueda_hora = any(w in query_lower for w in ["despacho", "hora", "horario", "tiempo"])
                    busqueda_unidad = any(w in query_lower for w in ["unidad", "unidades", "moto", "motos", "van", "crowd", "rental"])

                    if clave_regla and clave_regla in reglas_ruteo:
                        texto_regla = reglas_ruteo[clave_regla]
                        lineas = [l.strip() for l in texto_regla.split("\n") if l.strip()]

                        if svc_mapa:
                            lineas = [l for l in lineas if not any(palabra in l.lower() for palabra in ["origen", "orígenes", "📌 origen"])]

                        lineas_filtradas = []
                        if busqueda_hora:
                            lineas_filtradas = [l for l in lineas if any(h in l.lower() for h in ["despacho", "pm", "am", "hora"])]
                        elif busqueda_unidad:
                            lineas_filtradas = [l for l in lineas if any(u in l.lower() for u in ["moto", "van", "rental", "crowd", "mlp", "cell", "small"])]

                        if lineas_filtradas:
                            res = "\n".join(lineas_filtradas)
                            bloque_regla = f"📌 **Indicaciones específicas ({centro_encontrado}):**\n\n{res}"
                        else:
                            res = "\n".join(lineas)
                            bloque_regla = f"📋 **Indicaciones complementarias ({centro_encontrado}):**\n\n{res}"

                        if lineas and not (svc_mapa and busqueda_origen):
                            partes_respuesta.append(bloque_regla)

                # 5. MONTAJE DE LA RESPUESTA FINAL
                if partes_respuesta:
                    respuesta_main = "\n\n---\n\n".join(partes_respuesta)
                else:
                    if "resumen" in query_lower:
                        respuesta_main = "Aquí tienes la opción para armar tu reporte."
                    else:
                        respuesta_main = "⚠️ No encontré esa consulta en la base de datos. Puedes consultar por un SVC (ej. SJA1, SLE1, SCP1) o sobre temas específicos como **Alchichica, Xico, Dropeo, Bulk, SDD, etc.**"

            st.session_state.main_chat_messages.append({"role": "assistant", "content": respuesta_main})
            st.rerun()
    




# --- DATOS BASE ---
u_SDE = {"Moto Car - 3": [25, 30], "Moto Car Newbie": [25, 25], "Car - 5h": [25, 30], "Car - 5 Extendida": [25, 30], "Car - 3h": [25, 28]}

u_PREC = {      
    "Car - 8h": [70, 75],
    "Small Van 9h": [70, 75],
    "Car 5h Extendida": [70, 75],
    "Moto 3h": [30, 30],
    "Small Van MLP": [80, 100]
}

NOMBRES_PLANES_PREC = ["CHALCO", "COYOACÁN", "IZTAPALAPA", "MILPA ALTA", "TLAHUAC", "TLALPAN NORTE", "TLALPAN SUR", "XOCHIMILCO"]


# --- AÑADE ESTO DEBAJO DE U_PREC ---
u_PREC_SMX2 = {
    "Small Van MLP": [90, 110],
    "Moto - 3h": [30, 30],
    "Car newbie - 6h": [70, 75],
    "Car Zona Extendida": [70, 75],
    "Car - 8h": [70, 75],
    "Small 9h Ext Car": [70, 75]
}
NOMBRES_PLANES_PREG = ["CHALCO", "CHIMAS", "IXTAPALUCA VALLE CHALCO", "IZTACALCO", "IZTAPALAPA 2", "LA PAZ", "PUEBLOS", "TEXCOCO"]


# --- DATOS PARA PREC SMX8 (TAB 10) ---
u_PREC_SMX8 = {
    "Car - 8h": [70, 75],
    "Car Zona Extendida -8h": [70, 75],
    "Small 9h Ext Car": [70, 75]
}

NOMBRES_PLANES_PREC_SMX8 = [
    "ACOLMAN", "ECATEPEC CERRO", "OTUMBA", "TECAMAC", "TEMASCALAPA",
    "TEXCOCO", "ZUMPANGO", "PLAN 8", "PLAN 9", "PLAN 10", "PLAN 11"
]


NOMBRES_PLANES_C1 = [
    "CALKINI", 
    "CAMPECHE",
    "CANDELARIA",
    "CHAMPOTÓN",
    "ESCÁRCEGA",
    "ESCÁRCEGA EXT",
    "HOLPECHEN",
    "MAXCANUN",
    "SEYBAPLAYA",
    "PLAN 10",
    "PLAN 11"
]

u_C1 = {
    "Rental Large Van": [100, 100], "Large Van MLP": [100, 100], "Small Van MLP":[100, 100], "Delivery Cell Large Van": [1, 1], "Delivery Cell Small Van": [1, 1]
}

u_C2 = u_C1.copy()
u_C2["Large Van Híbrida"] = [100, 100]


# --- DATOS NUEVOS PARA C1 SJA1 ---
u_C1_SJA1 = { 
    "Small Van MLP foráneo": [110, 120], 
    "Large Van MLP foráneo": [110, 120], 
    "Car MLP": [80, 100],
    "Extra Large Van MLP H&B": [100, 100],
    "Rental Electric Large Van": [150, 150],
    "Rental Large Van": [150, 150],
    "Rental Replacement": [120, 120],
    "Truck 3.5 tons MLP": [1, 1],
    "Delivery Cell Large Van": [1, 1],
    "Car 8h": [70, 70], 
    "Car Newbie": [70, 70],
    "Car Zona Extendida": [70, 70],
    "Moto 3h": [30, 30],
    "Small Van 9h": [70, 70],
    "Small Van 9h Ext": [70, 70],
    "Small Van Newbie": [70, 70],
    "Media Milla SP": [1, 1]
}

NOMBRES_PLANES_C1_SJA1 = [
   "ACTOPAN", "⚠️ CENTRO 1", "⚠️ CENTRO 2", "EJA1 SP", "MISANTLA", "NAOLINCO", "PEROTE", "TEZUITLAN", "TLALTETELA", "TRAPICHE",  
   "TUZAMAPA", "XICO", "CONTINGENCIA CENTRO NODO", "CONTINGENCIA TUZAMAPA", "CONTINGENCIA XICO", "PLAN 16", "PLAN 17", "PLAN 18", "PLAN 19"
]


# --- DATOS NUEVOS PARA C1 SCH1 ---
u_C1_SCH1 = { 
    "Car MLP": [110, 120],
    "Small Van MLP": [110, 120],
    "Large Van MLP": [110, 120],
    "Small Van MLP Newbie": [110, 120],
    "Large Van MLP Newbie": [110, 120],
    "Extra large Van MLP": [110, 120],
    "Small Van MLP XPT": [110, 120],
    "Small Van MLP SDD": [110, 120],
    "Large Van MLP SDD": [110, 120],
    "Car MLP foráneo": [110, 120],
    "Extra large Van MLP H&B": [100, 100],
    "Rental Car": [120, 150],
    "Rental Electric Large Van": [120, 150],
    "Rental Large Van": [120, 150],
    "Rental Replacement": [120, 150],
    "Rental Small Van Electrica": [120, 150],
    "Rental Small Van": [120, 150],
    "Delivery Cells Car": [1, 1],
    "Truck 3.5 tons MLP": [1, 1],
    "Delivery Cell Large Van": [1, 1],
    "Car 8h": [70, 70],
    "Car Newbie": [50, 50],
    "Car Zona Extendida": [60, 60],
    "Moto 3h": [30, 30],
    "Moto Newbie": [25, 25],
    "Small Van 11h Ext": [70, 70],
    "Small Van 9h": [70, 70],
    "Small Van 9h Ext": [70, 70],
    "Small Van Newbie": [70, 70]
}

NOMBRES_PLANES_C1_SCH1 = [
   "AEROPUERTO", "CANTERA", "DELICIAS", "GRANJAS", "MEOQUI", "NORTE", "SUR", "CUAUHTEMOC", "PARRAL", "PLAN 10",  
   "PLAN 11", "PLAN 12", "PLAN 13", "PLAN 14"
]


# --- DATOS NUEVOS PARA C1 VACÍA (TAB 9) ---
u_C1_VACIA = { 
    "Car MLP": [110, 120],
    "Small Van MLP": [110, 120],
    "Large Van MLP": [110, 120],
    "Small Van MLP Newbie": [110, 120],
    "Large Van MLP Newbie": [110, 120],
    "Extra large Van MLP": [110, 120],
    "Small Van MLP XPT": [110, 120],
    "Small Van MLP foráneo": [110, 120],
    "Large Van MLP foráneo": [110, 120],
    "Car MLP foráneo": [110, 120],
    "Extra large Van MLP H&B": [100, 100],
    "Rental Car": [120, 150],
    "Rental Electric Large Van": [120, 150],
    "Rental Large Van": [120, 150],
    "Rental Replacement": [120, 150],
    "Rental Small Van Electrica": [120, 150],
    "Rental Small Van": [120, 150],
    "Delivery Cells Car": [1, 1],
    "Truck 3.5 tons MLP": [1, 1],
    "Delivery Cell Large Van": [1, 1],
    "Car 8h": [70, 70],
    "Car Newbie": [50, 50],
    "Car Zona Extendida": [60, 60],
    "Car 3h": [30,30],
    "Car 5h": [30, 30],
    "Moto 3h": [30, 30],
    "Moto Newbie": [25, 25],
    "Small Van 11h Ext": [70, 70],
    "Small Van 9h": [70, 70],
    "Small Van 9h Ext": [70, 70],
    "Small Van Newbie": [70, 70]
}

NOMBRES_PLANES_C1_VACIA = [
   "PLAN 1", "PLAN 2", "PLAN 3", "PLAN 4", "PLAN 5", "PLAN 6", "PLAN 7", "PLAN 8", "PLAN 9", "PLAN 10",  
   "PLAN 11", "PLAN 12", "PLAN 13", "PLAN 14"
]


# --- DATOS NUEVOS PARA C1 SMD1 ---
u_C1_SMD1 = { 
    "Extra large Van MLP": [110, 120],
    "Small Van MLP foráneo": [110, 120],
    "Large Van MLP foráneo": [110, 120],
    "Large Van MLP Bulk": [100, 100],
    "Extra large Van MLP H&B": [50, 50],
    "Rental Electric Large Van": [120, 150],
    "Rental Large Van": [120, 150],
    "Rental Replacement": [120, 150],
    "Delivery Cell Large Van": [1, 1],
    "Car 8h": [70, 70],
    "Car Newbie": [50, 50],
    "Car Zona Ext 10h": [70, 70],
    "Moto 3h": [30, 30],
    "Small Van Newbie": [70, 70]
}

NOMBRES_PLANES_C1_SMD1 = [
   "⚠️ CENTRO 1", "⚠️ CENTRO 2", "⚠️ KANASIN", "MOTUL", "MUNA", "⚠️ NORTE", "SEYE", "UMAN", "PLAN 9", "PLAN 10",  
   "PLAN 11", "PLAN 12", "PLAN 13", "PLAN 14"
]


# ================= ORH POR UNIDAD =================

ORH_FIJOS = {
    "Rental E. Large Van": ["500", "70"],
    "Rental E. Small Van": ["450", "70"],
    "Rental Large Van": ["54", "70"],
    "Rental Small Van": ["480", "70"],

    "Large Van MLP": ["500", "80"],
    "Small Van MLP": ["487", "70"],
    "Large Van SDD": ["487", "70"],
    "Small Van SDD": ["487", "70"],

    "Car MLP": ["300", "66"],
    "Car Newbie 3h": ["180", "66"],
    "Car Newbie": ["360", "83"],

    "Car - 8h": ["360", "66"],
    "Car - 8h E1": ["360", "66"],
    "Car - 5h": ["300", "66"],
    "Car - 3h": ["300", "66"],

    "Moto - 3h": ["180", "66"],

    "Small Van SDD": ["487", "70"],
    "Car Zona Extendida": ["360", "66"],
    "Car - 5 Extendida": ["330", "66"],
    "Small 9h Ext Car": ["360", "66"]
}



def gen_master_rows(data_dict, table_id):
    rows = ""
    items = list(data_dict.items())
    total_items = len(items)

    nombres_prec = ["CHALCO", "COYOACÁN", "IZTAPALAPA", "MILPA ALTA", "TLAHUAC", "TLALPAN NORTE", "TLALPAN SUR", "XOCHIMILCO"]
    nombres_smx2 = ["CHALCO", "CHIMAS", "IXTAPALUCA VALLE CHALCO", "IZTACALCO", "IZTAPALAPA 2", "LA PAZ", "PUEBLOS", "TEXCOCO"]

    # ✅ Mostrar ORH/OCUPACIÓN solo en C1 y PREC SMX5 (ajusta si tu id real de PREC SMX5 es otro)
    mostrar_orh_ocup = (table_id in [1, 2, 6, 7, 8, 5, 9, 10])

    num_filas_objetivo = 45 if table_id == "PREC" else 3
    rango_final = max(total_items, num_filas_objetivo)

    for i in range(1, rango_final + 1):
        if (data_dict == u_PREC) and (i-1) < len(nombres_prec):
            p_name = nombres_prec[i-1]
        elif (data_dict == u_PREC_SMX2) and (i-1) < len(nombres_smx2):
            p_name = nombres_smx2[i-1]
        elif (data_dict == u_PREC_SMX8) and (i-1) < len(NOMBRES_PLANES_PREC_SMX8):
            p_name = NOMBRES_PLANES_PREC_SMX8[i-1]
        
        else:
            p_name = f"PLAN {i}"

        if (i-1) < total_items:
            name, spr = items[i-1]
        else:
            name, spr = "", [0, 0]

        # Caso A: Encabezado/Divisor
        if "---" in name:
            # Antes colspaneabas 5; ahora depende si agregamos 2 columnas visibles
            colspan = 8 if mostrar_orh_ocup else 5

            rows += f'''
            <tr class="es-divisor" style="background: #25282b !important; color: #25282b; height: 28px;">
                <td colspan="{colspan}" style="text-align: center; font-weight: bold; font-size: 13px; letter-spacing: 3px; border: none; pointer-events: none;"> 
                    {name}
                </td>
                <td class="edit-name" style="display:none;">IGNORAR</td>
                <td class="edit-spr-min" style="display:none;">0</td>
                <td class="edit-spr-max" style="display:none;">0</td>
                <td class="edit-orh" style="display:none;">0</td>
                <td class="edit-ocup" style="display:none;">0</td>
                <td class="f-stock" style="display:none;">0</td>
                <td class="f-left" style="display:none;">0</td>
            </tr>'''

        # Caso B: unidad normal o espacio vacío
        else:
            st_base = "background: #ebebeb; color: #969696;" if not name else ""

            # ✅ Celdas extra visibles SOLO en C1 y PREC SMX5
            celdas_orh_ocup = ""
            if mostrar_orh_ocup:
                celdas_orh_ocup = f'''
                <td contenteditable="true"
                    class="edit-orh"
                    oninput="recalc()"
                    style="text-align:center; border:0.2px solid #25282b; width:45px; background:#ffffff; color:#141414;">
                    0
                </td>

                <td class="orh-hora"
                    style="text-align:center; border:0.2px solid #25282b; width:60px; background:#f5f5f5; color:#141414; font-weight:bold;">
                    00:00
                </td>

                <td contenteditable="true"
                    class="edit-ocup"
                    oninput="recalc()"
                    style="text-align:center; border:0.2px solid #25282b; width:70px; background:#ffffff; color:#25282b;">
                    0
                </td>
                '''


                
            else:
                # En tablas donde NO deben verse, se mantienen ocultas (como ya lo tenías)
                celdas_orh_ocup = '''
                <td class="edit-orh" style="display:none;">0</td>
                <td class="orh-hora" style="display:none;">00:00</td>
                <td class="edit-ocup" style="display:none;">0</td>
                '''

            rows += f'''
            <tr class="master-row" style="{st_base}">
                <td contenteditable="true" class="edit-name" oninput="recalc()"
                    style="font-weight: bold; text-align: left; padding-left: 10px; border: 0.2px solid #25282b; width: 150px; color: #25282b;">
                    {name}
                </td>

                {celdas_orh_ocup}

                <td contenteditable="true" class="edit-spr-min" oninput="recalc()"
                    style="text-align: center; border: 0.2px solid #25282b; width: 45px; background-color: #25282b; color: #ffffff;">
                    {spr[0]}
                </td>

                <td contenteditable="true" class="edit-spr-max" oninput="recalc()"
                    style="text-align: center; border: 0.2px solid #25282b; width: 45px; background-color: #25282b; color: #ffffff;">
                    {spr[1]}
                </td>

                <td contenteditable="true" class="f-stock" oninput="recalc()"
                    style="text-align: center; border: 0.2px solid #25282b; width: 55px; font-weight: bold; font-size: 13px;">
                    0
                </td>

                <td class="f-ruteadas" 
                    style="text-align: center; border: 0.2px solid #25282b; width: 55px; background-color: #ffffff; font-weight: bold;">
                    0
                </td>

                <td class="f-left"
                    style="text-align:center; border:0.2px solid #25282b; width:45px; font-weight:bold; color:#25282b; border-radius:2px;">
                    0
                </td>
            </tr>'''
    return rows


# --- CATÁLOGO COMPLETO DE 31 UNIDADES (INICIA VISIBLE CON DISP = 0) ---
CATALOGO_SISTEMICO = {
    "Small Van MLP Newbie": [110, 120],
    "Large Van MLP Newbie": [110, 120],
    "Car MLP": [110, 120],
    "Small Van MLP": [110, 120],
    "Large Van MLP": [110, 120],
    "Small Van": [110, 120],
    "Large Van": [110, 120],
    "Extra large Van MLP": [110, 120],
    "Small Van MLP XPT": [110, 120],
    "Small Van MLP SDD": [110, 120],
    "Large Van MLP SDD": [110, 120],
    "Rental Car": [120, 150],
    "Rental Electric Large Van": [120, 150],
    "Rental Large Van": [120, 150],
    "Rental Replacement": [120, 150],
    "Rental Small Van Electrica": [120, 150],
    "Rental Small Van": [120, 150],
    "Extra large Van MLP H&B": [100, 100],
    "Delivery Cells Car": [1, 1],
    "Truck 3.5 tons MLP": [1, 1],
    "Delivery Cell Large Van": [1, 1],
    "Moto 3h": [30, 30],
    "Moto Newbie": [25, 25],
    "Car Newbie": [50, 50],
    "Car 3h": [30, 30],
    "Car 5h": [30, 30],
    "Car Zona Extendida": [60, 60],
    "Car 8h": [70, 70],
    "Small Van 11h Ext": [70, 70],
    "Small Van 9h": [70, 70],
    "Small Van 9h Ext": [70, 70],
    "Small Van Newbie": [70, 70],
    "Media Milla SP": [1, 1]
}



PLANES_SISTEMICO = [
   "ACTOPAN", "⚠️ CENTRO 1", "⚠️ CENTRO 2", "EJA1 SP", "MISANTLA", "NAOLINCO", "PEROTE", 
   "TEZUITLAN", "TLALTETELA", "TRAPICHE", "TUZAMAPA", "XICO", "CONTINGENCIA CENTRO NODO", 
   "CONTINGENCIA TUZAMAPA", "CONTINGENCIA XICO"
]

def gen_tabla_sistemico_planes():
    html = '''
    <div style="max-width: 980px; margin: 0 auto; background: #ffffff; padding: 0; border: 1.5px solid #25282b; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
        <div style="background: #25282b; color: #20B2AA; font-weight: 800; font-size: 17px; text-align: center; padding: 12px; border-bottom: 1.5px solid #25282b; letter-spacing: 0.5px;">
            📋 PLANIFICACIÓN POR POLÍGONOS (SISTÉMICO)
        </div>

        <table style="width: 100%; border-collapse: collapse; color: #222222; font-size: 13px; table-layout: fixed; border: 1.5px solid #25282b;">
            <thead>
                <tr style="height: 32px; background: #25282b; color: #ffffff; font-weight: 800; font-size: 12px; text-transform: uppercase;">
                    <th style="padding: 6px; text-align: center; width: 18%; border-right: 1px solid #ffffff;">PLAN</th>
                    <th style="padding: 6px; text-align: center; width: 13%; border-right: 1px solid #ffffff;">DROPEO</th>
                    <th style="padding: 6px; text-align: center; width: 15%; border-right: 1px solid #ffffff;"># USADAS</th>
                    <th style="padding: 6px; text-align: center; width: 14%; border-right: 1px solid #ffffff;">SPR</th>
                    <th style="padding: 6px; text-align: center; width: 28%; border-right: 1px solid #ffffff;">TIPO DE UNIDAD</th>
                    <th style="padding: 6px; text-align: center; width: 12%;">ESTADO</th>
                </tr>
            </thead>
            <tbody id="tbody-sistemico-planes">
    '''

    fila_global_idx = 0
    btn_s = "cursor:pointer; border:none; background:rgba(0,0,0,0.08); color:#25282b; font-weight:bold; width:22px; height:20px; border-radius:4px; display:inline-flex; align-items:center; justify-content:center;"

    for p_idx, plan_nom in enumerate(PLANES_SISTEMICO):
        num_filas = 4 if plan_nom == "⚠️ CENTRO 1" else 2

        for r_idx in range(num_filas):
            idx = fila_global_idx
            es_ultima_fila_plan = (r_idx == num_filas - 1)
            border_bottom = "2px solid #25282b" if es_ultima_fila_plan else "1px solid #cbd5e1"
            
            html += f'''
            <tr class="fila-plan-sistemico" data-plan="{plan_nom}" data-plan-idx="{p_idx}" id="sis-tr-{idx}" style="border-bottom: {border_bottom}; height: 44px; background: #ffffff;">
            '''

            if r_idx == 0:
                html += f'''
                <td rowspan="{num_filas}" class="td-plan-name" id="td-plan-nom-{p_idx}" style="background: #dcdcdc; border-right: 1.5px solid #25282b; border-bottom: 2px solid #25282b; padding: 6px; vertical-align: middle;">
                    <div style="display: flex; flex-direction: column; justify-content: center; align-items: center; min-height: 100%; gap: 6px;">
                        <div contenteditable="true" style="font-weight: 800; font-size: 14px; color: #0f172a; text-align: center; outline: none;" title="Haz clic para editar">{plan_nom}</div>
                        <div style="display: flex; gap: 4px; justify-content: center;">
                            <button onclick="agregarFilaPlanSis('{plan_nom}', {p_idx})" title="Agregar fila"
                                    style="cursor: pointer; background: rgba(0,0,0,0.06); color: #333333; border: 1px solid #a3a3a3; font-weight: 700; border-radius: 4px; width: 20px; height: 18px; font-size: 12px; display: inline-flex; align-items: center; justify-content: center; padding: 0; outline: none;">+</button>
                            <button onclick="quitarFilaPlanSis('{plan_nom}', {p_idx})" title="Quitar fila"
                                    style="cursor: pointer; background: rgba(0,0,0,0.06); color: #333333; border: 1px solid #a3a3a3; font-weight: 700; border-radius: 4px; width: 20px; height: 18px; font-size: 12px; display: inline-flex; align-items: center; justify-content: center; padding: 0; outline: none;">-</button>
                        </div>
                    </div>
                </td>

                <td rowspan="{num_filas}" class="td-plan-drop" id="td-plan-drop-{p_idx}" style="background: #ffffff; text-align: center; vertical-align: middle; border-right: 1.5px solid #25282b; border-bottom: 2px solid #25282b; padding: 4px;">
                    <input type="number" class="sis-plan-drop-in no-spinners" id="sis-drop-plan-{p_idx}" oninput="calcularPlanSistemico({p_idx})" onfocus="this.select()" value="0" placeholder="0"
                           style="width: 70px; text-align: center; padding: 4px; font-weight: 600; font-size: 20px; border: 1.5px solid transparent; background: transparent; color: #FF4500; outline: none; border-radius: 6px;" />
                </td>
                '''

            html += f'''
                <td style="padding: 2px; text-align: center; vertical-align: middle; background: #d3f0e5; border-right: 1px solid #25282b;">
                    <div style="display: flex; align-items: center; justify-content: space-between; padding: 2px 4px;">
                        <button style="{btn_s}" onclick="stepValSis(this, -1, 'u', {p_idx})">-</button>
                        <span id="sis-res-{idx}" class="res-adic-sis" style="font-weight: 700; font-size: 18px; color: #25282b;">0</span>
                        <button style="{btn_s}" onclick="stepValSis(this, 1, 'u', {p_idx})">+</button>
                    </div>
                </td>

                <td style="padding: 2px; text-align: center; vertical-align: middle; background: #ffffff; border-right: 1px solid #25282b;">
                    <div style="display: flex; align-items: center; justify-content: space-between; padding: 2px 4px;">
                        <button style="{btn_s}" onclick="stepValSis(this, -1, 's', {p_idx})">-</button>
                        <input type="number" id="sis-spr-{idx}" value="0" oninput="calcularPlanSistemico({p_idx})" onfocus="this.select()" class="no-spinners"
                               style="width: 40px; text-align: center; padding: 2px; font-weight: 700; font-size: 18px; border: none; background: transparent; color: #25282b; outline: none;" />
                        <button style="{btn_s}" onclick="stepValSis(this, 1, 's', {p_idx})">+</button>
                    </div>
                </td>

                <td style="padding: 4px 6px; text-align: left; vertical-align: middle; position: relative; border-right: 1.5px solid #25282b;">
                    <input type="text" class="edit-name-sis" id="sis-nombre-{idx}" oninput="buscarCoincidenciasUnidad(this, {idx}); calcularPlanSistemico({p_idx});" onkeydown="navegarSugerenciasUnidad(event, {idx})" onfocus="buscarCoincidenciasUnidad(this, {idx})" placeholder="Buscar unidad..." autocomplete="off"
                           style="width: 100%; box-sizing: border-box; font-weight: 600; font-size: 14px; color: #1e293b; outline: none; border: none; border-bottom: 1.5px solid #cbd5e1; background: #f8fafc; padding: 4px 6px; border-radius: 4px;" />
                    <div id="sis-sug-{idx}" class="sugerencias-sis-box" style="display: none; position: absolute; top: 90%; left: 6px; right: 6px; background: #ffffff; border: 1px solid #25282b; border-radius: 6px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); z-index: 999; max-height: 160px; overflow-y: auto;"></div>
                </td>
            '''

            if r_idx == 0:
                html += f'''
                <td rowspan="{num_filas}" class="td-plan-vacio" id="sis-vacio-plan-{p_idx}" style="text-align: center; vertical-align: middle; border-bottom: 2px solid #25282b; font-weight: 800; font-size: 13px; background: #ededed; color: #808080; padding: 6px;">
                    VACÍO
                </td>
                '''

            html += '</tr>'
            fila_global_idx += 1

    html += '''
            </tbody>
        </table>
    </div>
    '''
    return html
    


def export_c1_csv():
    data = []
    for unidad, spr in u_C1.items():
        data.append({
            "PLAN": "C1",
            "UNIDAD": unidad,
            "SPR_MIN": spr[0],
            "SPR_MAX": spr[1]
        })

    df_c1 = pd.DataFrame(data)
    csv = df_c1.to_csv(index=False).encode("utf-8")
    return csv






def gen_poligonos(data_target=None):
    polys = ""  # ✅ NO usar triple comillas aquí
 
    # Botones con dimensiones totalmente congeladas a nivel píxel
    btn_s = "cursor:pointer; border:none; background:rgba(0,0,0,0.08); color:#25282b; font-weight:bold; width:24px; min-width:24px; max-width:24px; height:24px; min-height:24px; max-height:24px; border-radius:4px; flex-shrink:0; display:inline-flex; align-items:center; justify-content:center;"
    
    nombres_prec = ["CHALCO", "COYOACÁN", "IZTAPALAPA", "MILPA ALTA", "TLAHUAC", "TLALPAN NORTE", "TLALPAN SUR", "XOCHIMILCO"]
    nombres_smx2 = ["CHALCO", "CHIMAS", "IXTAPALUCA VALLE CHALCO", "IZTACALCO", "IZTAPALAPA 2", "LA PAZ", "PUEBLOS", "TEXCOCO"]
    nombres_c1 = ["ESCÁRCEGA", "CAMPECHE", "ESCÁRCEGA EXT", "MAXCANUN", "CANDELARIA", "SEYBAPLAYA", "CHAMPOTÓN", "HOLPECHEN"]  
   
    es_c1 = data_target in (
        u_C1,
        u_C1_SJA1,
        u_C1_SCH1,
        u_C1_SMD1,
        u_C1_VACIA,
    )
    es_sde = (data_target == u_SDE)
    es_prec = (data_target == u_PREC)
    es_prec_smx2 = (data_target == u_PREC_SMX2)
    es_prec_smx8 = (data_target == u_PREC_SMX8)

    
    # Contenedor flex con ancho bloqueado al 100% de la celda
    div_flex = "display: flex; align-items: center; justify-content: space-between; padding: 2px 4px; width: 100%; min-width: 100%; max-width: 100%; box-sizing: border-box;"
    
    # Cajas de texto para números (Unidades y SPR)
    span_num_u = "font-weight: bold; display: inline-block; text-align: center; width: 28px; min-width: 28px; max-width: 28px; flex-shrink: 0;"
    span_num_spr = "font-weight: bold; display: inline-block; text-align: center; width: 38px; min-width: 38px; max-width: 43px; flex-shrink: 0;"
    
    # 🔥 ESTILO DEL SELECTOR RECALIBRADO (Letra más grande, legible y cómoda para la operación)
    select_style = "width:160px; max-width: 160px; border:none; background:transparent; font-weight:600; font-size:14px; color:#25282b; padding: 4px; cursor: pointer;"


    fila_nodos = '''
<tr class="fila-nodos">
    <td style="background:#ededed; border:0.5px solid #25282b; text-align:center; font-weight:bold; color:#FF6347;">
        NODOS
    </td>
    <td contenteditable="true"
        class="nodos-val"
        style="border:1.0px solid #25282b; text-align:center; font-weight:bold;">
        0
    </td>
    <td colspan="2" style="border:0.5px solid #25282b;"></td>
</tr>
'''


    
    fila_inner = f'''
    <tr class="calc-row">
        <td class="u-manual-cell" style="background: #d3f0e5; border: 0.6px solid #25282b; padding: 2px; width: 105px; min-width: 105px; max-width: 105px;">
            <div style="{div_flex}">
                <button style="{btn_s}" onclick="stepVal(this, -1, 'u')">-</button>
                <span contenteditable="true" class="u-manual" oninput="manualEdit(this)" style="{span_num_u}color: #25282b !important;">0</span>
                <button style="{btn_s}" onclick="stepVal(this, 1, 'u')">+</button>
            </div>
        </td>
        <td class="spr-real-cell" style="background: #FFFFFF; border: 0.6px solid #25282b; padding: 2px; width: 90px; min-width: 90px; max-width: 90px;">
            <div style="{div_flex}">
                <button style="{btn_s}" onclick="stepVal(this, -1, 's')">-</button>
                <span contenteditable="true" class="spr-real-val" oninput="manualEdit(this)" style="{span_num_spr} color: #25282b !important;">0</span>
                <button style="{btn_s}" onclick="stepVal(this, 1, 's')">+</button>
            </div>
        </td>
        <td style="border: 0.5px solid #25282b; padding: 2px; width: 170px; min-width: 170px; max-width: 170px;">
            <select class="s-type" onchange="resetRow(this); updateSelectColor(this);" style="{select_style} color: #808080;"> 
                <option value="">Seleccionar...</option>
            </select>
        </td>
        <td style="width: 45px; min-width: 45px; max-width: 45px; text-align: center; border: 0.5px solid #25282b;"><input type="checkbox" class="ok-check" style="transform: scale(1.7); accent-color: #9ACD32; cursor: pointer;"></td>
    </tr>'''



    campo_volumen_normal = '''
<div style="text-align:center;">
    <span class="v-total-val"
            contenteditable="true"
            oninput="recalc()"
            style="
            display:inline-block;
            min-width:55px;
            padding:2px 8px;
            border:none;
            border-radius:4px;
            background:#ededed;
            font-size:22px;
            font-weight:bold;
            color:#808080;
            text-align:center;
          ">
        0
    </span>
</div>
'''

    
    campo_volumen_c1 = '''
<div style="text-align:center;">
    <span class="v-total-val"
          contenteditable="true"
          oninput="recalc()"
          style="
            display:inline-block;
            min-width:55px;
            padding:2px 8px;
            border:none;
            border-radius:4px;
            background:#ededed;
            font-size:22px;
            font-weight:bold;
            color:#808080;
            text-align:center;
          ">
        0
    </span>
</div>

<hr style="margin:4px 0; border:none; border-top:2px solid #999;">

<!-- 🔥 NODOS EN DOS LÍNEAS (Palabra arriba, número 0 abajo) -->
<div style="font-size:12px; font-weight:bold; color:#25282b; text-align:center;">
    <div>Nodos:</div>
    <span class="nodos-val"
      contenteditable="true"
      style="
        display:inline-block;
        min-width:28px;
        text-align:center;
        border:none;
        border-radius:4px;
        background:#ededed;
        font-size:16px;
        font-weight:bold;
        color:#FF6347;
        padding:0 4px;
        margin-top:2px;
      ">
        0
    </span>
</div>
'''

    campo_campeche = '''
<div style="text-align:center;">
    <span class="v-total-val"
          contenteditable="true"
          oninput="recalc()"
          style="
            display:inline-block;
            min-width:55px;
            padding:2px 8px;
            border:none;
            border-radius:4px;
            background:#ededed;
            font-size:22px;
            font-weight:bold;
            color:#808080;
            text-align:center;
          ">
        0
    </span>
</div>

<hr style="margin:4px 0; border:none; border-top:1px solid #999;">

<div style="font-size:13px; font-weight:bold; color:#25282b; text-align:center;">
    Nodos:
    <div style="margin-top:2px;">
        <span class="nodos-campeche"
              contenteditable="true"
              style="
                display:inline-block;
                min-width:28px;
                text-align:center;
                border:none;
                border-radius:4px;
                background:#ededed;
                font-size:16px;
                font-weight:bold;
                color:#FF6347;
                padding:0 4px;
              ">
            0
        </span>
    </div>
</div>
'''


    ## Definimos dinámicamente si renderiza 10 o 20 tablas de polígonos
    if data_target == u_C1_SJA1:
        limite_tablas = len(NOMBRES_PLANES_C1_SJA1) + 1

    elif data_target == u_C1_SCH1:
        limite_tablas = 16

    elif data_target == u_C1_SMD1:
        limite_tablas = 20

    elif data_target == u_C1_VACIA:
        limite_tablas = 16  # 👈 CORREGIDO: Renderiza 15 tablas (16 - 1)

    elif es_sde:
        limite_tablas = 5

    elif es_prec_smx8:  # 🟢 LIMITE PARA SMX8: 7 reales + 4 extra = 11 tablas (12 - 1)
        limite_tablas = 12
        
    else:
        limite_tablas = 20
    
    for i in range(1, limite_tablas): 

        # 🟢 EVALUAR VACÍA PRIMERO
        if data_target == u_C1_VACIA and (i-1) < len(NOMBRES_PLANES_C1_VACIA):
            nombre_final = NOMBRES_PLANES_C1_VACIA[i-1]

        elif data_target == u_PREC and (i-1) < len(nombres_prec):
            nombre_final = nombres_prec[i-1]

        elif data_target == u_PREC_SMX2 and (i-1) < len(nombres_smx2):
            nombre_final = nombres_smx2[i-1]

        elif data_target == u_PREC_SMX8 and (i-1) < len(NOMBRES_PLANES_PREC_SMX8):
            nombre_final = NOMBRES_PLANES_PREC_SMX8[i-1]

        elif data_target == u_C1 and (i-1) < len(NOMBRES_PLANES_C1):
            nombre_final = NOMBRES_PLANES_C1[i-1]
            
        elif data_target == u_C1_SJA1 and (i-1) < len(NOMBRES_PLANES_C1_SJA1):
            nombre_final = NOMBRES_PLANES_C1_SJA1[i-1]

        elif data_target == u_C1_SCH1 and (i-1) < len(NOMBRES_PLANES_C1_SCH1):
            nombre_final = NOMBRES_PLANES_C1_SCH1[i-1]

        elif data_target == u_C1_SMD1 and (i-1) < len(NOMBRES_PLANES_C1_SMD1):
            nombre_final = NOMBRES_PLANES_C1_SMD1[i-1]

        else:
            nombre_final = f"PLAN {i}"

        # Asignación de formato de volumen
        if nombre_final == "CAMPECHE":
            contenido_volumen = campo_campeche

        elif es_c1:
            contenido_volumen = campo_volumen_c1

        else:
            contenido_volumen = campo_volumen_normal

        # 🌟 DEFINIMOS EL ALTO DE LA CELDA GRIS (ROWSPAN)
        if es_sde:
            rowspan_actual = 3
        elif es_prec:
            rowspan_actual = 3
        elif es_prec_smx8:  # 🟢 Opción para SMX8
            rowspan_actual = 3
        elif data_target == u_C1_SJA1:
            if nombre_final == "⚠️ CENTRO 1":
                rowspan_actual = 8
            else:
                rowspan_actual = 5
        elif data_target in (u_C1_SMD1, u_C1_VACIA):
            rowspan_actual = 5
        else:
            rowspan_actual = 3

        # 🌟 AGREGAMOS LAS FILAS EXTRA CORRESPONDIENTES
        if es_sde:
            filas_extra = fila_inner * 2
        elif es_prec:
            filas_extra = fila_inner * 2
        elif es_prec_smx8:  # 🟢 AQUÍ AÑADES LAS FILAS EXTRA PARA SMX8
            filas_extra = fila_inner * 2
        elif data_target == u_C1_SJA1:
            if nombre_final == "⚠️ CENTRO 1":
                filas_extra = fila_inner * 7
            else:
                filas_extra = fila_inner * 4
        elif data_target in (u_C1_SMD1, u_C1_VACIA):
            filas_extra = fila_inner * 4
        else:
            filas_extra = fila_inner * 2

        
        
        polys += f'''
        <div class="poligono-bloque" style="margin-bottom:12px; box-shadow: none; border-radius: 0px; overflow-x: auto; background: #ededed; border: 1.5px solid #25282b;">           
            <table style="width: 100%; min-width: 630px; border-collapse: collapse; border: 1.5px solid #25282b;">
                <thead>
                    <tr style="background: #25282b; color: white; font-size: 12px; height: 28px;">                        
                        <th style="padding: 0 10px; border-right: 1px solid #25282b; min-width: 130px; width: 130px;">PLAN</th>
                        <th style="border-right: 1px solid #25282b; width: 85px;">VOL. TOTAL</th>
                        <th style="width: 105px; min-width: 105px; max-width: 105px; border-right: 1px solid #25282b;"># USADAS</th>
                        <th style="width: 105px; min-width: 105px; max-width: 105px; border-right: 1px solid #25282b;">SPR</th>
                        <th style="width: 180px; min-width: 180px; max-width: 180px; border-right: 1px solid #25282b;">TIPO DE UNIDAD</th>
                        <th style="width: 45px; min-width: 45px; max-width: 45px; text-align: center;">OK</th> 
                    </tr>
                </thead>
                <tbody>
                    <tr class="calc-row"> 
                        <td class="plan-cell" rowspan="{rowspan_actual}" contenteditable="true" style="background: #dcdcdc; font-weight: bold; text-align:center; border: 1px solid #25282b; padding: 5px; color:#141414;">{nombre_final}</td>
                        <td class="vol-cell" rowspan="{rowspan_actual}"
                            style="color:#808080;
                                   font-weight:bold;
                                   text-align:center;
                                   border:1px solid #25282b;
                                   padding:5px;">
                            {contenido_volumen}
                        </td>
                        <td class="u-manual-cell" style="background: #d3f0e5; border: 0.5px solid #25282b; padding: 2px; width: 105px; min-width: 105px; max-width: 105px;">
                            <div style="{div_flex}">
                                <button style="{btn_s}" onclick="stepVal(this, -1, 'u')">-</button> 
                                <span contenteditable="true" class="u-manual" oninput="manualEdit(this)" style="{span_num_u} color: #25282b !important;">0</span>
                                <button style="{btn_s}" onclick="stepVal(this, 1, 'u')">+</button>
                            </div>
                        </td>
                        <td class="spr-real-cell" style="background: #FFFFFF; border: 0.5px solid #25282b; padding: 2px; width: 90px; min-width: 90px; max-width: 90px;">
                            <div style="{div_flex}">
                                <button style="{btn_s}" onclick="stepVal(this, -1, 's')">-</button>
                                <span contenteditable="true" class="spr-real-val" oninput="manualEdit(this)" style="{span_num_spr}">0</span>
                                <button style="{btn_s}" onclick="stepVal(this, 1, 's')">+</button>
                            </div>
                        </td>
                        <td style="border: 0.5px solid #25282b; padding: 2px;">
                            <select class="s-type" onchange="resetRow(this)" style="{select_style}">
                                <option>Seleccionar...</option>
                            </select>
                        </td>
                        <td style="width: 45px; min-width: 45px; max-width: 45px; text-align: center; border: 0.5px solid #25282b;"><input type="checkbox" class="ok-check" style="transform: scale(1.7); accent-color: #9ACD32; cursor: pointer;"></td>
                    </tr>
                    {filas_extra}
                    {""}
                    <tr style="background:#ededed; height: 32px;">
                        <td colspan="3" style="text-align:center; font-weight:bold; border: 1px solid #25282b; font-size: 14px; color:#25282b;">ESTADO:</td>
                        <td class="v-calculado-total" style="font-weight: bold; font-size: 14px; color: #d32f2f; border: 1px solid #25282b; text-align: center;">0</td>
                      <td class="p-diff delta" colspan="2" style="text-align: center; font-weight: bold; border: 1px solid #25282b; font-size: 14px; color: #25282b">VACÍO:</td>
                    </tr>
                    
                </tbody>
                
                   <div style="text-align:center; padding:5px; background:#ededed;">
                <button onclick="agregarFilaPlan(this)" 
                        style="cursor:pointer; margin-right:5px;">
                    ➕ 
                </button>

                <button onclick="quitarFilaPlan(this)"
                        style="cursor:pointer;">
                    ➖ 
                </button>

                <span class="contador-filas" style="margin-left:10px;font-weight:bold;">
                    Filas: {rowspan_actual}
                </span>
            </div>     
            
        </table>

            

        </div>'''
    return polys


# --- PERFILES LIMPIOS (DESACTIVADOS) ---
PERFILES = {}
perfil_actual = "LUNES"


app_html = f"""
<!DOCTYPE html>
<html>
<head>
    <!-- CDN DE SUPABASE -->
    <script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>


    <style>
      
         
        /* Efecto de iluminación al pasar el mouse por las filas */
        tr.master-row:hover, tr.calc-row:hover {{
            background-color: #fffecd !important;
            box-shadow: inset 0 0 2px #ffc107 !important;
            transition: background-color 0.15s ease, box-shadow 0.15s ease;
            cursor: pointer;
        }}


        /* Opcional: Para asegurar que el texto no se pierda al iluminar */
tr.master-row:hover td, tr.calc-row:hover td {{
    color: #000 !important; /* Asegura que el texto sea oscuro sobre el fondo amarillo */
}}


/* 📊 CONTADOR EXCLUSIVO PESTAÑA SCP1 */
        #mi-contador-scp1 {{
            position: fixed;
            top: 156px; 
            right: 20px; 
            background: rgba(37, 40, 43, 0.98); 
            color: #ffffff; 
            padding: 16px; 
            border-radius: 10px; 
            z-index: 999999; 
            font-family: sans-serif;
            font-size: 14px;
            box-shadow: 0 6px 18px rgba(0,0,0,0.6);
            border: 1.2px solid transparent;
            width: 300px;
            max-height: 410px;
            overflow-y: auto;
            pointer-events: auto;
            display: block;
        }}

        /* 📊 CONTADOR EXCLUSIVO PESTAÑA SJA1 */
        #mi-contador-sja1 {{
            position: fixed;
            top: 156px; 
            right: 20px; 
            background: rgba(37, 40, 43, 0.98); 
            color: #ffffff; 
            padding: 16px; 
            border-radius: 10px; 
            z-index: 999999; 
            font-family: sans-serif;
            font-size: 14px;
            box-shadow: 0 6px 18px rgba(0,0,0,0.6);
            border: 1.2px solid transparent;
            width: 350px;
            max-height: 210px;
            overflow-y: auto;
            pointer-events: auto;
            display: none;
        }}

        .cont-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid rgba(255,255,255,0.15);
            padding: 8px 0;
        }}

        .cont-item:last-child {{
            border-bottom: none;
        }}

        .cont-name {{
            font-weight: normal;
            color: #D3D3D3;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            max-width: 150px;
            font-size: 14px;
        }}

        .cont-vals {{
            font-family: monospace;
            font-weight: bold;
            text-align: right;
            font-size: 14px;
        }}


        /* 🟢 Ocultar flechas nativas de incremento/decremento en inputs con clase .no-spinners */
        .no-spinners::-webkit-outer-spin-button,
        .no-spinners::-webkit-inner-spin-button {{
            -webkit-appearance: none !important;
            margin: 0 !important;
         }}

         .no-spinners {{
             -moz-appearance: textfield !important;
         }}


        /* Redondear botones de +/- para que parezcan botones 3D físicos */
        .poligono-bloque button {{
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            transition: all 0.1s;
        }}

        .poligono-bloque button:active {{
            box-shadow: 0 0px 0px transparent;
            transform: translateY(1px); /* Se hunde al presionar */
        }}

         /* Efecto de hundimiento para botones de filtro (ACTIVAS/TODAS) */
.filter-btn:active {{
    transform: translateY(4px); 
    box-shadow: none !important;
}}  


/* 🔥 NUEVO: Color verde suave cuando la fila de polígono esté completada (OK) */
        tr.fila-ok {{
            background-color: #e8f5e9 !important; /* Verde pastel muy limpio */
            transition: background-color 0.3s ease;
        }}
        /* Mantiene el texto y celdas legibles en tonos verdes operativos */
        tr.fila-ok td {{
            color: #1b5e20 !important;
        }}
        

    </style>
    
</head>

    <style>
body {{ font-family: sans-serif; background: #ffffff; padding: 14px; }}
/* 1. ESTO EVITA QUE LA TABLA SE PEGUE AL CONTADOR FLOTANTE */
#visor {{
    margin-right: 250px !important; /* Deja espacio vacío a la derecha */
}}

/* 2. TABLA AL 100% PARA QUE NO SE VEA CORTADA */
.meli-table {{
    width: 100% !important; 
    border-collapse: collapse !important;
    border-spacing: 0 !important;
    table-layout: fixed;
    background: white;
    border: 1px solid #25282b;
    box-shadow: none !important;
    border-radius: 0 !important;
    overflow: hidden;
}}

.meli-table th {{
    background: #f3f3f3 !important;
    color: #222 !important;
    font-size: 14px;
    font-weight: 600;
    border: 1px solid #25282b !important;
    padding: 4px 6px;
    text-align: center;
    height: 24px;
}}

/* Quitar el borde derecho del último elemento (OK) para no chocar con el borde externo */
.meli-table th:last-child {{
    border-right: 2 !important;
}}

/* Asegurar que la tabla mantenga su borde externo principal */
.meli-table {{
    border: none !important;
    border-collapse: separate !important;
    border-spacing: 0 !important;
}}

.meli-table td {{
    border: 1px solid #25282b;
    padding: 2px 4px;
    font-size: 14px;
    height: 24px;
    background: white;
    color: #25282b;
}}

/* 🟢 Ocultar flechas nativas de subida/bajada en los inputs numéricos de SPR */
#tbody-sistemico-planes input[type=number]::-webkit-inner-spin-button,
#tbody-sistemico-planes input[type=number]::-webkit-outer-spin-button {{
    -webkit-appearance: none;
    margin: 0;
}}
#tbody-sistemico-planes input[type=number] {{
    -moz-appearance: textfield;
}}



/* 🟢 Resaltado cuando seleccionas o editas el nombre del plan en Sistémico */
.td-plan-name div[contenteditable="true"]:focus {{
    background: #ffffff !important;
    border: 1.5px solid #25282b !important;
    box-shadow: 0 0 4px rgba(0,0,0,0.15) !important;
}}


.sis-plan-drop-in:focus {{
    background: #ffffff !important;
    border: 2px solid #000000 !important;
    box-shadow: 0 0 0 1px #000000 !important;
    font-size: 20px !important;
    font-weight: 600 !important;
}}


/* ===== MODO FLOTANTE PERFECTAMENTE CENTRADO ===== */
#fleet-sticky.fleet-floating {{
  position: fixed !important;
  top: 170px;
  left: 50% !important;
  transform: translateX(-50%);
  width: min(1050px, 92vw) !important;
  max-height: 380px !important;
  overflow: hidden !important;
  z-index: 999999 !important;
  background: #ffffff !important;
  border: 3px solid #25282b !important;
  border-radius: 10px !important;
  box-shadow: 0 10px 30px rgba(0,0,0,0.50) !important;
  padding: 6px !important;
  margin: 0 !important;
}}

/* Muestra la barra superior de agarre al estar flotando */
#fleet-sticky.fleet-floating #handle-moverse-flotante {{
  display: block !important;
}}

/* Muestra la tabla limpia con scroll y oculta botones que estén dentro de las celdas */
#fleet-sticky.fleet-floating .t-content {{
  max-height: 300px !important;
  overflow: auto !important;
}}

#fleet-sticky.fleet-floating .t-content button {{
  display: none !important;
}}

/* Panel en modo NORMAL */
#fleet-sticky.fleet-normal {{
  position: static !important;
  transform: none !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
}}


/* ============================================================
   🚛 MODO FLOTANTE EXCLUSIVO PARA TARJETA NEGRA DE SISTÉMICO
   ============================================================ */
#sis-flota-contenedor.sis-floating {{
  position: fixed !important;
  top: 170px;
  left: 50% !important;
  transform: translateX(-50%);
  width: min(980px, 92vw) !important;
  max-height: 380px !important;
  overflow: hidden !important;
  z-index: 999999 !important;
  background: #17191b !important;
  border: 3px solid #2dd4bf !important;
  border-radius: 12px !important;
  box-shadow: 0 10px 30px rgba(0,0,0,0.60) !important;
  padding: 8px !important;
  margin: 0 !important;
}}

#sis-flota-contenedor.sis-normal {{
  position: static !important;
  transform: none !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
}}



/* El efecto Neomórfico en cada fila */
        .master-row {{ 
            border-radius: 9px;
            box-shadow: 1px 1px 5px #ededed, -2px -2px 6px #efefef;
            transition: all 0.2s ease;
        }}

/* Redondear las esquinas de las filas */
        .meli-table td:first-child {{ border-radius: 3px 0 0 3px; }}
        .meli-table td:last-child {{ border-radius: 0 3px 3px 0; }}

        
        #google-alert {{ 
            position: fixed; top: -100px; left: 50%; transform: translateX(-50%);
            background: #d32f2f; color: white; padding: 15px 25px; border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3); transition: 0.4s; z-index: 10000;
        }}
        #google-alert.show {{ top: 20px; }}
/* Pestañas Modernas con Volumen */
.tab-btn {{ 
    padding: 10px 12px; 
    cursor: pointer; 
    border: 1px solid #25282b; 
    background: linear-gradient(180deg, #f0f0f0 0%, #dcdcdc 100%); /* Efecto 3D de relieve */
    border-radius: 8px 8px 0 0; 
    font-weight: bold; 
    font-size: 13px;
    color: #25282b;
    transition: all 0.2s ease;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.8), 0 2px 4px rgba(0,0,0,0.1);
    margin-right: 2px;
    outline: none;
}}

/* Efecto al pasar el mouse (Hover) */
.tab-btn:hover {{ 
    background: linear-gradient(180deg, #ffffff 0%, #f8fbff 100%);
    color: #25282b;
    box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    transform: translateY(-2px); /* Se levanta un poco */
}}

/* Pestaña Activa (Seleccionada) */
.tab-btn.active {{
    background: linear-gradient(180deg, #424242 0%, #25282b 100%) !important;
    color: #ffffff !important; 
    border: 1px solid #061821 !important;
    box-shadow: inset 0 2px 5px rgba(0,0,0,0.3);
    transform: translateY(0); /* Se queda pegada abajo */
}}        .tab-btn.active {{ background: #333; color: white; }}
        
        .tools-panel {{ display: flex; flex-direction: column; gap: 10px; margin-top: 15px; }}
        .google-tool {{ background: linear-gradient(145deg, #ffffff, #DDA0DD); padding: 15px; border-radius: 15px; border: 1px solid #25282b; text-align: center; box-shadow: 5px 5px 15px #d1d1d1, -5px -5px 15px #ffffff; transition: transform 0.2s;}}
        .google-tool:hover {{
            transform: translateY(-3px);
        }}
        .google-tool input {{
            border-radius: 8px;
            border: 1px solid #25282b;
            padding: 5px;
            font-size: 16px;
            outline: none;
            box-shadow: inset 2px 2px 5px #d9dbde;
        }}

        
       /* CALCULADORA CON RESPLANDOR NEÓN */
        #calc_wrapper {{ background: #22c5bc; border-radius: 20px; padding: 15px; border: transparent; outline: none; transition: 0.3s; }}
        #calc_wrapper:focus {{ box-shadow: 0 0 20px #FF00FF, 0 0 40px #FF00FF; border: 2px solid #FF00FF; }}
        
        #calc_display_box {{ background: #fffacd; border-radius: 10px; padding: 10px; text-align: right; margin-bottom: 10px; min-height: 60px; }}
        .calc-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; }}
        .btn-c {{ background: white; border: none; font-weight: bold; border-radius: 8px; padding: 12px; cursor: pointer; box-shadow: 0 3px #ccc; font-size: 14px; }}
        .btn-c-eq {{ background: #FF00FF; color: white; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; font-size: 14px; }}
        .crono-card {{ background: #1c1c1c; border-radius: 12px; padding: 15px; color: white; font-family: sans-serif; text-align: center; }}
        /* Botones con un relieve sutil */
        .btn-c {{
            background: #f0f0f0; 
            border: none; 
            font-weight: bold; 
            border-radius: 12px; 
            padding: 12px; 
            cursor: pointer; 
            /* Sombra pequeña para que cada botón destaque */
            box-shadow: 3px 3px 6px #1da39b, -2px -2px 5px #27ebd2;
            transition: transform 0.1s;
        }}

        /* Efecto de "clic" real */
        .btn-c:active {{
            transform: scale(0.95);
            box-shadow: inset 2px 2px 5px #b1b1b1;
        }}


   /* FORZADO ULTRA-COMPACTO PARA LA FILA DE ESTADO */

/* SELECTOR DE ALTA ESPECIFICIDAD PARA LA FILA DE ESTADO */
html body .meli-table tbody tr:last-child td {{
    height: 25px !important;       /* Altura sin reducción */
    min-height: 25px !important;   /* Elimina restricciones */
    max-height: 20px !important;   /* Bloquea el crecimiento */
    padding-top: 2px !important;
    padding-bottom: 3px !important;
    line-height: 25px !important;  /* Centra el texto en el nuevo alto */
    font-size: 14px !important;    /* Reduce un poco la letra */
}}

/* Forzar que la fila misma no tenga altura mínima */
html body .meli-table tbody tr:last-child {{
    height: 16px !important;
}}


/* Ocultar flechas por defecto en inputs numéricos de la lista */
.in-2pct-lista::-webkit-outer-spin-button,
.in-2pct-lista::-webkit-inner-spin-button {{
    -webkit-appearance: none;
    margin: 0;
}}
.in-2pct-lista {{
    -moz-appearance: textfield;
}}


/* Colores y sombras (la sombra da el efecto de grosor) */
.btn-start {{ background: #28a745; color: white; box-shadow: 0 5px 0 #1e7e34; }}
.btn-stop  {{ background: #ffc107; color: #333;  box-shadow: 0 5px 0 #d39e00; }}
.btn-reset {{ background: #dc3545; color: white; box-shadow: 0 5px 0 #bd2130; }}

/* EFECTO DE CLIC (REACCIÓN) */
.crono-card button:active {{
    transform: translateY(4px); /* El botón baja físicamente */
    box-shadow: 0 1px 0 #333;   /* La sombra se reduce, pareciendo que se hunde */
}}

/* Efecto Hover (brillo sutil al pasar el mouse) */
.crono-card button:hover {{
    filter: brightness(1.1);
}}

/* Ajuste específico para los encabezados de Polígonos */
#body-plan-container th, 
.meli-table:nth-of-type(2) th {{
    font-size: 22px !important;    /* Tamaño de la letra */
    height: 90px !important;      /* Alto de la celda */
    padding: 11px 6px !important; /* Espacio interno */
    vertical-align: middle !important;
}}


.btn-step-sis:active {{
    transform: scale(0.90);
    background-color: #e2e8f0 !important;
}}



/* ===== MODO EXCEL CORREGIDO ===== */ 

body.excel-view #fleet-float,
body.excel-view #ruteo-float,
body.excel-view .tools-panel,
body.excel-view #btn-excel-view {{
    display: none !important;
}}

/* TABLAS MODO EXCEL: Encabezados compactos y datos legibles */
body.excel-view .meli-table td {{
    padding: 2px 3px !important;
    font-size: 14px !important; /* Datos legibles de 14px */
}}

body.excel-view .meli-table th {{
    padding: 2px 1px !important;       
    font-size: 11px !important;        
    letter-spacing: -0.3px !important; 
    overflow: hidden !important;
    line-height: 1.0 !important;        /* Hace que las dos líneas estén muy juntas y ordenadas */
    vertical-align: middle !important;
}}


/* ===== TOTAL RUTEADAS EN VISTA EXCEL (más grande y visible) ===== */
body.excel-view .meli-table tfoot.fila-total td {{
    font-size: 16px !important;   /* tamaño letra */
    padding: 6px 8px !important;  /* alto de la fila */
    line-height: 18px !important;
    font-weight: 900 !important;
}}

body.excel-view .meli-table tfoot.fila-total td[id^="total-ruteadas-"] {{
    font-size: 20px !important;   /* tamaño del número */
    font-weight: 900 !important;
    color: #66CDAA !important;
    text-align: center !important;
}}


/* ===== POLÍGONOS MODO EXCEL (FORZADO) ===== */

body.excel-view .poligono-bloque table {{
    border-collapse: collapse !important;
    width: 120% !important;
    table-layout: fixed !important; /* Mantiene las columnas bajo control estricto */
}}

body.excel-view .poligono-bloque td, 
body.excel-view .poligono-bloque th {{
    padding: 8px 3px !important;    /* Aumentamos el primer valor (6px) para dar altura */
    height: 60px !important;        /* Forzamos una altura de fila más cómoda */
    font-size: 13px !important;     /* Subimos un pelín la letra para que se lea bien */
    overflow: hidden !important;
    white-space: nowrap !important;
    text-overflow: ellipsis !important;
    text-align: center !important;
    vertical-align: middle !important;
}}

/* Fuerza anchos mínimos para las columnas críticas */
body.excel-view .poligono-bloque th:nth-child(5) {{ width: 90px !important; }} /* SCHEDULE */
body.excel-view .poligono-bloque th:nth-child(6) {{ width: 55px !important; }} /* USADAS */
body.excel-view .poligono-bloque th:nth-child(7) {{ width: 45px !important; }} /* DELTA */

/* 🟢 PASO 1: ESTILOS VISUALES DEL MENÚ LATERAL */
#btn-menu-lateral {{
    position: fixed;
    top: 0px;
    left: 5px;
    z-index: 9999999;
    width: 42px;
    height: 42px;
    border: 1px solid #444;
    border-radius: 6px;
    background: #25282b;
    color: white;
    font-size: 22px;
    font-weight: bold;
    cursor: pointer;
    box-shadow: 0 3px 8px rgba(0,0,0,0.45);
}}

#btn-menu-lateral:hover {{
    background: #34383c;
}}

#menu-lateral-ruteos {{
    position: fixed;
    top: 0;
    left: -520px;
    width: 500px;
    height: 100vh;
    background: #1e2022;
    z-index: 9999998;
    border-radius: 0 18px 18px 0;
    box-shadow: 8px 0 20px rgba(0, 0, 0, 0.65);
    transition: left 0.3s ease;
    padding: 20px 15px;
    box-sizing: border-box;
    color: white;
    overflow-y: auto;
}}

#menu-lateral-ruteos.abierto {{
    left: 0;
}}

.menu-ruteos-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 15px;
    margin-bottom: 20px;
    border-bottom: 1px solid #444;
}}

.menu-ruteos-titulo {{
    font-size: 15px;
    font-weight: bold;
    letter-spacing: 1px;
    color: #66CDAA;
}}


.menu-ruteos-titulo {{
    font-size: 15px;
    font-weight: bold;
    letter-spacing: 1px;
    color: #66CDAA;
}}

/* 🟢 ESTILO PARA LOS BOTONES DEL MENÚ LATERAL */
.opcion-menu-ruteos {{
    width: 100%;
    box-sizing: border-box;
    padding: 13px 15px;
    margin-bottom: 9px;
    border-radius: 7px;
    border: 1px solid #3b3f43;
    background: #292c30;
    color: #e4e6e8;
    font-size: 14px;
    font-weight: 600;
    text-align: left;
    cursor: pointer;
    transition: all 0.2s ease;
}}

.opcion-menu-ruteos:hover {{
    background: #363a3f;
    border-color: #66CDAA;
    color: white;
    transform: translateX(4px);
}}


</style> 
</head>

<body>
<div id="google-alert">⚠️ <span id="alert-msg"></span> [ENTER para cerrar]</div>



<!-- 🔔 BANNER FLOTANTE DE ALERTA (LETRAS MÁS GRANDES) -->
<div id="modal-alerta-ruteo" style="display: none; position: fixed; top: 8px; left: 50%; transform: translateX(-50%); width: 96%; max-width: 480px; z-index: 99999999; pointer-events: auto; box-sizing: border-box;">
    <div style="background: #141619; border: 3px solid #FFE600; border-radius: 12px; width: 100%; padding: 14px 12px; box-sizing: border-box; color: #ffffff; font-family: sans-serif; text-align: left; animation: pulsoTarjetaAlerta 0.7s infinite alternate;">
        
        <!-- Encabezado de Emergencia -->
        <div style="background: linear-gradient(90deg, #dc2626 0%, #991b1b 100%); margin: -14px -12px 12px -12px; padding: 10px 12px; border-radius: 9px 9px 0 0; display: flex; align-items: center; justify-content: space-between; gap: 6px; border-bottom: 2px solid #FFE600;">
            <div style="display: flex; align-items: center; gap: 8px; min-width: 0;">
                <span style="font-size: 24px; flex-shrink: 0; animation: vibrarCampana 0.3s infinite alternate;">🚨</span>
                <div style="min-width: 0;">
                    <div style="font-size: 11px; color: #FFE600; font-weight: 900; letter-spacing: 0.8px;">¡ATENCIÓN! INICIA RUTEO</div>
                    <div id="alerta-ruteo-titulo" style="font-size: 21px; font-weight: 900; color: #ffffff; word-wrap: break-word; line-height: 1.15;">RUTEO</div>
                </div>
            </div>
            <div style="display: flex; align-items: center; gap: 6px; flex-shrink: 0;">
                <span id="alerta-ruteo-hora" style="background: #FFE600; color: #000000; padding: 4px 8px; border-radius: 5px; font-weight: 900; font-size: 13px; white-space: nowrap;">00:00</span>
                <button onclick="cerrarAlertaRuteo()" title="Cerrar alerta (ENTER)" style="background: rgba(0,0,0,0.45); color: #ffffff; border: 1.5px solid #ffffff; border-radius: 5px; width: 28px; height: 28px; font-weight: bold; font-size: 15px; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; padding: 0;">✕</button>
            </div>
        </div>

        <!-- Cuerpo de alertas con letra más grande (15px) -->
        <div id="alerta-ruteo-cuerpo" style="font-size: 15px; line-height: 1.45; color: #ffffff; display: flex; flex-direction: column; gap: 10px; word-wrap: break-word;">
            <!-- Aquí se inyectan las alertas dinámicas -->
        </div>

        <button onclick="cerrarAlertaRuteo()" style="margin-top: 12px; width: 100%; background: linear-gradient(180deg, #FFE600 0%, #f59e0b 100%); color: #000000; border: 1.5px solid #ffffff; padding: 10px; border-radius: 8px; font-weight: 900; font-size: 14px; cursor: pointer; box-shadow: 0 3px 10px rgba(255, 230, 0, 0.4); text-transform: uppercase;">
            ✅ ENTENDIDO / CERRAR (CLIC)
        </button>
    </div>
</div>


<style>
@keyframes pulsoTarjetaAlerta {{
    0% {{
        border-color: #FFE600;
        box-shadow: 0 4px 18px rgba(255, 230, 0, 0.55), 0 0 25px rgba(220, 38, 38, 0.5);
    }}
    100% {{
        border-color: #ff2a2a;
        box-shadow: 0 4px 25px rgba(255, 42, 42, 0.95), 0 0 35px rgba(255, 230, 0, 0.75);
    }}
}}

@keyframes vibrarCampana {{
    0% {{ transform: rotate(-15deg) scale(1.05); }}
    100% {{ transform: rotate(15deg) scale(1.2); }}
}}
</style>




<!-- 🟢 ESTRUCTURA DEL MENÚ LATERAL -->
<button id="btn-menu-lateral" onclick="toggleMenuLateralVisual()" title="Abrir menú">☰</button>

<div id="menu-lateral-ruteos">
    <div class="menu-ruteos-header">
        <span class="menu-ruteos-titulo">MENÚ PRINCIPAL</span>
        <button onclick="toggleMenuLateralVisual()" style="border:none; background:transparent; color:white; font-size:21px; cursor:pointer;">✕</button>
    </div>
    
    <!-- 🧹 OPCIÓN 1: LIMPIAR PANTALLA -->
    <button class="opcion-menu-ruteos" onclick="limpiarPantallaCompleta()">🧹 &nbsp; LIMPIAR PANTALLA</button>

    <!-- 👁️ OPCIÓN 2: OCULTAR PLANES EXTRA -->

    <!-- 🗺️ OPCIÓN 3: MAPA DE EXTENDIDO -->
    <button class="opcion-menu-ruteos" onclick="toggleMapaOperativo()">🗺️ &nbsp; MAPA DE EXTENDIDO</button>

    <!-- CONTENEDOR DEL MAPA CON ZOOM -->
    <div id="panel-mapa-operativo" style="display: none; margin-top: 10px; padding: 10px; background: #17191b; border: 1px solid #34383d; border-radius: 12px; text-align: center;">
        <div style="display: flex; gap: 5px; justify-content: center; margin-bottom: 8px;">
            <button onclick="aplicarZoomMapa(1.2)" style="background: #25282b; color: white; border: 1px solid #555; padding: 4px 10px; border-radius: 4px; cursor: pointer; font-weight: bold;">🔍 +</button>
            <button onclick="aplicarZoomMapa(0.8)" style="background: #25282b; color: white; border: 1px solid #555; padding: 4px 10px; border-radius: 4px; cursor: pointer; font-weight: bold;">🔍 -</button>
            <button onclick="resetearZoomMapa()" style="background: #25282b; color: white; border: 1px solid #555; padding: 4px 10px; border-radius: 4px; cursor: pointer;">↺ Restablecer</button>
            <button onclick="abrirMapaPantallaCompleta()" style="background: #20B2AA; color: white; border: none; padding: 4px 10px; border-radius: 4px; cursor: pointer; font-weight: bold;">⤢ Ampliar</button>
        </div>

        <div id="contenedor-img-scroll" style="overflow: auto; max-height: 400px; border-radius: 8px; border: 1px solid #222;">
            <img id="img-mapa-operativo" src="https://drive.google.com/thumbnail?id=1M4GLEwFzhLrZjV-zmvGrdTQhC6IjwxOJ&sz=w1000" alt="Mapa Operativo" onclick="abrirMapaPantallaCompleta()" style="width: 100%; transition: transform 0.2s ease; transform-origin: top left; cursor: zoom-in;" title="Haz clic para abrir en pantalla completa" />
        </div>
</div>
    <!-- 📝 AQUÍ VA EL NUEVO BOTÓN: OPCIÓN 4 AGREGAR NOTA SVC -->
    <button class="opcion-menu-ruteos" onclick="abrirModalNotasSVC()" style="margin-top: 10px;">📝 &nbsp; AGREGAR NOTA SVC</button>

</div> <!-- 👈 AQUÍ SE CIERRA CORRECTAMENTE EL MENÚ LATERAL -->

<!-- MODAL MAPA PANTALLA COMPLETA SUPERPUESTO -->
<div id="modal-mapa-fullscreen" onclick="cerrarMapaPantallaCompleta()" style="display: none; position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: rgba(0, 0, 0, 0.85); z-index: 99999999; justify-content: center; align-items: center; cursor: zoom-out;">
    <span style="position: absolute; top: 15px; right: 25px; color: white; font-size: 35px; font-weight: bold;">✕</span>
    <img src="https://drive.google.com/thumbnail?id=1M4GLEwFzhLrZjV-zmvGrdTQhC6IjwxOJ&sz=w1000" style="max-width: 90%; max-height: 90%; border-radius: 8px; box-shadow: 0 0 20px rgba(0,0,0,0.8);" />
</div>

<!-- 📝 AQUÍ VA EL NUEVO MODAL EMERGENTE DE NOTAS SVC -->
<div id="modal-notas-svc" style="display: none; position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: rgba(15, 15, 18, 0.96); z-index: 9999999; padding: 25px; box-sizing: border-box; font-family: sans-serif;">
    <div style="max-width: 600px; margin: 50px auto; background: #25282b; border: 2px solid #20B2AA; border-radius: 12px; padding: 25px; box-shadow: 0 10px 30px rgba(0,0,0,0.8);">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #444; padding-bottom: 12px; margin-bottom: 20px;">
            <h2 style="color: #20B2AA; margin: 0; font-size: 20px; display: flex; align-items: center; gap: 8px;">📝 AGREGAR INFORMACIÓN DE SVC</h2>
            <button onclick="cerrarModalNotasSVC()" style="cursor: pointer; background: #dc3545; color: white; border: none; padding: 6px 12px; border-radius: 4px; font-weight: bold;">✕ CERRAR</button>
        </div>

        <div style="display: flex; flex-direction: column; gap: 15px;">
            <div>
                <label style="color: #d0d0d0; font-size: 13px; font-weight: bold; display: block; margin-bottom: 5px;">SVC / Tema:</label>
                <input type="text" id="input-nota-svc" placeholder="Ej. SJA1" style="width: 100%; box-sizing: border-box; padding: 10px; border-radius: 6px; border: 1px solid #555; background: #141414; color: white; font-size: 14px; font-weight: bold;">
            </div>

            <div>
                <label style="color: #d0d0d0; font-size: 13px; font-weight: bold; display: block; margin-bottom: 5px;">Información Adicional:</label>
                <textarea id="input-contenido-nota-svc" placeholder="Escribe aquí la información adicional que se debe considerar..." rows="4" style="width: 100%; box-sizing: border-box; padding: 10px; border-radius: 6px; border: 1px solid #555; background: #141414; color: white; font-size: 14px; resize: vertical;"></textarea>
            </div>

            <div style="display: flex; justify-content: flex-end; gap: 10px; margin-top: 10px;">
                <button onclick="cerrarModalNotasSVC()" style="cursor: pointer; background: #555; color: white; border: none; padding: 8px 16px; font-weight: bold; border-radius: 6px;">Cancelar</button>
                <button onclick="guardarNotaDesdeBot()" style="cursor: pointer; background: #20B2AA; color: white; border: none; padding: 8px 20px; font-weight: bold; border-radius: 6px;">💾 GUARDAR INFORMACIÓN</button>
            </div>
        </div>
    </div>
</div>

<div style="display:flex; flex-direction:column; gap:20px; width:100%;">


    <!-- COLUMNA DERECHA --> 


<!-- PANEL SUPERIOR -->
<div style="
    width:100%;
    padding:0;
    margin-bottom:10px;
">

<!-- 👇 RUTEO EN PANTALLA (DROPDOWN MODERNO CENTRADO) -->
<div style="
    background-color: #1e2022; 
    padding: 10px 18px; 
    border-radius: 12px; 
    text-align: center; 
    margin-bottom: 12px; 
    border: 1px solid #34383d;
    box-shadow: 0 4px 15px rgba(0,0,0,0.4);
    position: relative;
    max-width: 400px;
    margin-left: auto;
    margin-right: auto;
">
    <div style="font-size: 10px; color: #d0d0d0; font-weight: 800; letter-spacing: 1.5px; text-transform: uppercase; margin-bottom: 6px;">
        👇 RUTEO EN PANTALLA
    </div>

    <!-- Select nativo oculto para mantener compatibilidad con las funciones de tu app -->
    <select id="ciclo-selector" onchange="cambiarCiclo(this.value)" style="display: none !important;">
        <option value="2">🟢 C1 SCP1</option>
        <option value="6">🔴 C1 SJA1</option>
        <option value="7">🔴 C1 SCH1</option>
        <option value="8">🔴 C1 SMD1</option>
        <option value="1">🟡 PREC SMX5</option>
        <option value="5">🟡 PREC SMX2</option>
        <option value="4" selected>🟢 SISTÉMICO</option>
        <option value="9">🟣 C1 VACÍA</option>
        <option value="10">🟡 PREC SMX8</option>
    </select>

    <!-- Botón visible del Dropdown -->
    <div id="custom-dropdown-btn" onclick="toggleCustomDropdown()" style="
        background: #282c30;
        color: #ffffff;
        padding: 8px 16px;
        border-radius: 8px;
        font-size: 18px;
        font-weight: 800;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        border: 1px solid #42474e;
        transition: all 0.2s ease;
        user-select: none;
    ">
        <span id="custom-dropdown-selected" style="text-align: center; width: 100%;">🟢 SISTÉMICO</span>
        <span style="font-size: 12px; color: #888; transition: transform 0.2s; position: absolute; right: 16px;" id="dropdown-arrow">▼</span>
    </div>

    <!-- Lista desplegable estilizada -->
    <div id="custom-dropdown-menu" style="
        display: none;
        position: absolute;
        top: 100%;
        left: 0;
        right: 0;
        background: #25282c;
        border: 1px solid #42474e;
        border-radius: 10px;
        margin-top: 6px;
        box-shadow: 0 8px 20px rgba(0,0,0,0.6);
        z-index: 99999;
        overflow: hidden;
    ">
        <div class="custom-option" onclick="seleccionarOpcionCustom('2', '🟢 C1 SCP1')">🟢 C1 SCP1</div>
        <div class="custom-option" onclick="seleccionarOpcionCustom('6', '🔴 C1 SJA1')">🔴 C1 SJA1</div>
        <div class="custom-option" onclick="seleccionarOpcionCustom('7', '🔴 C1 SCH1')">🔴 C1 SCH1</div>
        <div class="custom-option" onclick="seleccionarOpcionCustom('8', '🔴 C1 SMD1')">🔴 C1 SMD1</div>
        <div class="custom-option" onclick="seleccionarOpcionCustom('1', '🟡 PREC SMX5')">🟡 PREC SMX5</div>
        <div class="custom-option" onclick="seleccionarOpcionCustom('5', '🟡 PREC SMX2')">🟡 PREC SMX2</div>
        <div class="custom-option" onclick="seleccionarOpcionCustom('4', '🟢 SISTÉMICO')">🟢 SISTÉMICO</div>
        <div class="custom-option" onclick="seleccionarOpcionCustom('9', '🟣 C1 VACÍA')">🟣 C1 VACÍA</div>
        <div class="custom-option" onclick="seleccionarOpcionCustom('10', '🟡 PREC SMX8')">🟡 PREC SMX8</div>
    </div>
</div>

<style>
    .custom-option {{
        padding: 10px 16px;
        font-size: 15px;
        font-weight: 700;
        color: #e0e0e0;
        text-align: center;
        cursor: pointer;
        transition: background 0.15s ease, color 0.15s ease;
        border-bottom: 1px solid #2e3237;
    }}
    .custom-option:last-child {{
        border-bottom: none;
    }}
    .custom-option:hover {{
        background: #20B2AA;
        color: #ffffff;
    }}
</style>

<script>
    function toggleCustomDropdown() {{
        const menu = document.getElementById("custom-dropdown-menu");
        const arrow = document.getElementById("dropdown-arrow");
        const visible = menu.style.display === "block";
        
        menu.style.display = visible ? "none" : "block";
        arrow.style.transform = visible ? "rotate(0deg)" : "rotate(180deg)";
    }}

    function seleccionarOpcionCustom(valor, texto) {{
        document.getElementById("custom-dropdown-selected").innerHTML = texto;
        toggleCustomDropdown();
        
        const selNative = document.getElementById("ciclo-selector");
        if (selNative) {{
            selNative.value = valor;
        }}

        if (typeof cambiarCiclo === "function") {{
            cambiarCiclo(valor);
        }}
    }}

    document.addEventListener("click", function(event) {{
        const dropdown = document.getElementById("custom-dropdown-btn");
        const menu = document.getElementById("custom-dropdown-menu");
        if (dropdown && menu && !dropdown.contains(event.target) && !menu.contains(event.target)) {{
            menu.style.display = "none";
            const arrow = document.getElementById("dropdown-arrow");
            if (arrow) arrow.style.transform = "rotate(0deg)";
        }}
    }});
</script>



<div id="panel-control-unico" style="
    display: flex; 
    justify-content: space-between; 
    align-items: center; 
    gap: 6px; 
    background: #25282b; 
    padding: 12px 8px; 
    border-radius: 10px; 
    color: white; 
    margin: 15px 0; 
    width: 100%; 
    box-sizing: border-box;
    overflow: hidden;
">
    <!-- Columna 1: Hora Actual -->
    <div style="flex: 1; min-width: 0; text-align: center;">
        <div id="hora-actual" style="font-size: clamp(14px, 5vw, 22px); font-weight: bold; white-space: nowrap;">00:00:00</div>
        <div style="font-size: clamp(7px, 2.2vw, 9px); color: #26d0ff; letter-spacing: 0.5px; margin-top: 2px;">HORA ACTUAL</div>
    </div>

    <!-- Columna 2: Siguiente Ruteo -->
    <div style="flex: 1.15; min-width: 0; text-align: center; border-left: 1px solid rgba(255,255,255,0.4); border-right: 1px solid rgba(255,255,255,0.4); padding: 0 4px;">
        <div id="proximo-ruteo" style="font-size: clamp(13px, 4.2vw, 16px); font-weight: bold; color: #ff9b21; line-height: 1.1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">Sin tareas</div>
        <div id="hora-ruteo" style="font-size: clamp(11px, 3.5vw, 14px); font-weight: bold; color: #ffffff; margin-top: 2px; white-space: nowrap;">--</div>
        <div style="font-size: clamp(7px, 2.2vw, 9px); color: #d0d0d0; letter-spacing: 0.5px; margin-top: 2px;">SIGUIENTE RUTEO</div>
    </div>

    <!-- Columna 3: Tiempo Restante -->
    <div style="flex: 1; min-width: 0; text-align: center;">
        <div id="cuenta-regresiva" style="font-size: clamp(14px, 5vw, 22px); font-weight: bold; color: #7CFFB2; white-space: nowrap;">00:00</div>
        <div style="font-size: clamp(7px, 2.2vw, 9px); color: #d0d0d0; letter-spacing: 0.5px; margin-top: 2px;">TIEMPO RESTANTE</div>
    </div>
</div>




        <div id="resumen-flota-ruteada" style="display: flex; gap: 15px; margin: 15px 0; justify-content: center;">
        <div style="background: #d7e5fa; padding: 8px; border-radius: 5px; border: 1px solid #bbdefb; text-align: center; width: 100px;">
            <div style="font-size: 10px; font-weight: bold; color: #0861c7;">MLP</div>
            <div id="val-mlp-rute-2" style="font-size: 14px; font-weight: bold;">0</div>
        </div>
        <div style="background: #c6f7f3; padding: 8px; border-radius: 5px; border: 1px solid #68b0ac; text-align: center; width: 100px;">
            <div style="font-size: 10px; font-weight: bold; color: #12736d;">RENTAL</div>
            <div id="val-rental-rute-2" style="font-size: 14px; font-weight: bold;">0</div>
        </div>
        <div style="background: #d3f5d3; padding: 8px; border-radius: 5px; border: 1px solid #90EE90; text-align: center; width: 100px;">
            <div style="font-size: 10px; font-weight: bold; color: #209626;">CAR</div>
            <div id="val-car-rute-2" style="font-size: 14px; font-weight: bold;">0</div>
        </div>
    </div>


<div id="dos-pct-global"
     style="
        background:#f5f5f5;
        border:1px solid #d0d0d0;
        border-radius:6px;
        padding:6px;
        margin-bottom:10px;
        text-align:center;
        font-weight:bold;
        color:#25282b;">
</div>






<!-- 3. CONTENEDOR EXCLUSIVO PARA LA TABLA QUE SÍ VA A FLOTAR -->
<div id="fleet-sticky" class="fleet-normal">

  <!-- Barrita con evento pointerdown nativo para soltado perfecto -->
  <div id="handle-moverse-flotante" 
       onpointerdown="iniciarArrastreFlotante(event)"
       style="display:none; width:100%; height:28px; background:#343a40; color:#ffffff; font-size:11px; font-weight:bold; line-height:28px; border-radius:6px 6px 0 0; margin:-6px -6px 6px -6px; cursor:grab; user-select:none; z-index:9999999; position:relative; padding:0 8px; box-sizing:border-box; touch-action:none;">
    
    <span style="float:left;">:: CLIC Y ARRASTRA AQUÍ PARA MOVER ::</span>
    
    <button onclick="toggleFleetFloating();" 
            onpointerdown="event.stopPropagation();"
            style="float:right; margin-top:3px; cursor:pointer; background:#dc3545; color:white; border:none; padding:2px 8px; border-radius:4px; font-size:10px; font-weight:bold; outline:none;">
      ✕ NORMAL (enter)
    </button>
    
    <div style="clear:both;"></div>
  </div>

  <!-- AQUÍ SIGUEN TODAS TUS TABLAS (tab-2, tab-6, tab-7, etc.) SIN CAMBIOS -->





  <!-- TABLAS DE DISPONIBILIDAD INTEGRADAS DENTRO DE FLEET-STICKY -->
  <div id="tab-2" class="t-content" style="display:none;">
      <table class="meli-table" style="width: 100%; table-layout: fixed; border-collapse: collapse;">
          <thead>
              <tr style="background: linear-gradient(180deg, #0a2e42 0%, #25282b 100%); color: white;">
                  <th style="border-right: 0.5px solid #25282b; padding: 4px 8px; font-size: 14px; color: #25282b !important;">UNIDAD</th>
                  <th colspan="2" style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 105px;">ORH</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">% OCUP</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MIN</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MAX</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color:#25282b !important; width:60px;">SCHEDULE</th>
                  <th style="border-right:0.7px solid #25282b; padding:4px 9px; font-size:11px; color:#25282b !important; width:57px; text-align:center; display:table-cell; vertical-align:middle;">USADAS</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color:#25282b !important; width:50px;">DELTA</th>
              </tr>
          </thead>
          <tbody id="body-2">{gen_master_rows(u_C1, 2)}</tbody>
          <tfoot class="fila-total">
              <tr class="fila-total">
                  <td style="border:none;"></td>
                  <td colspan="6" style="padding:6px; text-align:right;">🚛 TOTAL RUTEADAS</td>
                  <td id="total-ruteadas-2" style="text-align:center; color:#3CB371; font-size:16px; font-weight:bold;">0</td>
              </tr>
          </tfoot>
      </table>
  </div>

  <div id="tab-6" class="t-content" style="display:none;">
      <table class="meli-table" style="width: 100%; table-layout: fixed; border-collapse: collapse;">
          <thead>
              <tr style="background: linear-gradient(180deg, #0a2e42 0%, #25282b 100%); color: white;">
                  <th style="border-right: 0.5px solid #25282b; padding: 4px 8px; font-size: 14px; color: #25282b !important;">UNIDAD</th>
                  <th colspan="2" style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 105px;">ORH</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">% OCUP</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MIN</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MAX</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color:#25282b !important; width:60px;">SCHEDULE</th>
                  <th style="border-right:0.7px solid #25282b; padding:4px 9px; font-size:11px; color:#25282b !important; width:57px; text-align:center; display:table-cell; vertical-align:middle;">USADAS</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color:#25282b !important; width:50px;">DELTA</th>
              </tr>
          </thead>
          <tbody id="body-6">{gen_master_rows(u_C1_SJA1, 6)}</tbody>
          <tfoot class="fila-total"> 
              <tr class="fila-total">
                  <td style="border:none;"></td>
                  <td colspan="6" style="padding:6px; text-align:right;">🚛 TOTAL RUTEADAS</td>
                  <td id="total-ruteadas-6" style="text-align:center; color:#3CB371; font-size:16px; font-weight:bold !important;">0</td>
              </tr>
          </tfoot>
      </table>
  </div>



<div id="tab-7" class="t-content" style="display:none;">
    <table class="meli-table" style="width: 100%; table-layout: fixed; border-collapse: collapse;">
        <thead>
            <tr style="background: linear-gradient(180deg, #0a2e42 0%, #25282b 100%); color: white;">
                  <th style="border-right: 0.5px solid #25282b; padding: 4px 8px; font-size: 14px; color: #25282b !important;">UNIDAD</th>
                  <th colspan="2" style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 105px;">ORH</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">% OCUP</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MIN</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MAX</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color:#25282b !important; width:60px;">SCHEDULE</th>
                  <th style="border-right:0.7px solid #25282b; padding:4px 9px; font-size:11px; color:#25282b !important; width:57px; text-align:center; display:table-cell; vertical-align:middle;">USADAS</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color:#25282b !important; width:50px;">DELTA</th>
              </tr>
        </thead>
        <tbody id="body-7">{gen_master_rows(u_C1_SCH1, 7)}</tbody>
        <tfoot class="fila-total"> 
    <tr class="fila-total">
        <td style="border:none;"></td>
        <td colspan="6" style="padding:6px; text-align:right;">🚛 TOTAL RUTEADAS</td>
        <td id="total-ruteadas-7" style="text-align:center; color:#3CB371; font-size:16px; font-weight:bold !important;">0</td>
    </tr>
</tfoot>
    </table>
</div>


<div id="tab-8" class="t-content" style="display:none;">
    <table class="meli-table" style="width: 100%; table-layout: fixed; border-collapse: collapse;">
        <thead>
            <tr style="background: linear-gradient(180deg, #0a2e42 0%, #25282b 100%); color: white;">
                  <th style="border-right: 0.5px solid #25282b; padding: 4px 8px; font-size: 14px; color: #25282b !important;">UNIDAD</th>
                  <th colspan="2" style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 105px;">ORH</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">% OCUP</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MIN</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MAX</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color:#25282b !important; width:60px;">SCHEDULE</th>
                  <th style="border-right:0.7px solid #25282b; padding:4px 9px; font-size:11px; color:#25282b !important; width:57px; text-align:center; display:table-cell; vertical-align:middle;">USADAS</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color:#25282b !important; width:50px;">DELTA</th>
              </tr>
        </thead>
        <tbody id="body-8">{gen_master_rows(u_C1_SMD1, 8)}</tbody>
        <tfoot class="fila-total"> 
    <tr class="fila-total">
        <td style="border:none;"></td>
        <td colspan="6" style="padding:6px; text-align:right;">🚛 TOTAL RUTEADAS</td>
        <td id="total-ruteadas-8" style="text-align:center; color:#3CB371; font-size:16px; font-weight:bold !important;">0</td>
    </tr>
</tfoot>
    </table>
</div>




  <div id="tab-1" class="t-content" style="display:none;">
      <table class="meli-table" style="width: 100%; table-layout: fixed; border-collapse: collapse;">
          <thead>
              <tr style="background: linear-gradient(180deg, #0a2e42 0%, #25282b 100%); color: white;">
                  <th style="border-right: 0.5px solid #25282b; padding: 4px 8px; font-size: 14px; color: #25282b !important;">UNIDAD</th>
                  <th colspan="2" style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 105px;">ORH</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">% OCUP</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MIN</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MAX</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color: #25282b !important; width:60px;">SCHEDULE</th>
                  <th style="border-right:0.7px solid #25282b; padding:4px 9px; font-size:11px; color:#25282b !important; width:57px; text-align:center; display:table-cell; vertical-align:middle;">USADAS</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color: #25282b !important; width:50px;">DELTA</th>
              </tr>
          </thead>
          <tbody id="body-1">{gen_master_rows(u_PREC, 1)}</tbody>
          <tfoot class="fila-total">
              <tr class="fila-total">
                  <td style="border:none;"></td>
                  <td colspan="6" style="padding:6px; text-align:right;">🚛 TOTAL RUTEADAS</td>
                  <td id="total-car-real-1" style="text-align:center; color:#3CB371; font-size:16px; font-weight:bold;">0</td>
              </tr>
          </tfoot>
      </table>
  </div>

  <div id="tab-5" class="t-content" style="display:none;">
      <table class="meli-table" style="width: 100%; table-layout: fixed; border-collapse: collapse;">
          <thead>
              <tr style="background: linear-gradient(180deg, #0a2e42 0%, #25282b 100%); color: white;">
                  <th style="border-right: 0.5px solid #25282b; padding: 4px 8px; font-size: 14px; color: #25282b !important;">UNIDAD</th>
                  <th colspan="2" style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 105px;">ORH</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">% OCUP</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MIN</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MAX</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color: #25282b !important; width:60px;">SCHEDULE</th>
                  <th style="border-right:0.7px solid #25282b; padding:4px 9px; font-size:11px; color:#25282b !important; width:57px; text-align:center; display:table-cell; vertical-align:middle;">USADAS</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color: #25282b !important; width:50px;">DELTA</th>
              </tr>
          </thead>
          <tbody id="body-5">{gen_master_rows(u_PREC_SMX2, 5)}</tbody>
          <tfoot class="fila-total">
              <tr class="fila-total">
                  <td style="border:none;"></td>
                  <td colspan="6" style="padding:6px; text-align:right;">🚛 TOTAL RUTEADAS</td>
                  <td id="total-car-real-5" style="text-align:center; color:#3CB371; font-size:16px; font-weight:bold;">0</td>
              </tr>
          </tfoot>
      </table>
  </div>

  <div id="tab-4" class="t-content">
      <table class="meli-table" style="width: 100%; table-layout: fixed; border-collapse: collapse;">
          <thead>
              <tr style="background: linear-gradient(180deg, #0a2e42 0%, #25282b 100%); color: white;">
                  <th style="border-right: 0.5px solid #25282b; padding: 4px 8px; font-size: 14px; color: #25282b !important;">UNIDAD</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MIN</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MAX</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color: #25282b !important; width:60px;">SCHEDULE</th>
                  <th style="border-right:0.7px solid #25282b; padding:4px 9px; font-size:11px; color:#25282b !important; width:57px; text-align:center; display:table-cell; vertical-align:middle;">USADAS</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color: #25282b !important; width:50px;">DELTA</th>
              </tr>
          </thead>
          <tbody id="body-4">{gen_master_rows(u_SDE, 4)}</tbody>
          <tfoot class="fila-total">
              <tr class="fila-total">
                  <td style="border:none;"></td>
                  <td colspan="3" style="padding:6px; text-align:right;">🚛 TOTAL RUTEADAS</td>
                  <td id="total-car-real-4" style="text-align:center; color:#3CB371; font-size:16px; font-weight:bold;">0</td>
              </tr>
          </tfoot>
      </table>
  </div>



<!-- TABLA FLOTA C1 VACÍA (ID 9) -->
<div id="tab-9" class="t-content" style="display:none;">
    <table class="meli-table">
        <thead>
            <tr style="background: linear-gradient(180deg, #0a2e42 0%, #25282b 100%); color: white;">
                  <th style="border-right: 0.5px solid #25282b; padding: 4px 8px; font-size: 14px; color: #25282b !important;">UNIDAD</th>
                  <th colspan="2" style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 105px;">ORH</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">% OCUP</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MIN</th>
                  <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MAX</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color:#25282b !important; width:60px;">SCHEDULE</th>
                  <th style="border-right:0.7px solid #25282b; padding:4px 9px; font-size:11px; color:#25282b !important; width:57px; text-align:center; display:table-cell; vertical-align:middle;">USADAS</th>
                  <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color:#25282b !important; width:50px;">DELTA</th>
              </tr>
        </thead>
        <tbody id="body-9">{gen_master_rows(u_C1_VACIA, 9)}</tbody>
        <tfoot class="fila-total">
            <tr class="fila-total">
                <td style="border:none;"></td>
                <td colspan="6" style="padding:6px; text-align:right;">🚛 TOTAL RUTEADAS</td>
                <td id="total-ruteadas-9" style="text-align:center; color:#3CB371; font-size:16px; font-weight:bold;">0</td>
            </tr>
        </tfoot>
    </table>
</div>



<!-- TABLA FLOTA PREC SMX8 (ID 10) -->
<div id="tab-10" class="t-content" style="display:none;">
    <table class="meli-table" style="width: 100%; table-layout: fixed; border-collapse: collapse;">
        <thead>
            <tr style="background: linear-gradient(180deg, #0a2e42 0%, #25282b 100%); color: white;">
                <th style="border-right: 0.5px solid #25282b; padding: 4px 8px; font-size: 14px; color: #25282b !important;">UNIDAD</th>
                <th colspan="2" style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 105px;">ORH</th>
                <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">% OCUP</th>
                <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MIN</th>
                <th style="border-right: 0.5px solid #25282b; padding: 2px; font-size: 11px; color: #25282b !important; width: 45px;">SPR<br>MAX</th>
                <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color:#25282b !important; width:60px;">SCHEDULE</th>
                <th style="border-right:0.7px solid #25282b; padding:4px 9px; font-size:11px; color:#25282b !important; width:57px; text-align:center; display:table-cell; vertical-align:middle;">USADAS</th>
                <th style="border-right:0.5px solid #25282b; padding:4px 8px; font-size:11px; color:#25282b !important; width:50px;">DELTA</th>
            </tr>
        </thead>
        <tbody id="body-10">{gen_master_rows(u_PREC_SMX8, 10)}</tbody>
        <tfoot class="fila-total">
            <tr class="fila-total">
                <td style="border:none;"></td>
                <td colspan="6" style="padding:6px; text-align:right;">🚛 TOTAL RUTEADAS</td>
                <td id="total-ruteadas-10" style="text-align:center; color:#3CB371; font-size:16px; font-weight:bold;">0</td>
            </tr>
        </tfoot>
    </table>
</div>



</div> <!-- CIERRE CORRECTO DEL PANEL FLOTANTE FLEET-STICKY -->

        
        
            
                <button id="toggle-tools-btn" onclick="toggleTools()" 
        style="display: none !important; 
               background:#25282b !important; 
               background-image: none !important; 
               box-shadow: none !important; 
               color: #ffffff !important; 
               border: 1px solid #4682B4; 
           font-size: 11px; 
           padding: 5px 0; 
           border-radius: 3px; 
           font-weight: bold; 
           outline: none; 
           width: 100%; 
           margin-bottom: 15px;">
    ❌ OCULTAR UTILERÍAS
</button>




                <!--
                <div style="font-weight:bold; color:#25282b; margin-bottom:10px; font-size:12px; letter-spacing:1px;">⏱️ CONVERTIDOR DE TIEMPO</div>
                <input type="number" id="min-in" placeholder="Minutos" style="width:80px; text-align:center;" oninput="convertTime()">
                <div style="margin-top:10px;">
                    <span id="time-res" style="font-size: 24px; font-weight: bold; color: #FF4500;">0h 0m</span>
                 </div>
             </div>
        </div>
    </div>
</div>
-->




<!-- COLUMNA IZQUIERDA -->


<!-- PLANNERS -->
<div style="
    width:100%;
    overflow-y:auto;
    overflow-x:hidden;
">

    <div id="titulo-planificacion-poligonos" style="
    background: #25282b !important; 
    background-image: none !important; 
    box-shadow: none !important; 
    border: none !important;
    color: #20B2AA; 
    padding: 10px; 
    border-radius: 6px; 
    text-align: center; 
    font-weight: bold; 
    margin-top: 50px !important;
    margin-bottom: 10px !important;">
    📋 PLANIFICACIÓN POR POLÍGONOS
</div>
        
        <div id="polys-2" class="p-content" style="display:none;">{gen_poligonos(u_C1)}</div>
        <div id="polys-6" class="p-content" style="display:none;">{gen_poligonos(u_C1_SJA1)}</div>
        <div id="polys-7" class="p-content" style="display:none;">{gen_poligonos(u_C1_SCH1)}</div>
        <div id="polys-8" class="p-content" style="display:none;">{gen_poligonos(u_C1_SMD1)}</div>
        <div id="polys-1" class="p-content" style="display:none;">{gen_poligonos(u_PREC)}</div>
        <div id="polys-5" class="p-content" style="display:none;">{gen_poligonos(u_PREC_SMX2)}</div>

<!-- 🟢 CONTENEDOR SISTÉMICO: CALCULADORAS 2%, CONVERTIDOR Y CALCULADORA DIVISORA -->
<div id="polys-4" class="p-content" style="display:none;">

    <!-- ⚡ 1️⃣ FILA SUPERIOR: DOS CALCULADORAS DE 2% + CONVERTIDOR DE ORH (JUNTAS ARRIBA) -->
    <div style="display: flex; flex-direction: row; max-width: 700px; margin: 30px auto 20px auto; gap: 16px; align-items: stretch; justify-content: center;">
        
        

        <!-- RECUADRO 2: NÚMEROS MÁS GRANDES -->
        <div style="flex: 1; display: flex; flex-direction: column; gap: 10px;">
            
            <!-- 🟢 TARJETA 1: 2% PERMITIDO - TOTAL(+NODOS) -->
            <div style="background: #1e2022; padding: 12px 14px; border-radius: 12px; border: 1.5px solid #34383d; display: flex; flex-direction: column; align-items: center; gap: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.3); text-align: center;">
                <div>
                    <div style="font-size: 14px; font-weight: 800; color: #f76a36; letter-spacing: 0.5px; text-transform: uppercase;">MI 2%</div>
                    <input type="number" id="dos-pct-in-2" class="no-spinners" oninput="calcularDosPctIndividual(2)" onfocus="this.select()" value="0" placeholder="0"
                           style="width: 100%; box-sizing: border-box; padding: 4px; font-size: 26px; font-weight: 800; text-align: center; border-radius: 8px; border: 1.5px solid #f76a36; background: #141414; color: #DCDCDC; outline: none; margin-top: 4px; height: 46px;" />
                </div>
                <div style="width: 100%; border-top: 1px solid #34383d; padding-top: 6px;">
                    <span style="font-size: 10px; color: #aaaaaa; display: block; font-weight: bold; letter-spacing: 0.5px;">RESULTADO 2%:</span>
                    <span id="dos-pct-res-2" style="font-size: 32px; font-weight: 900; color: #f76a36; line-height: 1;">0</span>
                </div>
            </div>

            <!-- ⏱ TARJETA 2: CONVERTIDOR DE ORH -->
            <div style="background: #1e2022; padding: 12px 14px; border-radius: 12px; border: 1.5px solid #34383d; display: flex; flex-direction: column; align-items: center; gap: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.3); text-align: center;">
                <div>
                    <div style="font-size: 14px; font-weight: 800; color: #20B2AA; letter-spacing: 0.5px; text-transform: uppercase;">CONVERTIDOR ORH</div>
                    <input type="number" id="orh-minutos-in" class="no-spinners" oninput="convertirOrhRapido()" onfocus="this.select()" placeholder="Minutos"
                           style="width: 100%; box-sizing: border-box; padding: 4px; font-size: 24px; font-weight: 800; text-align: center; border-radius: 8px; border: 1.5px solid #cbd5e1; background: #ffffff; color: #0f172a; outline: none; margin-top: 4px; height: 46px;" />
                </div>
                <div style="width: 100%; border-top: 1px solid #34383d; padding-top: 6px;">
                    <span style="font-size: 10px; color: #aaaaaa; display: block; font-weight: bold; letter-spacing: 0.5px;">HORAS REALES:</span>
                    <span id="orh-horas-res" style="font-size: 30px; font-weight: 900; color: #20B2AA; font-family: monospace; line-height: 1;">00:00</span>
                </div>
            </div>

            <!-- ⏱ TARJETA 3: AJUSTE DE ORH -->
            <div style="background: #1e2022; padding: 12px 14px; border-radius: 12px; border: 1.5px solid #34383d; display: flex; flex-direction: column; gap: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.3);">
                <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #34383d; padding-bottom: 5px;">
                    <span style="font-size: 14px; font-weight: 800; color: #20B2AA; letter-spacing: 0.5px; text-transform: uppercase;">⏱️ SUBIR/BAJAR ORH</span>
                    <button id="btn-toggle-signo-orh" onclick="toggleOperacionOrh()" title="Cambiar a Suma o Resta"
                            style="cursor: pointer; background: #141414; color: #7CFFB2; border: 1px solid #20B2AA; border-radius: 5px; font-size: 9px; font-weight: 800; padding: 2px 6px; outline: none;">
                        RESTA (−)
                    </button>
                </div>

                <div style="display: flex; gap: 6px; align-items: center; justify-content: space-between;">
                    <div style="flex: 1;">
                        <span style="font-size: 9px; color: #94a3b8; font-weight: 700; display: block; text-align: center;">INICIAL</span>
                        <input type="number" id="calc-orh-inicial" class="no-spinners" 
                               onkeydown="moverFlechasOrh(event, this)" oninput="calcularAjusteOrh()" onfocus="this.select()" placeholder="0"
                               style="width: 100%; box-sizing: border-box; padding: 4px 2px; font-size: 22px; font-weight: 900; text-align: center; border: 1.5px solid #cbd5e1; background: #ffffff; color: #0f172a; outline: none; border-radius: 6px; height: 42px;" />
                    </div>

                    <span id="simbolo-operacion-orh" style="font-size: 20px; font-weight: 900; color: #20B2AA; user-select: none; padding-top: 12px;">−</span>

                    <div style="flex: 1.2;">
                        <span style="font-size: 9px; color: #94a3b8; font-weight: 700; display: block; text-align: center;">AJUSTAR</span>
                        <div style="display: flex; align-items: center; width: 100%; height: 42px;">
                            <button onclick="pasoMinutosOrh(-15)" title="-15m"
                                    style="cursor: pointer; background: #282c30; color: #dc2626; border: 1.5px solid #cbd5e1; border-right: none; font-weight: 900; border-radius: 6px 0 0 6px; width: 24px; min-width: 24px; height: 42px; font-size: 15px; outline: none; padding: 0;">-</button>
                            <input type="number" id="calc-orh-delta" class="no-spinners" 
                                   onkeydown="moverFlechasOrh(event, this)" oninput="calcularAjusteOrh()" onfocus="this.select()" placeholder="0"
                                   style="width: 100%; box-sizing: border-box; padding: 4px 0; font-size: 22px; font-weight: 900; text-align: center; border: 1.5px solid #cbd5e1; border-left: none; border-right: none; background: #ffffff; color: #0f172a; outline: none; border-radius: 0; height: 42px;" />
                            <button onclick="pasoMinutosOrh(15)" title="+15m"
                                    style="cursor: pointer; background: #282c30; color: #20B2AA; border: 1.5px solid #cbd5e1; border-left: none; font-weight: 900; border-radius: 0 6px 6px 0; width: 24px; min-width: 24px; height: 42px; font-size: 15px; outline: none; padding: 0;">+</button>
                        </div>
                    </div>
                </div>

                <div style="background: #141414; border: 1px solid #20B2AA; border-radius: 8px; padding: 6px 8px; text-align: center; display: flex; justify-content: space-around; align-items: center; margin-top: 2px;">
                    <div>
                        <span style="font-size: 8px; color: #94a3b8; display: block; font-weight: 700;">TOTAL MIN</span>
                        <span id="calc-orh-res-min" style="font-size: 24px; font-weight: 900; color: #3483fa; line-height: 1;">0</span>
                    </div>
                    <div style="border-left: 1px solid #34383d; height: 28px;"></div>
                    <div>
                        <span style="font-size: 8px; color: #94a3b8; display: block; font-weight: 700;">EN HORAS</span>
                        <span id="calc-orh-res-hhmm" style="font-size: 22px; font-weight: 900; color: #20B2AA; font-family: monospace; line-height: 1;">00:00</span>
                    </div>
                </div>
            </div>

        </div>

    </div> 
    <!-- 🛑 FIN DE LA FILA SUPERIOR -->


    <!-- ⚡ 2️⃣ FILA INFERIOR: CALCULADORA DIVISORA AMARILLA (ABAJO SOLA Y CENTRADA) -->
    <div style="max-width: 320px; margin: 0 auto 30px auto; background: #ffe600; padding: 16px; border-radius: 14px; border: 1.5px solid #e6c200; box-shadow: 0 4px 12px rgba(0,0,0,0.08);">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; border-bottom: 1px solid #474747; padding-bottom: 6px;">
            <div style="font-size: 13px; font-weight: 800; color: #474747; letter-spacing: 0.5px; text-transform: uppercase;">🧮 CALCULADORA</div>
        </div>

        <div style="display: flex; flex-direction: column; gap: 10px; align-items: center;">
            <!-- Campo 1: IDS -->
            <div style="width: 100%;">
                <label style="font-size: 11px; color: #64748b; font-weight: 800; display: block; margin-bottom: 3px; text-align: center; letter-spacing: 0.5px;">IDS</label>
                <input type="number" id="calc-div-num1" class="no-spinners" 
                       onkeydown="moverFlechasDivisora(event, this)" 
                       oninput="calcularDivisionSistemico()" 
                       onfocus="this.select()" placeholder="0"
                       style="width: 100%; box-sizing: border-box; padding: 6px 4px; font-size: 32px; font-weight: 900; text-align: center; border: 2px solid #cbd5e1; background: #f8fafc; color: #0f172a; outline: none; border-radius: 10px; height: 60px;" />
            </div>

            <div style="font-size: 22px; font-weight: 900; color: #64748b; user-select: none; line-height: 1;">÷</div>

            <!-- Campo 2: SPR / Divisor -->
            <div style="width: 100%;">
                <label style="font-size: 11px; color: #64748b; font-weight: 800; display: block; margin-bottom: 3px; text-align: center; letter-spacing: 0.5px;">SPR</label>
                <div style="display: flex; align-items: center; gap: 0; width: 100%;">
                    <button onclick="pasoDivisorSistemico(-1)" title="Restar 1"
                            style="cursor: pointer; background: #f1f5f9; color: #dc2626; border: 2px solid #cbd5e1; border-right: none; font-weight: 900; border-radius: 10px 0 0 10px; width: 42px; min-width: 42px; height: 60px; font-size: 22px; display: inline-flex; align-items: center; justify-content: center; outline: none; flex-shrink: 0; padding: 0;"
                            onmouseenter="this.style.background='#fee2e2';" onmouseleave="this.style.background='#f1f5f9';">-</button>

                    <input type="number" id="calc-div-num2" class="no-spinners" 
                           onkeydown="moverFlechasDivisora(event, this)" 
                           oninput="calcularDivisionSistemico()" 
                           onfocus="this.select()" placeholder="0"
                           style="width: 100%; box-sizing: border-box; padding: 6px 2px; font-size: 32px; font-weight: 900; text-align: center; border: 2px solid #cbd5e1; border-left: none; border-right: none; background: #f8fafc; color: #0f172a; outline: none; border-radius: 0; height: 60px;" />

                    <button onclick="pasoDivisorSistemico(1)" title="Sumar 1"
                            style="cursor: pointer; background: #f1f5f9; color: #0f766e; border: 2px solid #cbd5e1; border-left: none; font-weight: 900; border-radius: 0 10px 10px 0; width: 42px; min-width: 42px; height: 60px; font-size: 22px; display: inline-flex; align-items: center; justify-content: center; outline: none; flex-shrink: 0; padding: 0;"
                            onmouseenter="this.style.background='#ccfbf1';" onmouseleave="this.style.background='#f1f5f9';">+</button>
                </div>
            </div>

            <div style="font-size: 22px; font-weight: 900; color: #64748b; user-select: none; line-height: 1;">=</div>

            <!-- Campo 3: Resultado Unidades -->
            <div style="width: 100%; background: #1e2022; padding: 6px 8px; border-radius: 10px; border: 2px solid #34383d; text-align: center; height: 60px; box-sizing: border-box; display: flex; flex-direction: column; justify-content: center;">
                <span style="font-size: 10px; color: #aaaaaa; display: block; font-weight: 800; letter-spacing: 0.5px;">UNIDADES:</span>
                <span id="calc-div-res" style="font-size: 38px; font-weight: 900; color: #3483fa; line-height: 0.9;">0</span>
            </div>
        </div>
    </div>






<!-- ⚡ 3️⃣ FILA INFERIOR ADICIONAL: REGISTRO DE UNIDADES (LETRAS Y NÚMEROS MÁS GRANDES) -->
    <div style="max-width: 460px; margin: 20px auto 10px auto; background: #ffffff; padding: 18px; border-radius: 14px; border: 1.5px solid #cbd5e1; box-shadow: 0 4px 12px rgba(0,0,0,0.06); position: relative;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; border-bottom: 1px solid #f1f5f9; padding-bottom: 8px;">
            <div style="font-size: 13px; font-weight: 800; color: #0f766e; letter-spacing: 0.5px; text-transform: uppercase;">🚛 REGISTRO DE UNIDADES</div>
            <span style="font-size: 12px; color: #64748b; font-weight: 700;">Filas: <strong id="cant-filas-unidades" style="color: #0f172a; font-size: 14px;">3</strong></span>
        </div>

        <!-- Contenedor Dinámico de Filas -->
        <div id="contenedor-filas-unidades" style="display: flex; flex-direction: column; gap: 12px; padding-right: 2px;">
            
            <!-- Fila Base 0 -->
            <div class="fila-unidad-item" id="fila-unidad-0" style="display: flex; gap: 10px; align-items: center; position: relative;">
                <div style="flex: 1.8; position: relative;">
                    <input type="text" class="in-unidad-nombre" id="input-u-nombre-0" 
                           oninput="buscarCoincidenciasUnidadList(this, 0)" 
                           onkeydown="navegarSugerenciasUnidadList(event, 0)" 
                           onfocus="buscarCoincidenciasUnidadList(this, 0)" 
                           placeholder="Buscar unidad (Dato 1)..." autocomplete="off"
                           style="width: 100%; box-sizing: border-box; padding: 8px 10px; font-size: 15px; font-weight: 600; color: #0f172a; border: none; border-bottom: 2px solid #cbd5e1; background: #f8fafc; outline: none; border-radius: 4px;" />
                    <div id="sug-list-0" class="sugerencias-unit-box" style="display: none; position: absolute; top: 100%; left: 0; right: 0; background: #ffffff; border: 1.5px solid #0f766e; border-radius: 6px; box-shadow: 0 8px 18px rgba(0,0,0,0.2); z-index: 99999; max-height: 160px; overflow-y: auto;"></div>
                </div>

                <div style="flex: 1; display: flex; align-items: center; justify-content: space-between; background: #f8fafc; border: 1.5px solid #cbd5e1; border-radius: 8px; padding: 2px 6px; height: 38px; box-sizing: border-box;">
                    <button onclick="pasoUnidadCantidad(0, -1)" title="Restar 1"
                            style="cursor: pointer; background: transparent; color: #dc2626; border: none; font-weight: 900; font-size: 20px; width: 28px; height: 28px; display: inline-flex; align-items: center; justify-content: center; outline: none; padding: 0;">-</button>

                    <input type="number" class="in-unidad-cant no-spinners" id="input-u-cant-0" value="0" onfocus="this.select()"
                           style="width: 36px; text-align: center; font-size: 18px; font-weight: 900; border: none; background: transparent; color: #0f172a; outline: none; padding: 0;" />

                    <button onclick="pasoUnidadCantidad(0, 1)" title="Sumar 1"
                            style="cursor: pointer; background: transparent; color: #0f766e; border: none; font-weight: 900; font-size: 20px; width: 28px; height: 28px; display: inline-flex; align-items: center; justify-content: center; outline: none; padding: 0;">+</button>
                </div>
            </div>

            <!-- Fila Base 1 -->
            <div class="fila-unidad-item" id="fila-unidad-1" style="display: flex; gap: 10px; align-items: center; position: relative;">
                <div style="flex: 1.8; position: relative;">
                    <input type="text" class="in-unidad-nombre" id="input-u-nombre-1" 
                           oninput="buscarCoincidenciasUnidadList(this, 1)" 
                           onkeydown="navegarSugerenciasUnidadList(event, 1)" 
                           onfocus="buscarCoincidenciasUnidadList(this, 1)" 
                           placeholder="Buscar unidad (Dato 2)..." autocomplete="off"
                           style="width: 100%; box-sizing: border-box; padding: 8px 10px; font-size: 15px; font-weight: 600; color: #0f172a; border: none; border-bottom: 2px solid #cbd5e1; background: #f8fafc; outline: none; border-radius: 4px;" />
                    <div id="sug-list-1" class="sugerencias-unit-box" style="display: none; position: absolute; top: 100%; left: 0; right: 0; background: #ffffff; border: 1.5px solid #0f766e; border-radius: 6px; box-shadow: 0 8px 18px rgba(0,0,0,0.2); z-index: 99999; max-height: 160px; overflow-y: auto;"></div>
                </div>

                <div style="flex: 1; display: flex; align-items: center; justify-content: space-between; background: #f8fafc; border: 1.5px solid #cbd5e1; border-radius: 8px; padding: 2px 6px; height: 38px; box-sizing: border-box;">
                    <button onclick="pasoUnidadCantidad(1, -1)" title="Restar 1"
                            style="cursor: pointer; background: transparent; color: #dc2626; border: none; font-weight: 900; font-size: 20px; width: 28px; height: 28px; display: inline-flex; align-items: center; justify-content: center; outline: none; padding: 0;">-</button>

                    <input type="number" class="in-unidad-cant no-spinners" id="input-u-cant-1" value="0" onfocus="this.select()"
                           style="width: 36px; text-align: center; font-size: 18px; font-weight: 900; border: none; background: transparent; color: #0f172a; outline: none; padding: 0;" />

                    <button onclick="pasoUnidadCantidad(1, 1)" title="Sumar 1"
                            style="cursor: pointer; background: transparent; color: #0f766e; border: none; font-weight: 900; font-size: 20px; width: 28px; height: 28px; display: inline-flex; align-items: center; justify-content: center; outline: none; padding: 0;">+</button>
                </div>
            </div>

            <!-- Fila Base 2 -->
            <div class="fila-unidad-item" id="fila-unidad-2" style="display: flex; gap: 10px; align-items: center; position: relative;">
                <div style="flex: 1.8; position: relative;">
                    <input type="text" class="in-unidad-nombre" id="input-u-nombre-2" 
                           oninput="buscarCoincidenciasUnidadList(this, 2)" 
                           onkeydown="navegarSugerenciasUnidadList(event, 2)" 
                           onfocus="buscarCoincidenciasUnidadList(this, 2)" 
                           placeholder="Buscar unidad (Dato 3)..." autocomplete="off"
                           style="width: 100%; box-sizing: border-box; padding: 8px 10px; font-size: 15px; font-weight: 600; color: #0f172a; border: none; border-bottom: 2px solid #cbd5e1; background: #f8fafc; outline: none; border-radius: 4px;" />
                    <div id="sug-list-2" class="sugerencias-unit-box" style="display: none; position: absolute; top: 100%; left: 0; right: 0; background: #ffffff; border: 1.5px solid #0f766e; border-radius: 6px; box-shadow: 0 8px 18px rgba(0,0,0,0.2); z-index: 99999; max-height: 160px; overflow-y: auto;"></div>
                </div>

                <div style="flex: 1; display: flex; align-items: center; justify-content: space-between; background: #f8fafc; border: 1.5px solid #cbd5e1; border-radius: 8px; padding: 2px 6px; height: 38px; box-sizing: border-box;">
                    <button onclick="pasoUnidadCantidad(2, -1)" title="Restar 1"
                            style="cursor: pointer; background: transparent; color: #dc2626; border: none; font-weight: 900; font-size: 20px; width: 28px; height: 28px; display: inline-flex; align-items: center; justify-content: center; outline: none; padding: 0;">-</button>

                    <input type="number" class="in-unidad-cant no-spinners" id="input-u-cant-2" value="0" onfocus="this.select()"
                           style="width: 36px; text-align: center; font-size: 18px; font-weight: 900; border: none; background: transparent; color: #0f172a; outline: none; padding: 0;" />

                    <button onclick="pasoUnidadCantidad(2, 1)" title="Sumar 1"
                            style="cursor: pointer; background: transparent; color: #0f766e; border: none; font-weight: 900; font-size: 20px; width: 28px; height: 28px; display: inline-flex; align-items: center; justify-content: center; outline: none; padding: 0;">+</button>
                </div>
            </div>

        </div>

        <!-- Botones de Control (+ / - Filas) -->
        <div style="display: flex; gap: 8px; margin-top: 14px;">
            <button onclick="removerFilaUnidadList()" title="Eliminar última fila"
                    style="flex: 1; cursor: pointer; background: #f1f5f9; color: #64748b; border: 1px solid #cbd5e1; font-weight: 700; border-radius: 6px; padding: 6px 0; font-size: 18px; transition: all 0.15s ease;"
                    onmouseenter="this.style.background='#fee2e2'; this.style.color='#dc2626';" 
                    onmouseleave="this.style.background='#f1f5f9'; this.style.color='#64748b';">-</button>

            <button onclick="agregarFilaUnidadList()" title="Agregar fila"
                    style="flex: 1; cursor: pointer; background: #f1f5f9; color: #0f766e; border: 1px solid #cbd5e1; font-weight: 700; border-radius: 6px; padding: 6px 0; font-size: 18px; transition: all 0.15s ease;"
                    onmouseenter="this.style.background='#ccfbf1'; this.style.color='#0d9488';" 
                    onmouseleave="this.style.background='#f1f5f9'; this.style.color='#0f766e';">+</button>
        </div>
    </div>


</div> <!-- 🛑 AQUÍ SE CIERRA POLYS-4 -->

<div id="polys-9" class="p-content" style="display:none;">{gen_poligonos(u_C1_VACIA)}</div>
<div id="polys-10" class="p-content" style="display:none;">{gen_poligonos(u_PREC_SMX8)}</div>

<div id="excel-polys" style="display:none; margin-top:10px;">
    <div style="background:#25282b; color:white; font-weight:bold; text-align:center; padding:8px; font-size:18px; border:1px solid #0f5b84;">
        📋 RESUMEN DE POLÍGONOS
    </div>

    <table style="width:100%; border-collapse:collapse; background:white; font-size:16px; table-layout:fixed;">
        <thead>
            <tr style="background:#25282b; color:white; height:28px;">
                <th style="border:1px solid #c0c0c0;">PLAN</th>
                <th style="border:1px solid #c0c0c0;">VOL</th>
                <th style="border:1px solid #c0c0c0;">UNIDAD</th>
                <th style="border:1px solid #c0c0c0; width:55px;">ASIG</th>
                <th style="border:1px solid #c0c0c0;">NODO</th>
            </tr>
        </thead>
        <tbody id="excel-polys-body"></tbody>
    </table>
</div>

<!-- CONTADOR FLOTANTE OCULTO -->
<div id="fleet-float" hidden>
    <div style="font-weight:bold; margin-bottom:8px;">
        🚛 DISPONIBLE
    </div>

    <div id="fleet-float-body">
        Cargando...
    </div>
</div>





<script>

    const perfiles = {json.dumps(PERFILES)};
    const perfilActual = "{perfil_actual}";

    let currentTab = 2;
    let editedRowsPlan = new Set();
    let curC = "";
    let chronoInterval;
    let startTime;
    let elapsedTime = 0;
    let estadoPaquetesAntesDeExcel = "none"; // Guarda si el bloque estaba abierto o cerrado

    // 🟢 PASO 1: ABRIR/CERRAR MENÚ LATERAL (FUNCIÓN TOTALMENTE ISOLADA)
    function toggleMenuLateralVisual() {{
        const menu = document.getElementById("menu-lateral-ruteos");
        const boton = document.getElementById("btn-menu-lateral");
        if (!menu) return;
        menu.classList.toggle("abierto");
        if (boton) {{
            boton.style.display = menu.classList.contains("abierto") ? "none" : "block";
        }}
    }}


    // 🟢 Cálculo dinámico del 2% para los dos recuadros de Sistémico
    function calcularDosPctIndividual(idIndex) {{
        const inputVal = parseFloat(document.getElementById(`dos-pct-in-${{idIndex}}`)?.value) || 0;
        const resDisplay = document.getElementById(`dos-pct-res-${{idIndex}}`);

        if (resDisplay) {{
            let resultado = Math.round(inputVal * 0.02);
            resDisplay.innerText = resultado.toLocaleString();
        }}
    }}


    // 🟢 CÁLCULO CON 1 DECIMAL + NAVEGACIÓN CON FLECHAS
    function calcularDivisionSistemico() {{
        const num1 = parseFloat(document.getElementById('calc-div-num1')?.value) || 0;
        const num2 = parseFloat(document.getElementById('calc-div-num2')?.value) || 0;
        const resDisplay = document.getElementById('calc-div-res');

        if (!resDisplay) return;

        if (num1 > 0 && num2 > 0) {{
            let resultado = (num1 / num2).toFixed(1); // 1 decimal exacto
            resDisplay.innerText = resultado;
        }} else {{
            resDisplay.innerText = "0";
        }}
    }}


    let operacionOrhEsResta = true;

    // 🟢 ALTERNAR MODO ENTRE RESTA Y SUMA
    function toggleOperacionOrh() {{
        operacionOrhEsResta = !operacionOrhEsResta;
        const btn = document.getElementById("btn-toggle-signo-orh");
        const sim = document.getElementById("simbolo-operacion-orh");

        if (operacionOrhEsResta) {{
            if (btn) {{
                btn.innerText = "RESTA (−)";
                btn.style.color = "#7CFFB2";
                btn.style.borderColor = "#20B2AA";
            }}
            if (sim) sim.innerText = "−";
        }} else {{
            if (btn) {{
                btn.innerText = "SUMA (+)";
                btn.style.color = "#facc15";
                btn.style.borderColor = "#facc15";
            }}
            if (sim) sim.innerText = "+";
        }}
        calcularAjusteOrh();
    }}

    // 🟢 CÁLCULO DEL ORH AJUSTADO
    function calcularAjusteOrh() {{
        const orhIni = parseFloat(document.getElementById('calc-orh-inicial')?.value) || 0;
        const delta = parseFloat(document.getElementById('calc-orh-delta')?.value) || 0;
        const resMin = document.getElementById('calc-orh-res-min');
        const resHhmm = document.getElementById('calc-orh-res-hhmm');

        if (!resMin || !resHhmm) return;

        let totalMin = 0;
        if (operacionOrhEsResta) {{
            totalMin = Math.max(0, orhIni - delta);
        }} else {{
            totalMin = orhIni + delta;
        }}

        resMin.innerText = Math.round(totalMin);

        let horas = Math.floor(totalMin / 60);
        let mins = Math.round(totalMin % 60);
        let hStr = String(horas).padStart(2, '0');
        let mStr = String(mins).padStart(2, '0');
        resHhmm.innerText = `${{hStr}}:${{mStr}}`;
    }}


    // 🟢 NAVEGACIÓN DIRECTA CON FLECHAS EN LA CALCULADORA DE ORH
    function moverFlechasOrh(e, elem) {{
        const in1 = document.getElementById('calc-orh-inicial');
        const in2 = document.getElementById('calc-orh-delta');

        if (!in1 || !in2) return;

        if ((e.key === 'ArrowRight' || e.key === 'ArrowDown') && elem === in1) {{
            e.preventDefault();
            in2.focus();
            in2.select();
        }}
        
        if ((e.key === 'ArrowLeft' || e.key === 'ArrowUp') && elem === in2) {{
            e.preventDefault();
            in1.focus();
            in1.select();
        }}
    }}

    // 🟢 BOTONES +/- DE INCREMENTO RÁPIDO (EJ. 15, 30, 45, 60 MIN)
    function pasoMinutosOrh(delta) {{
        const inputMin = document.getElementById('calc-orh-delta');
        if (!inputMin) return;

        let valActual = parseFloat(inputMin.value) || 0;
        let nuevoVal = Math.max(0, valActual + delta);

        inputMin.value = nuevoVal;
        calcularAjusteOrh();
    }}



    // 🟢 NAVEGACIÓN DIRECTA CON FLECHAS EN CALCULADORA DIVISORA
    function moverFlechasDivisora(e, elem) {{
        const in1 = document.getElementById('calc-div-num1');
        const in2 = document.getElementById('calc-div-num2');

        if (!in1 || !in2) return;

        // Si presionas Flecha Derecha o Abajo estando en IDS (in1) -> Pasa a SPR (in2)
        if ((e.key === 'ArrowRight' || e.key === 'ArrowDown') && elem === in1) {{
            e.preventDefault();
            in2.focus();
            in2.select();
        }}
        
        // Si presionas Flecha Izquierda o Arriba estando en SPR (in2) -> Regresa a IDS (in1)
        if ((e.key === 'ArrowLeft' || e.key === 'ArrowUp') && elem === in2) {{
            e.preventDefault();
            in1.focus();
            in1.select();
        }}
    }}


    function pasoDivisorSistemico(delta) {{
        const inputDiv = document.getElementById('calc-div-num2');
        if (!inputDiv) return;

        let valActual = parseFloat(inputDiv.value) || 0;
        let nuevoVal = Math.max(1, valActual + delta); // Evita dividores menores a 1

        inputDiv.value = nuevoVal;
        calcularDivisionSistemico();
    }}


    // 🟢 CÁLCULO SUMATORIA Y 2% EN TIEMPO REAL (DATO 1)
    function calcularDosPctDato1Dinámico() {{
        const celdas = document.querySelectorAll('.in-2pct-lista');
        let sumaTotal = 0;

        celdas.forEach(input => {{
            let val = parseFloat(input.value) || 0;
            sumaTotal += val;
        }});

        const elSuma = document.getElementById('dos-pct-suma-total-1');
        const elRes = document.getElementById('dos-pct-res-1');

        if (elSuma) elSuma.innerText = sumaTotal.toLocaleString();
        if (elRes) elRes.innerText = Math.ceil(sumaTotal * 0.02).toLocaleString();
    }}

    // 🟢 NAVEGACIÓN CON FLECHAS (ARRIBA Y ABAJO SIN AUMENTAR NÚMEROS)
    function navegarConFlechas2Pct(event, currentInput) {{
        if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {{
            event.preventDefault(); // Evita que la flecha modifique el número
            const celdas = Array.from(document.querySelectorAll('.in-2pct-lista'));
            const index = celdas.indexOf(currentInput);

            if (event.key === 'ArrowDown' && index < celdas.length - 1) {{
                celdas[index + 1].focus();
                celdas[index + 1].select();
            }} else if (event.key === 'ArrowUp' && index > 0) {{
                celdas[index - 1].focus();
                celdas[index - 1].select();
            }}
        }}
    }}

    // 🟢 AÑADIR NAVEGACIÓN Y CELDAS DINÁMICAS AL PRESIONAR EL BOTÓN +
    function agregarCelda2Pct() {{
        const contenedor = document.getElementById('contenedor-celdas-2pct');
        if (!contenedor) return;

        const numCeldas = contenedor.querySelectorAll('.in-2pct-lista').length + 1;
        const nuevaInput = document.createElement('input');
        
        nuevaInput.type = 'number';
        nuevaInput.className = 'in-2pct-lista';
        nuevaInput.placeholder = `Dato ${{numCeldas}}`;
        nuevaInput.onkeydown = function(e) {{ navegarConFlechas2Pct(e, this); }};
        nuevaInput.oninput = calcularDosPctDato1Dinámico;
        nuevaInput.onfocus = function() {{ this.select(); }};
        nuevaInput.style.cssText = "width: 100%; padding: 6px; font-size: 15px; font-weight: 600; text-align: center; border: none; border-bottom: 1.5px solid #cbd5e1; background: #f8fafc; color: #0f172a; outline: none; border-radius: 4px;";

        contenedor.appendChild(nuevaInput);
        nuevaInput.focus();
    }}

    // 🟢 ELIMINAR ÚLTIMA CELDA DINÁMICA AL PRESIONAR EL BOTÓN -
    function removerCelda2Pct() {{
        const contenedor = document.getElementById('contenedor-celdas-2pct');
        if (!contenedor) return;

        const celdas = contenedor.querySelectorAll('.in-2pct-lista');
        if (celdas.length > 1) {{
            contenedor.removeChild(celdas[celdas.length - 1]);
            calcularDosPctDato1Dinámico();
        }}
    }}

    // 🟢 CÁLCULO DEL DATO 2 INDIVIDUAL (DATO ESTÁTICO)
    function calcularDosPctIndividual(num) {{
        if (num === 2) {{
            const input2 = parseFloat(document.getElementById('dos-pct-in-2')?.value) || 0;
            const res2 = document.getElementById('dos-pct-res-2');
            if (res2) res2.innerText = Math.ceil(input2 * 0.02).toLocaleString();
        }}
    }}


    // 🟢 LÓGICA DE BÚSQUEDA Y SUGERENCIAS DESPLEGABLES CON TECLADO
    function buscarCoincidenciasUnidad(input, idx) {{
        const query = input.value.toLowerCase().trim();
        const boxSug = document.getElementById(`sis-sug-${{idx}}`);
        if (!boxSug) return;

        boxSug.innerHTML = "";
        
        // Muestra sugerencias coincidentes o catálogo completo si hace focus sin escribir
        const coincidencias = Object.keys(catalogoUnidadesExtendido).filter(nombre => 
            query === "" || nombre.toLowerCase().includes(query)
        );

        if (coincidencias.length === 0) {{
            boxSug.style.display = "none";
            return;
        }}

        coincidencias.forEach((nombre, itemIndex) => {{
            const spr = catalogoUnidadesExtendido[nombre][1];
            const item = document.createElement("div");
            item.className = `sug-item-${{idx}}`;
            item.style.cssText = "padding: 8px 12px; font-size: 14px; font-weight: 600; color: #1e293b; cursor: pointer; transition: background 0.1s ease; border-bottom: 1px solid #f1f5f9;";
            item.innerHTML = `<span style="color:#0f172a;">${{nombre}}</span> <span style="font-size:12px; color:#94a3b8; float:right;">SPR: ${{spr}}</span>`;
            
            item.onmouseenter = function() {{
                resaltarSugerenciaItem(idx, itemIndex);
            }};

            item.onclick = function() {{
                seleccionarUnidadSugerida(idx, nombre, spr);
            }};

            boxSug.appendChild(item);
        }});

        boxSug.style.display = "block";
    }}

    let indiceSugerenciaSeleccionada = {{}};

    function resaltarSugerenciaItem(idx, itemIndex) {{
        const items = document.querySelectorAll(`.sug-item-${{idx}}`);
        items.forEach((it, i) => {{
            if (i === itemIndex) {{
                it.style.background = "#ccfbf1";
                it.style.color = "#0f766e";
            }} else {{
                it.style.background = "transparent";
                it.style.color = "#1e293b";
            }}
        }});
        indiceSugerenciaSeleccionada[idx] = itemIndex;
    }}

    function navegarSugerenciasUnidad(event, idx) {{
        const boxSug = document.getElementById(`sis-sug-${{idx}}`);
        if (!boxSug || boxSug.style.display === "none") return;

        const items = document.querySelectorAll(`.sug-item-${{idx}}`);
        if (items.length === 0) return;

        let currentIndex = indiceSugerenciaSeleccionada[idx] ?? -1;

        if (event.key === "ArrowDown") {{
            event.preventDefault();
            currentIndex = (currentIndex + 1) % items.length;
            resaltarSugerenciaItem(idx, currentIndex);
            items[currentIndex].scrollIntoView({{ block: "nearest" }});
        }} else if (event.key === "ArrowUp") {{
            event.preventDefault();
            currentIndex = (currentIndex - 1 + items.length) % items.length;
            resaltarSugerenciaItem(idx, currentIndex);
            items[currentIndex].scrollIntoView({{ block: "nearest" }});
        }} else if (event.key === "Enter") {{
            event.preventDefault();
            if (currentIndex >= 0 && items[currentIndex]) {{
                items[currentIndex].click();
            }}
        }} else if (event.key === "Escape") {{
            boxSug.style.display = "none";
        }}
    }}



    // 🟢 AL SELECCIONAR UNIDAD DE LA LISTA SUGERIDA
    function seleccionarUnidadSugerida(idx, nombre, spr) {{
        const inputNombre = document.getElementById(`sis-nombre-${{idx}}`);
        const inputSpr = document.getElementById(`sis-spr-${{idx}}`);
        const boxSug = document.getElementById(`sis-sug-${{idx}}`);

        if (inputNombre) inputNombre.value = nombre;
        if (inputSpr) inputSpr.value = spr; // Inyecta SPR automático
        if (boxSug) boxSug.style.display = "none";

        const fila = document.getElementById(`sis-tr-${{idx}}`);
        const planIdx = fila ? fila.getAttribute('data-plan-idx') : null;

        if (planIdx !== null) {{
            calcularPlanSistemico(planIdx);
        }} else {{
            distribuirAutomaticoSistemico();
        }}
    }}



    function agregarFilaSistemico() {{
        const tbody = document.getElementById("tbody-hibrido-sistemico");
        if (!tbody) return;

        const numFilas = tbody.querySelectorAll("tr.fila-hibrida-sis").length;
        const nuevaTr = document.createElement("tr");

        nuevaTr.className = "fila-hibrida-sis";
        nuevaTr.setAttribute("data-disp", "0");
        nuevaTr.setAttribute("data-usadas", "0");
        nuevaTr.style.cssText = "border-bottom: 1px solid #e2e8f0; height: 62px; transition: background 0.15s ease;";

        nuevaTr.innerHTML = `
            <td style="padding: 12px 10px; text-align: left; vertical-align: middle; position: relative;">
                <input type="text" class="edit-name-sis" id="sis-nombre-${{numFilas}}" oninput="buscarCoincidenciasUnidad(this, ${{numFilas}}); calcularFilaHibrida(${{numFilas}});" onkeydown="navegarSugerenciasUnidad(event, ${{numFilas}})" onfocus="buscarCoincidenciasUnidad(this, ${{numFilas}})" placeholder="Buscar unidad (ej. car, mlp)..." autocomplete="off"
                       style="width: 100%; box-sizing: border-box; font-weight: 600; font-size: 16px; color: #1e293b; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; -webkit-font-smoothing: antialiased; outline: none; border: none; border-bottom: 1.5px solid #cbd5e1; background: #f8fafc; padding: 4px 6px; border-radius: 4px;" />
                <div id="sis-sug-${{numFilas}}" class="sugerencias-sis-box" style="display: none; position: absolute; top: 80%; left: 10px; right: 10px; background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); z-index: 999; max-height: 160px; overflow-y: auto;"></div>
            </td>
            <td style="text-align: center; padding: 6px; vertical-align: middle;">
                <input type="number" id="sis-spr-${{numFilas}}" value="0" oninput="calcularFilaHibrida(${{numFilas}})" onfocus="this.select()"
                       style="width: 60px; text-align: center; padding: 4px 2px; font-weight: 500; font-size: 15px; border: none; border-bottom: 1px solid #cbd5e1; background: transparent; color: #94a3b8; outline: none;" />
            </td>
            <td style="text-align: center; padding: 6px; vertical-align: middle;">
                <div style="display: flex; align-items: center; justify-content: center; gap: 3px;">
                    <!-- Botón Restar en JS con dobles llaves -->
                    <button onclick="restarUnidadHibrida(${{numFilas}})" class="btn-step-sis" title="Restar 1"
                            style="cursor: pointer; background: transparent; color: #0f766e; border: none; font-weight: 800; font-size: 22px; width: 28px; height: 28px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; user-select: none; transition: all 0.15s ease;"
                            onmouseenter="this.style.background='#fee2e2'; this.style.color='#b91c1c'; this.style.boxShadow='0 0 8px rgba(220, 38, 38, 0.4)';" 
                            onmouseleave="this.style.background='transparent'; this.style.color='#dc2626'; this.style.boxShadow='none';">-</button>
                    
                    <!-- Contenedor del número de Utilizados + Badge Rojo Flotante -->
                    <div style="position: relative; display: inline-flex; align-items: center;">
                        <span contenteditable="true" class="u-manual-sis" id="sis-usadas-${{numFilas}}" oninput="actualizarUsadasValor(${{numFilas}}); calcularFilaHibrida(${{numFilas}});" onfocus="this.select()"
                              style="font-weight: 600; font-size: 21px; color: #0f172a; -webkit-font-smoothing: antialiased; min-width: 26px; text-align: center; outline: none; padding: 2px 2px; border-bottom: 1.5px solid #cbd5e1;">0</span>
                        
                        <!-- 🟢 BADGE ROJO DE EXCESO (+X) -->
                        <span id="sis-badge-exceso-${{numFilas}}" style="display: none; position: absolute; top: -10px; right: -14px; font-size: 11px; background: #dc2626; color: #ffffff; padding: 2px 5px; border-radius: 4px; font-weight: 800; line-height: 1; z-index: 10; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; -webkit-font-smoothing: antialiased; letter-spacing: -0.2px;"></span>
                    </div>

                    <!-- Botón Sumar -->
                    <button onclick="sumarUnidadHibrida(${{numFilas}})" class="btn-step-sis" title="Sumar 1"
                            style="cursor: pointer; background: transparent; color: #0f766e; border: none; font-weight: 800; font-size: 22px; width: 28px; height: 28px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; user-select: none; transition: all 0.15s ease;"
                            onmouseenter="this.style.background='#ccfbf1'; this.style.color='#0d9488'; this.style.boxShadow='0 0 8px rgba(15, 118, 110, 0.4)';" 
                            onmouseleave="this.style.background='transparent'; this.style.color='#0f766e'; this.style.boxShadow='none';">+</button>
                    
                    <span style="color: #94a3b8; font-size: 13px; font-weight: 400; padding: 0 1px;">de</span>
                    
                    <!-- Disponibles -->
                    <span contenteditable="true" class="disp-sis" id="sis-disp-${{numFilas}}" oninput="actualizarDispValor(${{numFilas}}); calcularFilaHibrida(${{numFilas}});" onfocus="this.select()"
                          style="font-weight: 500; font-size: 21px; color: #64748b; -webkit-font-smoothing: antialiased; min-width: 26px; text-align: center; outline: none; padding: 2px 2px; border-bottom: 1.5px solid #cbd5e1;">0</span>
                </div>
            </td>
            <td style="text-align: center; padding: 6px; vertical-align: middle;">
                <input type="number" id="sis-vol-${{numFilas}}" value="0" oninput="calcularFilaHibrida(${{numFilas}})" onfocus="this.select()" placeholder="0"
                       style="width: 78px; text-align: center; padding: 4px 2px; font-weight: 600; font-size: 16px; border: none; border-bottom: 1.5px solid #0f766e; background: #f8fafc; color: #0f766e; outline: none; border-radius: 2px;" />
            </td>
            <td style="text-align: center; padding: 6px; vertical-align: middle;">
                <span id="sis-res-${{numFilas}}" style="font-weight: 600; font-size: 22px; color: #16a34a; -webkit-font-smoothing: antialiased;">0</span>
            </td>
        `;

        tbody.appendChild(nuevaTr);
        const nuevoInput = document.getElementById(`sis-nombre-${{numFilas}}`);
        if (nuevoInput) nuevoInput.focus();
    }}
    


    // 🟢 REMOVER ÚLTIMA FILA
    function removerFilaSistemico() {{
        const tbody = document.getElementById("tbody-hibrido-sistemico");
        if (!tbody) return;

        const filas = tbody.querySelectorAll("tr.fila-hibrida-sis");
        if (filas.length > 1) {{
            tbody.removeChild(filas[filas.length - 1]);
            sincronizarTotalesSistemico();
        }}
    }}



    // 🟢 SUMAR UNIDAD (+1) Y REEVALUAR BADGE ROJO
    function sumarUnidadHibrida(idx) {{
        const elUsadas = document.getElementById(`sis-usadas-${{idx}}`);
        if (elUsadas) {{
            let val = parseInt(elUsadas.innerText) || 0;
            elUsadas.innerText = val + 1;
            actualizarUsadasValor(idx);
            calcularFilaHibrida(idx);
        }}
    }}



    // 🟢 CÁLCULO DE FILA Y FORZADO DE BADGE ROJO DE EXCESO (+X)
    function calcularFilaHibrida(idx) {{
        const inputNombre = document.getElementById(`sis-nombre-${{idx}}`);
        const elUsadas = document.getElementById(`sis-usadas-${{idx}}`);
        const elDisp = document.getElementById(`sis-disp-${{idx}}`);
        
        const elSpr = parseFloat(document.getElementById(`sis-spr-${{idx}}`)?.value) || 0;
        const elVol = parseFloat(document.getElementById(`sis-vol-${{idx}}`)?.value) || 0;
        const elRes = document.getElementById(`sis-res-${{idx}}`);

        // 1. Cálculo de Paquetes ÷ SPR
        if (elRes) {{
            if (elVol > 0 && elSpr > 0) {{
                let calc = Math.ceil(elVol / elSpr);
                elRes.innerText = calc;
            }} else {{
                elRes.innerText = "0";
            }}
        }}

        // 2. Lógica del Badge Rojo de Exceso para Car 3h, Car 5h y Car 8h
        if (inputNombre && elUsadas && elDisp) {{
            const nombre = (inputNombre.value || inputNombre.innerText || "").toLowerCase().trim();
            const usadas = parseInt(elUsadas.innerText) || 0;
            const disp = parseInt(elDisp.innerText) || 0;

            // Busca el badge o lo crea directamente si no existe en el DOM
            let badge = document.getElementById(`sis-badge-exceso-${{idx}}`);
            if (!badge) {{
                badge = document.createElement('span');
                badge.id = `sis-badge-exceso-${{idx}}`;
                badge.style.cssText = 'font-size: 11px; background: #d32f2f; color: #ffffff; padding: 1px 5px; border-radius: 4px; font-weight: 800; margin-left: 2px; margin-right: 2px; display: inline-block; vertical-align: middle; line-height: 1.2;';
                
                // Lo inyecta inmediatamente al lado derecho del primer número (Utilizados)
                elUsadas.after(badge);
            }}

            // Comprueba si la unidad es exclusivamente Car 3h, Car 5h o Car 8h
            const esCarValido = nombre.includes("car 3h") || nombre.includes("car - 3h") ||
                                nombre.includes("car 5h") || nombre.includes("car - 5h") ||
                                nombre.includes("car 5h") || nombre.includes("small van - 9h") ||
                                nombre.includes("car 8h") || nombre.includes("car - 8h");

            if (esCarValido && usadas > disp) {{
                const exceso = usadas - disp;
                badge.innerText = `+${{exceso}}`;
                badge.style.display = "inline-block";
                badge.title = `Exceso de ${{exceso}} unidad(es) sobre la disponibilidad`;
            }} else {{
                badge.style.display = "none";
            }}
        }}

        // 3. Sincroniza totales superiores si la pestaña activa es Sistémico
        if (currentTab === 4) {{
            sincronizarTotalesSistemico();
        }}
    }}
    

    // 🟢 CONVERTIDOR RÁPIDO DE ORH (MINUTOS A HORAS)
    function convertirOrhRapido() {{
        const inputMin = parseFloat(document.getElementById('orh-minutos-in')?.value) || 0;
        const resDisplay = document.getElementById('orh-horas-res');

        if (resDisplay) {{
            if (inputMin > 0) {{
                let horas = Math.floor(inputMin / 60);
                let mins = Math.round(inputMin % 60);
                let hStr = String(horas).padStart(2, '0');
                let mStr = String(mins).padStart(2, '0');
                resDisplay.innerText = `${{hStr}}:${{mStr}}`;
            }} else {{
                resDisplay.innerText = '00:00';
            }}
        }}
    }}


    function recalc() {{
        // 🟢 CANDADO PARA SISTÉMICO: Si estamos en la pestaña 4, no buscar tablas eliminadas
        if (currentTab === 4) return;

        let fleet = {{}};
        
        // --- NORMALIZACIÓN DE PESTAÑA PARA MANEJO DE IDS ---
        let tabId = currentTab;
        // ----------------------------------------------------


        // 1. Capturar datos de la flota (Tabla de arriba)
        document.querySelectorAll('#body-' + tabId + ' tr').forEach(row => {{
            let nameCell = row.querySelector('.edit-name');
            if (!nameCell) return;
            let name = nameCell.innerText.trim();
            let sch = parseInt(row.querySelector('.f-stock')?.innerText) || 0;
            let mi = row.querySelector('.edit-spr-min'), ma = row.querySelector('.edit-spr-max'), fs = row.querySelector('.f-stock');
            
            if(sch > 0) {{
                // --- ESTE ES EL COLOR DE FONDO DE LA FILA COMPLETA ---
                row.style.background = "white"; 

                // --- ESTE ES EL COLOR DE FONDO DE LA CELDA DE STOCK Y MÍNIMOS ---
                if (fs) fs.style.background = "#fcf8cc"; 

                // =======================================================================
                // 🔥 AQUÍ SE CAMBIA EL COLOR DE SPR MIN Y SPR MAX CUANDO SCHEDULE > 0
                // =======================================================================
                if (mi) {{ mi.style.background = "#ffffff"; mi.style.color = "#25282b"; mi.style.fontWeight = "bold"; }}
                if (ma) {{ ma.style.background = "#ffffff"; ma.style.color = "#25282b"; ma.style.fontWeight = "bold"; }}

                // --- ESTE ES EL COLOR DEL NOMBRE DE LA UNIDAD ---
                nameCell.style.color = "#25282b";
                nameCell.style.fontWeight = "bold";
            }} else {{
                row.style.background = "#DCDCDC"; 
                if (fs) fs.style.background = "#FFFF00"; 
                if (mi) {{ mi.style.background = "#dcdcdc"; mi.style.color = "#969696"; mi.style.fontWeight = "normal"; }}
                if (ma) {{ ma.style.background = "#dcdcdc"; ma.style.color = "#969696"; ma.style.fontWeight = "normal"; }}
                
                nameCell.style.color = "#969696";
                nameCell.style.fontWeight = "normal";
            }}
            
            if(name !== "" && name !== "NUEVA UNIDAD") {{
                fleet[name] = {{ max: parseFloat(ma?.innerText)||0, stock: sch, used: 0 }};
            }}
        }});


        // --- INICIO DEL BLOQUE DE SINCRONIZACIÓN ---
        let mapeoRuteadas = {{}};
        document.querySelectorAll('#polys-' + tabId + ' .calc-row').forEach(row => {{
            let s = row.querySelector('.s-type')?.value;
            let u = parseInt(row.querySelector('.u-manual')?.innerText) || 0;
            if (s && s !== "Seleccionar...") {{
                mapeoRuteadas[s] = (mapeoRuteadas[s] || 0) + u;
            }}
        }});

        document.querySelectorAll('#body-' + tabId + ' tr').forEach(row => {{
            let nameCell = row.querySelector('.edit-name');
            let ruteadaCell = row.querySelector('.f-ruteadas');
            if (nameCell && ruteadaCell) {{
                let name = nameCell.innerText.trim();
                ruteadaCell.innerText = mapeoRuteadas[name] || 0;
            }}
        }});
        // --- FIN DEL BLOQUE DE SINCRONIZACIÓN ---



        // 2. Calcular ocupación por polígono (Tabla de abajo)
        document.querySelectorAll('#polys-' + tabId + ' .poligono-bloque').forEach(bl => {{
            let vT = parseFloat(bl.querySelector('.v-total-val')?.innerText) || 0, vA = 0;
            let vCalcEl = bl.querySelector('.v-calculado-total');

            let nombrePlanPadre = bl.querySelector('td[rowspan]')?.innerText?.toUpperCase()?.trim() || "";
            let esCentro = (nombrePlanPadre === "⚠️ CENTRO 1" || nombrePlanPadre === "⚠️ CENTRO 2");
            
            let celdaNodos = bl.querySelector('.nodos-val');
            let tieneNodo = (tabId == 6 && celdaNodos && parseInt(celdaNodos.innerText) > 0);
            
            let filas = bl.querySelectorAll('.calc-row');

            filas.forEach((r, index) => {{
                let sType = r.querySelector('.s-type');
                let uManual = r.querySelector('.u-manual');
                let sp = r.querySelector('.spr-real-val');
                
                if (!sType || !uManual || !sp) return;

                if (!esCentro && tieneNodo && index === 0 && (sType.value === "" || sType.value === "Seleccionar...")) {{
                    sType.value = "Large Van MLP foráneo";
                    uManual.innerText = "1";
                }}

                if (sType.value === "" || sType.value === "Seleccionar...") {{
                    uManual.innerText = "0";
                }}
                
                let s = sType.value;
                let u = parseInt(uManual.innerText) || 0;

                let nombrePlanPadre = bl.querySelector('td[rowspan]')?.innerText?.toUpperCase() || "";
                if (nombrePlanPadre.includes("ALCHICHICA")) {{
                    if (s !== "Seleccionar..." && s !== "") {{
                        vA += (u * (parseFloat(sp.innerText) || 0));
                        sp.style.fontWeight = "bold";
                        sp.style.setProperty("background-color", "#edf2f2");
                        sp.style.setProperty("color", "#25282b");
                    }}
                    return; 
                }}

                if(s !== "Seleccionar..." && s !== "" && fleet[s]) {{
                    if(!editedRowsPlan.has(r)) sp.innerText = fleet[s].max; 
                    fleet[s].used += u; 
                    vA += (u * (parseFloat(sp.innerText) || 0));
                    sp.style.setProperty("background-color", "#edf2f2");
                    sp.style.setProperty("color", "#25282b");
                }} else {{
                    sp.style.setProperty("background-color", "#FFFFFF");
                }}
            }});

            if (vCalcEl) vCalcEl.innerText = Math.round(vA);
            let d = bl.querySelector('.p-diff');
            let diffVal = Math.round(vA);
            if (d) {{
                if (vT === 0) d.innerText = "VACÍO";
                else if (diffVal === Math.round(vT)) {{ d.innerText = "OK"; d.style.background = "#61b888"; }}
                else if (vA > vT) {{ d.innerText = "EXCESO: " + Math.round(vA - vT); d.style.background = "#f2bd5c"; }}
                else {{ d.innerText = "FALTAN: " + Math.round(vT - vA); d.style.background = "#fc9a88"; }}
            }}
        }});



        // 3. REPLICAR Y CALCULAR DELTA BASADO EN "RUTEADAS" MANUALES
        document.querySelectorAll('#body-' + tabId + ' tr').forEach(row => {{
            let nameCell = row.querySelector('.edit-name');
            if (!nameCell) return;
            
            let n = nameCell.innerText.trim();
            
            let ruteadasManuales = parseFloat(row.querySelector('.f-ruteadas')?.innerText || 0);
            let stock = parseFloat(row.querySelector('.f-stock')?.innerText || 0);
            let cL = row.querySelector('.f-left'); 
            
            let ruteadaCell = row.querySelector('.f-ruteadas');
            if (ruteadaCell) {{
                if (ruteadasManuales > 0) {{
                    ruteadaCell.style.backgroundColor = "#d3f0e5"; 
                    ruteadaCell.style.color = "#008B8B";           
                    ruteadaCell.style.fontWeight = "bold";
                }} else {{
                    ruteadaCell.style.backgroundColor = "#dcdcdc";
                    ruteadaCell.style.color = "";
                    ruteadaCell.style.fontWeight = "bold";
                }}
            }}

            if (cL) {{
                let exceso = ruteadasManuales - stock; 
                
                if (exceso > 0) {{
                    cL.innerText = "+" + exceso;
                    cL.style.color = "red"; 
                    cL.style.fontWeight = "bold"; 
                    cL.style.background = "transparent";
                }} else if (ruteadasManuales === stock && stock > 0) {{
                    cL.innerText = "0";
                    cL.style.color = "white"; 
                    cL.style.background = "#fc765d"; 
                    cL.style.fontWeight = "bold";
                }} else {{
                    let restantes = stock - ruteadasManuales;
                    cL.innerText = restantes;
                    cL.style.color = "#17191a"; 
                    cL.style.background = "transparent"; 
                    cL.style.fontWeight = "normal";
                }}
            }}
        }});




        // 3.5 BADGE DE UNIDADES ADICIONALES EN POLÍGONOS
        let contadorAcumulado = {{}};

        document.querySelectorAll('#polys-' + tabId + ' .calc-row').forEach(r => {{
            let sel = r.querySelector('.s-type')?.value;
            let uCell = r.querySelector('.u-manual-cell');
            let divFlex = uCell ? uCell.querySelector('div') : null;
            let spanU = r.querySelector('.u-manual');
            let uManual = parseInt(spanU?.innerText) || 0;

            if (!divFlex) return;

            let badge = divFlex.querySelector('.badge-adicional');

            if (sel && sel !== "Seleccionar..." && fleet[sel] && uManual > 0) {{
                let stockInicial = fleet[sel].stock;
                let usadasPrevias = contadorAcumulado[sel] || 0;

                let cubiertasPorSchedule = Math.max(0, Math.min(uManual, stockInicial - usadasPrevias));
                let excesoFila = uManual - cubiertasPorSchedule;

                contadorAcumulado[sel] = usadasPrevias + uManual;

                if (excesoFila > 0) {{
                    if (!badge) {{
                        badge = document.createElement('span');
                        badge.className = 'badge-adicional';
                        badge.style.cssText = 'font-size: 10px; background: #d32f2f; color: white; padding: 1px 4px; border-radius: 3px; font-weight: bold; margin-left: 2px;';
                        if (spanU) spanU.after(badge);
                    }}
                    badge.innerText = `+${{excesoFila}}`;
                    badge.style.display = 'inline-block';
                    badge.title = `${{cubiertasPorSchedule}} de Schedule + ${{excesoFila}} adicionales en este plan`;
                    uCell.style.backgroundColor = "#d3f0e5";
                }} else {{
                    if (badge) badge.style.display = 'none';
                    uCell.style.backgroundColor = "#d3f0e5";
                }}
            }} else {{
                if (badge) badge.style.display = 'none';
                if (uCell) uCell.style.backgroundColor = "#d3f0e5";
            }}
        }});




        // 4. FILTRAR LISTA 
        document.querySelectorAll('#polys-' + tabId + ' .poligono-bloque').forEach(bl => {{

            const permitidasSinStock = ["car 8h", "car - 8h", "car 5h", "car - 5h", "car 3h", "car - 3h"];

            bl.querySelectorAll('.s-type').forEach(s => {{ 
                let cur = s.value; 
                let opt = '<option value="">Seleccionar...</option>';
                
                Object.keys(fleet).forEach(k => {{
                    let nameLower = k.toLowerCase().trim();
                    let stock = fleet[k].stock;
                    let used = fleet[k].used;
                    
                    let esPermitida = permitidasSinStock.some(u => nameLower.includes(u));
                    let tieneCapacidad = (stock - used > 0);
                    
                    if (tieneCapacidad || esPermitida || k === cur) {{
                        opt += `<option value="${{k}}">${{k}}</option>`;
                    }}
                }});
                
                s.innerHTML = opt;
                s.value = cur;

                if (typeof updateSelectColor === 'function') updateSelectColor(s);
            }});
        }});


        // --- 5. CALCULO DE TOTALES ---
        let totals = {{
            mlpDecl: 0, mlpRute: 0,
            rentalDecl: 0, rentalRute: 0,
            carDecl: 0, carRute: 0,
            otrosRute: 0,
            totalRuteadas: 0
        }};

        document.querySelectorAll('#body-' + tabId + ' tr').forEach(row => {{
            let name = row.querySelector('.edit-name')?.innerText.toLowerCase().trim() || "";
            let sch = parseInt(row.querySelector('.f-stock')?.innerText) || 0;
            
            if (name.includes("mlp")) totals.mlpDecl += sch;
            else if (name.includes("rental")) totals.rentalDecl += sch;
            else if (name.includes("car") || name.includes("moto") || name.includes("Newbie") || name.includes("9h")) totals.carDecl += sch;
        }});


        totals.totalRuteadas = 0; 
        totals.mlpRute = 0;
        totals.rentalRute = 0;
        totals.carRute = 0;
        totals.otrosRute = 0; 

        document.querySelectorAll('#polys-' + tabId + ' .calc-row').forEach(row => {{
            let s = row.querySelector('.s-type')?.value; 
            let u = parseInt(row.querySelector('.u-manual')?.innerText) || 0;

            if (!s || s === "Seleccionar...") return;

            let name = s.toLowerCase().trim();

            if (name.includes("mlp")) {{
                totals.mlpRute += u;
            }} else if (name.includes("rental")) {{
                totals.rentalRute += u;
            }} else if (name.includes("delivery")) {{
                totals.otrosRute += u;
            }} else if (name.includes("car") || name.includes("moto") || name.includes("Newbie") || name.includes("9h")) {{
                totals.carRute += u;
            }} else {{
                totals.otrosRute += u; 
            }}

            totals.totalRuteadas = totals.mlpRute + totals.rentalRute + totals.carRute + totals.otrosRute;
        }});

        totals.totalRuteadas = totals.mlpRute + totals.rentalRute + totals.carRute + totals.otrosRute;

        function setT(id, val) {{
            let finalId = id + '-' + tabId;
            let el = document.getElementById(finalId);
            if (el) {{
                el.innerText = Math.round(val);
            }}
        }}

        setT('total-mlp-decl', totals.mlpDecl);
        setT('total-mlp-rute', totals.mlpRute);
        setT('total-rental-decl', totals.rentalDecl);
        setT('total-rental-rute', totals.rentalRute);
        setT('total-car-schedule', totals.carDecl);
        setT('total-car-real', totals.carRute);
        setT('total-otros', totals.otrosRute); 

        setTimeout(() => {{
            let valorCorrecto = totals.mlpRute + totals.rentalRute + totals.carRute + totals.otrosRute;
            let el = document.getElementById('total-ruteadas-' + tabId);
            if (el) {{
                el.innerText = Math.round(valorCorrecto);
                el.style.color = "#66CDAA"; 
            }}
        }}, 500); 

        if (typeof updateFleetFloat === 'function') updateFleetFloat();
        if (typeof actualizarTotales === 'function') actualizarTotales();
        if (typeof actualizarDosPorciento === 'function') actualizarDosPorciento();

        let elMlp = document.getElementById('val-mlp-rute-' + tabId);
        let elRental = document.getElementById('val-rental-rute-' + tabId);
        let elCar = document.getElementById('val-car-rute-' + tabId);

        if(elMlp) elMlp.innerText = Math.round(totals.mlpRute);
        if(elRental) elRental.innerText = Math.round(totals.rentalRute);
        if(elCar) elCar.innerText = Math.round(totals.carRute);
    }}


   function cambiarCiclo(valorTab) {{
        // Ocultar todas las tablas y secciones
        document.querySelectorAll('.t-content').forEach(el => el.style.display = 'none');
        document.querySelectorAll('.p-content').forEach(el => el.style.display = 'none');

        currentTab = parseInt(valorTab);

        const tituloPoligonos = document.getElementById('titulo-planificacion-poligonos');

        if (currentTab === 4) {{
            const tablaExt = document.getElementById('tab-4');
            if (tablaExt) tablaExt.style.display = 'none';
            if (tituloPoligonos) tituloPoligonos.style.display = 'none';
        }} else {{
            const tablaActiva = document.getElementById('tab-' + valorTab);
            if (tablaActiva) tablaActiva.style.display = 'block';
            if (tituloPoligonos) tituloPoligonos.style.display = 'block';
        }}

        // Mostrar la pestaña seleccionada
        const polyActivo = document.getElementById('polys-' + valorTab);
        if (polyActivo) polyActivo.style.display = 'block';

        if (typeof recalc === 'function') recalc();
    }}
    

    // 🟢 FUNCIÓN DE LIMPIEZA COMPLETA (SISTÉMICO + RESTO DE RUTEOS)
    function limpiarPantallaCompleta() {{
        if (!confirm("¿Deseas vaciar los valores editados de la pantalla para iniciar un nuevo ruteo?")) return;

        // 1. Limpiar Polígonos Estándar (Volúmenes y Nodos)
        document.querySelectorAll('.v-total-val, .nodos-val, .nodos-campeche').forEach(el => {{
            if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') {{
                el.value = "0";
            }} else {{
                el.innerText = "0";
            }}
        }});

        // 2. Limpiar Celdas de Filas de Polígonos (# Usadas, SPR, Selectores y Checkboxes)
        document.querySelectorAll('.calc-row').forEach(row => {{
            let uSpan = row.querySelector('.u-manual');
            let sprSpan = row.querySelector('.spr-real-val');
            let selectType = row.querySelector('.s-type');
            let checkOk = row.querySelector('.ok-check');

            if (uSpan) uSpan.innerText = "0";
            if (sprSpan) sprSpan.innerText = "0";
            if (selectType) {{
                selectType.value = ""; 
                if (typeof updateSelectColor === 'function') updateSelectColor(selectType); 
            }}
            if (checkOk) checkOk.checked = false;
        }});

        // 3. Limpiar Tablas de Flota Estándar Superior (Stock, ORH y Ocupación)
        document.querySelectorAll('.f-stock, .edit-orh, .edit-ocup').forEach(el => {{
            el.innerText = "0";
        }});
        document.querySelectorAll('.orh-hora').forEach(el => {{
            el.innerText = "00:00";
        }});

        if (typeof editedRowsPlan !== 'undefined' && editedRowsPlan.clear) {{
            editedRowsPlan.clear();
        }}

        // 4. Limpiar las 3 Calculadoras de Sistémico
        limpiarSistemico();

        // 5. Recalcular la interfaz para actualizar totales en ruteos estándar
        if (typeof recalc === 'function') {{
            recalc();
        }}

        // 6. Cerrar el menú lateral
        if (typeof toggleMenuLateralVisual === 'function') {{
            toggleMenuLateralVisual();
        }}
    }}

    
    
    


    // 🟢 FUNCIÓN OCULTAR / MOSTRAR PLANES EXTRA (GENÉRICOS)
    let planesExtraOcultos = false;

    function togglePlanesExtra() {{
        planesExtraOcultos = !planesExtraOcultos;
        const btnMenu = document.getElementById("btn-ocultar-extra-menu");

        // Recorrer todos los bloques de polígonos en pantalla
        document.querySelectorAll(".poligono-bloque").forEach(bloque => {{
            const tdPlan = bloque.querySelector("td.plan-cell");
            if (tdPlan) {{
                const nombrePlan = tdPlan.innerText.trim().toUpperCase();

                // Expresión regular que detecta nombres genéricos tipo PLAN 1, PLAN 2, PLAN 10, etc.
                const esPlanGenerico = /^PLAN\s+\d+$/i.test(nombrePlan);

                if (esPlanGenerico) {{
                    bloque.style.display = planesExtraOcultos ? "none" : "block";
                }}
            }}
        }});

        // Actualizar el texto del botón en el menú
        if (btnMenu) {{
            btnMenu.innerHTML = planesExtraOcultos 
                ? "👁️ &nbsp; MOSTRAR PLANES EXTRA" 
                : "👁️ &nbsp; OCULTAR PLANES EXTRA";
        }}

        // Cierra el menú al ejecutar la acción
        toggleMenuLateralVisual();
    }}
    

    // 🟢 FUNCIONES DEL MAPA OPERATIVO (MOSTRAR, ZOOM Y AMPLIAR)
    let escalaMapaActual = 1.0;

    function toggleMapaOperativo() {{
        const panelMapa = document.getElementById("panel-mapa-operativo");
        if (!panelMapa) return;
        panelMapa.style.display = (panelMapa.style.display === "none" || panelMapa.style.display === "") ? "block" : "none";
    }}

    function aplicarZoomMapa(factor) {{
        escalaMapaActual *= factor;
        if (escalaMapaActual < 1.0) escalaMapaActual = 1.0;
        if (escalaMapaActual > 3.0) escalaMapaActual = 3.0;
        
        const img = document.getElementById("img-mapa-operativo");
        if (img) {{
            img.style.width = (100 * escalaMapaActual) + "%";
        }}
    }}

    function resetearZoomMapa() {{
        escalaMapaActual = 1.0;
        const img = document.getElementById("img-mapa-operativo");
        if (img) {{
            img.style.width = "100%";
        }}
    }}

    function abrirMapaPantallaCompleta() {{
        const modal = document.getElementById("modal-mapa-fullscreen");
        if (modal) modal.style.display = "flex";
    }}

    function cerrarMapaPantallaCompleta() {{
        const modal = document.getElementById("modal-mapa-fullscreen");
        if (modal) modal.style.display = "none";
    }}


    // 🟢 FUNCIONES DE NOTAS SVC (APUNTANDO A NOTAS_SVC_2)
    const SUPABASE_URL = "{st.secrets.get('SUPABASE_URL', '')}";
    const SUPABASE_KEY = "{st.secrets.get('SUPABASE_KEY', '')}";
    
    // Inicialización compatible con el CDN oficial
    let supabaseClient = null;
    if (typeof supabase !== 'undefined' && typeof supabase.createClient === 'function' && SUPABASE_URL && SUPABASE_KEY) {{
        supabaseClient = supabase.createClient(SUPABASE_URL, SUPABASE_KEY);
    }}

    function abrirModalNotasSVC() {{
        toggleMenuLateralVisual();
        let modal = document.getElementById("modal-notas-svc");
        if (modal) modal.style.display = "block";
    }}

    function cerrarModalNotasSVC() {{
        let modal = document.getElementById("modal-notas-svc");
        if (modal) modal.style.display = "none";
    }}

    async function guardarNotaDesdeBot() {{
        const inputSvc = document.getElementById("input-nota-svc");
        const inputNota = document.getElementById("input-contenido-nota-svc");
        if (!inputSvc || !inputNota) return;

        const svc = inputSvc.value.trim().toUpperCase();
        const contenido = inputNota.value.trim();

        if (!svc || !contenido) {{
            alert("⚠️ Por favor completa todos los campos.");
            return;
        }}

        if (!supabaseClient) {{
            alert("⚠️ No hay conexión con la base de datos.");
            return;
        }}

        try {{
            // Guardado en la tabla notas_svc_2 en Supabase
            const {{ data, error }} = await supabaseClient
                .from("notas_svc_2")
                .upsert([{{ svc: svc, contenido: contenido }}], {{ onConflict: 'svc' }});

            if (error) {{
                alert("❌ Error al guardar en BD: " + error.message);
                return;
            }}

            inputSvc.value = "";
            inputNota.value = "";
            alert("✅ Información guardada correctamente para " + svc);
            cerrarModalNotasSVC();
        }} catch (err) {{
            alert("❌ Error al procesar la solicitud.");
        }}
    }}


    // 🟢 CATÁLOGO COMPLETO DE UNIDADES Y SPR MÁXIMO
    const catalogoUnidadesExtendido = {{
        "Car MLP": [110, 120],
        "Small Van MLP": [110, 120],
        "Large Van MLP": [110, 120],
        "Small Van": [110, 120],
        "Large Van": [110, 120],
        "Small Van MLP Newbie": [110, 120],
        "Large Van MLP Newbie": [110, 120],
        "Extra large Van MLP": [110, 120],
        "Small Van MLP XPT": [110, 120],
        "Small Van MLP foráneo": [110, 120],
        "Large Van MLP foráneo": [110, 120],
        "Car MLP foráneo": [110, 120],
        "Extra large Van MLP H&B": [100, 100],
        "Rental Car": [120, 150],
        "Rental Electric Large Van": [120, 150],
        "Rental Large Van": [120, 150],
        "Rental Replacement": [120, 150],
        "Rental Small Van Electrica": [120, 150],
        "Rental Small Van": [120, 150],
        "Delivery Cells Car": [1, 1],
        "Truck 3.5 tons MLP": [1, 1],
        "Delivery Cell Large Van": [1, 1],
        "Car 8h": [70, 70],
        "Car Newbie": [50, 50],
        "Car Zona Extendida": [60, 60],
        "Car 3h": [30, 30],
        "Car 5h": [30, 30],
        "Moto 3h": [30, 30],
        "Moto Newbie": [25, 25],
        "Small Van 11h Ext": [70, 70],
        "Small Van 9h": [70, 70],
        "Small Van 9h Ext": [70, 70],
        "Small Van Newbie": [70, 70]
    }};

    // 🟢 Llenar el Datalist para búsqueda nativa integrada
    function poblarSelectExtendido() {{
        const dl = document.getElementById("lista-unidades-ext");
        if (!dl) return;

        dl.innerHTML = "";

        Object.keys(catalogoUnidadesExtendido).forEach(nombreUnidad => {{
            let sprMax = catalogoUnidadesExtendido[nombreUnidad][1];
            let opt = document.createElement("option");
            // El valor sugerido incluye nombre y SPR para facilitar búsqueda por cualquier coincidencia
            opt.value = `${{nombreUnidad}} — SPR Max: ${{sprMax}}`;
            dl.appendChild(opt);
        }});
    }}



    // 🟢 Detectar la selección desde el buscador integrado
    function seleccionarUnidadBuscador() {{
        const inputVal = document.getElementById("ext-unidad-input")?.value?.trim() || "";
        const inputSpr = document.getElementById("ext-spr-in");
        if (!inputSpr) return;

        // Extraer el nombre real limpiando la etiqueta del SPR
        let nombreLimpio = inputVal.split(" — ")[0].trim();

        if (catalogoUnidadesExtendido[nombreLimpio]) {{
            inputSpr.value = catalogoUnidadesExtendido[nombreLimpio][1];
        }} else {{
            // Búsqueda aproximada por si el usuario escribe directamente sin seleccionar de la lista
            let clave = Object.keys(catalogoUnidadesExtendido).find(k => k.toLowerCase() === nombreLimpio.toLowerCase());
            if (clave) {{
                inputSpr.value = catalogoUnidadesExtendido[clave][1];
            }}
        }}

        calcularExtendidoRapido();
    }}

    function validarAutoAjusteSpr() {{
        seleccionarUnidadBuscador();
    }}

    // 🟢 Cálculo matemático directo
    function calcularExtendidoRapido() {{
        const volumen = parseFloat(document.getElementById("ext-volumen-in")?.value) || 0;
        const spr = parseFloat(document.getElementById("ext-spr-in")?.value) || 0;
        const displayResultado = document.getElementById("ext-resultado-unidades");
        const displayFormula = document.getElementById("ext-detalle-formula");

        if (!displayResultado) return;

        if (volumen > 0 && spr > 0) {{
            let unidadesCalculadas = Math.ceil(volumen / spr);
            displayResultado.innerText = unidadesCalculadas;
            if (displayFormula) {{
                displayFormula.innerText = `(${{volumen}} paquetes ÷ ${{spr}} SPR = ${{unidadesCalculadas}} unidades)`;
            }}
        }} else {{
            displayResultado.innerText = "0";
            if (displayFormula) {{
                displayFormula.innerText = "(0 paquetes ÷ 0 SPR)";
            }}
        }}
    }}



    // ==============================================================================
    // 💾 REDUCIR ORH
    // ==============================================================================

    // 🟢 FUNCIÓN REDUCIR ORH EN 1 HORA (60 MINUTOS)
    function reducirHoras() {{
        const filas = document.querySelectorAll("tr");
    
        filas.forEach(fila => {{
            let celdaOrh = fila.querySelector(".edit-orh");
            let celdaHora = fila.querySelector(".orh-hora");
        
            if (celdaOrh && !fila.classList.contains("es-divisor")) {{
                let textoLimpio = celdaOrh.innerText.replace(/[^0-9.]/g, '');
                let orhActual = parseFloat(textoLimpio) || 0;
            
                if (orhActual > 0) {{
                    // Guardar valor original si no se ha guardado antes
                    if (!fila.hasAttribute("data-orh-original")) {{
                        fila.setAttribute("data-orh-original", orhActual);
                    }}

                    let nuevoOrh = orhActual - 60;
                    if (nuevoOrh < 0) nuevoOrh = 0;
                
                    celdaOrh.innerText = nuevoOrh;
                
                    let horasNuevas = nuevoOrh / 60;
                    if (celdaHora) {{
                        let hInt = Math.floor(horasNuevas);
                        let mInt = Math.round((horasNuevas - hInt) * 60);
                        celdaHora.innerText = (hInt < 10 ? "0" + hInt : hInt) + ":" + (mInt < 10 ? "0" + mInt : mInt);
                    }}
                }}
            }}
        }});

        if (typeof recalc === "function") {{
            recalc();
        }}
    }}



    function aplicarPerfil() {{

    let perfil = perfiles[perfilActual];

    if(!perfil) return;

    Object.keys(perfil).forEach(tabId => {{

        document.querySelectorAll('#body-' + tabId + ' tr').forEach(row => {{

            let unidad =
                row.querySelector('.edit-name')?.innerText.trim(); 

            if(perfil[tabId][unidad]) {{

                let data = perfil[tabId][unidad];

                let orh =
                    row.querySelector('.edit-orh');

                let disp =
                    row.querySelector('.edit-ocup');

                if(orh)
                    orh.innerText = data.orh;

                if(disp)
                    disp.innerText = data.disp;
            }}
        }});
   }});

    recalc();
}}


// --- LÓGICA DE SUMA A PRUEBA DE ERRORES ---
    (function initSuma() {{
        console.log("Iniciando lógica de suma...");
        const inputs = document.querySelectorAll('.sum-input');
        const totalDisplay = document.getElementById('total-final');

        if (inputs.length === 0) {{
            console.error("ERROR: No se encontraron los inputs con clase .sum-input");
        }}

        inputs.forEach(input => {{
            input.addEventListener('input', () => {{
                let sum = 0;
                inputs.forEach(i => {{
                    sum += parseFloat(i.value) || 0;
                }});
                if (totalDisplay) {{
                    totalDisplay.value = sum;
                    console.log("Total actualizado:", sum);
                }}
            }});
        }});
    }})();



function agregarFilaPlan(btn){{

    const bloque = btn.closest(".poligono-bloque");
    const tbody = bloque.querySelector("tbody");

    const filas = tbody.querySelectorAll(".calc-row");

    const filaBase = filas[0];

    const nuevaFila = filaBase.cloneNode(true);


    // quitar celdas con rowspan (PLAN y VOL)
    nuevaFila.querySelectorAll("[rowspan]").forEach(td => {{
        td.remove();
    }});


    // limpiar valores
    const u = nuevaFila.querySelector(".u-manual");
    if(u) u.innerText = "0";

    const spr = nuevaFila.querySelector(".spr-real-val");
    if(spr) spr.innerText = "0";

    const select = nuevaFila.querySelector(".s-type");
    if(select) select.selectedIndex = 0;

    const check = nuevaFila.querySelector(".ok-check");
    if(check) check.checked = false;


    // insertar antes de ESTADO
    const estado = tbody.querySelector("tr:last-child");

    tbody.insertBefore(nuevaFila, estado);
 

    actualizarRowspan(bloque);

    recalc();
}}



function quitarFilaPlan(btn){{

    const bloque = btn.closest(".poligono-bloque");
    const tbody = bloque.querySelector("tbody");

    const filas = tbody.querySelectorAll(".calc-row");


    if(filas.length <= 1){{
        return;
    }}


    filas[filas.length - 1].remove();


    actualizarRowspan(bloque);


    // 🔥 obliga al navegador a recalcular la tabla completa
    const tabla = bloque.querySelector("table");

    if(tabla){{

        tabla.style.width = "100%";
        tabla.style.tableLayout = "fixed";

        // refresca el render
        void tabla.offsetWidth;

        setTimeout(() => {{
            tabla.style.tableLayout = "fixed";
        }}, 50);
    }}


    recalc();
}}



function actualizarContador(bloque){{

    const filas = bloque.querySelectorAll(".calc-row");

    const contador = bloque.querySelector(".contador-filas");

    if(contador){{
        contador.innerText = "Filas: " + filas.length;
    }}

}}


function actualizarRowspan(bloque){{

    let filas = bloque.querySelectorAll(".calc-row").length;

    let plan = bloque.querySelector(".plan-cell");
    let vol = bloque.querySelector(".vol-cell");

    if(plan) plan.rowSpan = filas;
    if(vol) vol.rowSpan = filas;
}}


function actualizarRowspan(bloque){{

    const filas = bloque.querySelectorAll(".calc-row").length;

    const plan = bloque.querySelector("td.plan-cell");
    const volumen = bloque.querySelector("td.vol-cell");

    if(plan){{
        plan.rowSpan = filas;
    }}

    if(volumen){{
        volumen.rowSpan = filas;
    }}


    const contador = bloque.querySelector(".contador-filas");

    if(contador){{
        contador.innerText = "Filas: " + filas;
    }}
}}


function toggleMenuPestanas() {{
    let panel = document.getElementById("panel-selector-pestanas");
    if (panel) {{
        panel.style.display = (panel.style.display === "none" || panel.style.display === "") ? "block" : "none";
    }}
}}

function toggleBtnPestana(btnId, visible) {{
    let btn = document.getElementById(btnId);
    if (btn) {{
        btn.style.display = visible ? "inline-block" : "none";
    }}
}}



// 🟢 BOTÓN GLOBAL FLOTAR ☁️ DE LA BARRA SUPERIOR
function toggleFleetFloating() {{
    if (currentTab === 4) {{
        // Activa/Desactiva el modo flotante solo en Sistémico
        toggleSisFlotante();
    }} else {{
        // Mantiene el comportamiento nativo de las demás pestañas
        const panel = document.getElementById("fleet-sticky");
        const btn = document.getElementById("fleet-toggle-btn");
        if (!panel) return;

        const goingToFloat = !panel.classList.contains("fleet-floating");

        if (goingToFloat) {{
            panel.classList.remove("fleet-normal");
            panel.classList.add("fleet-floating");
            if (btn) btn.textContent = "NORMAL (enter)";
        }} else {{
            panel.classList.remove("fleet-floating");
            panel.classList.add("fleet-normal");
            panel.removeAttribute("style");
            if (btn) btn.textContent = "FLOTAR ☁️";
        }}
    }}
}}


// 🟢 CONMUTADOR EXCLUSIVO DE LA TARJETA SISTÉMICO
function toggleSisFlotante() {{
    const el = document.getElementById("sis-flota-contenedor");
    const handle = document.getElementById("handle-moverse-sis");
    const btn = document.getElementById("fleet-toggle-btn");
    if (!el) return;

    const goingToFloat = !el.classList.contains("sis-floating");

    if (goingToFloat) {{
        el.classList.remove("sis-normal");
        el.classList.add("sis-floating");
        if (handle) handle.style.display = "block";
        if (btn) btn.textContent = "NORMAL (enter)";
    }} else {{
        el.classList.remove("sis-floating");
        el.classList.add("sis-normal");
        if (handle) handle.style.display = "none";
        el.removeAttribute("style");
        if (btn) btn.textContent = "FLOTAR ☁️";
    }}
}}


// 🟢 FUNCIÓN ARRASTRE VERTICAL DE LA TARJETA SISTÉMICO
    function iniciarArrastreSisFlotante(e) {{
        const el = document.getElementById("sis-flota-contenedor");
        const handle = document.getElementById("handle-moverse-sis");
        if (!el || !handle) return;

        e.preventDefault();
        e.stopPropagation();

        if (e.pointerId !== undefined) {{
            try {{ handle.setPointerCapture(e.pointerId); }} catch(err) {{}}
        }}

        const startY = e.clientY;
        const rect = el.getBoundingClientRect();
        const startTop = rect.top;

        handle.style.cursor = "grabbing";

        function enMovimiento(evt) {{
            const dy = evt.clientY - startY;
            let newTop = startTop + dy;

            const minTop = 10;
            const maxTop = window.innerHeight - el.offsetHeight - 10;
            newTop = Math.max(minTop, Math.min(maxTop, newTop));

            el.style.setProperty("top", newTop + "px", "important");
        }}

        function alSoltar(evt) {{
            handle.style.cursor = "grab";
            if (evt && evt.pointerId !== undefined) {{
                try {{ handle.releasePointerCapture(evt.pointerId); }} catch(err) {{}}
            }}
            window.removeEventListener("pointermove", enMovimiento, true);
            window.removeEventListener("pointerup", alSoltar, true);
            window.removeEventListener("pointercancel", alSoltar, true);
        }}

        window.addEventListener("pointermove", enMovimiento, true);
        window.addEventListener("pointerup", alSoltar, true);
        window.addEventListener("pointercancel", alSoltar, true);
    }}



function showTab(n, btn) {{


    
        // 1. --- LOGICA NUEVA PARA EL BLOQUE C1 ---
    const bloqueC1 = document.getElementById('contenedor-paquetes-c1');
        if (bloqueC1) {{
            // Asumimos que la pestaña C1 es la que tiene el número 6 (si es otra, cambia el 6)
           if (n === 6) {{
            bloqueC1.style.display = 'block';
           }} else {{
              bloqueC1.style.display = 'none';
           }}
        }}


    
        // 1. Si la Vista Excel estaba activa, la apagamos de forma segura antes de cambiar de pestaña
        if (document.body.classList.contains("excel-view")) {{
            document.body.classList.remove("excel-view");
            
            // Cambiamos el texto del botón a su estado original
            let bExcel = document.getElementById("excel-btn");
            if (bExcel) bExcel.innerHTML = "VISTA EXCEL";
            
            // Ocultamos el bloque de la tabla espejo de Excel
            let excelPanel = document.getElementById("excel-polys");
            if (excelPanel) excelPanel.style.display = "none";
            
            // Restauramos de inmediato TODAS las filas de totales ocultas para que no se pierdan en SMX5/SDE
            const idsArestaurar = [
                "total-no-car-2", "total-car-schedule-2", "total-car-real-2",
                "total-no-car-6", "total-car-schedule-6", "total-car-real-6",
                "total-no-car-7", "total-car-schedule-7", "total-car-real-7",
                "total-no-car-8", "total-car-schedule-8", "total-car-real-8",
                "total-no-car-1", "total-car-schedule-1", "total-car-real-1",
                "total-no-car-5", "total-car-schedule-5", "total-car-real-5"
             ];
            idsArestaurar.forEach(id => {{
                let el = document.getElementById(id);
                if (el) {{
                    let fila = el.closest('tr');
                    if (fila) fila.style.removeProperty('display');
                }}
            }});
            
            // Aseguramos que los footers de todas las tablas vuelvan a mostrarse normales
            document.querySelectorAll('.meli-table tfoot tr').forEach(fila => {{
                fila.style.setProperty('display', 'table-row', 'important');
            }});
        }}

        // 2. Lógica nativa de tu aplicación para mover pestañas
        currentTab = n;
        document.querySelectorAll('.p-content, .t-content')
            .forEach(el => el.style.display = 'none');
        document.querySelectorAll('.tab-btn')
            .forEach(b => b.classList.remove('active'));

        document.getElementById('polys-' + n).style.display = 'block';
        document.getElementById('tab-' + n).style.display = 'block';

        btn.classList.add('active');

        recalc();
        if (typeof actualizarVisibilidadContador === "function") actualizarVisibilidadContador();
        updateFleetFloat();

        // ==============================================================================
        // 🔒 CANDADO DE VISIBILIDAD EXCLUSIVA (GANÁNDOLE AL CSS)
        // ==============================================================================
        const excelBtn = document.getElementById('excel-btn');
        if (excelBtn) {{
            if (n === 2 || n === 6 || n === 7 || n === 8 || n === 9 || n === 10) {{ // 🟢 Añadido "n === 9"
                excelBtn.style.setProperty('display', 'inline-block', 'important');
            }} else {{
                excelBtn.style.setProperty('display', 'none', 'important');
            }}
        }}
    }}



    // 🟢 BOTONES DE INCREMENTO Y DECREMENTO MANUALLY (+ / -)
    function stepValSis(btn, delta, type, planIdx) {{
        let row = btn.closest('tr');
        if (!row) return;

        let idx = row.id.replace('sis-tr-', '');
        if (type === 'u') {{
            let resSpan = document.getElementById(`sis-res-${{idx}}`);
            if (resSpan) {{
                let val = parseInt(resSpan.innerText) || 0;
                let newVal = Math.max(0, val + delta);
                resSpan.innerText = newVal;
            }}
        }} else if (type === 's') {{
            let sprIn = document.getElementById(`sis-spr-${{idx}}`);
            if (sprIn) {{
                let val = parseFloat(sprIn.value) || 0;
                let newVal = Math.max(0, val + delta);
                sprIn.value = newVal;
            }}
        }}
        // Recalcular disponibilidad de patio y vacio del plan
        sincronizarTotalesSistemico();
        calcularVacioSistemico(planIdx);
    }}
    

    // 🟢 RECALCULAR PLAN Y COLUMNA ESTADO (RESTA DE VOLUMEN)
    function calcularVacioSistemico(planIdx) {{
        let dropIn = document.getElementById(`sis-drop-plan-${{planIdx}}`);
        let vacioCell = document.getElementById(`sis-vacio-plan-${{planIdx}}`);
        if (!dropIn || !vacioCell) return;

        let totalVolumen = parseFloat(dropIn.value) || 0;
        let cubierto = 0;

        let filasPlan = document.querySelectorAll(`.fila-plan-sistemico[data-plan-idx="${{planIdx}}"]`);
        filasPlan.forEach(fila => {{
            let idx = fila.id.replace("sis-tr-", "");
            let resSpan = document.getElementById(`sis-res-${{idx}}`);
            let sprIn = document.getElementById(`sis-spr-${{idx}}`);
            let inputNombre = document.getElementById(`sis-nombre-${{idx}}`);

            let u = parseInt(resSpan?.innerText) || 0;
            let spr = parseFloat(sprIn?.value) || 0;
            let nombre = inputNombre?.value?.trim() || "";

            // Auto-completar el SPR si está en 0 pero hay unidad escrita
            if (nombre && spr === 0) {{
                let claveCat = Object.keys(catalogoUnidadesExtendido).find(k => k.toLowerCase() === nombre.toLowerCase());
                if (claveCat) {{
                    spr = catalogoUnidadesExtendido[claveCat][1];
                    if (sprIn) sprIn.value = spr;
                }}
            }}

            cubierto += (u * spr);
        }});

        let restante = totalVolumen - cubierto;

        if (totalVolumen === 0) {{
            vacioCell.innerText = "VACÍO";
            vacioCell.style.background = "#ededed";
            vacioCell.style.color = "#808080";
        }} else if (restante === 0) {{
            vacioCell.innerText = "OK";
            vacioCell.style.background = "#61b888";
            vacioCell.style.color = "#ffffff";
        }} else if (restante < 0) {{
            vacioCell.innerText = "EXCESO: " + Math.abs(restante);
            vacioCell.style.background = "#f2bd5c";
            vacioCell.style.color = "#25282b";
        }} else {{
            vacioCell.innerText = "FALTAN: " + restante;
            vacioCell.style.background = "#fc9a88";
            vacioCell.style.color = "#25282b";
        }}
    }}


    function showAlert(msg) {{
        document.getElementById('alert-msg').innerText = msg;
        document.getElementById('google-alert').classList.add('show');
    }}
    function hideAlert() {{ document.getElementById('google-alert').classList.remove('show'); }}

    function stepVal(btn, delta, type) {{
    let row = btn.closest('tr');
    let sel = row.querySelector('.s-type').value;
    
    // Si no hay unidad seleccionada, no hace nada
    if(sel === "Seleccionar..." || !sel) return;

    // Buscamos la fila correspondiente en la tabla de Flota para sacar el MAX
    let fRows = Array.from(document.querySelectorAll('#body-' + currentTab + ' tr'));
    let fRow = fRows.find(r => r.querySelector('.edit-name').innerText.trim() === sel);
    
    if (!fRow) return; // Seguridad por si no encuentra la unidad

    let left = parseInt(fRow.querySelector('.f-left').innerText) || 0;
    let sprMaxReal = parseFloat(fRow.querySelector('.edit-spr-max').innerText) || 0;

    if(type === 'u') {{
        let span = row.querySelector('.u-manual');
        let val = parseInt(span.innerText) || 0;
        let newVal = val + delta;
        if (newVal < 0) newVal = 0; // Evita valores negativos en la celda del polígono

        // 🔥 PERMITE AGREGAR CUALQUIER UNIDAD ADICIONAL CON EL BOTÓN +
        if (delta > 0 && left <= 0) {{
            showAlert("⚠️ UNIDAD ADICIONAL. Se registrará como exceso en Delta.");
        }}
        
        span.innerText = newVal;
    }} else {{
        let span = row.querySelector('.spr-real-val');
        let val = parseFloat(span.innerText) || 0;
        let newVal = Math.round(val + delta);

        // VALIDACIÓN: Solo bloquea si intentas SUBIR el SPR por encima del máximo
        if (delta > 0 && newVal > sprMaxReal) {{
            showAlert("⚠️ NO PUEDES SOBREPASAR EL SPR MÁXIMO (" + sprMaxReal + ")");
            return; 
        }}
        
        span.innerText = newVal;
    }}
    editedRowsPlan.add(row);
    recalc();
}}



function actualizarHoraMinuto(celda){{

    let valor = celda.innerText.trim().replace(",", ".");

    if(valor === "") valor = "0";

    let numero = parseFloat(valor);

    if(isNaN(numero))
        numero = 0;

    let minutosTotales;

    // Si tiene decimal, se interpreta como HORAS
    if(valor.includes(".")){{
        minutosTotales = Math.round(numero * 60);
    }}
    // Si es entero grande (ej. 145), se interpreta como MINUTOS
    else if(numero >= 24){{
        minutosTotales = Math.round(numero);
    }}
    // Si es entero pequeño (ej. 2), se interpreta como HORAS
    else{{
        minutosTotales = Math.round(numero * 60);
    }}

    let horas = Math.floor(minutosTotales / 60);
    let mins = minutosTotales % 60;

    let fila = celda.closest("tr");
    let hm = fila.querySelector(".orh-hora");

    if(hm){{
        // 🔥 CAMBIO DE COLOR HORA ORH: Forzamos el color naranja/café llamativo (#d97706) en el texto nativo
        hm.style.color = "#141414";
        
        hm.innerText =
            String(horas).padStart(2,"0") +
            ":" +
            String(mins).padStart(2,"0");
    }}
}}

document.querySelectorAll(".edit-orh").forEach(function(celda){{

    actualizarHoraMinuto(celda);

    celda.addEventListener("input", function(){{

        actualizarHoraMinuto(this);

    }});

}});




function actualizarDosPorciento() {{

    let volumenTotal = 0;

    document.querySelectorAll(
        '#polys-' + currentTab + ' .v-total-val'
    ).forEach(el => {{

        volumenTotal +=
            parseFloat(el.innerText) || 0;

    }});

    let permitido =
        Math.round(volumenTotal * 0.02);

    let div =
        document.getElementById('dos-pct-global');

    if (div) {{

        div.innerHTML =
            `<b>2% PERMITIDO:</b> ${{permitido.toLocaleString()}}`;

    }}
}}




    

    

    



    
    function focusCalc() {{
        document.getElementById('calc_wrapper').focus();
    }}



    // 🟢 FILTRADO DE ACTIVAS (DISP > 0) Y TODAS (INICIA MOSTRANDO TODAS)
    function filterRows(onlyActive) {{
        // 1. Filtrado para tablas de flota de otros ruteos
        const rowsMaster = document.querySelectorAll('#body-' + currentTab + ' .master-row');
        rowsMaster.forEach(row => {{
            const stock = parseInt(row.querySelector('.f-stock')?.innerText) || 0;
            row.style.display = (onlyActive && stock === 0) ? 'none' : '';
        }});

        // 2. Filtrado para la Tabla Híbrida de Sistémico según la columna DISP
        const rowsSistemico = document.querySelectorAll('.fila-hibrida-sis');
        rowsSistemico.forEach(row => {{
            const dispVal = parseInt(row.getAttribute('data-disp')) || 0;
            row.style.display = (onlyActive && dispVal === 0) ? 'none' : 'table-row';
        }});
    }}



    // 🟢 MANTENER ATRIBUTOS DATA Y LECTURA EN TIEMPO REAL
    function actualizarDispValor(idx) {{
        const elDisp = document.getElementById(`sis-disp-${{idx}}`);
        const fila = elDisp?.closest('tr');
        if (elDisp && fila) {{
            let val = parseInt(elDisp.innerText) || 0;
            fila.setAttribute('data-disp', val);
        }}
    }}

    function actualizarUsadasValor(idx) {{
        const elUsadas = document.getElementById(`sis-usadas-${{idx}}`);
        const fila = elUsadas?.closest('tr');
        if (elUsadas && fila) {{
            let val = parseInt(elUsadas.innerText) || 0;
            fila.setAttribute('data-usadas', val);
        }}
    }}

    // 🟢 SUMAR UNIDAD (+1)
    function sumarUnidadHibrida(idx) {{
        const elUsadas = document.getElementById(`sis-usadas-${{idx}}`);
        if (elUsadas) {{
            let val = parseInt(elUsadas.innerText) || 0;
            elUsadas.innerText = val + 1;
            actualizarUsadasValor(idx);
            calcularFilaHibrida(idx);
        }}
    }}

    // 🟢 RESTAR UNIDAD (-1, MÍNIMO 0)
    function restarUnidadHibrida(idx) {{
        const elUsadas = document.getElementById(`sis-usadas-${{idx}}`);
        if (elUsadas) {{
            let val = parseInt(elUsadas.innerText) || 0;
            if (val > 0) {{
                elUsadas.innerText = val - 1;
                actualizarUsadasValor(idx);
                calcularFilaHibrida(idx);
            }}
        }}
    }}


    // 🟢 CÁLCULO DE UNIDADES ADICIONALES POR FILA (IDs DROPEADOS ÷ SPR LOGIS)
    function calcularFilaPlanSistemico(idx) {{
        const inputSpr = document.getElementById(`sis-spr-${{idx}}`);
        const inputDrop = document.getElementById(`sis-drop-${{idx}}`);
        const resDisplay = document.getElementById(`sis-res-${{idx}}`);

        const spr = parseFloat(inputSpr?.value) || 0;
        const drop = parseFloat(inputDrop?.value) || 0;

        if (resDisplay) {{
            if (drop > 0 && spr > 0) {{
                let adicionales = Math.ceil(drop / spr);
                resDisplay.innerText = adicionales;
            }} else {{
                resDisplay.innerText = "0";
            }}
        }}

        sincronizarTotalesSistemico();
    }}

    // 🟢 SELECCIÓN Y COMPROBACIÓN DE SUGERENCIA CON AUTO-PRECARGA DE SPR
    function seleccionarUnidadSugerida(idx, nombre, spr) {{
        const inputNombre = document.getElementById(`sis-nombre-${{idx}}`);
        const inputSpr = document.getElementById(`sis-spr-${{idx}}`);
        const boxSug = document.getElementById(`sis-sug-${{idx}}`);

        if (inputNombre) inputNombre.value = nombre;
        if (inputSpr && (!inputSpr.value || inputSpr.value == "0")) {{
            inputSpr.value = spr;
        }}
        if (boxSug) boxSug.style.display = "none";

        calcularFilaPlanSistemico(idx);
    }}


    
    // 🟢 LIMPIEZA EXCLUSIVA Y COMPLETA PARA SISTÉMICO
    function limpiarSistemico() {{
        // 1. REINICIAR CALCULADORA 2% DATO 1 (DINÁMICA)
        const contenedor2pct = document.getElementById('contenedor-celdas-2pct');
        if (contenedor2pct) {{
            contenedor2pct.innerHTML = `
                <input type="number" class="in-2pct-lista" onkeydown="navegarConFlechas2Pct(event, this)" oninput="calcularDosPctDato1Dinámico()" onfocus="this.select()" placeholder="Dato 1" style="width: 100%; box-sizing: border-box; padding: 6px; font-size: 15px; font-weight: 600; text-align: center; border: none; border-bottom: 1.5px solid #cbd5e1; background: #f8fafc; color: #0f172a; outline: none; border-radius: 4px;" />
                <input type="number" class="in-2pct-lista" onkeydown="navegarConFlechas2Pct(event, this)" oninput="calcularDosPctDato1Dinámico()" onfocus="this.select()" placeholder="Dato 2" style="width: 100%; box-sizing: border-box; padding: 6px; font-size: 15px; font-weight: 600; text-align: center; border: none; border-bottom: 1.5px solid #cbd5e1; background: #f8fafc; color: #0f172a; outline: none; border-radius: 4px;" />
                <input type="number" class="in-2pct-lista" onkeydown="navegarConFlechas2Pct(event, this)" oninput="calcularDosPctDato1Dinámico()" onfocus="this.select()" placeholder="Dato 3" style="width: 100%; box-sizing: border-box; padding: 6px; font-size: 15px; font-weight: 600; text-align: center; border: none; border-bottom: 1.5px solid #cbd5e1; background: #f8fafc; color: #0f172a; outline: none; border-radius: 4px;" />
            `;
        }}
        
        const elSuma1 = document.getElementById('dos-pct-suma-total-1');
        const elRes1 = document.getElementById('dos-pct-res-1');
        if (elSuma1) elSuma1.innerText = '0';
        if (elRes1) elRes1.innerText = '0';

        // 2. REINICIAR CALCULADORA 2% DATO 2 (TOTAL + NODOS)
        const inDato2 = document.getElementById('dos-pct-in-2');
        const elRes2 = document.getElementById('dos-pct-res-2');
        if (inDato2) inDato2.value = '';
        if (elRes2) elRes2.innerText = '0';

        // 3. REINICIAR CONVERTIDOR DE ORH
        const inOrhMin = document.getElementById('orh-minutos-in');
        const elResOrh = document.getElementById('orh-horas-res');
        if (inOrhMin) inOrhMin.value = '';
        if (elResOrh) elResOrh.innerText = '00:00';

        // 4. REINICIAR CALCULADORA DIVISORA (IDS ÷ SPR)
        const inDiv1 = document.getElementById('calc-div-num1');
        const inDiv2 = document.getElementById('calc-div-num2');
        const resDiv = document.getElementById('calc-div-res');
        if (inDiv1) inDiv1.value = '';
        if (inDiv2) inDiv2.value = '';
        if (resDiv) resDiv.innerText = '0';

        // 5. REINICIAR CALCULADORA DE AJUSTE ORH
        const inOrh1 = document.getElementById('calc-orh-inicial');
        const inOrh2 = document.getElementById('calc-orh-delta');
        const resOrhM = document.getElementById('calc-orh-res-min');
        const resOrhH = document.getElementById('calc-orh-res-hhmm');
        if (inOrh1) inOrh1.value = '';
        if (inOrh2) inOrh2.value = '';
        if (resOrhM) resOrhM.innerText = '0';
        if (resOrhH) resOrhH.innerText = '(00:00)';

        // 6. REINICIAR REGISTRO DE UNIDADES A 0
        document.querySelectorAll('.in-unidad-nombre').forEach(input => input.value = '');
        document.querySelectorAll('.in-unidad-cant').forEach(input => input.value = '0');
    }}


    // 🟢 AUMENTAR O DISMINUIR CANTIDAD EN FILA INDIVIDUAL
    function pasoUnidadCantidad(idx, delta) {{
        const inputCant = document.getElementById(`input-u-cant-${{idx}}`);
        if (!inputCant) return;

        let valActual = parseInt(inputCant.value) || 0;
        let nuevoVal = Math.max(0, valActual + delta);
        inputCant.value = nuevoVal;
    }}

    
    // 🟢 AGREGAR NUEVA FILA EDITABLE CON TAMAÑO DE LETRA AJUSTADO
    function agregarFilaUnidadList() {{
        const contenedor = document.getElementById('contenedor-filas-unidades');
        if (!contenedor) return;

        const numFilas = contenedor.querySelectorAll('.fila-unidad-item').length;
        const nuevaFila = document.createElement('div');
        
        nuevaFila.className = 'fila-unidad-item';
        nuevaFila.id = `fila-unidad-${{numFilas}}`;
        nuevaFila.style.cssText = 'display: flex; gap: 10px; align-items: center; position: relative;';

        nuevaFila.innerHTML = `
            <div style="flex: 1.8; position: relative;">
                <input type="text" class="in-unidad-nombre" id="input-u-nombre-${{numFilas}}" 
                       oninput="buscarCoincidenciasUnidadList(this, ${{numFilas}})" 
                       onkeydown="navegarSugerenciasUnidadList(event, ${{numFilas}})" 
                       onfocus="buscarCoincidenciasUnidadList(this, ${{numFilas}})" 
                       placeholder="Buscar unidad (Dato ${{numFilas + 1}})..." autocomplete="off"
                       style="width: 100%; box-sizing: border-box; padding: 8px 10px; font-size: 15px !important; font-weight: 600; color: #0f172a; border: none; border-bottom: 2px solid #cbd5e1; background: #f8fafc; outline: none; border-radius: 4px;" />
                <div id="sug-list-${{numFilas}}" class="sugerencias-unit-box" style="display: none; position: absolute; top: 100%; left: 0; right: 0; background: #ffffff; border: 1.5px solid #0f766e; border-radius: 6px; box-shadow: 0 8px 18px rgba(0,0,0,0.2); z-index: 99999; max-height: 160px; overflow-y: auto;"></div>
            </div>

            <div style="flex: 1; display: flex; align-items: center; justify-content: space-between; background: #f8fafc; border: 1.5px solid #cbd5e1; border-radius: 8px; padding: 2px 6px; height: 38px; box-sizing: border-box;">
                <button onclick="pasoUnidadCantidad(${{numFilas}}, -1)" title="Restar 1"
                        style="cursor: pointer; background: transparent; color: #dc2626; border: none; font-weight: 900; font-size: 20px; width: 28px; height: 28px; display: inline-flex; align-items: center; justify-content: center; outline: none; padding: 0;">-</button>

                <input type="number" class="in-unidad-cant no-spinners" id="input-u-cant-${{numFilas}}" value="0" onfocus="this.select()"
                       style="width: 36px; text-align: center; font-size: 18px; font-weight: 900; border: none; background: transparent; color: #0f172a; outline: none; padding: 0;" />

                <button onclick="pasoUnidadCantidad(${{numFilas}}, 1)" title="Sumar 1"
                        style="cursor: pointer; background: transparent; color: #0f766e; border: none; font-weight: 900; font-size: 20px; width: 28px; height: 28px; display: inline-flex; align-items: center; justify-content: center; outline: none; padding: 0;">+</button>
            </div>
        `;

        contenedor.appendChild(nuevaFila);
        actualizarContadorFilasUnidades();

        const inputNombre = document.getElementById(`input-u-nombre-${{numFilas}}`);
        if (inputNombre) inputNombre.focus();
    }}
    
    

    // 🟢 ELIMINAR ÚLTIMA FILA
    function removerFilaUnidadList() {{
        const contenedor = document.getElementById('contenedor-filas-unidades');
        if (!contenedor) return;

        const filas = contenedor.querySelectorAll('.fila-unidad-item');
        if (filas.length > 1) {{
            contenedor.removeChild(filas[filas.length - 1]);
            actualizarContadorFilasUnidades();
        }}
    }}

    function actualizarContadorFilasUnidades() {{
        const cant = document.querySelectorAll('.fila-unidad-item').length;
        const elSpan = document.getElementById('cant-filas-unidades');
        if (elSpan) elSpan.innerText = cant;
    }}



    let indiceUnidadListSeleccionada = {{}};

    // 🟢 AUMENTAR O DISMINUIR CANTIDAD EN FILA INDIVIDUAL
    function pasoUnidadCantidad(idx, delta) {{
        const inputCant = document.getElementById(`input-u-cant-${{idx}}`);
        if (!inputCant) return;

        let valActual = parseInt(inputCant.value) || 0;
        let nuevoVal = Math.max(0, valActual + delta);
        inputCant.value = nuevoVal;
    }}

    // 🟢 AGREGAR NUEVA FILA EDITABLE HACIA ABAJO
    function agregarFilaUnidadList() {{
        const contenedor = document.getElementById('contenedor-filas-unidades');
        if (!contenedor) return;

        const numFilas = contenedor.querySelectorAll('.fila-unidad-item').length;
        const nuevaFila = document.createElement('div');
        
        nuevaFila.className = 'fila-unidad-item';
        nuevaFila.id = `fila-unidad-${{numFilas}}`;
        nuevaFila.style.cssText = 'display: flex; gap: 10px; align-items: center; position: relative;';

        nuevaFila.innerHTML = `
            <div style="flex: 1.8; position: relative;">
                <input type="text" class="in-unidad-nombre" id="input-u-nombre-${{numFilas}}" 
                       oninput="buscarCoincidenciasUnidadList(this, ${{numFilas}})" 
                       onkeydown="navegarSugerenciasUnidadList(event, ${{numFilas}})" 
                       onfocus="buscarCoincidenciasUnidadList(this, ${{numFilas}})" 
                       placeholder="Buscar unidad (Dato ${{numFilas + 1}})..." autocomplete="off"
                       style="width: 100%; box-sizing: border-box; padding: 6px 8px; font-size: 15px; font-weight: 700; color: #0f172a; border: none; border-bottom: 1.5px solid #cbd5e1; background: #f8fafc; outline: none; border-radius: 4px;" />
                <div id="sug-list-${{numFilas}}" class="sugerencias-unit-box" style="display: none; position: absolute; top: 100%; left: 0; right: 0; background: #ffffff; border: 1.5px solid #0f766e; border-radius: 6px; box-shadow: 0 8px 18px rgba(0,0,0,0.2); z-index: 99999; max-height: 150px; overflow-y: auto;"></div>
            </div>

            <div style="flex: 1; display: flex; align-items: center; justify-content: space-between; background: #f8fafc; border: 1.5px solid #cbd5e1; border-radius: 8px; padding: 2px 6px; height: 34px; box-sizing: border-box;">
                <button onclick="pasoUnidadCantidad(${{numFilas}}, -1)" title="Restar 1"
                        style="cursor: pointer; background: transparent; color: #dc2626; border: none; font-weight: 900; font-size: 16px; width: 26px; height: 26px; display: inline-flex; align-items: center; justify-content: center; outline: none; padding: 0;">-</button>

                <input type="number" class="in-unidad-cant no-spinners" id="input-u-cant-${{numFilas}}" value="0" onfocus="this.select()"
                       style="width: 32px; text-align: center; font-size: 15px; font-weight: 900; border: none; background: transparent; color: #0f172a; outline: none; padding: 0;" />

                <button onclick="pasoUnidadCantidad(${{numFilas}}, 1)" title="Sumar 1"
                        style="cursor: pointer; background: transparent; color: #0f766e; border: none; font-weight: 900; font-size: 16px; width: 26px; height: 26px; display: inline-flex; align-items: center; justify-content: center; outline: none; padding: 0;">+</button>
            </div>
        `;

        contenedor.appendChild(nuevaFila);
        actualizarContadorFilasUnidades();

        const inputNombre = document.getElementById(`input-u-nombre-${{numFilas}}`);
        if (inputNombre) inputNombre.focus();
    }}

    // 🟢 ELIMINAR ÚLTIMA FILA (MÍNIMO 1)
    function removerFilaUnidadList() {{
        const contenedor = document.getElementById('contenedor-filas-unidades');
        if (!contenedor) return;

        const filas = contenedor.querySelectorAll('.fila-unidad-item');
        if (filas.length > 1) {{
            contenedor.removeChild(filas[filas.length - 1]);
            actualizarContadorFilasUnidades();
        }}
    }}

    function actualizarContadorFilasUnidades() {{
        const cant = document.querySelectorAll('.fila-unidad-item').length;
        const elSpan = document.getElementById('cant-filas-unidades');
        if (elSpan) elSpan.innerText = cant;
    }}

    // 🟢 BÚSQUEDA Y AUTOCOMPLETADO CON RESALTADO AUTOMÁTICO DE LA MEJOR COINCIDENCIA (ÍNDICE 0)
    function buscarCoincidenciasUnidadList(input, idx) {{
        const query = input.value.toLowerCase().trim();
        const boxSug = document.getElementById(`sug-list-${{idx}}`);
        if (!boxSug) return;

        boxSug.innerHTML = "";

        const coincidencias = Object.keys(catalogoUnidadesExtendido).filter(nombre => 
            query === "" || nombre.toLowerCase().includes(query)
        );

        if (coincidencias.length === 0) {{
            boxSug.style.display = "none";
            return;
        }}

        coincidencias.forEach((nombre, itemIndex) => {{
            const item = document.createElement("div");
            item.className = `sug-unit-item-${{idx}}`;
            item.style.cssText = "padding: 6px 10px; font-size: 12px; font-weight: 700; color: #0f172a; cursor: pointer; border-bottom: 1px solid #f1f5f9; transition: background 0.1s ease;";
            item.innerText = nombre;

            item.onmouseenter = function() {{
                resaltarSugerenciaUnitItem(idx, itemIndex);
            }};

            item.onclick = function() {{
                input.value = nombre;
                boxSug.style.display = "none";
            }};

            boxSug.appendChild(item);
        }});

        boxSug.style.display = "block";

        // 🌟 RESALTA AUTOMÁTICAMENTE LA PRIMERA OPCIÓN (COINCIDENCIA MAYOR)
        resaltarSugerenciaUnitItem(idx, 0);
    }}

    // 🟢 RESALTAR ELEMENTO DE LA LISTA
    function resaltarSugerenciaUnitItem(idx, itemIndex) {{
        const items = document.querySelectorAll(`.sug-unit-item-${{idx}}`);
        items.forEach((it, i) => {{
            if (i === itemIndex) {{
                it.style.background = "#ccfbf1";
                it.style.color = "#0f766e";
            }} else {{
                it.style.background = "transparent";
                it.style.color = "#0f172a";
            }}
        }});
        indiceUnidadListSeleccionada[idx] = itemIndex;
    }}

    // 🟢 NAVEGACIÓN CON TECLADO (FLECHAS ARRIBA/ABAJO Y ENTER)
    function navegarSugerenciasUnidadList(event, idx) {{
        const boxSug = document.getElementById(`sug-list-${{idx}}`);
        if (!boxSug || boxSug.style.display === "none") return;

        const items = document.querySelectorAll(`.sug-unit-item-${{idx}}`);
        if (items.length === 0) return;

        let currentIndex = indiceUnidadListSeleccionada[idx] ?? 0;

        if (event.key === "ArrowDown") {{
            event.preventDefault();
            currentIndex = (currentIndex + 1) % items.length;
            resaltarSugerenciaUnitItem(idx, currentIndex);
            items[currentIndex].scrollIntoView({{ block: "nearest" }});
        }} else if (event.key === "ArrowUp") {{
            event.preventDefault();
            currentIndex = (currentIndex - 1 + items.length) % items.length;
            resaltarSugerenciaUnitItem(idx, currentIndex);
            items[currentIndex].scrollIntoView({{ block: "nearest" }});
        }} else if (event.key === "Enter") {{
            event.preventDefault();
            if (currentIndex >= 0 && items[currentIndex]) {{
                items[currentIndex].click();
            }}
        }} else if (event.key === "Escape") {{
            boxSug.style.display = "none";
        }}
    }}

    // Ocultar la lista flotante al hacer clic fuera
    document.addEventListener("click", function(e) {{
        document.querySelectorAll(".sugerencias-unit-box").forEach(box => {{
            if (!box.contains(e.target) && !e.target.classList.contains("in-unidad-nombre")) {{
                box.style.display = "none";
            }}
        }});
    }});

    

    // 🟢 CÁLCULO DE FILA Y EVALUADOR DE BADGE ROJO DE EXCESO (+X)
    function calcularFilaHibrida(idx) {{
        const inputNombre = document.getElementById(`sis-nombre-${{idx}}`);
        const elUsadas = document.getElementById(`sis-usadas-${{idx}}`);
        const elDisp = document.getElementById(`sis-disp-${{idx}}`);
        const badgeExceso = document.getElementById(`sis-badge-exceso-${{idx}}`);
        
        const elSpr = parseFloat(document.getElementById(`sis-spr-${{idx}}`)?.value) || 0;
        const elVol = parseFloat(document.getElementById(`sis-vol-${{idx}}`)?.value) || 0;
        const elRes = document.getElementById(`sis-res-${{idx}}`);

        // 1. Cálculo de resultado de paquetes ÷ SPR
        if (elRes) {{
            if (elVol > 0 && elSpr > 0) {{
                let calc = Math.ceil(elVol / elSpr);
                elRes.innerText = calc;
            }} else {{
                elRes.innerText = "0";
            }}
        }}

        // 2. Evaluador del Badge de Exceso exclusivo para Car 3h, Car 5h, Car 8h
        if (inputNombre && elUsadas && elDisp && badgeExceso) {{
            const nombre = (inputNombre.value || inputNombre.innerText || "").toLowerCase().trim();
            const usadas = parseInt(elUsadas.innerText) || 0;
            const disp = parseInt(elDisp.innerText) || 0;

            // Detección de variantes de Car 3h, Car 5h, Car 8h
            const esCarPermitido = nombre.includes("car 3h") || nombre.includes("car - 3h") ||
                                   nombre.includes("car 5h") || nombre.includes("car - 5h") ||
                                   nombre.includes("car 8h") || nombre.includes("car - 8h");

            if (esCarPermitido && usadas > disp) {{
                const exceso = usadas - disp;
                badgeExceso.innerText = `+${{exceso}}`;
                badgeExceso.style.display = "inline-block";
            }} else {{
                badgeExceso.style.display = "none";
            }}
        }}

        // 3. Sincroniza totales superiores en Sistémico
        if (currentTab === 4) {{
            sincronizarTotalesSistemico();
        }}
    }}



    

    // 🟢 RECALCULAR PLAN Y ESTADO (DISPARADOR PRINCIPAL)
    function calcularPlanSistemico(planIdx) {{
        distribuirAutomaticoSistemico();
        const planesUnicos = [...new Set(Array.from(document.querySelectorAll('.fila-plan-sistemico')).map(f => f.getAttribute('data-plan-idx')))];
        planesUnicos.forEach(pIdx => calcularVacioSistemico(pIdx));
    }}

    // 🧠 MOTOR AUTO-CALCULAR SEGÚN INVENTARIO EN PATIO
    function distribuirAutomaticoSistemico() {{
        let flotaDisponibilidad = obtenerInventarioPatio();

        let planesData = [];
        const planesUnicos = [...new Set(Array.from(document.querySelectorAll('.fila-plan-sistemico')).map(f => f.getAttribute('data-plan-idx')))];

        planesUnicos.forEach(planIdx => {{
            let dropIn = document.getElementById(`sis-drop-plan-${{planIdx}}`);
            let dropTotal = parseFloat(dropIn?.value) || 0;
            let filasPlan = document.querySelectorAll(`.fila-plan-sistemico[data-plan-idx="${{planIdx}}"]`);

            let unidadesDelPlan = [];
            filasPlan.forEach(fila => {{
                let idx = fila.id.replace("sis-tr-", "");
                let inputNombre = document.getElementById(`sis-nombre-${{idx}}`);
                let inputSpr = document.getElementById(`sis-spr-${{idx}}`);
                let elRes = document.getElementById(`sis-res-${{idx}}`);

                let nombre = inputNombre?.value?.trim() || "";
                let spr = parseFloat(inputSpr?.value) || 0;

                // Si el SPR está en 0, auto-completar desde el catálogo
                if (nombre && spr === 0) {{
                    let claveCat = Object.keys(catalogoUnidadesExtendido).find(k => k.toLowerCase() === nombre.toLowerCase());
                    if (claveCat) {{
                        spr = catalogoUnidadesExtendido[claveCat][1];
                        if (inputSpr) inputSpr.value = spr;
                    }}
                }}

                if (nombre && spr > 0) {{
                    unidadesDelPlan.push({{ idx, nombre, spr, elRes, asignadas: 0 }});
                }}
            }});

            if (dropTotal > 0 && unidadesDelPlan.length > 0) {{
                planesData.push({{
                    planIdx,
                    dropTotal,
                    unidadesDelPlan
                }});
            }}
        }});

        planesData.sort((a, b) => b.dropTotal - a.dropTotal);

        planesData.forEach(pData => {{
            let dropRestantePlan = pData.dropTotal;

            pData.unidadesDelPlan.forEach(uInfo => {{
                if (dropRestantePlan <= 0) return;

                let claveUnidad = uInfo.nombre.toLowerCase();
                let dispInfo = flotaDisponibilidad[claveUnidad];
                let disponiblesPatio = dispInfo ? (dispInfo.disponible - dispInfo.usadas) : 0;

                if (disponiblesPatio > 0) {{
                    let necesarias = Math.ceil(dropRestantePlan / uInfo.spr);
                    let tomar = Math.min(necesarias, disponiblesPatio);

                    uInfo.asignadas += tomar;
                    dispInfo.usadas += tomar;

                    let capacidadCubierta = tomar * uInfo.spr;
                    dropRestantePlan -= capacidadCubierta;
                    if (dropRestantePlan < 0) dropRestantePlan = 0;
                }}
            }});

            if (dropRestantePlan > 0) {{
                pData.unidadesDelPlan.forEach(uInfo => {{
                    if (dropRestantePlan <= 0) return;

                    let claveUnidad = uInfo.nombre.toLowerCase();
                    let esExcepcionInfinita = 
                        claveUnidad.includes("car 8h") || claveUnidad.includes("car - 8h") ||
                        claveUnidad.includes("car 5h") || claveUnidad.includes("car - 5h") ||
                        claveUnidad.includes("car 3h") || claveUnidad.includes("car - 3h") ||
                        claveUnidad.includes("small van 9h ext");

                    if (esExcepcionInfinita) {{
                        let necesariasExceso = Math.ceil(dropRestantePlan / uInfo.spr);
                        uInfo.asignadas += necesariasExceso;

                        let capacidadCubierta = necesariasExceso * uInfo.spr;
                        dropRestantePlan -= capacidadCubierta;
                        if (dropRestantePlan < 0) dropRestantePlan = 0;
                    }}
                }});
            }}

            pData.unidadesDelPlan.forEach(uInfo => {{
                if (uInfo.elRes) uInfo.elRes.innerText = uInfo.asignadas;
            }});
        }});

        sincronizarTotalesSistemico();
    }}
    

    // 🟢 BÚSQUEDA Y SUGERENCIAS EN LA MINITABLA FLOTANTE DE PATIO
    function buscarCoincidenciasFlotaSis(input, idx) {{
        const query = input.value.toLowerCase().trim();
        const boxSug = document.getElementById(`sis-flota-sug-${{idx}}`);
        if (!boxSug) return;

        boxSug.innerHTML = "";
        
        const coincidencias = Object.keys(catalogoUnidadesExtendido).filter(nombre => 
            query === "" || nombre.toLowerCase().includes(query)
        );

        if (coincidencias.length === 0) {{
            boxSug.style.display = "none";
            return;
        }}

        coincidencias.forEach((nombre, itemIndex) => {{
            const spr = catalogoUnidadesExtendido[nombre][1];
            const item = document.createElement("div");
            item.className = `sug-flota-item-${{idx}}`;
            item.style.cssText = "padding: 6px 10px; font-size: 12px; font-weight: 600; color: #f5f5f5; cursor: pointer; transition: background 0.1s ease; border-bottom: 1px solid #333333;";
            item.innerHTML = `<span style="color:#2dd4bf;">${{nombre}}</span> <span style="font-size:11px; color:#a3a3a3; float:right;">SPR: ${{spr}}</span>`;
            
            item.onmouseenter = function() {{
                resaltarSugerenciaFlotaItem(idx, itemIndex);
            }};

            item.onclick = function() {{
                seleccionarUnidadFlotaSugerida(idx, nombre, spr);
            }};

            boxSug.appendChild(item);
        }});

        boxSug.style.display = "block";
    }}

    let indiceFlotaSugerenciaSeleccionada = {{}};

    function resaltarSugerenciaFlotaItem(idx, itemIndex) {{
        const items = document.querySelectorAll(`.sug-flota-item-${{idx}}`);
        items.forEach((it, i) => {{
            if (i === itemIndex) {{
                it.style.background = "#0f766e";
                it.style.color = "#ffffff";
            }} else {{
                it.style.background = "transparent";
                it.style.color = "#f5f5f5";
            }}
        }});
        indiceFlotaSugerenciaSeleccionada[idx] = itemIndex;
    }}

    function navegarSugerenciasFlotaSis(event, idx) {{
        const boxSug = document.getElementById(`sis-flota-sug-${{idx}}`);
        if (!boxSug || boxSug.style.display === "none") return;

        const items = document.querySelectorAll(`.sug-flota-item-${{idx}}`);
        if (items.length === 0) return;

        let currentIndex = indiceFlotaSugerenciaSeleccionada[idx] ?? -1;

        if (event.key === "ArrowDown") {{
            event.preventDefault();
            currentIndex = (currentIndex + 1) % items.length;
            resaltarSugerenciaFlotaItem(idx, currentIndex);
            items[currentIndex].scrollIntoView({{ block: "nearest" }});
        }} else if (event.key === "ArrowUp") {{
            event.preventDefault();
            currentIndex = (currentIndex - 1 + items.length) % items.length;
            resaltarSugerenciaFlotaItem(idx, currentIndex);
            items[currentIndex].scrollIntoView({{ block: "nearest" }});
        }} else if (event.key === "Enter") {{
            event.preventDefault();
            if (currentIndex >= 0 && items[currentIndex]) {{
                items[currentIndex].click();
            }}
        }} else if (event.key === "Escape") {{
            boxSug.style.display = "none";
        }}
    }}

    function seleccionarUnidadFlotaSugerida(idx, nombre, spr) {{
        const inputNombre = document.getElementById(`sis-flota-nombre-${{idx}}`);
        const spanSpr = document.getElementById(`sis-flota-spr-${{idx}}`);
        const boxSug = document.getElementById(`sis-flota-sug-${{idx}}`);

        if (inputNombre) inputNombre.value = nombre;
        if (spanSpr) spanSpr.innerText = spr;
        if (boxSug) boxSug.style.display = "none";

        sincronizarTotalesSistemico();
    }}

    // Ocultar sugerencias de flota al hacer clic fuera
    document.addEventListener("click", function(e) {{
        document.querySelectorAll(".sugerencias-flota-box").forEach(box => {{
            if (!box.contains(e.target) && !e.target.classList.contains("edit-name-flota-sis")) {{
                box.style.display = "none";
            }}
        }});
    }});


    
    function agregarFilaFlotaSis() {{
        const tbody = document.getElementById("tbody-flota-flotante-sis");
        if (!tbody) return;

        const numFilas = tbody.querySelectorAll(".row-flota-sis").length;
        const nuevaTr = document.createElement("tr");

        nuevaTr.className = "row-flota-sis";
        nuevaTr.id = `sis-flota-tr-${{numFilas}}`;
        nuevaTr.style.cssText = "border-bottom: 1px solid #262626; height: 42px;";

        nuevaTr.innerHTML = `
            <td style="padding: 6px; text-align: left; vertical-align: middle; position: relative;">
                <input type="text" class="edit-name-flota-sis" id="sis-flota-nombre-${{numFilas}}" oninput="buscarCoincidenciasFlotaSis(this, ${{numFilas}});" onkeydown="navegarSugerenciasFlotaSis(event, ${{numFilas}})" onfocus="buscarCoincidenciasFlotaSis(this, ${{numFilas}})" placeholder="Buscar unidad..." autocomplete="off"
                       style="width: 100%; box-sizing: border-box; font-weight: 700; font-size: 15px; color: #ffffff; outline: none; border: none; border-bottom: 1.5px solid #525252; background: transparent; padding: 4px 6px;" />
                <div id="sis-flota-sug-${{numFilas}}" class="sugerencias-flota-box" style="display: none; position: absolute; top: 90%; left: 6px; right: 6px; background: #262626; border: 1px solid #525252; border-radius: 6px; box-shadow: 0 4px 12px rgba(0,0,0,0.5); z-index: 999; max-height: 160px; overflow-y: auto;"></div>
            </td>
            <td style="text-align: center; color: #d4d4d4; font-weight: 700; font-size: 15px;">
                <span id="sis-flota-spr-${{numFilas}}">0</span>
            </td>
            <td style="text-align: center; padding: 3px;">
                <input type="number" class="sis-disp-flota-in" id="sis-disp-flota-${{numFilas}}" oninput="sincronizarTotalesSistemico();" onfocus="this.select()" value="0" placeholder="0"
                       style="width: 65px; text-align: center; padding: 4px; font-weight: 800; font-size: 16px; border: 1.5px solid #facc15; background: #0a0a0a; color: #facc15; outline: none; border-radius: 5px;" />
            </td>
            <td style="text-align: center; font-weight: 800; font-size: 16px; color: #2dd4bf;" id="sis-rest-flota-${{numFilas}}">
                0
            </td>
        `;

        tbody.appendChild(nuevaTr);
        const nuevoInput = document.getElementById(`sis-flota-nombre-${{numFilas}}`);
        if (nuevoInput) nuevoInput.focus();
    }}



    function quitarFilaFlotaSis() {{
        const tbody = document.getElementById("tbody-flota-flotante-sis");
        if (!tbody) return;

        const filas = tbody.querySelectorAll(".row-flota-sis");
        if (filas.length > 1) {{
            tbody.removeChild(filas[filas.length - 1]);
            sincronizarTotalesSistemico();
        }}
    }}

    // 🟢 LECTURA DE DISPONIBILIDAD EN PATIO DESDE LOS BUSCADORES DE LA MINITABLA
    function obtenerInventarioPatio() {{
        let flota = {{}};
        document.querySelectorAll('.row-flota-sis').forEach((row) => {{
            let inputNombre = row.querySelector('.edit-name-flota-sis');
            let inputDisp = row.querySelector('.sis-disp-flota-in');
            
            let nombre = inputNombre?.value?.trim() || "";
            let dispVal = parseInt(inputDisp?.value) || 0;

            if (nombre) {{
                flota[nombre.toLowerCase()] = {{
                    nombreReal: nombre,
                    disponible: dispVal,
                    usadas: 0
                }};
            }}
        }});
        return flota;
    }}

    // 🟢 RECALCULADOR DEL RESTANTE EN PATIO EN TIEMPO REAL
    function sincronizarTotalesSistemico() {{
        let conteoUnidades = {{}};

        document.querySelectorAll('.fila-plan-sistemico').forEach(fila => {{
            let idx = fila.id.replace("sis-tr-", "");
            let elNombre = document.getElementById(`sis-nombre-${{idx}}`);
            let elRes = document.getElementById(`sis-res-${{idx}}`);

            let nombre = elNombre?.value?.trim()?.toLowerCase() || "";
            let asignadas = parseInt(elRes?.innerText) || 0;

            if (nombre && asignadas > 0) {{
                conteoUnidades[nombre] = (conteoUnidades[nombre] || 0) + asignadas;
            }}
        }});

        document.querySelectorAll('.row-flota-sis').forEach((row) => {{
            let inputNombre = row.querySelector('.edit-name-flota-sis');
            let inputDisp = row.querySelector('.sis-disp-flota-in');
            let restCell = row.querySelector('td[id^="sis-rest-flota-"]');

            let nombre = inputNombre?.value?.trim()?.toLowerCase() || "";
            let disponible = parseInt(inputDisp?.value) || 0;
            let ocupadas = conteoUnidades[nombre] || 0;

            if (restCell) {{
                let restante = disponible - ocupadas;
                restCell.innerText = restante;
                restCell.style.color = restante < 0 ? "#ef4444" : "#2dd4bf";
            }}
        }});
    }}
    

    // 🟢 Y EN TU FUNCIÓN DE FILTRAR (BUSCA DÓNDE TIENES 'filterRows'), REEMPLÁZALA POR ESTA:
    function filterRows(onlyActive) {{
        // 1. Filtrado para las tablas estándar
        const rowsMaster = document.querySelectorAll('#body-' + currentTab + ' .master-row');
        rowsMaster.forEach(row => {{
            const stock = parseInt(row.querySelector('.f-stock')?.innerText) || 0;
            const ruteadas = parseInt(row.querySelector('.f-ruteadas')?.innerText) || 0;
            row.style.display = (onlyActive && stock === 0 && ruteadas === 0) ? 'none' : '';
        }});

        // 2. Filtrado para la Tabla Híbrida de Sistémico (Acepta DISP > 0 O USADAS > 0)
        const rowsSistemico = document.querySelectorAll('.fila-hibrida-sis');
        rowsSistemico.forEach(row => {{
            const dispVal = parseInt(row.getAttribute('data-disp')) || 0;
            const usadasVal = parseInt(row.getAttribute('data-usadas')) || 0;

            if (onlyActive) {{
                row.style.display = (dispVal > 0 || usadasVal > 0) ? 'table-row' : 'none';
            }} else {{
                row.style.display = 'table-row';
            }}
        }});
    }}
    


            
    // ==========================================
// 🔥 PEGA LA FUNCIÓN TOGGLETOOLS EXACTAMENTE AQUÍ:
// ==========================================
    let herramientasVisibles = true;

    function toggleTools() {{
    const crono = document.querySelector('.crono-card');
    const convertidorContenido = document.querySelectorAll('.google-tool > *:not(#toggle-tools-btn)');
    const boton = document.getElementById('toggle-tools-btn');

    herramientasVisibles = !herramientasVisibles;

    if (crono) {{
        crono.style.display = herramientasVisibles ? '' : 'none';
    }}

    convertidorContenido.forEach(elemento => {{
        elemento.style.display = herramientasVisibles ? '' : 'none';
    }});

    // AQUÍ ESTÁ EL CAMBIO:
    if (!herramientasVisibles) {{
        boton.innerHTML = '🛠️ MOSTRAR UTILERÍAS';
        boton.className = 'btn-mostrar'; // Cambiamos la clase, no el estilo
    }} else {{
        boton.innerHTML = '❌ OCULTAR UTILERÍAS';
        boton.className = 'btn-ocultar'; // Cambiamos la clase, no el estilo
    }}
}}


    function convertTime() {{
        let m = parseInt(document.getElementById('min-in').value) || 0;
        document.getElementById('time-res').innerText = Math.floor(m/60) + "h " + (m%60) + "m";
    }}
    function an(n) {{ curC += n; updateCalc(); }}
    function ao(o) {{ curC += " " + o + " "; updateCalc(); }}
    function cl() {{ curC = ""; updateCalc(); document.getElementById('calc_h').innerText = ""; }}
    function del() {{ curC = curC.trim().slice(0, -1); updateCalc(); }}
    function updateCalc() {{ document.getElementById('calc_r').innerText = curC || "0"; }}
    function calc_eq() {{ try {{ let res = eval(curC); document.getElementById('calc_h').innerText = curC + " ="; curC = res.toString(); updateCalc(); }} catch {{ }} }}
    
    function updateReloj() {{ document.getElementById('reloj-actual').innerText = new Date().toLocaleTimeString('en-GB'); }}
    setInterval(updateReloj, 1000);

    function startC() {{ if(!chronoInterval) {{ startTime = Date.now() - elapsedTime; chronoInterval = setInterval(()=>{{ elapsedTime = Date.now() - startTime; updateCDisplay(); }}, 100); }} }}
    function stopC() {{ clearInterval(chronoInterval); chronoInterval = null; }}
    function resetC() {{ stopC(); elapsedTime = 0; updateCDisplay(); }}
    function updateCDisplay() {{ 
        let d = new Date(elapsedTime);
        let h = String(Math.floor(elapsedTime/3600000)).padStart(2,'0');
        let m = String(d.getUTCMinutes()).padStart(2,'0');
        let s = String(d.getUTCSeconds()).padStart(2,'0');
        let ms = Math.floor(d.getUTCMilliseconds()/100);
        document.getElementById('crono-main').innerText = `${{h}}:${{m}}:${{s}}.${{ms}}`;
    }}


function manualEdit(el) {{ 
        let r = el.closest('tr');
        if (r) {{
            editedRowsPlan.add(r);
            
            let table = r.closest('table');
            let tbody = table ? table.querySelector('tbody') : null;
            let selectType = r.querySelector('.s-type');
            let unidadSeleccionada = selectType ? selectType.value : "";
            
            let permiteInfinito = false;
            let esUnidadCar = unidadSeleccionada.toLowerCase().includes("car");

            // 1. Validamos la pestaña activa de la misma forma segura
            let activeTabBtn = document.querySelector('.tab-btn.active');
            if (activeTabBtn) {{
                let tabId = activeTabBtn.textContent.trim();
                
                // Regla C: SCH1 (7) y SMD1 (8) con CAR 8H
                if ((currentTab === 7 || currentTab === 8) && unidadSeleccionada.trim() === "CAR 8H") {{
                    permiteInfinito = true;
                }}
                // Regra A: C1 con Large Van MLP
                else if (tabId === "C1 SCP1" && unidadSeleccionada.trim() === "Large Van MLP") {{
                    permiteInfinito = true;
                }} 
                // Regla B: SDE o PREC con cualquier Car
                else if ((tabId === "SDE" || tabId === "PREC") && esUnidadCar) {{
                    permiteInfinito = true;
                }}
            }}

            // 2. Si cumple la regla y es la última fila, la clonamos antes del recálculo
            if (permiteInfinito && tbody) {{
                let filasCalculo = tbody.querySelectorAll('tr.calc-row');
                let ultimaFila = filasCalculo[filasCalculo.length - 1];
                
                if (r === ultimaFila) {{
                    let nuevaFila = r.cloneNode(true);
                    
                    let nuevoSelect = nuevaFila.querySelector('.s-type');
                    if (nuevoSelect) {{
                        nuevoSelect.value = "";
                        nuevoSelect.style.color = "#808080";
                    }}
                    
                    let nuevoSpanU = nuevaFila.querySelector('.u-manual');
                    if (nuevoSpanU) nuevoSpanU.innerText = "0";
                    
                    let nuevoSpanS = nuevaFila.querySelector('.spr-real-val');
                    if (nuevoSpanS) nuevoSpanS.innerText = "0";

                    let nuevoCheck = nuevaFila.querySelector('.ok-check');
                    if (nuevoCheck) nuevoCheck.checked = false;

                    tbody.appendChild(nuevaFila);
                }}
            }}
        }}
        // 3. Ejecutamos tu recálculo original pase lo que pase
        recalc(); 
    }}


function resetRow(sel) {{ 
        let r = sel.closest('tr');
        if (!r) return;
        let table = sel.closest('table');
        if (!table) return;

        let tbody = table.querySelector('tbody');
        let unidadSeleccionada = sel.value;

        // 1. Limpieza si se regresa a la opción por defecto
        if (unidadSeleccionada === "") {{
            r.querySelector('.u-manual').innerText = "0";
            r.querySelector('.spr-real-val').innerText = "0";
            editedRowsPlan.delete(r);
            recalc();
            return;
        }}

        // 2. Capturar el Volumen Total de este bloque de polígono
        let volTotalSpan = table.querySelector('.v-total-val');
        let volumenTotal = volTotalSpan ? parseFloat(volTotalSpan.textContent) || 0 : 0;

        // 3. Obtener el SPR, el Stock Total inicial (Schedule)
        let sprEncontrado = 0;
        let stockInicialFlota = 0;
        let totalUnidadesUsadasEnEstaPestana = 0;
        
        let filasFlota = document.querySelectorAll('#body-' + currentTab + ' .master-row');
        for (let filaFlota of filasFlota) {{
            let celdaNombre = filaFlota.querySelector('.edit-name');
            if (celdaNombre && celdaNombre.innerText.trim() === unidadSeleccionada.trim()) {{
                let celdaSprMax = filaFlota.querySelector('.edit-spr-max');
                let celdaStock = filaFlota.querySelector('.f-stock'); // Columna SCHEDULE de la tabla superior activa
                
                if (celdaSprMax) sprEncontrado = parseFloat(celdaSprMax.innerText) || 0;
                if (celdaStock) stockInicialFlota = parseInt(celdaStock.innerText) || 0;
                break;
            }}
        }}

        // 4. Inyectar el SPR en la celda correspondiente
        let spanS = r.querySelector('.spr-real-val');
        if (spanS) {{
            spanS.innerText = sprEncontrado;
        }}

        // 5. CALCULAR EL VOLUMEN CUBIERTO POR LAS *OTRAS* FILAS DE ESTE MISMO POLÍGONO
        let volumenYaCubierto = 0;
        let todasLasFilasPlan = tbody.querySelectorAll('tr.calc-row');
        
        todasLasFilasPlan.forEach(filaPlan => {{
            if (filaPlan !== r) {{
                let u = parseInt(filaPlan.querySelector('.u-manual').innerText) || 0;
                let spr = parseFloat(filaPlan.querySelector('.spr-real-val').innerText) || 0;
                volumenYaCubierto += (u * spr);
            }}
        }});

        // El volumen que verdaderamente nos falta cubrir
        let volumenRestantePlan = volumenTotal - volumenYaCubierto;
        if (volumenRestantePlan < 0) volumenRestantePlan = 0;

        // 6. CORREGIDO: CONTAR UNIDADES OCUPADAS ÚNICAMENTE EN LA PESTAÑA ACTIVA
        // Filtramos usando el ID específico de los polígonos activos (#polys-X)
        document.querySelectorAll('#polys-' + currentTab + ' .calc-row').forEach(fGlobal => {{
            if (fGlobal !== r) {{
                let t = fGlobal.querySelector('.s-type')?.value || "";
                if (t.trim() === unidadSeleccionada.trim()) {{
                    totalUnidadesUsadasEnEstaPestana += parseInt(fGlobal.querySelector('.u-manual').innerText) || 0;
                }}
            }}
        }});

        // Inventario real remanente en el patio para la pestaña actual
        let inventarioDisponibleReal = stockInicialFlota - totalUnidadesUsadasEnEstaPestana;
        if (inventarioDisponibleReal < 0) inventarioDisponibleReal = 0;

        // 7. CÁLCULO DE LAS UNIDADES NECESARIAS CON SU TOPE INVIOLABLE
        let unidadesCalculadas = 0;
        
        if (unidadSeleccionada.trim() === "Delivery Cell Large Van") {{
            unidadesCalculadas = 1;
        }} else if (volumenRestantePlan > 0 && sprEncontrado > 0) {{
            // Cuántas se necesitan idealmente para finiquitar los paquetes faltantes
            unidadesCalculadas = Math.ceil(volumenRestantePlan / sprEncontrado);
            
            // Reglas de excepciones infinitas/negativas para tus otras pestañas
            let permiteInfinito = false;
            let esUnidadCar = unidadSeleccionada.toLowerCase().includes("car");
            let activeTabBtn = document.querySelector('.tab-btn.active');
            
            if (activeTabBtn) {{
                let tabId = activeTabBtn.textContent.trim();

                // Regla nueva para CAR 8H en pestañas 7 y 8
                if ((currentTab === 7 || currentTab === 8) && unidadSeleccionada.trim() === "CAR 8H") {{
                    permiteInfinito = true;
                }}
                else if (tabId === "C1 SCP1" && unidadSeleccionada.trim() === "Large Van MLP") {{
                    permiteInfinito = true;
                }} 
                else if ((currentTab === 1 || currentTab === 5 || currentTab === 4) && esUnidadCar) {{
                    if (unidadSeleccionada.trim() !== "Small 9h Ext Car") {{
                        permiteInfinito = true;
                    }}
                }}
            }}

            // CANDADO DE DISPONIBILIDAD: Si no es unidad infinita, limitamos strictly al stock físico real de la pestaña
            if (!permiteInfinito) {{
                if (unidadesCalculadas > inventarioDisponibleReal) {{
                    unidadesCalculadas = inventarioDisponibleReal; // Agarra todo lo que queda de esta pestaña
                    
                    if (unidadesCalculadas === 0) {{
                        showAlert("⚠️ FLOTA AGOTADA. No quedan unidades disponibles de: " + unidadSeleccionada);
                    }} else {{
                        showAlert("⚠️ FLOTA INSUFICIENTE. Se asignaron las últimas " + unidadesCalculadas + " unidades para amortiguar el volumen.");
                    }}
                }}
            }}
        }}

        // Inyectar el resultado final calculado en la columna "# USADAS"
        let spanU = r.querySelector('.u-manual');
        if (spanU) {{
            spanU.innerText = unidadesCalculadas;
        }}

        // 8. ADICIÓN MANUAL DE FILA EXTRA (Conserva tu expansión automática de la tabla)
        let permiteInfinitoFila = false;
        let esUnidadCarFila = unidadSeleccionada.toLowerCase().includes("car");
        let activeTabBtnFila = document.querySelector('.tab-btn.active');
        
        if (activeTabBtnFila) {{
            let tabId = activeTabBtnFila.textContent.trim();
            if (tabId === "C1 SCP1" && unidadSeleccionada.trim() === "Large Van MLP") {{
                permiteInfinitoFila = true;
            }} else if ((currentTab === 1 || currentTab === 5 || currentTab === 4) && esUnidadCarFila) {{
                if (unidadSeleccionada.trim() !== "Small 9h Ext Car") {{
                    permiteInfinitoFila = true;
                }}
            }}
        }}

        if (permiteInfinitoFila && tbody) {{
            let filasCalculo = tbody.querySelectorAll('tr.calc-row');
            let ultimaFila = filasCalculo[filasCalculo.length - 1];
            
            if (r === ultimaFila) {{
                let nuevaFila = r.cloneNode(true);
                let nuevoSelect = nuevaFila.querySelector('.s-type');
                if (nuevoSelect) {{
                    nuevoSelect.value = "";
                    nuevoSelect.style.color = "#808080";
                }}
                
                let nuevoSpanU = nuevaFila.querySelector('.u-manual');
                if (nuevoSpanU) nuevoSpanU.innerText = "0";
                
                let nuevoSpanS = nuevaFila.querySelector('.spr-real-val');
                if (nuevoSpanS) nuevoSpanS.innerText = "0";

                let nuevoCheck = nuevaFila.querySelector('.ok-check');
                if (nuevoCheck) nuevoCheck.checked = false;

                tbody.appendChild(nuevaFila);
            }}
        }}

        // Disparar recálculo general para sincronizar los paneles flotantes y contadores
        if (typeof manualEdit === 'function' && spanU) {{
            manualEdit(spanU);
        }} else {{
            recalc();
        }}
    }}



// === TU ESCUCHADOR DE TECLADO SIGUE TOTALMENTE INTACTO ABAJO ===
    document.addEventListener('keydown', (e) => {{
        const calc = document.getElementById('calc_wrapper');
        const alerta = document.getElementById('google-alert');
        const modalRuteo = document.getElementById('modal-alerta-ruteo');

        const elementoActivo = document.activeElement;
        const estaEscribiendo = elementoActivo && (
            elementoActivo.tagName === 'INPUT' || 
            elementoActivo.tagName === 'TEXTAREA' || 
            elementoActivo.isContentEditable
        );

        // 🟢 1. PRIMERO: Cerrar alerta de ruteo con ESCAPE siempre, o con ENTER si no estás escribiendo
        if (modalRuteo && modalRuteo.style.display === 'block') {{
            if (e.key === 'Escape' || (e.key === 'Enter' && !estaEscribiendo)) {{
                e.preventDefault();
                e.stopPropagation();
                cerrarAlertaRuteo();
                return;
            }}
        }}

        // 2. SEGUNDO: Tu alerta roja original
        if (e.key === 'Enter' && alerta && alerta.classList.contains('show')) {{
            e.preventDefault();
            e.stopPropagation();
            hideAlert();
            return;
        }}

        // 3. TERCERO: Tu calculadora
        if (document.activeElement === calc) {{
            if (e.key >= '0' && e.key <= '9') an(e.key);
            if (e.key === '+') ao('+');
            if (e.key === '-') ao('-');
            if (e.key === '*') ao('*');
            if (e.key === '/') {{ e.preventDefault(); ao('/'); }}
            if (e.key === 'Enter') {{ e.preventDefault(); calc_eq(); }}
            if (e.key === 'Escape') cl();
            if (e.key === 'Backspace') del();
        }}
    }});


    document.addEventListener("DOMContentLoaded", function() {{
        const selector = document.getElementById("ciclo-selector");
        if (selector) {{
            cambiarCiclo(selector.value);
        }}
    }});





function toggleExcelView() {{
    const isExcel = !document.body.classList.contains("excel-view");
    document.body.classList.toggle("excel-view", isExcel);
    
    let btn = document.getElementById("excel-btn");
    let excel = document.getElementById("excel-polys");
    let bPaquetes = document.getElementById("contenedor-paquetes-c1"); // <--- Captura el contenedor
    
    // IDs de las filas que quieres ocultar en modo Excel
    const idsAocultar = [
        "total-no-car-2", "total-car-schedule-2", "total-car-real-2",
        "total-no-car-6", "total-car-schedule-6", "total-car-real-6",
        "total-no-car-7", "total-car-schedule-7", "total-car-real-7",
        "total-no-car-8", "total-car-schedule-8", "total-car-real-8",
        "total-no-car-1", "total-car-schedule-1", "total-car-real-1",
        "total-no-car-9", "total-car-schedule-9", "total-car-real-9",
        "total-no-car-5", "total-car-schedule-5", "total-car-real-5",
        "total-no-car-10", "total-car-schedule-10", "total-car-real-10"
    ];
    if (isExcel) {{
        // --- MODO EXCEL: OCULTAR ---
        if (bPaquetes) {{
            estadoPaquetesAntesDeExcel = bPaquetes.style.display; // Guarda el estado actual (si era block o none)
            bPaquetes.style.display = "none"; // 🔥 Oculta el contenedor en Excel
        }}
        
        generarExcelPolys();
        btn.innerHTML = "VISTA NORMAL";
        if(excel) excel.style.display = "block";
        
        ["polys-1", "polys-2", "polys-4", "polys-5", "polys-6", "polys-7", "polys-8", "polys-9", "polys-10"].forEach(id => {{
            let el = document.getElementById(id);
            if(el) el.style.display = "none";
        }});
        idsAocultar.forEach(id => {{
            let el = document.getElementById(id);
            if(el) {{
                let fila = el.closest('tr');
                if(fila) fila.style.display = 'none';
            }}
        }});
    }} else {{
        // --- MODO NORMAL: RESTAURAR ---
        if (bPaquetes) {{
            bPaquetes.style.display = estadoPaquetesAntesDeExcel; // 🔥 Devuelve su estado correcto en Vista Normal
        }}
        
        btn.innerHTML = "VISTA EXCEL";
        if(excel) excel.style.display = "none";
        
        // Restaurar bloques de pestañas
        ["polys-1", "polys-2", "polys-4", "polys-5", "polys-6", "polys-7", "polys-8", "polys-9"].forEach(id => {{
            let el = document.getElementById(id);
            if(el) el.style.display = (id === "polys-" + currentTab) ? "block" : "none";
        }});
        
        // 📊 RESTAURACIÓN INTELIGENTE: Devolvemos la visibilidad al contador que corresponda según la pestaña activa
        if (contScp1 && contSja1) {{
            if (currentTab == 2) {{
                contScp1.style.display = 'block';
                contSja1.style.display = 'none';
            }} else if (currentTab == 6) {{
                contScp1.style.display = 'none';
                contSja1.style.display = 'block';
            }} else {{
                contScp1.style.display = 'none';
                contSja1.style.display = 'none';
            }}
        }}

        // RESTAURACIÓN FORZADA:
        // 1. Quitar el 'display: none' de las filas ocultas
        idsAocultar.forEach(id => {{
            let el = document.getElementById(id);
            if(el) {{
                let fila = el.closest('tr');
                if(fila) fila.style.removeProperty('display');
            }}
        }});
        // 2. Obligar a las filas del tfoot a mostrarse
        document.querySelectorAll('.meli-table tfoot tr').forEach(fila => {{
            fila.style.setProperty('display', 'table-row', 'important');
            actualizarVisibilidadContador();
        }});
    }}
}}



function generarExcelPolys() {{
    let body = document.getElementById("excel-polys-body");
    if(!body) return;

    body.innerHTML = "";
    let tabId = currentTab;
    document.querySelectorAll('#polys-' + tabId + ' .poligono-bloque').forEach(bl => {{
        let plan = bl.querySelector('tbody tr td')?.innerText.trim() || "";
        let vol = bl.querySelector('.v-total-val')?.innerText.trim() || "0";

        let nodoExcel = bl.querySelector('.nodos-val')?.innerText.trim() ||
                        bl.querySelector('.nodos-campeche')?.innerText.trim() || "0";
        let nodoTxt = (parseInt(nodoExcel) || 0) > 0 ? nodoExcel : "-";

        let filasCalc = Array.from(bl.querySelectorAll('.calc-row'));
        let filasValidas = filasCalc.filter(r => {{
            let u = r.querySelector('.s-type')?.value || "";
            return u !== "" && u !== "Seleccionar...";
        }});

        if (filasValidas.length === 0) return;

        filasValidas.forEach((r, index) => {{
            let unidad = r.querySelector('.s-type')?.value || "";
            let asignadas = r.querySelector('.u-manual')?.innerText.trim() || "0";

            let fRows = Array.from(document.querySelectorAll('#body-' + tabId + ' tr'));
            let fRow = fRows.find(fr => fr.querySelector('.edit-name')?.innerText.trim() === unidad);
            let valSpr = "-";

            

            let filaHtml = '<tr>';
            if (index === 0) {{
                filaHtml += `
                    <td rowspan="${{filasValidas.length}}" style="border:1px solid #808080; padding:3px; text-align:center; font-weight:bold; vertical-align:middle;">${{plan}}</td>
                    <td rowspan="${{filasValidas.length}}" style="border:1px solid #808080; text-align:center; font-weight:bold; vertical-align:middle;">${{vol}}</td>
                `;
            }}
            filaHtml += `
                <td style="border:1px solid #808080; padding-left:6px; vertical-align:middle;">${{unidad}}</td>
                <td style="border:1px solid #808080; text-align:center; vertical-align:middle; font-weight:bold;">${{asignadas}}</td>
            `;
            if (index === 0) {{
                filaHtml += `<td rowspan="${{filasValidas.length}}" style="border:1px solid #808080; text-align:center; font-weight:bold; vertical-align:middle;">${{nodoTxt}}</td>`;
            }}
            filaHtml += '</tr>';
            body.innerHTML += filaHtml;
        }});
    }});

    let valRuteadasNormal = document.getElementById('total-ruteadas-' + tabId)?.innerText || "0";
    let celdaTotalExcel = document.getElementById('excel-total-ruteadas-naranja');
    if(celdaTotalExcel) celdaTotalExcel.innerText = valRuteadasNormal;

    let tablaActual = document.querySelector('#tab-' + tabId + ' table');
    if (tablaActual) {{
        let filasFooter = tablaActual.querySelectorAll('tfoot tr');
        filasFooter.forEach(fila => {{
            if (!fila.innerText.includes("TOTAL RUTEADAS")) {{
                fila.style.display = 'none';
            }}
        }});
    }}
}}




function obtenerCarFlexible() {{

    const opciones = [
        "Car - 8h",
        "Car - 5h",
        "Car - 3h"
    ];

    for (let nombre of opciones) {{

        let unidad = fleet.find(f =>
            f.nombre === nombre &&
            f.stock > 0
        );

        if (unidad) {{
            return unidad;
        }}
    }}

    return null;

}}


    

    function calcularTodosLosPlanesSistemico() {{
        const planesUnicos = [...new Set(Array.from(document.querySelectorAll('.fila-plan-sistemico')).map(f => f.getAttribute('data-plan-idx')))];
        planesUnicos.forEach(planIdx => calcularPlanSistemico(planIdx));
    }}

    

    // 🟢 AGREGAR NUEVA FILA SIN ROMPER ROWSPAN DE PLAN, DROP Y ESTADO
    function agregarFilaPlanSis(planNom, planIdx) {{
        const tbody = document.getElementById("tbody-sistemico-planes");
        if (!tbody) return;

        const filasExistentes = document.querySelectorAll(`.fila-plan-sistemico[data-plan-idx="${{planIdx}}"]`);
        const nuevaNumFilas = filasExistentes.length + 1;

        const tdPlan = document.getElementById(`td-plan-nom-${{planIdx}}`);
        const tdDrop = document.getElementById(`td-plan-drop-${{planIdx}}`);
        const tdVacio = document.getElementById(`sis-vacio-plan-${{planIdx}}`);

        if (tdPlan) tdPlan.rowSpan = nuevaNumFilas;
        if (tdDrop) tdDrop.rowSpan = nuevaNumFilas;
        if (tdVacio) tdVacio.rowSpan = nuevaNumFilas;

        const ultimaFilaAnterior = filasExistentes[filasExistentes.length - 1];
        if (ultimaFilaAnterior) {{
            ultimaFilaAnterior.style.borderBottom = "1px solid #cbd5e1";
        }}

        const totalFilasGlobal = tbody.querySelectorAll('.fila-plan-sistemico').length;
        const btn_s = "cursor:pointer; border:none; background:rgba(0,0,0,0.08); color:#25282b; font-weight:bold; width:22px; height:20px; border-radius:4px; display:inline-flex; align-items:center; justify-content:center;";
        
        const nuevaTr = document.createElement("tr");
        nuevaTr.className = "fila-plan-sistemico";
        nuevaTr.setAttribute("data-plan", planNom);
        nuevaTr.setAttribute("data-plan-idx", planIdx);
        nuevaTr.id = `sis-tr-${{totalFilasGlobal}}`;
        nuevaTr.style.cssText = "border-bottom: 2px solid #25282b; height: 44px; background: #ffffff;";

        nuevaTr.innerHTML = `
            <td style="padding: 2px; text-align: center; vertical-align: middle; background: #d3f0e5; border-right: 1px solid #25282b;">
                <div style="display: flex; align-items: center; justify-content: space-between; padding: 2px 4px;">
                    <button style="${{btn_s}}" onclick="stepValSis(this, -1, 'u', ${{planIdx}})">-</button>
                    <span id="sis-res-${{totalFilasGlobal}}" class="res-adic-sis" style="font-weight: 700; font-size: 18px; color: #25282b;">0</span>
                    <button style="${{btn_s}}" onclick="stepValSis(this, 1, 'u', ${{planIdx}})">+</button>
                </div>
            </td>
            <td style="padding: 2px; text-align: center; vertical-align: middle; background: #ffffff; border-right: 1px solid #25282b;">
                <div style="display: flex; align-items: center; justify-content: space-between; padding: 2px 4px;">
                    <button style="${{btn_s}}" onclick="stepValSis(this, -1, 's', ${{planIdx}})">-</button>
                    <input type="number" id="sis-spr-${{totalFilasGlobal}}" value="0" oninput="calcularPlanSistemico(${{planIdx}})" onfocus="this.select()"
                           style="width: 40px; text-align: center; padding: 2px; font-weight: 700; font-size: 18px; border: none; background: transparent; color: #25282b; outline: none; -moz-appearance: textfield;" />
                    <button style="${{btn_s}}" onclick="stepValSis(this, 1, 's', ${{planIdx}})">+</button>
                </div>
            </td>
            <td style="padding: 4px 6px; text-align: left; vertical-align: middle; position: relative; border-right: 1.5px solid #25282b;">
                <input type="text" class="edit-name-sis" id="sis-nombre-${{totalFilasGlobal}}" oninput="buscarCoincidenciasUnidad(this, ${{totalFilasGlobal}}); calcularPlanSistemico(${{planIdx}});" onkeydown="navegarSugerenciasUnidad(event, ${{totalFilasGlobal}})" onfocus="buscarCoincidenciasUnidad(this, ${{totalFilasGlobal}})" placeholder="Buscar unidad..." autocomplete="off"
                       style="width: 100%; box-sizing: border-box; font-weight: 600; font-size: 14px; color: #1e293b; outline: none; border: none; border-bottom: 1.5px solid #cbd5e1; background: #f8fafc; padding: 4px 6px; border-radius: 4px;" />
                <div id="sis-sug-${{totalFilasGlobal}}" class="sugerencias-sis-box" style="display: none; position: absolute; top: 90%; left: 6px; right: 6px; background: #ffffff; border: 1px solid #25282b; border-radius: 6px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); z-index: 999; max-height: 160px; overflow-y: auto;"></div>
            </td>
        `;

        ultimaFilaAnterior.after(nuevaTr);
        calcularPlanSistemico(planIdx);
    }}
    

    // 🟢 QUITAR FILA REAJUSTANDO CORRECTAMENTE EL ROWSPAN
    function quitarFilaPlanSis(planNom, planIdx) {{
        const filasExistentes = document.querySelectorAll(`.fila-plan-sistemico[data-plan-idx="${{planIdx}}"]`);
        if (filasExistentes.length > 1) {{
            const ultimaFila = filasExistentes[filasExistentes.length - 1];
            ultimaFila.remove();

            const nuevaNumFilas = filasExistentes.length - 1;
            const tdPlan = document.getElementById(`td-plan-nom-${{planIdx}}`);
            const tdDrop = document.getElementById(`td-plan-drop-${{planIdx}}`);
            const tdVacio = document.getElementById(`sis-vacio-plan-${{planIdx}}`);

            if (tdPlan) tdPlan.rowSpan = nuevaNumFilas;
            if (tdDrop) tdDrop.rowSpan = nuevaNumFilas;
            if (tdVacio) tdVacio.rowSpan = nuevaNumFilas;

            const nuevaUltimaFila = filasExistentes[filasExistentes.length - 2];
            if (nuevaUltimaFila) {{
                nuevaUltimaFila.style.borderBottom = "2px solid #25282b";
            }}

            calcularPlanSistemico(planIdx);
        }}
    }}
    

    
    

    // 🟢 4. FILTRAR PLANES OCULTANDO LOS QUE NO TIENEN UNIDADES NI IDs (AL PULSAR "ACTIVAS")
    function filterRowsSistemico(onlyActive) {{
        const planesUnicos = [...new Set(Array.from(document.querySelectorAll('.fila-plan-sistemico')).map(f => f.getAttribute('data-plan-idx')))];

        planesUnicos.forEach(planIdx => {{
            let dropIn = document.getElementById(`sis-drop-plan-${{planIdx}}`);
            let dropTotal = parseFloat(dropIn?.value) || 0;
            let filasPlan = document.querySelectorAll(`.fila-plan-sistemico[data-plan-idx="${{planIdx}}"]`);

            let tieneUnidadValida = false;
            filasPlan.forEach(fila => {{
                let idx = fila.id.replace("sis-tr-", "");
                let inputNombre = document.getElementById(`sis-nombre-${{idx}}`);
                if (inputNombre && inputNombre.value.trim() !== "") {{
                    tieneUnidadValida = true;
                }}
            }});

            const mostrar = !onlyActive || (dropTotal > 0 || tieneUnidadValida);

            filasPlan.forEach(fila => {{
                fila.style.display = mostrar ? "table-row" : "none";
            }});
        }});
    }}

    // Redireccionar botón global de filtro
    const fnFilterRowsOriginal = window.filterRows;
    window.filterRows = function(onlyActive) {{
        if (currentTab === 4) {{
            filterRowsSistemico(onlyActive);
        }} else if (typeof fnFilterRowsOriginal === 'function') {{
            fnFilterRowsOriginal(onlyActive);
        }}
    }};


function distribuirAutomatico() {{

    // ==============================================================================
    // ⚙️ SECCIÓN 1: CAPTURA DE DATOS EN PANTALLA Y CONFIGURACIÓN INICIAL
    // ==============================================================================
    
    // 1.1 LEER FLOTA DISPONIBLE DESDE LA TABLA SUPERIOR ACTIVA
    let fleet = [];
    document.querySelectorAll('#body-' + currentTab + ' tr').forEach(row => {{
        let nombre = row.querySelector('.edit-name')?.innerText.trim();
        let sprMax = parseFloat(row.querySelector('.edit-spr-max')?.innerText) || 0;
        let stock = parseInt(row.querySelector('.f-stock')?.innerText) || 0;

        if (nombre && nombre !== "IGNORAR" && stock > 0) {{
            fleet.push({{
                nombre: nombre,
                spr: sprMax,
                stock: stock,
                restante: stock
            }});
        }}
    }});

    // 1.2 DESCONTAR DEL INVENTARIO LO QUE YA INGRESASTE MANUALMENTE EN LOS POLÍGONOS
    document.querySelectorAll('#polys-' + currentTab + ' .calc-row').forEach(r => {{
        let tipo = r.querySelector('.s-type')?.value;
        let unidades = parseInt(r.querySelector('.u-manual')?.innerText) || 0;

        if (tipo && tipo !== "Seleccionar..." && unidades > 0) {{
            let unidadReal = fleet.find(f => f.nombre === tipo);
            if (unidadReal) {{
                unidadReal.restante -= unidades;
            }}
        }}
    }});

    console.log("FLEET DISPONIBLE EN PESTAÑA ACTIVA:", fleet.map(f => f.nombre));

    // 1.3 ORDENAR FLOTA POR CAPACIDAD (MAYOR SPR) REGLA NATIVA
    fleet.sort((a, b) => b.spr - a.spr);

    // 1.4 CAPTURAR Y ORDENAR POLÍGONOS POR PRIORIDAD DE NODO/VOLUMEN
    let bloques = Array.from(document.querySelectorAll('#polys-' + currentTab + ' .poligono-bloque'));
    let polys = [];

    bloques.forEach(bl => {{
        let volumen = parseFloat(bl.querySelector('.v-total-val')?.innerText) || 0;
        if (volumen > 0) {{
            polys.push({{
                bloque: bl,
                volumen: volumen
            }});
        }}
    }});

    // 🔒 CONDICIONAL EXCLUSIVA: Solo se aplica si la pestaña activa es C1 SJA1 (ID 6)
    if (currentTab == 6) {{
        polys.sort((a, b) => {{
            let nameA = a.bloque.querySelector('td[rowspan]')?.innerText?.toUpperCase()?.trim() || "";
            let nameB = b.bloque.querySelector('td[rowspan]')?.innerText?.toUpperCase()?.trim() || "";
            
            let esPrioritarioA = (nameA === "PEROTE" || nameA === "TLALTETELA") ? 1 : 0;
            let esPrioritarioB = (nameB === "PEROTE" || nameB === "TLALTETELA") ? 1 : 0;
            
            // Coloca a Perote y Tlaltetela al principio del arreglo
            return esPrioritarioB - esPrioritarioA;
        }});
    }}


    // ==============================================================================
    // 🚚 SECCIÓN 2: BLOQUE DE PREASIGNACIONES ESPECÍFICAS (PASO 1 DEL MOTOR)
    // ==============================================================================
    
    // --- 🟢 CARRIL PESTAÑA 1: PREC SMX5 (REGLAS STRICTAS DE AGOTADO Y MOTOS) ---
    if (currentTab == 1) {{
        
        // 1️⃣ REGLA: AGOTAR SMALL VAN MLP EN CHALCO, TLALPAN SUR Y XOCHIMILCO
        let smallVanMLP = fleet.find(f => f.nombre.toLowerCase().includes("small van mlp"));
        if (smallVanMLP && smallVanMLP.restante > 0) {{
            let planesSmallVan = ["CHALCO", "TLALPAN SUR", "XOCHIMILCO"];
            
            planesSmallVan.forEach(nombrePlanBuscado => {{
                if (smallVanMLP.restante <= 0) return;

                let polyPlan = polys.find(p => (p.bloque.querySelector('td[rowspan]')?.innerText?.trim()?.toUpperCase() || "") === nombrePlanBuscado);
                if (!polyPlan) return;

                let objetivo = parseFloat(polyPlan.bloque.querySelector('.v-total-val')?.innerText) || 0;
                let yaAsignado = 0;
                polyPlan.bloque.querySelectorAll('.calc-row').forEach(r => {{
                    yaAsignado += (parseInt(r.querySelector('.u-manual')?.innerText) || 0) * (parseFloat(r.querySelector('.spr-real-val')?.innerText) || 0);
                }});

                let restante = objetivo - yaAsignado;
                
                let usar = Math.min(Math.ceil(restante / smallVanMLP.spr), smallVanMLP.restante);
                if (nombrePlanBuscado === "XOCHIMILCO" && smallVanMLP.restante > 0 && usar < smallVanMLP.restante) {{
                    usar = smallVanMLP.restante;
                }}

                if (usar <= 0) return;

                let filaLibre = Array.from(polyPlan.bloque.querySelectorAll('.calc-row')).find(f => {{
                    let tipo = f.querySelector('.s-type')?.value?.trim() || "";
                    let unidades = parseInt(f.querySelector('.u-manual')?.innerText) || 0;
                    return unidades === 0 && (tipo === "" || tipo === "Seleccionar...");
                }});

                if (filaLibre) {{
                    filaLibre.querySelector('.s-type').value = smallVanMLP.nombre;
                    filaLibre.querySelector('.u-manual').innerText = usar;
                    filaLibre.querySelector('.spr-real-val').innerText = smallVanMLP.spr;
                    editedRowsPlan.add(filaLibre);
                    smallVanMLP.restante -= usar;
                }}
            }});
        }}

        // 2️⃣ REGLA: CAR 5H EXTENDIDA -> XOCHIMILCO
        let carExtendida = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes("car 5h extendida"));
        if (carExtendida) {{
            let polyXochimilco = polys.find(p => (p.bloque.querySelector('td[rowspan]')?.innerText?.trim()?.toUpperCase() || "") === "XOCHIMILCO");
            if (polyXochimilco) {{
                let objetivo = parseFloat(polyXochimilco.bloque.querySelector('.v-total-val')?.innerText) || 0;
                let yaAsignado = 0;
                polyXochimilco.bloque.querySelectorAll('.calc-row').forEach(r => {{
                    yaAsignado += (parseInt(r.querySelector('.u-manual')?.innerText) || 0) * (parseFloat(r.querySelector('.spr-real-val')?.innerText) || 0);
                }});

                let restante = objetivo - yaAsignado;
                if (restante > 0) {{
                    let usar = Math.min(Math.ceil(restante / carExtendida.spr), carExtendida.restante);
                    if (usar > 0) {{
                        let filaLibre = Array.from(polyXochimilco.bloque.querySelectorAll('.calc-row')).find(f => {{
                            let tipo = f.querySelector('.s-type')?.value?.trim() || "";
                            let unidades = parseInt(f.querySelector('.u-manual')?.innerText) || 0;
                            return unidades === 0 && (tipo === "" || tipo === "Seleccionar...");
                        }});

                        if (filaLibre) {{
                            filaLibre.querySelector('.s-type').value = carExtendida.nombre;
                            filaLibre.querySelector('.u-manual').innerText = usar;
                            filaLibre.querySelector('.spr-real-val').innerText = carExtendida.spr;
                            editedRowsPlan.add(filaLibre);
                            carExtendida.restante -= usar;
                        }}
                    }}
                }}
            }}
        }}

        // 3️⃣ REGLA: MOTOS -> TODAS A COYOACÁN (AUNQUE HAYA EXCESO)
        let motoObj = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes("moto"));
        if (motoObj) {{
            let polyCoyoacan = polys.find(p => (p.bloque.querySelector('td[rowspan]')?.innerText?.trim()?.toUpperCase() || "") === "COYOACÁN");
            if (polyCoyoacan) {{
                let usarMotos = motoObj.restante;

                let filaLibre = Array.from(polyCoyoacan.bloque.querySelectorAll('.calc-row')).find(f => {{
                    let tipo = f.querySelector('.s-type')?.value?.trim() || "";
                    let unidades = parseInt(f.querySelector('.u-manual')?.innerText) || 0;
                    return unidades === 0 && (tipo === "" || tipo === "Seleccionar...");
                }});

                if (filaLibre) {{
                    filaLibre.querySelector('.s-type').value = motoObj.nombre;
                    filaLibre.querySelector('.u-manual').innerText = usarMotos;
                    filaLibre.querySelector('.spr-real-val').innerText = motoObj.spr;
                    editedRowsPlan.add(filaLibre);
                    motoObj.restante = 0;
                }}
            }}
        }}

        // 4️⃣ REGLA: RESTO DE PLANES -> CAR - 8H Y SMALL VAN 9H
        polys.forEach(polyPlan => {{
            let objetivo = parseFloat(polyPlan.bloque.querySelector('.v-total-val')?.innerText) || 0;
            let yaAsignado = 0;
            polyPlan.bloque.querySelectorAll('.calc-row').forEach(r => {{
                yaAsignado += (parseInt(r.querySelector('.u-manual')?.innerText) || 0) * (parseFloat(r.querySelector('.spr-real-val')?.innerText) || 0);
            }});

            let restante = objetivo - yaAsignado;
            if (restante <= 0) return;

            let unidadGeneral = fleet.find(f => f.restante > 0 && (
                f.nombre.toLowerCase().includes("car - 8h") || 
                f.nombre.toLowerCase().includes("small van 9h")
            ));
            if (!unidadGeneral) return;

            let usar = Math.min(Math.ceil(restante / unidadGeneral.spr), unidadGeneral.restante);
            if (usar <= 0) return;

            let filaLibre = Array.from(polyPlan.bloque.querySelectorAll('.calc-row')).find(f => {{
                let tipo = f.querySelector('.s-type')?.value?.trim() || "";
                let unidades = parseInt(f.querySelector('.u-manual')?.innerText) || 0;
                return unidades === 0 && (tipo === "" || tipo === "Seleccionar...");
            }});

            if (filaLibre) {{
                filaLibre.querySelector('.s-type').value = unidadGeneral.nombre;
                filaLibre.querySelector('.u-manual').innerText = usar;
                filaLibre.querySelector('.spr-real-val').innerText = unidadGeneral.spr;
                editedRowsPlan.add(filaLibre);
                unidadGeneral.restante -= usar;
            }}
        }});
    }}

    // --- 🟡 CARRIL PESTAÑA 5: PREC SMX2 (PRIORIDADES EXACTAS) ---
    if (currentTab == 5) {{
        
        let asignarPlanEspecialSMX2 = (nombrePlanBuscado, listaUnidadesPreferidas) => {{
            let polyPlan = polys.find(p => (p.bloque.querySelector('td[rowspan]')?.innerText?.trim()?.toUpperCase() || "") === nombrePlanBuscado.toUpperCase());
            if (!polyPlan) return;

            let objetivo = parseFloat(polyPlan.bloque.querySelector('.v-total-val')?.innerText) || 0;
            let yaAsignado = 0;
            polyPlan.bloque.querySelectorAll('.calc-row').forEach(r => {{
                yaAsignado += (parseInt(r.querySelector('.u-manual')?.innerText) || 0) * (parseFloat(r.querySelector('.spr-real-val')?.innerText) || 0);
            }});

            let restante = objetivo - yaAsignado;
            if (restante <= 0) return;

            // Recorrer unidades preferidas para este plan
            for (let pref of listaUnidadesPreferidas) {{
                let unidadObj = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes(pref.toLowerCase()));
                if (!unidadObj) continue;

                let usar = Math.min(Math.ceil(restante / unidadObj.spr), unidadObj.restante);
                if (usar <= 0) continue;

                let filaLibre = Array.from(polyPlan.bloque.querySelectorAll('.calc-row')).find(f => {{
                    let tipo = f.querySelector('.s-type')?.value?.trim() || "";
                    let unidades = parseInt(f.querySelector('.u-manual')?.innerText) || 0;
                    return unidades === 0 && (tipo === "" || tipo === "Seleccionar...");
                }});

                if (filaLibre) {{
                    filaLibre.querySelector('.s-type').value = unidadObj.nombre;
                    filaLibre.querySelector('.u-manual').innerText = usar;
                    filaLibre.querySelector('.spr-real-val').innerText = unidadObj.spr;
                    editedRowsPlan.add(filaLibre);
                    unidadObj.restante -= usar;
                    restante -= (usar * unidadObj.spr);
                }}

                if (restante <= 0) break;
            }}
        }};

        // 👉 Chalco - Small Van MLP
        asignarPlanEspecialSMX2("CHALCO", ["Small Van MLP"]);

        // 👉 Chimas - Car Zona Ext
        asignarPlanEspecialSMX2("CHIMAS", ["Car Zona Extendida"]);

        // 👉 Ixtapaluca - Small Van MLP / Car Zona Ext
        asignarPlanEspecialSMX2("IXTAPALUCA VALLE CHALCO", ["Small Van MLP", "Car Zona Extendida"]);

        // 👉 Iztacalco - Car Zona Ext
        asignarPlanEspecialSMX2("IZTACALCO", ["Car Zona Extendida"]);

        // 👉 Iztapalapa 2 - Car newbie - 6h / Car Zona Ext
        asignarPlanEspecialSMX2("IZTAPALAPA 2", ["Car newbie - 6h", "Car Zona Extendida"]);

        // 👉 La Paz - Small Van MLP / Moto - 3h / Car Zona Ext
        asignarPlanEspecialSMX2("LA PAZ", ["Small Van MLP", "Moto - 3h", "Car Zona Extendida"]);

        // 👉 Pueblos - Car Zona Ext
        asignarPlanEspecialSMX2("PUEBLOS", ["Car Zona Extendida"]);

        // 👉 Texcoco - Car Zona Ext
        asignarPlanEspecialSMX2("TEXCOCO", ["Car Zona Extendida"]);

        // 👉 Resto de volumen en cualquier plan -> Car - 8h / Small 9h Ext Car
        polys.forEach(polyPlan => {{
            let objetivo = parseFloat(polyPlan.bloque.querySelector('.v-total-val')?.innerText) || 0;
            let yaAsignado = 0;
            polyPlan.bloque.querySelectorAll('.calc-row').forEach(r => {{
                yaAsignado += (parseInt(r.querySelector('.u-manual')?.innerText) || 0) * (parseFloat(r.querySelector('.spr-real-val')?.innerText) || 0);
            }});

            let restante = objetivo - yaAsignado;
            if (restante <= 0) return;

            let unidadGeneral = fleet.find(f => f.restante > 0 && (
                f.nombre.toLowerCase().includes("car - 8h") || 
                f.nombre.toLowerCase().includes("small 9h ext car")
            ));
            if (!unidadGeneral) return;

            let usar = Math.min(Math.ceil(restante / unidadGeneral.spr), unidadGeneral.restante);
            if (usar <= 0) return;

            let filaLibre = Array.from(polyPlan.bloque.querySelectorAll('.calc-row')).find(f => {{
                let tipo = f.querySelector('.s-type')?.value?.trim() || "";
                let unidades = parseInt(f.querySelector('.u-manual')?.innerText) || 0;
                return unidades === 0 && (tipo === "" || tipo === "Seleccionar...");
            }});

            if (filaLibre) {{
                filaLibre.querySelector('.s-type').value = unidadGeneral.nombre;
                filaLibre.querySelector('.u-manual').innerText = usar;
                filaLibre.querySelector('.spr-real-val').innerText = unidadGeneral.spr;
                editedRowsPlan.add(filaLibre);
                unidadGeneral.restante -= usar;
            }}
        }});
    }}


    // --- 🔵 CARRIL PESTAÑA 2: C1 BASE / SCP1 (Incluye Campeche y sus Dedicadas) ---
    if (currentTab == 2) {{
        // Preasignación Large Van MLP
        let largeVanMLP = fleet.find(f => f.nombre === "Large Van MLP");
        if (largeVanMLP && largeVanMLP.restante > 0) {{
            let planesPrioridad = ["ESCÁRCEGA", "ESCÁRCEGA EXT", "MAXCANUN", "CANDELARIA", "SEYBAPLAYA", "CHAMPOTÓN", "HOLPECHEN"];
            planesPrioridad.forEach(nombreBuscado => {{
                let polyPlan = polys.find(p => (p.bloque.querySelector('td[rowspan]')?.innerText?.trim()?.toUpperCase() || "") === nombreBuscado);
                if (!polyPlan) return;

                let objetivo = parseFloat(polyPlan.bloque.querySelector('.v-total-val')?.innerText) || 0;
                let yaAsignado = 0;
                polyPlan.bloque.querySelectorAll('.calc-row').forEach(r => {{
                    yaAsignado += (parseInt(r.querySelector('.u-manual')?.innerText) || 0) * (parseFloat(r.querySelector('.spr-real-val')?.innerText) || 0);
                }});

                let restante = objetivo - yaAsignado;
                if (restante <= 0) return;

                let usar = Math.min(Math.ceil(restante / largeVanMLP.spr), largeVanMLP.restante);
                if (usar <= 0) return;

                let filaLibre = Array.from(polyPlan.bloque.querySelectorAll('.calc-row')).find(f => {{
                    let tipo = f.querySelector('.s-type')?.value?.trim() || "";
                    let unidades = parseInt(f.querySelector('.u-manual')?.innerText) || 0;
                    return unidades === 0 && (tipo === "" || tipo === "Seleccionar...");
                }});

                if (filaLibre) {{
                    filaLibre.querySelector('.s-type').value = largeVanMLP.nombre;
                    filaLibre.querySelector('.u-manual').innerText = usar;
                    filaLibre.querySelector('.spr-real-val').innerText = largeVanMLP.spr;
                    editedRowsPlan.add(filaLibre);
                    largeVanMLP.restante -= usar;
                }}
            }});
        }}

        // Preasignación Exclusiva de Delivery Cell para los Nodos de CAMPECHE
        let deliveryCell = fleet.find(f => f.nombre === "Delivery Cell Large Van");
        if (deliveryCell && deliveryCell.restante > 0) {{
            let campeche = polys.find(p => (p.bloque.querySelector('td[rowspan]')?.innerText?.trim()?.toUpperCase() || "") === "CAMPECHE");
            if (campeche) {{
                let nodos = parseInt(campeche.bloque.querySelector('.nodos-campeche')?.innerText) || 0;
                if (nodos > 0) {{
                    let filaLibre = Array.from(campeche.bloque.querySelectorAll('.calc-row')).find(f => {{
                        let tipo = f.querySelector('.s-type')?.value?.trim() || "";
                        let unidades = parseInt(f.querySelector('.u-manual')?.innerText) || 0;
                        return unidades === 0 && (tipo === "" || tipo === "Seleccionar...");
                    }});
                    if (filaLibre) {{
                        filaLibre.querySelector('.s-type').value = deliveryCell.nombre;
                        filaLibre.querySelector('.u-manual').innerText = 1;
                        filaLibre.querySelector('.spr-real-val').innerText = deliveryCell.spr;
                        editedRowsPlan.add(filaLibre);
                        deliveryCell.restante -= 1;
                    }}
                }}
            }}
        }}
    }}


    // ==============================================================================
    // 🎛️ SECCIÓN 3: MOTOR DE DISTRIBUCIÓN PRINCIPAL POR PESTAÑA (PASO 2 DEL MOTOR)
    // ==============================================================================
    if (currentTab == 6) {{
        // 🚀 EJECUTA EL NUEVO MOTOR EN CARRIL AISLADO PARA C1 SJA1
        polys.forEach(poly => {{
            procesarAsignacionUnidadSJA1(poly);
        }});
    }} else if (currentTab == 8) {{
        // 🍊 CARRIL SMD1
        polys.forEach(poly => {{
            procesarAsignacionUnidadSMD1(poly);
        }});
    }} else {{
        // 🔴 OPERACIÓN ORIGINAL PARA EL RESTO DE LAS PESTAÑAS (C1 SCP1, SDE, PREC)
        polys.forEach(poly => {{
            let bloque = poly.bloque;
            let nombrePlan = bloque.querySelector('td[rowspan]')?.innerText?.toUpperCase()?.trim() || "";
            let objetivo = parseFloat(bloque.querySelector('.v-total-val')?.innerText) || 0;

            let yaAsignado = 0;
            bloque.querySelectorAll('.calc-row').forEach(r => {{
                yaAsignado += (parseInt(r.querySelector('.u-manual')?.innerText) || 0) * (parseFloat(r.querySelector('.spr-real-val')?.innerText) || 0);
            }});

            let restante = objetivo - yaAsignado;
            if (restante <= 0) return;

            let filas = Array.from(bloque.querySelectorAll('.calc-row'));
            for (let fila of filas) {{
                let yaTieneUnidad = parseInt(fila.querySelector('.u-manual')?.innerText) > 0;
                let tipoActual = fila.querySelector('.s-type')?.value?.trim() || "";
                let yaTieneTipo = tipoActual !== "" && tipoActual !== "Seleccionar...";

                if (yaTieneUnidad || yaTieneTipo) continue;
                if (restante <= 0) break;

                let unidad = null;

                // Regla Nativa de Flota para Pestaña 2 (Asignación General vs Campeche)
                if (currentTab == 2 && nombrePlan == "CAMPECHE") {{
                    unidad = fleet.find(f => f.nombre === "Rental Large Van");
                }} else if (currentTab == 2) {{
                    unidad = fleet.find(f => f.restante > 0 && f.nombre !== "Rental Large Van");
                }} else {{
                    unidad = fleet.find(f => f.restante > 0);
                }}

                // Desborde de Emergencia Tradicional Nativo (Si se vacía el stock principal)
                if (!unidad) {{
                    if (currentTab == 4) {{ // SDE
                        let options = ["Car - 5h", "Car - 3h"];
                        for (let opt of options) {{
                            unidad = fleet.find(f => f.nombre.includes(opt));
                            if (unidad) break;
                        }}
                    }} else if (currentTab == 7) {{ // C1 SCH1
                        let options = ["Car - 8h"];
                        for (let opt of options) {{
                            unidad = fleet.find(f => f.nombre.includes(opt));
                            if (unidad) break;
                        }}
                    }} else if (currentTab == 8) {{ // C1 SMD1
                        let options = ["Car - 8h"];
                        for (let opt of options) {{
                            unidad = fleet.find(f => f.nombre.includes(opt));
                            if (unidad) break;
                        }}
                    }} else if (currentTab == 2) {{ // C1 SCP1
                        let options = ["Large Van MLP", "Car - 8h", "Car - 5h"];
                        for (let opt of options) {{
                            unidad = fleet.find(f => f.nombre.includes(opt));
                            if (unidad) break;
                        }}
                    }} else if (currentTab == 1 || currentTab == 5 || currentTab == 10) {{ // 🟢 PRECARGAS (SMX5, SMX2 y SMX8)
                        // Si se agota la flota declarada, se le asigna Car - 8h obligatoria para cubrir el resto
                        let options = ["Car - 8h", "Car - 5h"];
                        
                        // 1. Busca si existe en el array de fleet
                        for (let opt of options) {{
                            unidad = fleet.find(f => f.nombre.toLowerCase().includes(opt.toLowerCase()));
                            if (unidad) break;
                        }}

                        // 2. Si no estaba cargada en fleet (porque tenía 0 en Schedule), la creamos al vuelo
                        if (!unidad) {{
                            let sprAux = 75; // SPR máximo por defecto
                            
                            // Buscar el SPR real en la tabla superior de la pantalla si está disponible
                            let fRows = Array.from(document.querySelectorAll('#body-' + currentTab + ' tr'));
                            let fRowCar = fRows.find(r => r.querySelector('.edit-name')?.innerText.toLowerCase().includes("car - 8h"));
                            if (fRowCar) {{
                                sprAux = parseFloat(fRowCar.querySelector('.edit-spr-max')?.innerText) || 75;
                            }}

                            unidad = {{
                                nombre: "Car - 8h",
                                spr: sprAux,
                                stock: 0,
                                restante: 0
                            }};
                        }}
                    }}
                    if (!unidad) break;
                }}

                // MATEMÁTICA TRADICIONAL DE REPARTO REAL NATIVO
                let necesarias = Math.ceil(restante / unidad.spr);
                let usar;

                let permiteNegativo = unidad.nombre === "Car - 8h" || unidad.nombre === "Car - 5h" || unidad.nombre === "Car - 3h" || (currentTab == 2 && unidad.nombre === "Large Van MLP");
                if (unidad.restante > 0) {{
                    usar = Math.min(necesarias, unidad.restante);
                }} else if (permiteNegativo) {{
                    usar = necesarias;
                }} else {{
                    usar = 0;
                }}

                if (usar <= 0) continue;

                let filaExistente = filas.find(f => f.querySelector('.s-type')?.value === unidad.nombre);
                if (filaExistente) {{
                    let actual = parseInt(filaExistente.querySelector('.u-manual')?.innerText) || 0;
                    filaExistente.querySelector('.u-manual').innerText = actual + usar;
                    filaExistente.querySelector('.spr-real-val').innerText = unidad.spr;
                    editedRowsPlan.add(filaExistente);
                }} else {{
                    fila.querySelector('.s-type').value = unidad.nombre;
                    fila.querySelector('.u-manual').innerText = usar;
                    fila.querySelector('.spr-real-val').innerText = unidad.spr;
                    editedRowsPlan.add(fila);
                }}

                unidad.restante -= usar;
                restante -= (usar * unidad.spr);
            }}
        }});
    }}


// ==============================================================================
// 🔥 SECCIÓN 4: MOTOR EXCLUSIVO CON NUEVAS PRIORIDADES PARA C1 SJA1 (TAB 6)
// ==============================================================================
function procesarAsignacionUnidadSJA1(poly) {{
    let bloque = poly.bloque;
    let nombrePlan = bloque.querySelector('td[rowspan]')?.innerText?.toUpperCase()?.trim() || "";
    let objetivo = parseFloat(bloque.querySelector('.v-total-val')?.innerText) || 0;

    let yaAsignado = 0;
    bloque.querySelectorAll('.calc-row').forEach(r => {{
        let unidades = parseInt(r.querySelector('.u-manual')?.innerText) || 0;
        let spr = parseFloat(r.querySelector('.spr-real-val')?.innerText) || 0;
        yaAsignado += (unidades * spr);
    }});

    let restante = objetivo - yaAsignado;
    if (restante <= 0) return;

    let filas = Array.from(bloque.querySelectorAll('.calc-row'));
    for (let fila of filas) {{
        let yaTieneUnidad = parseInt(fila.querySelector('.u-manual')?.innerText) > 0;
        let tipoActual = fila.querySelector('.s-type')?.value?.trim() || "";
        let yaTieneTipo = tipoActual !== "" && tipoActual !== "Seleccionar...";

        if (yaTieneUnidad || yaTieneTipo) continue;
        if (restante <= 0) break;

        let unidad = null;

        // 4.1 PRIORIDAD PLANES LOCALES: "CENTRO 1" Y "CENTRO 2"
        if (nombrePlan === "⚠️ CENTRO 1" || nombrePlan === "⚠️ CENTRO 2") {{
            
            if (nombrePlan === "⚠️ CENTRO 1") {{
                const listaEspecialesC1 = [
                    "Extra Large Van MLP H&B", 
                    "Truck 3.5 tons MLP", 
                    "Delivery Cell Large Van"
                ];
                
                for (let nombre of listaEspecialesC1) {{
                    unidad = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase() === nombre.toLowerCase());
                    if (unidad) break;
                }}

                if (!unidad) {{
                    const listaRental = ["Rental Electric Large Van", "Rental Large Van", "Rental Replacement"];
                    for (let nombre of listaRental) {{
                        unidad = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes(nombre.toLowerCase()));
                        if (unidad) break;
                    }}
                }}

            }} else if (nombrePlan === "⚠️ CENTRO 2") {{
                const listaRental = ["Rental Electric Large Van", "Rental Large Van", "Rental Replacement"];
                for (let nombre of listaRental) {{
                    unidad = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes(nombre.toLowerCase()));
                    if (unidad) break;
                }}
            }}
        }}

        // 4.2 PLAN ESPECÍFICO: EJA1 SP (Media Milla SP)
        else if (nombrePlan.includes("EJA1 SP") || nombrePlan.includes("EJA1")) {{
            unidad = fleet.find(f => f.restante > 0 && (f.nombre.toLowerCase().includes("media milla sp") || f.nombre.toLowerCase().includes("media milla")));
        }}

        // 4.3 CASOS ESPECÍFICOS PARA XICO Y TUZAMAPA
        else if (nombrePlan === "XICO" || nombrePlan === "TUZAMAPA") {{
            unidad = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes("large van mlp foráneo"));

            if (!unidad) {{
                unidad = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes("small van mlp foráneo"));
            }}

            if (!unidad) {{
                let listaSustitutas = [
                    "car 8h", 
                    "car newbie", 
                    "car zona extendida", 
                    "small van 9h", 
                    "small van 9h ext", 
                    "small van newbie", 
                    "moto 3h"
                ];
                for (let palabra of listaSustitutas) {{
                    unidad = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes(palabra));
                    if (unidad) break;
                }}
            }}
        }}

        // 4.4 🌟 PRIORIDAD MÁXIMA FORÁNEA: PEROTE Y TLALTETELA (FORÁNEOS CON NODO)
        else if (nombrePlan === "PEROTE" || nombrePlan === "TLALTETELA") {{
            // Exigen llenar con Large Van MLP foráneo para soportar los nodos
            unidad = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes("large van mlp foráneo"));

            // Si se agotan, pasan a Small Van como respaldo
            if (!unidad) {{
                unidad = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes("small van mlp foráneo"));
            }}
        }}

        // 4.5 RESTO DE PLANES FORÁNEOS GENERALES
        else {{
            unidad = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes("large van mlp foráneo"));
            
            if (!unidad) {{
                unidad = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes("small van mlp foráneo"));
            }}
        }}

        if (!unidad) break;

        // MATEMÁTICA DE ASIGNACIÓN REGULAR PARA SJA1
        let necesarias = Math.ceil(restante / unidad.spr);
        let usar = (unidad.restante > 0) ? Math.min(necesarias, unidad.restante) : 0;

        if (usar <= 0) continue;

        let filaExistente = filas.find(f => f.querySelector('.s-type')?.value === unidad.nombre);
        if (filaExistente) {{
            let actual = parseInt(filaExistente.querySelector('.u-manual')?.innerText) || 0;
            filaExistente.querySelector('.u-manual').innerText = actual + usar;
            filaExistente.querySelector('.spr-real-val').innerText = unidad.spr;
            editedRowsPlan.add(filaExistente);
        }} else {{
            fila.querySelector('.s-type').value = unidad.nombre;
            fila.querySelector('.u-manual').innerText = usar;
            fila.querySelector('.spr-real-val').innerText = unidad.spr;
            editedRowsPlan.add(fila);
        }}

        unidad.restante -= usar;
        restante -= (usar * unidad.spr);
    }}
}}


// ==============================================================================
// 🍊 SECCIÓN 4.1: MOTOR EXCLUSIVO CON NUEVAS PRIORIDADES PARA C1 SMD1 (TAB 8)
// ==============================================================================
function procesarAsignacionUnidadSMD1(poly) {{
    let bloque = poly.bloque;
    let nombrePlan = bloque.querySelector('td[rowspan]')?.innerText?.toUpperCase()?.trim() || "";
    let objetivo = parseFloat(bloque.querySelector('.v-total-val')?.innerText) || 0;

    let yaAsignado = 0;
    bloque.querySelectorAll('.calc-row').forEach(r => {{
        let unidades = parseInt(r.querySelector('.u-manual')?.innerText) || 0;
        let spr = parseFloat(r.querySelector('.spr-real-val')?.innerText) || 0;
        yaAsignado += (unidades * spr);
    }});

    let restante = objetivo - yaAsignado;
    if (restante <= 0) return;

    let filas = Array.from(bloque.querySelectorAll('.calc-row'));

    // Lista de prioridades según el tipo de plan
    let prioridadesPlan = [];

    if (nombrePlan === "⚠️ CENTRO 1" || nombrePlan === "⚠️ CENTRO 2") {{
        // 🔴 Centro: Rentals / H&B / Bulk / Cars / Vans
        prioridadesPlan = [
            "Rental Electric Large Van", "Rental Large Van", "Rental Replacement",
            "Extra large Van MLP H&B", "Large Van MLP Bulk",
            "Car Newbie", "Car 8h", "Small Van Newbie",
            "Large Van MLP foráneo", "Small Van MLP foráneo"
        ];
    }} else if (nombrePlan === "⚠️ NORTE") {{
        // 🟠 Norte: Car Zona Ext 10h / Large Van MLP foráneo
        prioridadesPlan = ["Car Zona Ext 10h", "Large Van MLP foráneo"];
    }} else if (nombrePlan === "⚠️ KANASIN") {{
        // 🟡 Kanasin: Car 8h, Car Newbie, Small Van Newbie, y respaldo foráneo
        prioridadesPlan = ["Car 8h", "Car Newbie", "Small Van Newbie", "Large Van MLP foráneo"];
    }} else {{
        // 🟣 Resto de planes: Large Van MLP foráneo / Small Van MLP foráneo
        prioridadesPlan = ["Large Van MLP foráneo", "Small Van MLP foráneo", "Extra large Van MLP"];
    }}

    for (let pref of prioridadesPlan) {{
        if (restante <= 0) break;

        let unidad = fleet.find(f => f.restante > 0 && f.nombre.toLowerCase().includes(pref.toLowerCase()));
        if (!unidad) continue;

        let necesarias = Math.ceil(restante / unidad.spr);
        let usar = Math.min(necesarias, unidad.restante);

        if (usar <= 0) continue;

        let filaLibre = filas.find(f => {{
            let tipo = f.querySelector('.s-type')?.value?.trim() || "";
            let u = parseInt(f.querySelector('.u-manual')?.innerText) || 0;
            return u === 0 && (tipo === "" || tipo === "Seleccionar...");
        }});

        if (filaLibre) {{
            filaLibre.querySelector('.s-type').value = unidad.nombre;
            filaLibre.querySelector('.u-manual').innerText = usar;
            filaLibre.querySelector('.spr-real-val').innerText = unidad.spr;
            editedRowsPlan.add(filaLibre);
            unidad.restante -= usar;
            restante -= (usar * unidad.spr);
        }}
    }}
}}





    // ============================================================================================
    // 📊 SECCIÓN 5: RECALCULAR COMPLETO Y REFRESCAR TOTALES// TERMINA DISTRIBUIDOR AUTOMATICO
    // ============================================================================================
    recalc();
}}





function actualizarTotales() {{
        // La lógica fue movida a updateFleetFloat() 
        return;
    }}


// --- AQUÍ PEGA LA FUNCIÓN NUEVA ---
    function updateSelectColor(selectElement) {{
        if (selectElement.value === "") {{
            selectElement.style.color = "#A9A9A9"; // Gris
        }} else {{
            selectElement.style.color = "#25282b"; // Negro
        }}
    }}


function updateFleetFloat() {{
    let htmlLeft = "";
    let htmlRight = "";

    let totalMLPReal = 0;       // Ruteadas (Usadas)
    let totalMLPStock = 0;      // Declaradas (Sched)

    let totalRentalReal = 0;    // Ruteadas (Usadas)
    let totalRentalStock = 0;   // Declaradas (Sched)

    let totalCarReal = 0;       // Ruteadas
    let totalCarSchedule = 0;   // Declaradas
    let totalNoCar = 0;         // El total original de MLP que tu código ya calculaba

    // ⬇️ BUCLE DE ACTUALIZACIÓN
    document.querySelectorAll('#body-' + currentTab + ' tr').forEach(row => {{
        let name = row.querySelector('.edit-name')?.innerText.trim();
        let stock = parseInt(row.querySelector('.f-stock')?.innerText) || 0;
        
        // 🔥 LEEMOS DIRECTAMENTE LO QUE DICE EN "USADAS"
        let asignado = parseInt(row.querySelector('.f-ruteadas')?.innerText) || 0;

        if(name && (stock > 0 || asignado > 0)) {{
            let nameLower = name.toLowerCase();

            // 🔥 EXCLUSIÓN EXPLÍCITA: Ignorar "Extra Large Van MLP H&B" y "Truck 3.5 tons MLP" de los cálculos MLP
            let esExtraLargeMLP = nameLower.includes("extra large van mlp h&b") || nameLower.includes("extra large van mlp h & b");
            let esTruck35MLP = nameLower.includes("truck 3.5 tons mlp") || nameLower.includes("truck 3.5 ton mlp");
            let debeExcluirMLP = esExtraLargeMLP || esTruck35MLP;

            // 1. CONTEO DE CARS (Ajustado para evitar falsos positivos)
            let esCarStrict = (
                (nameLower.includes("car") || nameLower.includes("moto") || nameLower.includes("small van") || nameLower.includes("newbie")) &&
                !nameLower.includes("mlp") && !nameLower.includes("van grande") && !nameLower.includes("large van")
            );

            if (esCarStrict) {{
                totalCarSchedule += stock;
            }}

            // 2. CONTEO DE MLP (Excluyendo explícitamente las unidades añadidas)
            if (name.includes("MLP") && !debeExcluirMLP) {{
                totalMLPStock += stock;
                totalMLPReal += asignado;
            }}

            // 3. CONTEO DE RENTALS
            if (nameLower.includes("rental")) {{
                totalRentalStock += stock;
                totalRentalReal += asignado;
            }}

            let colorCategoria = esCarStrict ? "#FF4500" : "#0000CD";

            // 🔥 SUMA DIRECTA DE LA COLUMNA USADAS 
            if (esCarStrict) {{
                totalCarReal += asignado;
            }} else {{
                if (!debeExcluirMLP && (name === "Large Van MLP" || name === "Small Van MLP" || name.includes("foráneo"))) {{
                    totalNoCar += asignado;
                }}
            }}

            let leftDisplay = row.querySelector('.f-left')?.innerText || "0";

            htmlLeft += `
                <div style="display:flex; justify-content:space-between; margin-bottom:4px; font-size:14px;"> 
                    <span style="color:#0a2745;">${{name}}</span>
                    <span style="color:${{colorCategoria}}; font-weight:bold;">${{leftDisplay}}/${{stock}}</span>
                </div>
            `;
        }}
    }});

    // Columna derecha flotante: Desglose Declaradas vs Ruteadas
    htmlRight = `
        <div style="margin-top: 5px; padding-top: 5px;"> 
            <div style="display:flex; justify-content:space-between; color: #D2691E; font-weight: 800; font-size: 14px;">
                <span>TOTAL CAR (sched):</span> <span>${{totalCarSchedule}}</span>
            </div>
            <div style="display:flex; justify-content:space-between; color: #FF4500; font-weight: 800; font-size: 14px; margin-bottom: 8px;">
                <span>TOTAL CAR (real):</span> <span>${{totalCarReal}}</span>
            </div>

            <div style="border-top: 1px solid #25282b; padding-top: 4px;"></div>

            <div style="display:flex; justify-content:space-between; color: #0000CD; font-weight: 800; font-size: 14px;">
                <span>TOTAL MLP (decl):</span> <span>${{totalMLPStock}}</span>
            </div>
            <div style="display:flex; justify-content:space-between; color: #0000CD; font-weight: 800; font-size: 14px; margin-bottom: 8px;">
                <span>TOTAL MLP (rute):</span> <span>${{totalMLPReal}}</span>
            </div>

            <div style="border-top: 1px solid #25282b; padding-top: 4px;"></div>

            <div style="display:flex; justify-content:space-between; color: #25282b; font-weight: 800; font-size: 14px;">
                <span>TOTAL RENTAL (decl):</span> <span>${{totalRentalStock}}</span>
            </div>
            <div style="display:flex; justify-content:space-between; color: #25282b; font-weight: 800; font-size: 14px;">
                <span>TOTAL RENTAL (rute):</span> <span>${{totalRentalReal}}</span>
            </div>
        </div>
    `;

    let html = `
    <div style="display:flex; gap:15px; align-items:flex-start;">
        <div style="flex:1; min-width:180px;">${{htmlLeft}}</div>
        <div style="width:190px; border-left:2px solid #25282b; padding-left:12px;">${{htmlRight}}</div>
    </div>
    `;

    let elNoCar = document.getElementById('total-no-car-' + currentTab);
    if (elNoCar) {{
        elNoCar.innerText = totalNoCar; 
    }}

    let elCarReal = document.getElementById('total-car-real-' + currentTab);
    if (elCarReal) {{
        elCarReal.innerText = totalCarReal;
    }}

    let totalRuteadas = totalMLPReal + totalCarReal + totalRentalReal; 
    let elRuteadas = document.getElementById('total-ruteadas-' + currentTab);
    if (elRuteadas) {{
        elRuteadas.innerText = totalRuteadas;
    }}

    let elCarSchedule = document.getElementById('total-car-schedule-' + currentTab);
    if (elCarSchedule) {{
        elCarSchedule.innerText = totalCarSchedule;
    }}

    document.getElementById('fleet-float-body').innerHTML = html;

    // Actualización segura de los cuadritos superiores
    if (document.getElementById("val-mlp-rute-2")) document.getElementById("val-mlp-rute-2").innerText = totalMLPReal;
    if (document.getElementById("val-rental-rute-2")) document.getElementById("val-rental-rute-2").innerText = totalRentalReal;
    if (document.getElementById("val-car-rute-2")) document.getElementById("val-car-rute-2").innerText = totalCarReal;

    if (typeof guardarEstado === 'function') {{ guardarEstado(); }}
}}

aplicarPerfil();
recalc();


// ==============================================================================
//  🚨 PEGA TU FUNCIÓN EXCLUSIVAMENTE EN ESTE ESPACIO VACÍO (FUERA DE LAS OTRAS)
// ==============================================================================
function togglePrioridades() {{
    const panel = document.getElementById('panel-prioridades');
    // Si el top es negativo, lo ponemos en 0 para que baje
    if (panel.style.top === '0px') {{
        panel.style.top = '-600px'; // Se oculta subiendo
    }} else {{
        panel.style.top = '0px';    // Se despliega bajando
    }}
}}








// --- FUNCIÓN DE FILTRADO ---
function actualizarSelects() {{

    const listaPermitidas = [
        "Small Van MLP foráneo",
        "Car 8h",
        "Car - 8h"
    ];

    document.querySelectorAll('.s-type').forEach(select => {{
        let valorActual = select.value;
        select.innerHTML = '<option value="">Seleccionar...</option>';
        
        document.querySelectorAll('#body-' + currentTab + ' tr').forEach(row => {{
            let name = row.querySelector('.edit-name')?.innerText.trim();
            if (!name || name === "IGNORAR") return;
            
            let stock = parseInt(row.querySelector('.f-stock')?.innerText) || 0;
            let left = parseInt(row.querySelector('.f-left')?.innerText) || 0;
            let nameLower = name.toLowerCase();

            let permiteSinStock = listaPermitidas.some(u => nameLower.includes(u));
            
            // Si permite sin stock O aún tiene disponible en patio, la agregamos
            if (permiteSinStock || left > 0 || stock > 0) {{
                let opt = document.createElement('option');
                opt.value = name;
                opt.textContent = name;
                select.appendChild(opt);
            }}
        }});
        select.value = valorActual;
    }});
}}

// Este bloque ahora llama a recalc() en lugar de a actualizarSelects
document.addEventListener('input', (e) => {{
    if (e.target.classList.contains('f-stock') || e.target.classList.contains('u-manual')) {{
        recalc(); 
    }}
}});

// Esto asegura que al cargar la página ya esté filtrado
window.addEventListener('load', () => {{
    actualizarSelects();
    agregarIndicadorSchedule(); // <--- Aquí añadimos la llamada
}});

actualizarDosPorciento();
// ==============================================================================





// ==============================================================================
// NAVEGACIÓN TIPO EXCEL
// ==============================================================================

document.addEventListener("keydown", function(e){{

    const celda = document.activeElement;

    if (!celda || !celda.hasAttribute("contenteditable")) return;

    const fila = celda.closest("tr");
    if (!fila) return;

    const tabla = fila.closest("table");
    if (!tabla) return;

    const filas = Array.from(
        tabla.querySelectorAll("tbody tr")
    );

    const filaIdx = filas.indexOf(fila);

    const celdasFila = Array.from(
        fila.querySelectorAll('[contenteditable="true"]')
    );

    const colIdx = celdasFila.indexOf(celda);

    if(e.key === "ArrowDown"){{
        e.preventDefault();

        const sigFila = filas[filaIdx + 1];

        if(sigFila){{
            const celdas = sigFila.querySelectorAll('[contenteditable="true"]');
            if(celdas[colIdx]) celdas[colIdx].focus();
        }}
    }}

    if(e.key === "ArrowUp"){{
        e.preventDefault();

        const antFila = filas[filaIdx - 1];

        if(antFila){{
            const celdas = antFila.querySelectorAll('[contenteditable="true"]');
            if(celdas[colIdx]) celdas[colIdx].focus();
        }}
    }}

    if(e.key === "ArrowRight"){{
        e.preventDefault();

        if(celdasFila[colIdx + 1]){{
            celdasFila[colIdx + 1].focus();
        }}
    }}

    if(e.key === "ArrowLeft"){{
        e.preventDefault();

        if(celdasFila[colIdx - 1]){{
            celdasFila[colIdx - 1].focus();
        }}
    }}

}});

// ==============================================================================



// =====================================
// SELECCIONAR TODO AL ENTRAR A UNA CELDA
// =====================================

document.addEventListener("focusin", function(e) {{

    const celda = e.target;

    if (!celda.hasAttribute("contenteditable")) return;

    setTimeout(() => {{

        const rango = document.createRange();
        rango.selectNodeContents(celda);

        const seleccion = window.getSelection();
        seleccion.removeAllRanges();
        seleccion.addRange(rango);

    }}, 0);

}});




// ======================================================
// RELOJ Y RUTEOS CON ALERTAS AUTOMÁTICAS
// ======================================================

const ruteos = [
    {{ nombre: "STL1", hora: "01:49" }},
    {{ nombre: "SGD2", hora: "17:00" }},
    {{ nombre: "SMX7", hora: "17:30" }},
    {{ nombre: "SMD2", hora: "17:55" }},
    {{ nombre: "SCV1", hora: "18:35" }},
    {{ nombre: "SMX2 C0", hora: "01:51" }},
    {{ nombre: "SMX5 C0", hora: "22:15" }},
    {{ nombre: "SJA1 C1", hora: "01:53" }}
];

let ultimaAlerta = "";
let intervaloAlarmaSonora = null;
let intervaloTituloPestana = null;
const tituloOriginalPagina = document.title;

// 🔔 SONIDO SUAVE Y ARMÓNICO (Estilo notificación cálida)
function reproducirSonidoAlerta() {{
    try {{
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        const ctx = new AudioCtx();

        // Dos notas suaves y cálidas (Do5 -> Mi5)
        const notas = [
            {{ freq: 523.25, inicio: 0, duracion: 0.35 }},
            {{ freq: 659.25, inicio: 0.16, duracion: 0.45 }}
        ];

        notas.forEach(n => {{
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();

            osc.type = "sine"; // Onda pura, sin estridencia
            osc.frequency.setValueAtTime(n.freq, ctx.currentTime + n.inicio);

            // Volumen suave (0.14) con entrada y salida desvanecida
            gain.gain.setValueAtTime(0.001, ctx.currentTime + n.inicio);
            gain.gain.linearRampToValueAtTime(0.14, ctx.currentTime + n.inicio + 0.04);
            gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + n.inicio + n.duracion);

            osc.connect(gain);
            gain.connect(ctx.destination);

            osc.start(ctx.currentTime + n.inicio);
            osc.stop(ctx.currentTime + n.inicio + n.duracion);
        }});
    }} catch (e) {{}}
}}



// 🚨 Disparador de alertas de alto impacto
function dispararAlertaRuteo(nombreRuteo, horaRuteo) {{
    const modal = document.getElementById("modal-alerta-ruteo");
    const titulo = document.getElementById("alerta-ruteo-titulo");
    const badgeHora = document.getElementById("alerta-ruteo-hora");
    const cuerpo = document.getElementById("alerta-ruteo-cuerpo");

    if (!modal || !cuerpo) return;

    titulo.innerText = nombreRuteo;
    badgeHora.innerText = horaRuteo + " hrs";

    // 1. REGLA GLOBAL (Todos los ruteos)
    let alertasHtml = `
        <div style="background: #172554; border: 1.5px solid #38bdf8; border-left: 5px solid #38bdf8; padding: 9px 10px; border-radius: 6px; box-shadow: 0 2px 6px rgba(0,0,0,0.4);">
            🌧️ <b style="color: #7dd3fc;">FILE DE LLUVIAS:</b><br>Recuerda revisar el file de lluvias para reducción de <b style="color: #FFE600;">ORH</b>.
        </div>
    `;

    // 2. REGLA ESPECÍFICA: SMX2 C0
    if (nombreRuteo.toUpperCase() === "SMX2 C0") {{
        alertasHtml += `
            <div style="background: #422006; border: 1.5px solid #facc15; border-left: 5px solid #facc15; padding: 9px 10px; border-radius: 6px; box-shadow: 0 2px 6px rgba(0,0,0,0.4);">
                🚐 <b style="color: #fde047;">REGLA SMALL VAN (SMX2 C0):</b><br>• Las <b>Small Van NO llevan nodos</b> si en el plan hay MLP o Rentals.<br>• Si <b>solo</b> hay Small Van, entonces <b>SÍ llevan</b>.
            </div>
        `;
    }}

    // 3. REGLA ESPECÍFICA: SJA1 C1
    if (nombreRuteo.toUpperCase() === "SJA1 C1") {{
        alertasHtml += `
            <div style="background: #450a0a; border: 1.5px solid #f87171; border-left: 5px solid #ff2a2a; padding: 9px 10px; border-radius: 6px; box-shadow: 0 2px 6px rgba(0,0,0,0.4);">
                ⚠️ <b style="color: #fca5a5;">REGLA CENTRO (SJA1 C1):</b><br>
                • <b>MLP en Centro</b> NO llevan nodos.<br>
                • <b>Rentals</b> híbridas y <b>DC</b> dedicadas.<br>
                • Hay <b>restricción vehicular en Centro</b> y deja IDs fuera.
            </div>
        `;
    }}

    cuerpo.innerHTML = alertasHtml;
    modal.style.display = "flex";

    if (intervaloAlarmaSonora) clearInterval(intervaloAlarmaSonora);
    if (intervaloTituloPestana) clearInterval(intervaloTituloPestana);

    reproducirSonidoAlerta();
    intervaloAlarmaSonora = setInterval(() => {{
        reproducirSonidoAlerta();
    }}, 3500);

    let toggleTitulo = false;
    intervaloTituloPestana = setInterval(() => {{
        document.title = toggleTitulo ? `🚨 ¡RUTEO ${{nombreRuteo}}!` : `⚠️ REVISAR REGLAS (${{horaRuteo}})`;
        toggleTitulo = !toggleTitulo;
    }}, 800);
}}

function cerrarAlertaRuteo() {{
    const modal = document.getElementById("modal-alerta-ruteo");
    if (modal) modal.style.display = "none";

    if (intervaloAlarmaSonora) {{
        clearInterval(intervaloAlarmaSonora);
        intervaloAlarmaSonora = null;
    }}
    if (intervaloTituloPestana) {{
        clearInterval(intervaloTituloPestana);
        intervaloTituloPestana = null;
    }}
    document.title = tituloOriginalPagina;
}}

function actualizarRelojRuteos() {{
    const ahora = new Date();
    document.getElementById("hora-actual").innerText = ahora.toLocaleTimeString();

    const hh = String(ahora.getHours()).padStart(2, "0");
    const mm = String(ahora.getMinutes()).padStart(2, "0");
    const horaActualStr = `${{hh}}:${{mm}}`;

    // 🔍 VERIFICAR SI INICIA UN RUTEO EN ESTE MINUTO EXACTO
    for (let tarea of ruteos) {{
        const claveAlerta = `${{tarea.nombre}}_${{tarea.hora}}`;
        if (tarea.hora === horaActualStr && ultimaAlerta !== claveAlerta) {{
            ultimaAlerta = claveAlerta;
            dispararAlertaRuteo(tarea.nombre, tarea.hora);
        }}
    }}

    // CÁLCULO DEL SIGUIENTE RUTEO Y CUENTA REGRESIVA
    let siguiente = null;
    for (let tarea of ruteos) {{
        let partes = tarea.hora.split(":");
        let fechaTarea = new Date();
        fechaTarea.setHours(parseInt(partes[0]), parseInt(partes[1]), 0, 0);
        if (fechaTarea > ahora) {{
            siguiente = {{ tarea, fechaTarea }};
            break;
        }}
    }}

    const elProximo = document.getElementById("proximo-ruteo");
    const elCuenta = document.getElementById("cuenta-regresiva");
    const elHora = document.getElementById("hora-ruteo");

    if (!siguiente) {{
        elProximo.innerText = "Fin del turno";
        if (elHora) elHora.innerText = "--";
        elCuenta.innerText = "--:--";
    }} else {{
        elProximo.innerText = siguiente.tarea.nombre;
        
        if (elHora) {{
            elHora.innerText = "A LAS " + siguiente.tarea.hora;
        }}
        
        let diff = siguiente.fechaTarea - ahora;
        let mins = Math.floor(diff / 60000);
        let secs = Math.floor((diff % 60000) / 1000);
        
        elCuenta.innerText = String(mins).padStart(2, "0") + ":" + String(secs).padStart(2, "0");
        elCuenta.style.color = mins < 5 ? "#FF0000" : "#7CFFB2";
    }}
}}

setInterval(actualizarRelojRuteos, 1000);
actualizarRelojRuteos();



// ==============================================================================
// FUNCIÓN MOVER VERTICAL CON SOLTADO AUTOMÁTICO (POINTER CAPTURE)
// ==============================================================================
function iniciarArrastreFlotante(e) {{
  const el = document.getElementById("fleet-sticky");
  const handle = document.getElementById("handle-moverse-flotante");
  if (!el || !handle) return;

  // Previene selección accidental de texto
  e.preventDefault();
  e.stopPropagation();

  // 🔒 Amarra el puntero del ratón a la barra para no perder el evento mouseup/pointerup
  if (e.pointerId !== undefined) {{
    try {{
      handle.setPointerCapture(e.pointerId);
    }} catch(err) {{}}
  }}

  const startY = e.clientY;
  const rect = el.getBoundingClientRect();
  const startTop = rect.top;

  handle.style.cursor = "grabbing";

  function enMovimiento(evt) {{
    const dy = evt.clientY - startY;
    let newTop = startTop + dy;

    // Respeta los límites de la pantalla
    const minTop = 10;
    const maxTop = window.innerHeight - el.offsetHeight - 10;
    newTop = Math.max(minTop, Math.min(maxTop, newTop));

    el.style.setProperty("top", newTop + "px", "important");
  }}

  function alSoltar(evt) {{
    handle.style.cursor = "grab";
    
    // 🔓 Libera la captura del puntero
    if (evt && evt.pointerId !== undefined) {{
      try {{
        handle.releasePointerCapture(evt.pointerId);
      }} catch(err) {{}}
    }}

    // Remueve eventos al soltar el clic
    window.removeEventListener("pointermove", enMovimiento, true);
    window.removeEventListener("pointerup", alSoltar, true);
    window.removeEventListener("pointercancel", alSoltar, true);
  }}

  // Escucha los Pointer Events globales
  window.addEventListener("pointermove", enMovimiento, true);
  window.addEventListener("pointerup", alSoltar, true);
  window.addEventListener("pointercancel", alSoltar, true);
}}


    
</script>
</body>
</html>
"""

html(app_html, height=1200, scrolling=True)








import streamlit as st
import streamlit.components.v1 as components

# 🟢 CONSOLA RESTADOR INFERIOR (SIN EL MAPA DUPLICADO ABAJO)
html_limpio = """
<style>
    body { background-color: #25282b; font-family: 'Segoe UI', Tahoma, sans-serif; margin: 0; }
    .main-box { background: #25282b; padding: 10px; display: flex; flex-direction: column; align-items: center; }
    
    .unified-console {
        background: #25282b; border-radius: 15px; padding: 15px; 
        margin-bottom: 150px; border: 1px solid #25282b; text-align: center; width: 100%; max-width: 500px;
    }
    .display-screen {
        background: #25282b; border-radius: 10px; padding: 10px; margin-bottom: 15px; border: 2px solid #25282b;
    }
    .btn-3d {
        background: linear-gradient(145deg, #1e90ff, #1c82e6);
        color: white; border: none; padding: 12px 25px; border-radius: 10px;
        font-weight: bold; cursor: pointer; box-shadow: 0 5px #0a56a3; transition: 0.1s;
    }
    .btn-3d:active { box-shadow: 0 2px #0a56a3; transform: translateY(3px); }
</style>

<div class="main-box">
    <div class="unified-console"> 
        <div class="display-screen">
            <div style="color: #ffffff; font-size: 10px; margin-bottom: 5px;">HORA / RESTADOR / CONVERTIDOR</div>
            <div id="horaReal" style="font-size: 38px; color: #FF00FF; font-family: sans-serif; font-weight: bold;">--:--</div>
        </div>
        <div style="display: flex; justify-content: center; align-items: center; gap: 15px;">
            <div>
                <span style="color: #add8e6; font-size: 11px; display: block;">MINUTOS</span>
                <input type="number" id="minInput" value="10" 
                    style="background: #222; color: #FFE4E1; border: none; padding: 8px; border-radius: 5px; width: 70px; text-align: center; font-size: 20px; font-weight: bold;">
            </div>
            <button class="btn-3d" onclick="ejecutarTodo()">CALCULAR</button>
        </div>
    </div>
</div>

<script>
    function ejecutarTodo() {
        const mins = document.getElementById('minInput').value || 0;
        const ahora = new Date();
        const nuevaFecha = new Date(ahora.getTime() - (mins * 60000));
        const h = String(nuevaFecha.getHours()).padStart(2, '0');
        const m = String(nuevaFecha.getMinutes()).padStart(2, '0');
        document.getElementById('horaReal').innerText = h + ":" + m;
    }
    ejecutarTodo();
</script>
"""

st.markdown("---")
html(html_limpio, height=280, scrolling=False)
