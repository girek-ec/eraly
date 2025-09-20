# apps/dataentry/urls.py
from django.urls import path
from .views import EntradaRapidaView, EntradaLotesView

app_name = "dataentry"

urlpatterns = [
    path("rapida/", EntradaRapidaView.as_view(), name="entrada_rapida"),
    path("lotes/",  EntradaLotesView.as_view(),  name="entrada_lotes"),
]