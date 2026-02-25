def definir_campos():

    return {

        "kg_materia_prima": {
            "label": "Kg Materia Prima",
            "type": "number",
            "default": 10000.0
        },

        "personas_apoyo": {
            "label": "Personas Apoyo",
            "type": "number",
            "default": 4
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
        }

    }


def calcular(p):

    MP = p["kg_materia_prima"]

    # =============================
    # RENDIMIENTOS
    # =============================

    HGT = MP * 0.68
    CC = MP * 0.29
    PT_filetero = MP * 0.97

    # =============================
    # RRHH
    # =============================

    valor_filetero = 50
    costo_fileteros = PT_filetero * valor_filetero

    valor_apoyo_unit = (PT_filetero * 0.45) + 20000
    if valor_apoyo_unit < 25000:
        valor_apoyo_unit = 25000

    costo_apoyo = p["personas_apoyo"] * valor_apoyo_unit
    costo_empaque = p["personas_empaque"] * valor_apoyo_unit
    costo_aseo = p["personas_aseo"] * 25000
    costo_horas_extra = p["horas_extra"] * 3889

    total_rrhh = (
        costo_fileteros +
        costo_apoyo +
        costo_empaque +
        costo_aseo +
        costo_horas_extra
    )

    total_rrhh *= 1.2

    rrhh_unit_hgt = total_rrhh / HGT

    # =============================
    # PLANTA
    # =============================

    planta_unit_base = 64.94 + 49.57 + 4.99 
    planta_total = planta_unit_base * HGT
    planta_unit_hgt = planta_total / HGT

    # =============================
    # CALIDAD
    # =============================

    calidad_uf = (2.65 + 0.39) * p["valor_uf"] * p["dias_productivos"]
    calidad_total = calidad_uf + 114807 + 9193
    calidad_unit_hgt = calidad_total / HGT

    # =============================
    # INSUMOS (FIJOS)
    # =============================

    insumo_hgt_unit = 109.17
    insumo_cc_unit = 69.16

    # =============================
    # MAQUILA BASE HGT
    # =============================

    maquila_hgt = (
        rrhh_unit_hgt +
        planta_unit_hgt +
        calidad_unit_hgt 
    )

    return {
        "HGT (kg)": HGT,
        "Cabeza y Cola (kg)": CC,
        "RRHH Total": total_rrhh,
        "RRHH por HGT": rrhh_unit_hgt,
        "Planta por HGT": planta_unit_hgt,
        "Calidad por HGT": calidad_unit_hgt,
        "Insumo HGT Unit": insumo_hgt_unit,
        "Insumo CC Unit": insumo_cc_unit,
        "MAQUILA HGT": maquila_hgt
    }