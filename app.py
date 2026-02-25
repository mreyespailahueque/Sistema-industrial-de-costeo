import streamlit as st
from recetas import jibia, bacalao, albacora
from io import BytesIO
from datetime import datetime

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib import pagesizes


# =====================================================
# CONFIGURACIÓN
# =====================================================

st.set_page_config(page_title="Sistema Industrial de Costeo", layout="wide")
st.title("Sistema Industrial de Costeo")

RECETAS = {
    "Jibia": jibia,
    "Bacalao": bacalao,
    "Albacora": albacora
}

# =====================================================
# SELECTOR ESPECIE
# =====================================================

especie = st.selectbox(
    "Seleccionar especie",
    ["-- Seleccione --"] + list(RECETAS.keys())
)

if especie == "-- Seleccione --":
    st.info("Seleccione una especie para comenzar la simulación.")
    st.stop()

# =====================================================
# CARGAR RECETA
# =====================================================

receta = RECETAS[especie]

st.divider()
st.subheader(f"Simulación {especie}")

campos = receta.definir_campos()
parametros = {}

# =====================================================
# GENERAR CAMPOS DINÁMICOS
# =====================================================

for key, config in campos.items():

    if config["type"] == "select":
        parametros[key] = st.selectbox(
            config["label"],
            config["options"],
            key=f"{especie}_{key}"
        )

    elif config["type"] == "number":
        parametros[key] = st.number_input(
            config["label"],
            value=config.get("default", 0.0),
            key=f"{especie}_{key}"
        )

    elif config["type"] == "bool":
        parametros[key] = st.toggle(
            config["label"],
            key=f"{especie}_{key}"
        )

# =====================================================
# BOTÓN CALCULAR
# =====================================================

if st.button("Calcular", key=f"btn_{especie}"):

    resultado = receta.calcular(parametros)

    st.subheader("Resultado")

    for k, v in resultado.items():
        if isinstance(v, float):
            st.write(f"**{k}**: {v:,.2f}")
        else:
            st.write(f"**{k}**: {v}")

    # =================================================
    # GENERAR PDF
    # =================================================

    def generar_pdf(param, result):

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=pagesizes.A4)
        elements = []

        styles = getSampleStyleSheet()

        # LOGO (si existe)
        try:
            logo = Image("logo_empresa.png", width=2*inch, height=1*inch)
            elements.append(logo)
        except:
            pass

        elements.append(Spacer(1, 0.3 * inch))
        elements.append(Paragraph("INFORME SIMULACIÓN COSTEO", styles["Heading1"]))
        elements.append(Spacer(1, 0.2 * inch))

        fecha = datetime.now().strftime("%d-%m-%Y %H:%M")
        elements.append(Paragraph(f"Fecha: {fecha}", styles["Normal"]))
        elements.append(Paragraph(f"Especie: {especie}", styles["Normal"]))
        elements.append(Spacer(1, 0.4 * inch))

        # Parámetros
        tabla_param = [[k, str(v)] for k, v in param.items()]
        t1 = Table(tabla_param, colWidths=[220, 200])
        t1.setStyle(TableStyle([
            ("GRID", (0,0), (-1,-1), 0.5, colors.grey)
        ]))

        elements.append(Paragraph("PARÁMETROS UTILIZADOS", styles["Heading2"]))
        elements.append(Spacer(1, 0.2 * inch))
        elements.append(t1)
        elements.append(Spacer(1, 0.5 * inch))

        # Resultados
        tabla_res = [[k, f"{v:,.2f}" if isinstance(v, float) else str(v)]
                     for k, v in result.items()]

        t2 = Table(tabla_res, colWidths=[220, 200])
        t2.setStyle(TableStyle([
            ("BACKGROUND", (0,-1), (-1,-1), colors.lightgrey),
            ("GRID", (0,0), (-1,-1), 0.5, colors.grey)
        ]))

        elements.append(Paragraph("RESULTADOS", styles["Heading2"]))
        elements.append(Spacer(1, 0.2 * inch))
        elements.append(t2)

        doc.build(elements)
        buffer.seek(0)

        return buffer

    pdf_file = generar_pdf(parametros, resultado)

    st.download_button(
        label="Descargar Informe PDF",
        data=pdf_file,
        file_name=f"informe_{especie.lower()}.pdf",
        mime="application/pdf"
    )