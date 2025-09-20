from django.contrib import admin
from .models import Cuenta, Cliente, Proveedor, CentroCosto, Asiento

@admin.register(Cuenta)
class CuentaAdmin(admin.ModelAdmin):
    list_display  = ("codigo", "nombre", "grupo", "tipo", "parent", "activa")
    search_fields = ("codigo", "nombre", "descripcion")
    list_filter   = ("tipo", "grupo", "activa")

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display  = ("nombre", "alias", "activo")
    search_fields = ("nombre", "alias")
    list_filter   = ("activo",)

@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display  = ("nombre", "alias", "activo")
    search_fields = ("nombre", "alias")
    list_filter   = ("activo",)

@admin.register(CentroCosto)
class CentroCostoAdmin(admin.ModelAdmin):
    list_display  = ("nombre", "alias", "activo")
    search_fields = ("nombre", "alias")
    list_filter   = ("activo",)

@admin.register(Asiento)
class AsientoAdmin(admin.ModelAdmin):
    date_hierarchy     = "fecha"
    list_display       = ("fecha", "cuenta", "importe", "centro_costo", "grupo_lote", "proveedor", "cliente")
    search_fields      = ("descripcion", "documento")
    list_filter        = ("cuenta__tipo", "cuenta__grupo")
    autocomplete_fields = ("cuenta", "centro_costo", "grupo_lote", "proveedor", "cliente")
