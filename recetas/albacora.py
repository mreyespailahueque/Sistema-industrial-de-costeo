def definir_campos():

    return {

        "proceso": {
            "type": "select",
            "label": "Tipo Proceso",
            "options": [
                "Solo HGT",
                "HGT + Loins",
                "HGT + Steak",
                "HGT + Loins + Steak"
            ]
        },

        "modificar_rendimiento": {
            "type": "bool",
            "label": "Modificar rendimientos"
        },

        "rend_hgt": {
            "type": "number",
            "label": "Rendimiento HGT (%)",
            "default": 0.0
        },

        "rend_loins": {
            "type": "number",
            "label": "Rendimiento Loins (%)",
            "default": 0.0
        },

        "rend_steak": {
            "type": "number",
            "label": "Rendimiento Steak (%)",
            "default": 0.0
        },

        "mp": {
            "type": "number",
            "label": "Kg Materia Prima",
            "default": 10000.0
        },

        "personas_apoyo": {
            "type": "number",
            "label": "Personas Apoyo",
            "default": 4.0
        },

        "personas_empaque": {
            "type": "number",
            "label": "Personas Empaque",
            "default": 3.0
        },

        "personas_aseo": {
            "type": "number",
            "label": "Personas Aseo",
            "default": 1.0
        },

        "horas_extra": {
            "type": "number",
            "label": "Horas Extra",
            "default": 0.0
        },

        "dias_productivos": {
            "type": "number",
            "label": "Días Productivos",
            "default": 1.0
        },

        "valor_uf": {
            "type": "number",
            "label": "Valor UF",
            "default": 37000.0
        }
    }


def calcular(p):

    mp = p["mp"]
    proceso = p["proceso"]

    # ==========================
    # RENDIMIENTOS ESTÁNDAR
    # ==========================

    rend_estandar = {
        "Solo HGT": (0.98, 0, 0),
        "HGT + Loins": (0.75, 0.22, 0),
        "HGT + Steak": (0.88, 0, 0.07),
        "HGT + Loins + Steak": (0.65, 0.15, 0.15)
    }

    if p["modificar_rendimiento"]:
        r_hgt = p["rend_hgt"] / 100
        r_loins = p["rend_loins"] / 100
        r_steak = p["rend_steak"] / 100
    else:
        r_hgt, r_loins, r_steak = rend_estandar[proceso]

    # ==========================
    # PRODUCCIÓN
    # ==========================

    hgt = mp * r_hgt
    loins = mp * r_loins
    steak = mp * r_steak

    pt_total = hgt + loins + steak

    # 🔒 Evitar división por cero
    if pt_total == 0:
        return {
            "Error": "PT Total es 0. Revise rendimientos."
        }

    # ==========================
    # FILETEROS
    # ==========================

    costo_fileteros = (loins + steak) * 100

    # ==========================
    # APOYO
    # ==========================

    valor_apoyo = (pt_total * 1.5) + 20000
    if valor_apoyo < 25000:
        valor_apoyo = 25000

    costo_apoyo = p["personas_apoyo"] * valor_apoyo

    # ==========================
    # EMPAQUE
    # ==========================

    valor_empaque = (pt_total * 0.9) + 20000
    if valor_empaque < 25000:
        valor_empaque = 25000

    costo_empaque = p["personas_empaque"] * valor_empaque

    # ==========================
    # ASEO
    # ==========================

    costo_aseo = p["personas_aseo"] * 25000

    # ==========================
    # HORAS EXTRA
    # ==========================

    costo_hextra = p["horas_extra"] * 4667

    total_rrhh = (
        costo_fileteros
        + costo_apoyo
        + costo_empaque
        + costo_aseo
        + costo_hextra
    ) * 1.2

    # ==========================
    # PLANTA
    # ==========================

    MANTENCION = 64.94
    ENERGIA = 49.57
    AGUA = 4.99

    total_planta = (MANTENCION + ENERGIA + AGUA) * pt_total

    # ==========================
    # CALIDAD
    # ==========================

    calidad = p["dias_productivos"] * (
        (2.65 * p["valor_uf"])
        + (0.39 * p["valor_uf"])
        + 114807
        + 9193
    )

    # ==========================
    # INSUMOS
    # ==========================

    insumos_hgt = (hgt / 2837) * 31000 + (hgt / 3547) * 29232

    insumos_loins = (
        (loins / 22) * 629
        + (loins / 22) * 677
        + (loins / 2.5) * 183
    )

    insumos_steak = (
        (steak / 4.5) * 500
        + (steak / 0.2) * 38
    )

    total_insumos = insumos_hgt + insumos_loins + insumos_steak

    # ==========================
    # VALORES UNITARIOS
    # ==========================

    rrhh_unit = total_rrhh / pt_total
    planta_unit = total_planta / pt_total
    calidad_unit = calidad / pt_total
    insumos_unit = total_insumos / pt_total

    maquila = rrhh_unit + planta_unit + calidad_unit 

    return {
        "PT Total": pt_total,
        "HGT": hgt,
        "Loins": loins,
        "Steak": steak,
        "RRHH $/PT": rrhh_unit,
        "Planta $/PT": planta_unit,
        "Calidad $/PT": calidad_unit,
        "Insumos $/PT": insumos_unit,
        "MAQUILA $/PT": maquila
    }