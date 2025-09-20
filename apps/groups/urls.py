from django.urls import path
from . import views

app_name = "groups"

urlpatterns = [
    # CRUD básicos
    path("",                   views.GruposListView.as_view(),  name="list"),
    path("nuevo/",             views.GrupoCreateView.as_view(), name="new"),
    path("<int:pk>/",          views.GrupoDetailView.as_view(), name="detail"),
    path("<int:pk>/editar/",   views.GrupoUpdateView.as_view(), name="edit"),
    path("<int:pk>/eliminar/", views.GrupoDeleteView.as_view(), name="del"),

    # Historial de acciones del grupo
    path("<int:pk>/historial/", views.grupo_history, name="history"),

    # Checklist
    path("checklist/", views.checklist_select, name="checklist_select"),
    path("<int:grupo_id>/checklist/", views.checklist_hoy_default, name="checklist_hoy_default"),
    path("<int:grupo_id>/checklist/<int:plantilla_id>/", views.checklist_hoy, name="checklist_hoy"),
    path("checklist/historial/", views.checklist_historial, name="checklist_hist"),
    path("checklist/toggle/<int:marca_id>/", views.toggle_marca, name="toggle_marca"),

    # Crear grupo desde selección
    path("crear-desde-seleccion/<str:tipo>/", views.crear_grupo_desde_seleccion, name="crear_desde_seleccion"),

    # Gestión de miembros (FK)
    path("<int:pk>/miembros/agregar/",   views.grupo_members_add,         name="members_add"),
    path("<int:pk>/miembros/quitar/",    views.grupo_members_bulk_remove, name="members_bulk_remove"),
    path("<int:pk>/miembros/quitar/<int:animal_id>/", views.grupo_member_remove, name="member_remove"),
]
