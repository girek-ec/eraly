from django.contrib import admin
from .models import (
    Unidad, Nutriente, Ingrediente, IngredienteNutriente,
    Racion, RacionIngrediente, RacionRestriccion, MovimientoAlimentoGrupo,FeedDelivery, FeedKardex

)

@admin.register(Unidad)
class UnidadAdmin(admin.ModelAdmin):
    list_display = ("nombre", "simbolo")
    search_fields = ("nombre", "simbolo")

@admin.register(Nutriente)
class NutrienteAdmin(admin.ModelAdmin):
    list_display = ("nombre", "unidad")
    search_fields = ("nombre", "alias")
    autocomplete_fields = ("unidad",)

@admin.register(Ingrediente)
class IngredienteAdmin(admin.ModelAdmin):
    list_display = ("nombre", "unidad_compra", "precio_unitario", "activo")
    search_fields = ("nombre", "alias", "proveedor")
    list_filter = ("activo",)
    autocomplete_fields = ("unidad_compra",)

@admin.register(IngredienteNutriente)
class IngredienteNutrienteAdmin(admin.ModelAdmin):
    list_display = ("ingrediente", "nutriente", "valor")
    search_fields = ("ingrediente__nombre", "nutriente__nombre")
    autocomplete_fields = ("ingrediente", "nutriente")

@admin.register(Racion)
class RacionAdmin(admin.ModelAdmin):
    list_display = ("nombre", "precio")
    search_fields = ("nombre", "alias")

@admin.register(RacionIngrediente)
class RacionIngredienteAdmin(admin.ModelAdmin):
    list_display = ("racion", "ingrediente", "inclusion_kg", "precio_unitario")
    search_fields = ("racion__nombre", "ingrediente__nombre")
    autocomplete_fields = ("racion", "ingrediente")

@admin.register(RacionRestriccion)
class RacionRestriccionAdmin(admin.ModelAdmin):
    list_display = ("racion", "nutriente", "minimo", "maximo")
    search_fields = ("racion__nombre", "nutriente__nombre")
    autocomplete_fields = ("racion", "nutriente")

@admin.register(MovimientoAlimentoGrupo)
class MovimientoAlimentoGrupoAdmin(admin.ModelAdmin):
    list_display = ("fecha", "grupo", "proveedor", "cantidad_kg", "costo_total")
    search_fields = ("grupo__codigo", "proveedor", "documento", "lote", "descripcion")
    list_filter = ("fecha",)
    autocomplete_fields = ("grupo",)


@admin.register(FeedDelivery)
class FeedDeliveryAdmin(admin.ModelAdmin):
    list_display = ("fecha","turno","lote","racion","kg_totales","cabezas_dia")
    list_filter = ("turno","racion","lote","fecha")
    search_fields = ("lote__codigo","racion")

@admin.register(FeedKardex)
class FeedKardexAdmin(admin.ModelAdmin):
    list_display = ("fecha","producto","entrada_kg","salida_kg","saldo_kg","ref_lote")
    list_filter = ("producto","fecha")
    search_fields = ("producto",)