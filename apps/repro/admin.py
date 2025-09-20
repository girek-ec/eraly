from django.contrib import admin
from .models import (
    IngresoHembra, Servicio, ChequeoGestacion, MovimientoHembra,
    Parto, Destete, CondicionCorporal, EventoSalud
)

@admin.register(IngresoHembra)
class IngresoAdmin(admin.ModelAdmin):
    list_display = ("hembra","fecha","origen","cuarentena_dias")

@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ("hembra","fecha","tipo","fpp","dosis")

@admin.register(ChequeoGestacion)
class ChequeoAdmin(admin.ModelAdmin):
    list_display = ("hembra","fecha","resultado","metodo")

@admin.register(MovimientoHembra)
class MovAdmin(admin.ModelAdmin):
    list_display = ("hembra","fecha","desde","hacia")

@admin.register(Parto)
class PartoAdmin(admin.ModelAdmin):
    list_display = ("hembra","fecha","nacidos_totales","nacidos_vivos","asistido")

@admin.register(Destete)
class DesteteAdmin(admin.ModelAdmin):
    list_display = ("hembra","fecha","lechones","peso_prom","grupo_destino")

@admin.register(CondicionCorporal)
class BCSAdmin(admin.ModelAdmin):
    list_display = ("hembra","fecha","bcs")

@admin.register(EventoSalud)
class SaludAdmin(admin.ModelAdmin):
    list_display = ("hembra","fecha","tipo")
from django.contrib import admin

# Register your models here.
