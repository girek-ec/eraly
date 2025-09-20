# apps/repro/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.urls import reverse

# Referencias a modelos de otras apps
from apps.animals.models import Hembra, Macho, Semen
from apps.groups.models import Grupo

# 🔴 IMPORTANTE: NUNCA importes forms aquí (evita import circular)
# from apps.repro import forms  # ❌ ELIMINAR

# ---------- Utilidades ----------
def hoy():
    """Atajo: fecha local de hoy (callable apto para default=...)."""
    return timezone.localdate()

# ---------- Constantes (choices) ----------
ESTADO_HEMBRA = [
    ("ADAPTACION", "Adaptación"),
    ("SERVIDA", "Servida"),
    ("GESTACION", "Gestación"),
    ("PREPARTO", "Preparto"),
    ("LACTANCIA", "Lactancia"),
    ("DESTETADA", "Destetada"),
    ("VACIA", "Vacía"),
]

TIPO_SERVICIO = [("IA", "Inseminación"), ("MONTA", "Monta")]

RESULTADO_PREÑEZ = [
    ("GESTANTE", "Gestante"),
    ("VACIA", "Vacía"),
    ("DUDOSA", "Dudosa"),
    ("REPETIDA", "Repetida (retorno al celo)"),
    ("ABORTO_TEMPRANO", "Aborto temprano"),
    ("REABSORCION", "Reabsorción embrionaria"),
    ("MOMIFICADOS", "Fetos momificados"),
    ("PSEUDOGESTANTE", "Pseudogestante"),
]

# Método usado para el diagnóstico (para que sea <select>)
METODO_DIAGNOSTICO_GESTACION = [
    ("ECO_B", "Ecografía modo B"),
    ("ECO_DOPPLER", "Ecografía Doppler"),
    ("PROGESTERONA", "Progesterona sérica"),
    ("NO_RETORNO", "No retorno al celo"),
    ("PALPACION", "Palpación/observación"),
    ("SIGNOS_MAM", "Signos mamarios"),
    ("CLINICO", "Criterio clínico general"),
]

UBICACION = [
    ("CUARENTENA", "Cuarentena"),
    ("GESTACION", "Gestación"),
    ("MATERNIDAD", "Maternidad"),
    ("LACTANCIA", "Lactancia"),
    ("REPRO", "Reproductoras"),
]

TIPO_SALUD = [
    ("MMA", "MMA"),
    ("FIEBRE", "Fiebre"),
    ("COJERA", "Cojera"),
    ("OTRO", "Otro"),
]

# ========= Eventos =========

class IngresoHembra(models.Model):
    hembra = models.ForeignKey(Hembra, on_delete=models.CASCADE, related_name="ev_ingresos")
    fecha = models.DateField(default=hoy)
    origen = models.CharField(max_length=100, blank=True)
    cuarentena_dias = models.PositiveIntegerField(default=0)
    observacion = models.CharField(max_length=200, blank=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Al ingresar, la hembra pasa a ADAPTACION
        if self.hembra:
            self.hembra.estado = "ADAPTACION"
            self.hembra.save(update_fields=["estado"])

    def __str__(self):
        return f"Ingreso {self.hembra} {self.fecha}"


class Servicio(models.Model):
    hembra = models.ForeignKey(Hembra, on_delete=models.CASCADE, related_name="ev_servicios")
    fecha = models.DateField(default=hoy)
    tipo = models.CharField(max_length=6, choices=TIPO_SERVICIO, default="IA")
    semen = models.ForeignKey(Semen, null=True, blank=True, on_delete=models.SET_NULL)
    macho = models.ForeignKey(Macho, null=True, blank=True, on_delete=models.SET_NULL)
    dosis = models.PositiveIntegerField(default=1)
    fpp = models.DateField("Fecha probable de parto", null=True, blank=True)  # se calcula
    observacion = models.TextField(blank=True, default="")
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    def save(self, *args, **kwargs):
        # FPP ≈ 115 días si no viene
        if not self.fpp and self.fecha:
            self.fpp = self.fecha + timezone.timedelta(days=115)
        super().save(*args, **kwargs)
        if self.hembra:
            self.hembra.estado = "SERVIDA"
            self.hembra.save(update_fields=["estado"])

    def __str__(self):
        return f"Servicio {self.hembra} {self.fecha} {self.tipo}"


class ChequeoGestacion(models.Model):
    """
    Chequeo de gestación.
    'metodo' y 'resultado' como CharField con choices -> Django renderiza <select>.
    'servicio' es opcional.
    """
    hembra = models.ForeignKey(Hembra, on_delete=models.CASCADE, related_name="ev_chequeos")
    servicio = models.ForeignKey("repro.Servicio", on_delete=models.SET_NULL, null=True, blank=True)
    fecha = models.DateField(default=timezone.localdate)

    # ✅ CharField con choices (NO forms.ChoiceField)
    metodo = models.CharField(
        max_length=20,  # >= longitud de la clave más larga
        choices=METODO_DIAGNOSTICO_GESTACION,
        null=True, blank=True,
        help_text="Método usado para el diagnóstico"
    )

    resultado = models.CharField(
        max_length=40,
        choices=RESULTADO_PREÑEZ,
        help_text="Resultado del diagnóstico de gestación"
    )

    observacion = models.CharField(max_length=200, blank=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ["-fecha", "id"]

    def __str__(self):
        res = self.get_resultado_display() if self.resultado else "—"
        met = self.get_metodo_display() if self.metodo else "—"
        return f"{self.hembra} · {self.fecha} · {res} · {met}"


class MovimientoHembra(models.Model):
    hembra = models.ForeignKey(Hembra, on_delete=models.CASCADE, related_name="ev_movimientos")
    fecha = models.DateField(default=hoy)
    desde = models.CharField(max_length=20, choices=UBICACION, blank=True)
    hacia = models.CharField(max_length=20, choices=UBICACION)
    observacion = models.CharField(max_length=200, blank=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Si se mueve a MATERNIDAD, el estado productivo pasa a PREPARTO
        if self.hembra and self.hacia == "MATERNIDAD":
            self.hembra.estado = "PREPARTO"
            self.hembra.save(update_fields=["estado"])

    def __str__(self):
        return f"Mov {self.hembra} → {self.hacia} {self.fecha}"


class Parto(models.Model):
    hembra = models.ForeignKey(Hembra, on_delete=models.CASCADE, related_name="ev_partos")
    servicio = models.ForeignKey(Servicio, on_delete=models.SET_NULL, null=True, blank=True)
    fecha = models.DateField(default=hoy)
    asistido = models.BooleanField(default=False)
    nacidos_totales = models.PositiveIntegerField(default=0)
    nacidos_vivos = models.PositiveIntegerField(default=0)
    nacidos_muertos = models.PositiveIntegerField(default=0)
    momias = models.PositiveIntegerField(default=0)
    adopciones_in = models.PositiveIntegerField(default=0)
    adopciones_out = models.PositiveIntegerField(default=0)
    observacion = models.CharField(max_length=200, blank=True)
    creado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.hembra:
            # sube contador y pasa a lactancia
            self.hembra.partos_previos = (self.hembra.partos_previos or 0) + 1
            self.hembra.estado = "LACTANCIA"
            self.hembra.save(update_fields=["partos_previos", "estado"])

    def __str__(self):
        return f"Parto {self.hembra} {self.fecha}"


class Destete(models.Model):
    hembra = models.ForeignKey(Hembra, on_delete=models.CASCADE, related_name="ev_destetes")
    fecha = models.DateField(default=hoy)
    lechones = models.PositiveIntegerField(default=0)
    peso_prom = models.FloatField(null=True, blank=True)
    grupo_destino = models.ForeignKey(Grupo, null=True, blank=True, on_delete=models.SET_NULL)
    observacion = models.CharField(max_length=200, blank=True)
    intervalo_dc = models.PositiveIntegerField(null=True, blank=True, help_text="Días destete→celo (cuando se registre)")

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.hembra:
            self.hembra.estado = "DESTETADA"
            self.hembra.save(update_fields=["estado"])

    def __str__(self):
        return f"Destete {self.hembra} {self.fecha}"


class CondicionCorporal(models.Model):
    hembra = models.ForeignKey(Hembra, on_delete=models.CASCADE, related_name="ev_bcs")
    fecha = models.DateField(default=hoy)
    bcs = models.FloatField("Condición corporal (1–5)")
    observacion = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"BCS {self.hembra} {self.fecha} = {self.bcs}"


class EventoSalud(models.Model):
    hembra = models.ForeignKey(Hembra, on_delete=models.CASCADE, related_name="ev_salud")
    fecha = models.DateField(default=hoy)
    tipo = models.CharField(max_length=12, choices=TIPO_SALUD, default="OTRO")
    tratamiento = models.CharField(max_length=200, blank=True)
    observacion = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"Salud {self.hembra} {self.fecha} {self.tipo}"
