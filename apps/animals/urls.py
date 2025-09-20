# apps/animals/urls.py
from django.urls import path
from . import views

app_name = "animals"

urlpatterns = [
    # Listas existentes
    path("hembras/", views.HembraList.as_view(), name="hembras_list"),
    path("machos/", views.MachoList.as_view(), name="machos_list"),
    path("individuos/", views.IndividuoList.as_view(), name="individuos_list"),
    path("semen/", views.SemenList.as_view(), name="semen_list"),

    # CRUD Hembras
    path("hembras/nueva/", views.HembraCreate.as_view(), name="hembras_new"),
    path("hembras/<int:pk>/editar/", views.HembraUpdate.as_view(), name="hembras_edit"),
    path("hembras/<int:pk>/eliminar/", views.HembraDelete.as_view(), name="hembras_del"),

    # CRUD Machos
    path("machos/nuevo/", views.MachoCreate.as_view(), name="machos_new"),
    path("machos/<int:pk>/editar/", views.MachoUpdate.as_view(), name="machos_edit"),
    path("machos/<int:pk>/eliminar/", views.MachoDelete.as_view(), name="machos_del"),

    # CRUD Semen
    path("semen/nuevo/", views.SemenCreate.as_view(), name="semen_new"),
    path("semen/<int:pk>/editar/", views.SemenUpdate.as_view(), name="semen_edit"),
    path("semen/<int:pk>/eliminar/", views.SemenDelete.as_view(), name="semen_del"),


    # CRUD Individuos
    # Acciones masivas para Individuos
    path("individuos/nuevo/", views.IndividuoCreate.as_view(), name="individuos_new"),
    path("individuos/<int:pk>/editar/", views.IndividuoUpdate.as_view(), name="individuos_edit"),
    path("individuos/<int:pk>/eliminar/", views.IndividuoDelete.as_view(), name="individuos_del"),
    # Detalle de individuo (historial)
    path("individuos/<int:pk>/", views.IndividuoDetail.as_view(), name="individuos_detail"),



# 👉 Acciones masivas para INDIVIDUOS (desde grupo)
    path("individuos/bulk/from-group/<int:grupo_id>/", views.ind_bulk_from_group, name="ind_bulk_from_group"),
    path("individuos/bulk/mass/<str:accion>/", views.IndividuoBulkMassActionView.as_view(), name="ind_bulk_mass"),


]
