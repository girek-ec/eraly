# apps/animals/constants.py
# -*- coding: utf-8 -*-

# Grupos de opciones (válidos para ChoiceField con optgroups)
GENETICA_GROUPED = [
    ("Razas tradicionales / base", [
        ("CRIOLLO_ANDINO", "Criollo Andino"),
        ("CRIOLLO_COSTENO", "Criollo Costeño (Manabí)"),
        ("CRIOLLO_AMAZONICO", "Criollo Amazónico"),
        ("CRIOLLO_MONTUBIO", "Criollo Montubio"),
        ("LARGE_WHITE", "Large White (Yorkshire)"),
        ("LANDRACE", "Landrace"),
        ("DUROC", "Duroc"),
        ("PIETRAIN", "Pietrain"),
        ("HAMPSHIRE", "Hampshire"),
        ("BERKSHIRE", "Berkshire"),
        ("CHESTER_WHITE", "Chester White"),
        ("SPOTTED", "Spotted"),
    ]),
    ("Líneas maternas comerciales", [
        ("PIC_CAMBOROUGH", "PIC Camborough"),
        ("TN_TN70", "Topigs Norsvin TN70"),
        ("HYPOR_LIBRA", "Hypor Libra"),
        ("CHOICE_NAIMA", "Choice Genetics Naïma"),
        ("DANBRED_LY", "DanBred (Landrace × Yorkshire)"),
        ("NORSVIN_LANDRACE", "Norsvin Landrace"),
        ("GENESUS_MATERNAL", "Genesus Maternal"),
    ]),
    ("Líneas terminales (machos / semen)", [
        ("PIC_337", "PIC 337"),
        ("PIC_408", "PIC 408"),
        ("PIC_410", "PIC 410"),
        ("TN_TEMPO", "Topigs Norsvin Tempo"),
        ("HYPOR_MAXTER", "Hypor Maxter"),
        ("HYPOR_MAGNUS", "Hypor Magnus"),
        ("DANBRED_DUROC", "DanBred Duroc"),
        ("CHOICE_TERMINAL", "Choice Genetics (terminal)"),
        ("GENESUS_DUROC", "Genesus Duroc"),
        ("PIETRAIN_TERMINAL", "Pietrain (terminal)"),
        ("DUROC_TERMINAL", "Duroc (terminal)"),
    ]),
    ("Cruzamientos habituales", [
        ("LWxLR", "LW × LR (maternas)"),
        ("LRxLW", "LR × LW (maternas)"),
        ("F1xDUROC", "F1 Materna × Duroc"),
        ("F1xPIETRAIN", "F1 Materna × Pietrain"),
    ]),
    ("Otros", [
        ("OTRO", "OTRO"),
        ("DESCONOCIDO", "Desconocido"),
    ]),
]

# Valor por defecto cuando el usuario no elige
DEFAULT_GENETICA = "OTRO"

# (Opcional) Versión aplanada por si luego la quieres como choices en el MODELO.
GENETICA_CHOICES = tuple(
    (value, label)
    for _group, group_opts in GENETICA_GROUPED
    for (value, label) in group_opts
)

__all__ = ["GENETICA_GROUPED", "DEFAULT_GENETICA", "GENETICA_CHOICES"]



# Tipos de origen (ajústalos a tu operación)
TIPO_ORIGEN_CHOICES = [
    ("NAC", "Nacida en la granja"),
    ("COMPRA", "Compra"),
    ("TRANSF", "Transferencia"),
    ("OTRO", "Otro"),
]