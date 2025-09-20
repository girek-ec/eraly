from django.urls import path
from . import views

app_name = "feed"

urlpatterns = [
    path("", views.FeedHomeView.as_view(), name="home"),
    path("entrada-grupo/", views.EntradaAlimentoGrupoCreateView.as_view(), name="entrada-grupo"),

    path("unidades/", views.UnidadList.as_view(), name="unidades-list"),
    path("unidades/nuevo/", views.UnidadCreate.as_view(), name="unidades-new"),
    path("unidades/<int:pk>/editar/", views.UnidadUpdate.as_view(), name="unidades-edit"),
    path("unidades/<int:pk>/eliminar/", views.UnidadDelete.as_view(), name="unidades-del"),

    path("nutrientes/", views.NutrienteList.as_view(), name="nutrientes-list"),
    path("nutrientes/nuevo/", views.NutrienteCreate.as_view(), name="nutrientes-new"),
    path("nutrientes/<int:pk>/editar/", views.NutrienteUpdate.as_view(), name="nutrientes-edit"),
    path("nutrientes/<int:pk>/eliminar/", views.NutrienteDelete.as_view(), name="nutrientes-del"),

    path("ingredientes/", views.IngredienteList.as_view(), name="ingredientes-list"),
    path("ingredientes/nuevo/", views.ingrediente_create, name="ingredientes-new"),
    path("ingredientes/<int:pk>/editar/", views.ingrediente_update, name="ingredientes-edit"),
    path("ingredientes/<int:pk>/eliminar/", views.IngredienteDelete.as_view(), name="ingredientes-del"),  # <- ESTA

    path("raciones/", views.RacionList.as_view(), name="raciones-list"),
    path("raciones/nuevo/", views.racion_create, name="raciones-new"),
    path("raciones/<int:pk>/editar/", views.racion_update, name="raciones-edit"),
    path("raciones/<int:pk>/eliminar/", views.RacionDelete.as_view(), name="raciones-del"),  # <- ESTA
    path("entregas/nueva/", views.FeedDeliveryCreate.as_view(), name="delivery_new"),
    path("entregas/", views.FeedDeliveryList.as_view(), name="delivery_list"),
    path("kardex/", views.FeedKardexList.as_view(), name="kardex_list"),

]
