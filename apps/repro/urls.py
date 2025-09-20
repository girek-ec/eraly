# apps/repro/urls.py
from django.urls import path
from . import views

app_name = "repro"

urlpatterns = [
    # Ficha individual + eventos individuales
    path("hembras/<int:pk>/", views.HembraDetalleView.as_view(), name="hembra_detalle"),
    path("hembras/<int:hembra_id>/ingreso/nuevo/",   views.NuevoIngreso.as_view(),   name="nuevo_ingreso"),
    path("hembras/<int:hembra_id>/servicio/nuevo/",  views.NuevoServicio.as_view(),  name="nuevo_servicio"),
    path("hembras/<int:hembra_id>/chequeo/nuevo/",   views.NuevoChequeo.as_view(),   name="nuevo_chequeo"),
    path("hembras/<int:hembra_id>/movimiento/nuevo/",views.NuevoMovimiento.as_view(),name="nuevo_movimiento"),
    path("hembras/<int:hembra_id>/parto/nuevo/",     views.NuevoParto.as_view(),     name="nuevo_parto"),
    path("hembras/<int:hembra_id>/destete/nuevo/",   views.NuevoDestete.as_view(),   name="nuevo_destete"),
    path("hembras/<int:hembra_id>/bcs/nuevo/",       views.NuevoBCS.as_view(),       name="nuevo_bcs"),
    path("hembras/<int:hembra_id>/salud/nuevo/",     views.NuevoSalud.as_view(),     name="nuevo_salud"),

    # Flujo masivo (desde listado o grupo). Mantengo start/apply por compatibilidad.
    path("hembras/bulk/start/", views.hembra_bulk_start, name="hembra_bulk_start"),
    path("hembras/bulk/apply/", views.hembra_bulk_apply, name="hembra_bulk_apply"),

    # Desde el detalle de grupo: recibe checkboxes y redirige
    path("hembras/bulk/from-group/<int:grupo_id>/", views.hembra_bulk_from_group, name="hembra_bulk_from_group"),

    # NUEVO: formulario masivo en tabla con overrides por fila
    path("hembras/bulk/mass/<str:accion>/", views.HembraBulkMassActionView.as_view(), name="hembra_bulk_mass"),


    # Puente desde detalle del grupo de HEMBRAS
    path("hembras/bulk/from-group/<int:grupo_id>/",
         views.hembra_bulk_from_group,
         name="hembra_bulk_from_group"),

    # Captura masiva genérica (servicio, chequeo, movimiento, parto, bcs, salud)
    path("hembras/bulk/mass/<str:accion>/",
         views.HembraBulkMassActionView.as_view(),
         name="hembra_bulk_mass"),

    # *** Destete especial (crea lote de INDIVIDUOS) ***
    path("hembras/bulk/destete/",
         views.HembraDesteteBulkView.as_view(),
         name="hembra_bulk_destete"),
]
