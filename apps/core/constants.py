# CORE

# Engorde (AIAO)
FASE_ENGORDE_CHOICES = [
    ("REC", "Recepción / Adaptación"),
    ("NURSERY", "Precebo / Nursery"),
    ("TRAN", "Transición"),
    ("GROWER", "Levante / Grower"),
    ("FINISHER", "Ceba / Terminación"),
    ("PRE", "Pre-embarque"),
    ("SALE", "Salida / Venta"),
]

# Reproducción
FASE_REPRO_CHOICES = [
    ("GDU", "Desarrollo de Reemplazos (GDU)"),
    ("SERVICE", "Servicio / IA / Cubrición"),
    ("GEST", "Gestación"),
    ("FARR", "Maternidad / Lactancia"),
    ("WEAN", "Destete"),
]

# Soporte sanitario/operativo
FASE_SOPORTE_CHOICES = [
    ("QUAR", "Cuarentena / Aclimatación"),
    ("HOSP", "Hospital / Aislamiento"),
]

# Combo completo (si unificas en un solo modelo Grupo)
FASE_GRUPO_CHOICES = (
    FASE_ENGORDE_CHOICES + FASE_REPRO_CHOICES + FASE_SOPORTE_CHOICES
)

# Objetivos referenciales (útiles para hints/validaciones)
OBJETIVOS_FASE = {
    "NURSERY":  {"dias": 30-45, "peso_ini": 8,  "peso_fin": 23,  "fcr_obj": 1.5-1.7},
    "TRAN":     {"dias": 14-21, "peso_ini": 23, "peso_fin": 38,  "fcr_obj": 1.8-2.0},
    "GROWER":   {"dias": 30-40, "peso_ini": 35, "peso_fin": 65,  "fcr_obj": 2.0-2.3},
    "FINISHER": {"dias": 45-60, "peso_ini": 65, "peso_fin": 115, "fcr_obj": 2.6-2.9},
    "PRE":      {"dias": 2-5},
    "REC":      {"dias": 3-5},
    "GDU":      {"edad_obj_meses": 6-7},
    "GEST":     {"dias": 115},
    "FARR":     {"dias": 21-28},
}
# Transiciones sugeridas (útil para wizards de cambio de fase)
NEXT_FASE = {
    "REC": "NURSERY",
    "NURSERY": "TRAN",     # o "GROWER" si no usas TRANSICIÓN
    "TRAN": "GROWER",
    "GROWER": "FINISHER",
    "FINISHER": "PRE",
    "PRE": "SALE",
    "GDU": "SERVICE",
    "SERVICE": "GEST",
    "GEST": "FARR",
    "FARR": "WEAN",
    "WEAN": "NURSERY",
}
