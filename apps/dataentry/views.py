# apps/dataentry/views.py
from django.views.generic import TemplateView

class EntradaRapidaView(TemplateView):
    template_name = "dataentry/entrada_rapida.html"

class EntradaLotesView(TemplateView):
    template_name = "dataentry/entrada_lotes.html"
