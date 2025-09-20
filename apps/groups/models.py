# apps/groups/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.urls import reverse


# -----------------------------
# Fases y Tipos de grupo
# -----------------------------
try:
    # Si tu core define estas fases, úsalo:
    from apps.core import FASE_GRUPO_CHOICES as CORE_FASES
except Exception:
    CORE_FASES = [
        ("REC", "Recepción / Adaptación"),
        ("NURSERY", "Precebo / Nursery"),
        ("TRAN", "Transición"),
        ("GROWER", "Levante / Grower"),
        ("FINISHER", "Ceba / Terminación"),
        ("PRE", "Pre-embarque"),
        ("SALE", "Salida / Venta"),
        ("GDU", "Desarrollo de Reemplazos (GDU)"),
        ("SERVICE", "Servicio / IA / Cubrición"),
        ("GEST", "Gestación"),
        ("FARR", "Maternidad / Lactancia"),
        ("WEAN", "Destete"),
        ("QUAR", "Cuarentena / Aclimatación"),
        ("HOSP", "Hospital / Aislamiento"),
    ]

LEGACY_FASE_CHOICES = [
    ("recria", "Recría (LEGACY)"),
    ("engorde", "Engorde (LEGACY)"),
    ("reproductoras", "Reproductoras (LEGACY)"),
]

FASE_CHOICES = tuple(list(CORE_FASES) + LEGACY_FASE_CHOICES)

TIPO_GRUPO = [
    ("HEMBRAS", "Hembras"),
    ("MACHOS", "Machos"),
    ("INDIVIDUOS", "Individuos"),
]


class Grupo(models.Model):
    """
    Entidad de agrupación de animales homogéneos por clase (NO mezclar).
    """
    codigo = models.CharField(max_length=20, unique=True)
    tipo = models.CharField(max_length=12, choices=TIPO_GRUPO, default="HEMBRAS")
    fase = models.CharField(max_length=16, choices=FASE_CHOICES, default="REC")

    # Ventana temporal del grupo
    fecha_inicio = models.DateField()
    fecha_fin    = models.DateField(null=True, blank=True)

    # Conteos macro
    animales_iniciales = models.IntegerField(default=0)
    animales_actuales  = models.IntegerField(default=0)

    # Pesos promedio
    peso_inicial_prom = models.FloatField(null=True, blank=True)
    peso_actual_prom  = models.FloatField(null=True, blank=True)

    # Acumulados
    alimento_kg     = models.FloatField(default=0.0)
    costo_alimento  = models.FloatField(default=0.0)
    costo_otros     = models.FloatField(default=0.0)

    # Ubicación
    nave   = models.CharField(max_length=40, blank=True, null=True)
    corral = models.CharField(max_length=40, blank=True, null=True)

    # Objetivos
    peso_objetivo   = models.FloatField(blank=True, null=True)
    dias_objetivo   = models.PositiveIntegerField(blank=True, null=True)
    adg_objetivo    = models.FloatField(blank=True, null=True)
    fcr_objetivo    = models.FloatField(blank=True, null=True)

    # Ración actual
    racion_actual    = models.CharField(max_length=60, blank=True, null=True)
    kg_cab_objetivo  = models.FloatField(blank=True, null=True)
    proveedor_racion = models.CharField(max_length=80, blank=True, null=True)
    almacen          = models.CharField(max_length=80, blank=True, null=True)

    # Alertas
    umbral_mort_sem       = models.FloatField(blank=True, null=True, help_text="% mort/sem")
    umbral_caida_consumo  = models.FloatField(blank=True, null=True, help_text="% caída consumo vs semana previa")
    temp_min_alerta       = models.FloatField(blank=True, null=True)
    temp_max_alerta       = models.FloatField(blank=True, null=True)

    # Relaciones por clase (NO mezclar clases)
    hembras    = models.ManyToManyField("animals.Hembra", blank=True, related_name="grupos_h")
    machos     = models.ManyToManyField("animals.Macho", blank=True, related_name="grupos_m")
    individuos = models.ManyToManyField("animals.Individuo", blank=True, related_name="grupos_i")

    def __str__(self):
        return f"{self.codigo} · {self.get_tipo_display()}"

    def get_absolute_url(self):
        return reverse("groups:detail", args=[self.pk])


# -------------- Eventos de grupo (opcionales, existentes) --------------

class Weighing(models.Model):
    lote = models.ForeignKey("groups.Grupo", on_delete=models.CASCADE, related_name="pesadas")
    fecha = models.DateField(default=timezone.localdate)
    muestra_n = models.PositiveIntegerField(default=0)
    peso_promedio = models.FloatField()
    desvio = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["lote", "fecha"])]

    def __str__(self):
        return f"{self.lote} · {self.fecha} · {self.peso_promedio:.1f} kg"


class MortalityEvent(models.Model):
    CAUSA = [("ENF", "Enfermedad"), ("ACC", "Accidente"), ("OTR", "Otros")]
    lote = models.ForeignKey("groups.Grupo", on_delete=models.CASCADE, related_name="bajas")
    fecha = models.DateField(default=timezone.localdate)
    cantidad = models.PositiveIntegerField()
    causa = models.CharField(max_length=3, choices=CAUSA)
    peso_aprox = models.FloatField(null=True, blank=True)
    observacion = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["lote", "fecha"])]

    def __str__(self):
        return f"{self.lote} · {self.fecha} · {self.cantidad} ({self.get_causa_display()})"


class Treatment(models.Model):
    TIPO = [("TRAT", "Tratamiento"), ("VAC", "Vacunación")]
    lote = models.ForeignKey("groups.Grupo", on_delete=models.CASCADE, related_name="tratamientos")
    fecha = models.DateField(default=timezone.localdate)
    tipo = models.CharField(max_length=4, choices=TIPO, default="TRAT")
    producto = models.CharField(max_length=80)
    dosis = models.CharField(max_length=60, blank=True)
    via = models.CharField(max_length=40, blank=True)
    n_animales = models.PositiveIntegerField(default=0)
    motivo = models.CharField(max_length=120, blank=True)

    class Meta:
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["lote", "fecha"])]

    def __str__(self):
        return f"{self.lote} · {self.fecha} · {self.get_tipo_display()} · {self.producto}"


class EnvironmentLog(models.Model):
    lote = models.ForeignKey("groups.Grupo", on_delete=models.CASCADE, related_name="ambiente")
    fecha = models.DateField(default=timezone.localdate)
    temp_min = models.FloatField(null=True, blank=True)
    temp_max = models.FloatField(null=True, blank=True)
    humedad_prom = models.FloatField(null=True, blank=True)
    notas = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["lote", "fecha"])]

    def __str__(self):
        return f"{self.lote} · {self.fecha} · {self.temp_min}-{self.temp_max}°C"


# ----------------- Checklists (si los usas) -----------------

class ChecklistTemplate(models.Model):
    nombre = models.CharField(max_length=80)
    frecuencia = models.CharField(
        max_length=10,
        choices=[("DIARIA", "Diaria"), ("SEMANAL", "Semanal"), ("MENSUAL", "Mensual")],
        default="DIARIA"
    )
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["frecuencia", "nombre"]
        unique_together = [("nombre", "frecuencia")]

    def __str__(self):
        return f"{self.nombre} ({self.frecuencia})"


class ChecklistItem(models.Model):
    template = models.ForeignKey(ChecklistTemplate, on_delete=models.CASCADE, related_name="items")
    orden = models.PositiveIntegerField(default=1)
    texto = models.CharField(max_length=200)
    es_numero = models.BooleanField(default=False)

    class Meta:
        ordering = ["orden"]
        unique_together = [("template", "texto")]

    def __str__(self):
        return f"[{self.template.nombre}] {self.texto}"


class ChecklistRun(models.Model):
    grupo = models.ForeignKey("groups.Grupo", on_delete=models.CASCADE, related_name="checklist_runs")
    template = models.ForeignKey(ChecklistTemplate, on_delete=models.PROTECT)
    fecha = models.DateField(default=timezone.localdate)
    turno = models.CharField(max_length=5, choices=[("AM", "AM"), ("PM", "PM")], default="AM")
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    notas = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = [("grupo", "template", "fecha", "turno")]
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["grupo", "template", "fecha"])]

    def __str__(self):
        return f"{self.grupo} · {self.template.nombre} · {self.fecha} {self.turno}"


class ChecklistRunItem(models.Model):
    run = models.ForeignKey(ChecklistRun, on_delete=models.CASCADE, related_name="run_items")
    item = models.ForeignKey(ChecklistItem, on_delete=models.PROTECT)
    done = models.BooleanField(default=False)
    valor_numerico = models.FloatField(null=True, blank=True)
    observacion = models.CharField(max_length=200, blank=True)

    class Meta:
        unique_together = [("run", "item")]
        ordering = ["item__orden"]

    def __str__(self):
        return f"{self.run} · {self.item.texto} → {'✓' if self.done else '✗'}"


class DailyChecklistMark(models.Model):
    grupo = models.ForeignKey("groups.Grupo", on_delete=models.CASCADE,
                              related_name="daily_marks", null=True, blank=True)
    template = models.ForeignKey(
        ChecklistTemplate,
        on_delete=models.PROTECT,
        null=True, blank=True,
        related_name="daily_marks"
    )
    item = models.ForeignKey(ChecklistItem, on_delete=models.PROTECT)
    fecha = models.DateField(default=timezone.localdate)
    turno = models.CharField(max_length=5, choices=[("AM","AM"),("PM","PM")], default="AM")
    done = models.BooleanField(default=False)
    observacion = models.CharField(max_length=200, blank=True)

    class Meta:
        unique_together = [("grupo","template","item","fecha","turno")]
        ordering = ["-fecha","item__orden"]


# ----------------- NUEVO: Historial de acciones masivas de grupo -----------------

GROUP_ACTIONS = [
    # Repro (si ya las usas con Hembras)
    ("SERVICIO", "Servicio (IA/Monta)"),
    ("CHEQUEO", "Chequeo de gestación"),
    ("MOVIMIENTO", "Movimiento"),
    ("PARTO", "Parto"),
    ("DESTETE", "Destete"),

    # 👉 Individuos
    ("PESAJE", "Pesaje (Individuos)"),
    ("TRATAMIENTO", "Tratamiento/Vacunación (Individuos)"),
    ("MORTALIDAD", "Mortalidad (Individuos)"),
    ("MOV_FASE", "Movimiento de fase (Individuos)"),
    ("TRANSFERENCIA", "Transferencia de grupo (Individuos)"),
    ("VENTA", "Venta/Salida (Individuos)"),
]
class GroupActionLog(models.Model):
    """
    Bitácora de acciones masivas aplicadas a un 'Grupo'.
    Se registra la acción, fecha, cuántos animales involucrados, quién la ejecutó
    y un 'payload' (JSON) con los valores comunes + overrides por hembra si existieron.
    """
    grupo = models.ForeignKey(Grupo, on_delete=models.CASCADE, related_name="action_logs")
    accion = models.CharField(max_length=12, choices=GROUP_ACTIONS)
    fecha = models.DateTimeField(default=timezone.now)
    n_animales = models.PositiveIntegerField(default=0)
    payload = models.JSONField(default=dict, blank=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["grupo", "accion", "fecha"])]

    def __str__(self):
        return f"{self.grupo.codigo} · {self.accion} · {self.fecha:%Y-%m-%d %H:%M}"


class GroupActionLog(models.Model):
    grupo = models.ForeignKey(Grupo, on_delete=models.CASCADE, related_name="action_logs")
    accion = models.CharField(max_length=16, choices=GROUP_ACTIONS)
    fecha = models.DateTimeField(default=timezone.now)
    n_animales = models.PositiveIntegerField(default=0)
    payload = models.JSONField(default=dict, blank=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["grupo", "accion", "fecha"])]

    def __str__(self):
        return f"{self.grupo.codigo} · {self.get_accion_display()} · {self.fecha:%Y-%m-%d %H:%M}"