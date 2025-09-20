# apps/groups/admin.py
from django.contrib import admin
from django.utils.safestring import mark_safe
from django.utils import timezone
import json

from .models import (
    Grupo,
    Weighing,
    MortalityEvent,
    Treatment,
    EnvironmentLog,
    ChecklistTemplate,
    ChecklistItem,
    ChecklistRun,
    ChecklistRunItem,
    DailyChecklistMark,
    GroupActionLog,
)

# =============== GRUPO ===============

@admin.register(Grupo)
class GrupoAdmin(admin.ModelAdmin):
    list_display = (
        "codigo",
        "tipo",
        "fase",
        "fecha_inicio",
        "animales_iniciales",
        "animales_actuales",
        "peso_actual_prom",
        "nave",
        "corral",
    )
    list_filter = ("tipo", "fase", "fecha_inicio")
    search_fields = ("codigo", "nave", "corral")
    date_hierarchy = "fecha_inicio"
    ordering = ("-fecha_inicio", "codigo")
    readonly_fields = ()

# =============== EVENTOS / LOGS ===============

@admin.register(Weighing)
class WeighingAdmin(admin.ModelAdmin):
    list_display = ("lote", "fecha", "muestra_n", "peso_promedio", "desvio")
    list_filter = ("lote",)
    search_fields = ("lote__codigo",)
    date_hierarchy = "fecha"
    ordering = ("-fecha", "-id")


@admin.register(MortalityEvent)
class MortalityEventAdmin(admin.ModelAdmin):
    list_display = ("lote", "fecha", "cantidad", "causa", "peso_aprox", "observacion")
    list_filter = ("lote", "causa")
    search_fields = ("lote__codigo", "observacion")
    date_hierarchy = "fecha"
    ordering = ("-fecha", "-id")


@admin.register(Treatment)
class TreatmentAdmin(admin.ModelAdmin):
    list_display = ("lote", "fecha", "tipo", "producto", "n_animales", "dosis", "via")
    list_filter = ("lote", "tipo", "fecha")
    search_fields = ("lote__codigo", "producto", "motivo")
    date_hierarchy = "fecha"
    ordering = ("-fecha", "-id")


@admin.register(EnvironmentLog)
class EnvironmentLogAdmin(admin.ModelAdmin):
    list_display = ("lote", "fecha", "temp_min", "temp_max", "humedad_prom", "notas")
    list_filter = ("lote",)
    search_fields = ("lote__codigo", "notas")
    date_hierarchy = "fecha"
    ordering = ("-fecha", "-id")


# =============== CHECKLISTS ===============

@admin.register(ChecklistTemplate)
class ChecklistTemplateAdmin(admin.ModelAdmin):
    list_display = ("nombre", "frecuencia", "activo")
    list_filter = ("frecuencia", "activo")
    search_fields = ("nombre",)
    ordering = ("frecuencia", "nombre")


@admin.register(ChecklistItem)
class ChecklistItemAdmin(admin.ModelAdmin):
    list_display = ("template", "orden", "texto", "es_numero")
    list_filter = ("template", "es_numero")
    search_fields = ("texto", "template__nombre")
    ordering = ("template", "orden")


@admin.register(ChecklistRun)
class ChecklistRunAdmin(admin.ModelAdmin):
    list_display = ("grupo", "template", "fecha", "turno", "creado_por")
    list_filter = ("grupo", "template", "turno")
    search_fields = ("grupo__codigo", "template__nombre")
    date_hierarchy = "fecha"
    ordering = ("-fecha", "-id")


@admin.register(ChecklistRunItem)
class ChecklistRunItemAdmin(admin.ModelAdmin):
    list_display = ("run", "item", "done", "valor_numerico", "observacion")
    list_filter = ("run__grupo", "run__template", "done")
    search_fields = ("run__grupo__codigo", "item__texto", "observacion")
    ordering = ("run", "item")


@admin.register(DailyChecklistMark)
class DailyChecklistMarkAdmin(admin.ModelAdmin):
    list_display = ("grupo", "template", "item", "fecha", "turno", "done", "observacion")
    list_filter = ("grupo", "template", "turno", "done")
    search_fields = ("grupo__codigo", "template__nombre", "item__texto", "observacion")
    date_hierarchy = "fecha"
    ordering = ("-fecha", "-id")


# =============== HISTORIAL DE ACCIONES MASIVAS ===============

@admin.register(GroupActionLog)
class GroupActionLogAdmin(admin.ModelAdmin):
    """
    Admin seguro (sin errores E108/E116/E127):
    - list_display usa SOLO campos existentes o métodos definidos aquí.
    - list_filter usa SOLO campos existentes.
    - date_hierarchy apunta a un Field real (fecha).
    """
    list_display = ("id", "grupo", "accion", "fecha", "n_animales", "usuario", "payload_short")
    list_filter = ("accion", "grupo")
    search_fields = ("grupo__codigo", "accion", "usuario__username")
    date_hierarchy = "fecha"
    ordering = ("-fecha", "-id")
    readonly_fields = ("fecha", "payload_pretty")

    fieldsets = (
        (None, {
            "fields": ("grupo", "accion", "fecha", "n_animales", "usuario")
        }),
        ("Detalle (payload JSON)", {
            "classes": ("collapse",),
            "fields": ("payload_pretty",),
        }),
    )

    # -------- helpers de representación --------
    def payload_short(self, obj):
        """
        Muestra un resumen compacto del JSON para la lista.
        """
        try:
            txt = json.dumps(obj.payload or {}, ensure_ascii=False)
            if len(txt) > 120:
                return f"{txt[:117]}..."
            return txt
        except Exception:
            return "-"
    payload_short.short_description = "Payload (resumen)"

    def payload_pretty(self, obj):
        """
        Muestra el JSON con indentado en la vista de detalle.
        """
        try:
            txt = json.dumps(obj.payload or {}, ensure_ascii=False, indent=2)
            return mark_safe(f"<pre style='max-width:100%;white-space:pre-wrap'>{txt}</pre>")
        except Exception:
            return "-"
    payload_pretty.short_description = "Payload (formateado)"
