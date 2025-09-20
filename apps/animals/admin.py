
from django.contrib import admin
from .models import Hembra, Macho, Individuo, Semen
@admin.register(Hembra)
class HembraAdmin(admin.ModelAdmin):
    list_display = ("codigo","genetica","estado","activa","ubicacion")
    search_fields = ("codigo","registro","eid")

@admin.register(Macho)
class MachoAdmin(admin.ModelAdmin):
    list_display = ("codigo","genetica","activo")

@admin.register(Individuo)
class IndividuoAdmin(admin.ModelAdmin):
    list_display = ("codigo","sexo","madre","padre","peso","activo")

@admin.register(Semen)
class SemenAdmin(admin.ModelAdmin):
    list_display = ("codigo","macho_donante","dosis_iniciales","dosis_disponibles")
