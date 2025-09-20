# apps/animals/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone

# =========================
# Constantes generales
# =========================
try:
    from .constants import GENETICA_CHOICES, DEFAULT_GENETICA
except Exception:
    GENETICA_CHOICES = [("OTRO", "OTRO")]
    DEFAULT_GENETICA = "OTRO"

SEXO = [
    ("F", "Hembra"),
    ("M", "Macho"),
    ("U", "Indet."),
]

TIPO_ORIGEN = [
    ("COMPRA", "Compra"),
    ("NACIMIENTO", "Nacimiento"),
    ("TRASLADO", "Traslado"),
    ("OTRO", "Otro"),
]

# Fases/estado de Hembra (como ya usabas)
ESTADO_HEMBRA = [
    ("ADAPTACION", "Adaptación"),
    ("SERVIDA", "Servida"),
    ("GESTACION", "Gestación"),
    ("PREPARTO", "Preparto"),
    ("LACTANCIA", "Lactancia"),
    ("DESTETADA", "Destetada"),
    ("VACIA", "Vacía"),
]

# 👉 Fases para Individuo (ciclo completo en español)
FASE_INDIVIDUO = [
    ("LACTANCIA", "Lactancia (0–21 días)"),
    ("DESTETE_PREINICIADOR", "Destete – Preiniciador (21–28 días)"),
    ("INICIAL_LEVANTE", "Fase Inicial / Levante (28–60 días)"),
    ("CRECIMIENTO", "Fase de Crecimiento (60–100 días)"),
    ("DESARROLLO", "Fase de Desarrollo (100–125 días)"),
    ("ENGORDE_FINAL", "Fase de Engorde / Finalización (130–150 días)"),
    ("FUERA_SISTEMA", "Fuera de sistema (venta/baja)"),
]


INDIVIDUO_FASES = [
    ("DESTETE", "Destetados / Preiniciador"),
    ("INICIAL", "Fase Inicial / Levante"),
    ("CRECIMIENTO", "Crecimiento"),
    ("DESARROLLO", "Desarrollo"),
    ("ENGORDE", "Engorde / Finalización"),
]

# =========================
# Modelos de animales
# =========================
class Hembra(models.Model):
    # Identidad
    codigo = models.CharField(max_length=10, unique=True)
    registro = models.CharField(max_length=20, blank=True, null=True)
    nombre = models.CharField(max_length=60, blank=True, null=True)
    eid = models.CharField(max_length=30, blank=True, null=True)

    # Fechas
    fecha_entrada = models.DateField()
    fecha_nac = models.DateField(blank=True, null=True)

    # Genética y origen
    genetica = models.CharField("Genética", max_length=40, choices=GENETICA_CHOICES, default=DEFAULT_GENETICA)
    documento_entrada = models.CharField(max_length=120, blank=True, null=True)

    # Relación al Grupo
    grupo_animal = models.ForeignKey(
        "groups.Grupo", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="hembras_fk"
    )

    tipo_origen = models.CharField(max_length=20, choices=TIPO_ORIGEN, blank=True, null=True)
    origen = models.CharField(max_length=100, blank=True, null=True)
    ubicacion = models.CharField(max_length=50, blank=True, null=True)

    # Estado productivo
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_HEMBRA,
        default="ADAPTACION",
        blank=True,
    )
    partos_previos = models.PositiveIntegerField(default=0)

    # Económico y notas
    precio = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    comentario = models.TextField(blank=True, null=True)

    # Flags
    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ["codigo"]

    def __str__(self):
        return self.codigo


class Macho(models.Model):
    # Identidad
    codigo = models.CharField(max_length=10, unique=True)
    registro = models.CharField(max_length=20, blank=True, null=True)
    nombre = models.CharField(max_length=60, blank=True, null=True)
    eid = models.CharField(max_length=30, blank=True, null=True)

    # Fechas
    fecha_entrada = models.DateField()
    fecha_nac = models.DateField(blank=True, null=True)

    # Genética y origen
    genetica = models.CharField("Genética", max_length=40, choices=GENETICA_CHOICES, default=DEFAULT_GENETICA)
    documento_entrada = models.CharField(max_length=120, blank=True, null=True)

    # Grupo
    grupo_animal = models.ForeignKey(
        "groups.Grupo",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="machos_fk"
    )
    tipo_origen = models.CharField(max_length=20, choices=TIPO_ORIGEN, blank=True, null=True)
    origen = models.CharField(max_length=100, blank=True, null=True)
    ubicacion = models.CharField(max_length=50, blank=True, null=True)

    # Económico y notas
    precio = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    comentario = models.TextField(blank=True, null=True)

    # Flag
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["codigo"]

    def __str__(self):
        return self.codigo


class Individuo(models.Model):
    """
    Individuo = animal único. Primera fase en el sistema: DESTETE_PREINICIADOR.
    """
    # Identidad
    codigo = models.CharField(max_length=10, unique=True)
    registro = models.CharField(max_length=20, blank=True, null=True)
    nombre = models.CharField(max_length=60, blank=True, null=True)
    sexo = models.CharField(max_length=1, choices=SEXO, default="U")

    # Fechas
    fecha_llegada = models.DateField()
    fecha_nac = models.DateField(blank=True, null=True)

    # Genética y origen
    genetica = models.CharField("Genética", max_length=40, choices=GENETICA_CHOICES, default=DEFAULT_GENETICA)
    documento_entrada = models.CharField(max_length=120, blank=True, null=True)

    # Grupo
    grupo_animal = models.ForeignKey(
        "groups.Grupo",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="individuos_fk"
    )
    tipo_origen = models.CharField(max_length=20, choices=TIPO_ORIGEN, blank=True, null=True)
    origen = models.CharField(max_length=100, blank=True, null=True)
    ubicacion_inicial = models.CharField(max_length=50, blank=True, null=True)

    # Genealogía
    madre = models.ForeignKey("Hembra", null=True, blank=True, on_delete=models.SET_NULL, related_name="crias")
    padre = models.ForeignKey("Macho", null=True, blank=True, on_delete=models.SET_NULL, related_name="progenie")

    # 👉 Fase / estado productivo
    fase = models.CharField(max_length=24, choices=FASE_INDIVIDUO, default="DESTETE_PREINICIADOR", blank=True)

    # Métricas y economía
    peso = models.FloatField(blank=True, null=True)
    precio = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    comentario = models.TextField(blank=True, null=True)

    # Flag
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["codigo"]

    def __str__(self):
        return self.codigo


class Semen(models.Model):
    """
    ✅ Restaura todos los campos que tu formulario espera.
    """
    codigo = models.CharField(max_length=20, unique=True)
    macho_donante = models.ForeignKey(Macho, null=True, blank=True, on_delete=models.SET_NULL, related_name="lotes_semen")

    dosis_iniciales = models.PositiveIntegerField(default=0)
    dosis_disponibles = models.PositiveIntegerField(default=0)

    genetica = models.CharField("Genética", max_length=40, choices=GENETICA_CHOICES, default=DEFAULT_GENETICA)

    fecha_recoleccion = models.DateField(blank=True, null=True)
    fecha_eliminacion = models.DateField(blank=True, null=True)

    comentario = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["codigo"]

    def __str__(self):
        return self.codigo


# =========================
# 👉 EVENTOS DE INDIVIDUO
# =========================
class BaseEventoIndividuo(models.Model):
    individuo = models.ForeignKey(Individuo, on_delete=models.CASCADE, related_name="eventos")
    fecha = models.DateField(default=timezone.localdate)
    observacion = models.CharField(max_length=200, blank=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        abstract = True
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["individuo", "fecha"])]

    def __str__(self):
        return f"{self.__class__.__name__} · {self.individuo.codigo} · {self.fecha}"


class MovimientoFaseInd(models.Model):
    """
    Cambio de fase y/o cambio de grupo del Individuo.
    Ejemplos:
      - DESTETE -> INICIAL
      - INICIAL -> CRECIMIENTO
      - Cambio a otro Grupo destino dentro de la misma fase
    """
    individuo = models.ForeignKey(
        "animals.Individuo",
        on_delete=models.CASCADE,
        related_name="eventos_mov_fase",
        related_query_name="evento_mov_fase",
    )
    fecha = models.DateField(default=timezone.localdate)

    # Fase de origen y destino
    desde_fase = models.CharField(max_length=20, choices=INDIVIDUO_FASES, blank=True, null=True)
    hacia_fase = models.CharField(max_length=20, choices=INDIVIDUO_FASES)

    # Grupo destino (opcional). Si lo indicas, el individuo pasa a ese grupo.
    grupo_destino = models.ForeignKey(
        "groups.Grupo",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="movimientos_ind_destino",
        related_query_name="movimiento_ind_destino",
    )

    observacion = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["individuo", "fecha"])]

    def __str__(self):
        return f"{self.individuo.codigo} — {self.desde_fase or '—'} → {self.hacia_fase} ({self.fecha})"


class PesajeInd(models.Model):
    """
    Pesaje de un individuo.
    """
    individuo = models.ForeignKey(
        "animals.Individuo",
        on_delete=models.CASCADE,
        related_name="eventos_pesajes",           # <— ÚNICO
        related_query_name="evento_pesaje",       # <— ÚNICO
    )
    fecha = models.DateField(default=timezone.localdate)
    peso = models.FloatField()
    grupo = models.ForeignKey(
        "groups.Grupo",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="pesajes_ind",               # <— ÚNICO en Grupo
        related_query_name="pesaje_ind",
    )
    observacion = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["individuo", "fecha"])]

    def __str__(self):
        return f"{self.individuo.codigo} — {self.peso:.1f} kg ({self.fecha})"


class TransferenciaInd(models.Model):
    """
    Transferencia individual:
      - Puede implicar cambio de grupo (origen → destino)
      - Puede implicar cambio de fase (opcional, si corresponde)
    """
    individuo = models.ForeignKey(
        "animals.Individuo",
        on_delete=models.CASCADE,
        related_name="eventos_transferencia",
        related_query_name="evento_transferencia",
    )
    fecha = models.DateField(default=timezone.localdate)

    # Grupo origen/destino (opcionales para registrar trazabilidad)
    grupo_origen = models.ForeignKey(
        "groups.Grupo",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="transferencias_origen",
        related_query_name="transferencia_origen",
    )
    grupo_destino = models.ForeignKey(
        "groups.Grupo",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="transferencias_destino",
        related_query_name="transferencia_destino",
    )

    # Fase (solo si quieres registrar el cambio de fase aquí)
    fase_destino = models.CharField(
        max_length=20,
        choices=INDIVIDUO_FASES,
        null=True, blank=True,
        help_text="Si lo completas, la fase del individuo se actualiza a este valor."
    )

    observacion = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["individuo", "fecha"])]

    def __str__(self):
        go = self.grupo_origen.codigo if self.grupo_origen else "—"
        gd = self.grupo_destino.codigo if self.grupo_destino else "—"
        return f"{self.individuo.codigo} · {go} → {gd} · {self.fecha}"

class TratamientoInd(models.Model):
    """
    Tratamiento/Vacunación individual (cuando requieras registrar por individuo).
    """
    individuo = models.ForeignKey(
        "animals.Individuo",
        on_delete=models.CASCADE,
        related_name="eventos_tratamientos",       # <— ÚNICO
        related_query_name="evento_tratamiento",   # <— ÚNICO
    )
    fecha = models.DateField(default=timezone.localdate)
    tipo = models.CharField(max_length=6, choices=[("TRAT","Tratamiento"), ("VAC","Vacunación")], default="TRAT")
    producto = models.CharField(max_length=80)
    dosis = models.CharField(max_length=60, blank=True)
    via = models.CharField(max_length=40, blank=True)
    motivo = models.CharField(max_length=120, blank=True)
    observacion = models.CharField(max_length=200, blank=True)  # <-- NUEVO
    grupo = models.ForeignKey(
        "groups.Grupo",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="tratamientos_ind",           # <— ÚNICO en Grupo
        related_query_name="tratamiento_ind",
    )

    class Meta:
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["individuo", "fecha"])]

    def __str__(self):
        return f"{self.individuo.codigo} — {self.get_tipo_display()} {self.producto} ({self.fecha})"


class MortalidadInd(models.Model):
    """
    Baja individual.
    """
    individuo = models.ForeignKey(
        "animals.Individuo",
        on_delete=models.CASCADE,
        related_name="eventos_mortalidades",       # <— ÚNICO
        related_query_name="evento_mortalidad",    # <— ÚNICO
    )
    fecha = models.DateField(default=timezone.localdate)
    causa = models.CharField(max_length=3, choices=[("ENF","Enfermedad"),("ACC","Accidente"),("OTR","Otros")])
    peso_aprox = models.FloatField(null=True, blank=True)
    observacion = models.CharField(max_length=200, blank=True)
    grupo = models.ForeignKey(
        "groups.Grupo",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="mortalidades_ind",           # <— ÚNICO en Grupo
        related_query_name="mortalidad_ind",
    )

    class Meta:
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["individuo", "fecha"])]

    def __str__(self):
        return f"{self.individuo.codigo} — baja {self.get_causa_display()} ({self.fecha})"


class VentaInd(models.Model):
    """
    Venta / salida individual.
    """
    individuo = models.ForeignKey(
        "animals.Individuo",
        on_delete=models.CASCADE,
        related_name="eventos_ventas",             # <— ÚNICO
        related_query_name="evento_venta",         # <— ÚNICO
    )
    fecha = models.DateField(default=timezone.localdate)
    destino = models.CharField(max_length=120, blank=True)
    peso = models.FloatField(null=True, blank=True)
    precio = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    grupo = models.ForeignKey(
        "groups.Grupo",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="ventas_ind",                 # <— ÚNICO en Grupo
        related_query_name="venta_ind",
    )
    observacion = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["individuo", "fecha"])]

    def __str__(self):
        return f"{self.individuo.codigo} — venta {self.fecha}"