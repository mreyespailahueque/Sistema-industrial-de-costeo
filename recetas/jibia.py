# recetas/jibia.py

RENDIMIENTOS_TIPO = {
    "S/VISCERAS S/NUCAS": 0.81,
    "C/VISCERAS S/NUCAS": 0.66,
    "C/VISCERAS C/NUCAS": 0.69
}

# =====================================================
# DEFINICIÓN DE CAMPOS (INTERFAZ DINÁMICA)
# =====================================================

def definir_campos():

    return {
        "tipo": {
            "label": "Tipo Jibia",
            "type": "select",
            "options": list(RENDIMIENTOS_TIPO.keys())
        },
        "mmpp_kg": {
            "label": "Kg Materia Prima",
            "type": "number",
            "default": 10000.0
        },
        "personas_apoyo": {
            "label": "Personas Apoyo",
            "type": "number",
            "default": 5
        },
        "personas_empaque": {
            "label": "Personas Empaque",
            "type": "number",
            "default": 4
        },
        "personas_aseo": {
            "label": "Personas Aseo",
            "type": "number",
            "default": 1
        },
        "horas_extra": {
            "label": "Horas Extra",
            "type": "number",
            "default": 0.0
        },
        "dias_productivos": {
            "label": "Días Productivos",
            "type": "number",
            "default": 1.0
        },
        "valor_uf": {
            "label": "Valor UF",
            "type": "number",
            "default": 37000.0
        },
        "festivo": {
            "label": "¿Día Festivo?",
            "type": "bool"
        }
    }

# =====================================================
# CÁLCULO DE LA RECETA
# =====================================================

def calcular(param):

    rendimiento = RENDIMIENTOS_TIPO[param["tipo"]]
    pt = param["mmpp_kg"] * rendimiento

    # Fileteros
    fileteros = (
        (pt * 0.57 * 45) +
        (pt * 0.15 * 20) +
        (pt * 0.2746 * 55)
    )

    base = ((pt * 0.45) + 20000)
    if base < 25000:
        base = 25000

    apoyo = param["personas_apoyo"] * base
    empaque = param["personas_empaque"] * base
    aseo = param["personas_aseo"] * 25000

    valor_hora = 3889
    horas_extra = param["horas_extra"] * valor_hora

    compensado = 0
    horas_festivo = 0

    total_personas = (
        param["personas_apoyo"]
        + param["personas_empaque"]
        + param["personas_aseo"]
    )

    if param["festivo"]:
        compensado = total_personas * 20000
        horas_festivo = (total_personas * 8) * valor_hora

    rrhh = (
        fileteros + apoyo + empaque + aseo
        + horas_extra + compensado + horas_festivo
    ) * 1.2

    rrhh_por_pt = rrhh / pt

    planta_por_pt = 64.94 + 49.57 + 4.99 + 39.76

    sacos = (pt / 20) * 199

    laminas = (
        ((pt / 10) * 0.5986 * 72) +
        ((pt / 10) * 0.1294 * 93) +
        ((pt / 10) * 0.1513 * 92) +
        ((pt / 10) * 0.1207 * 87)
    )

    insumos_por_pt = (sacos + laminas) / pt

    calidad = (
        (2.65 * param["valor_uf"] * param["dias_productivos"]) +
        (0.39 * param["valor_uf"] * param["dias_productivos"]) +
        (114807 * param["dias_productivos"]) +
        (9193 * param["dias_productivos"])
    )

    calidad_por_pt = calidad / pt

    maquila = rrhh_por_pt + planta_por_pt  + calidad_por_pt

    return {
        "PT": pt,
        "RRHH por PT": rrhh_por_pt,
        "Planta por PT": planta_por_pt,
        "Insumos por PT": insumos_por_pt,
        "Calidad por PT": calidad_por_pt,
        "Maquila Final": maquila
    }