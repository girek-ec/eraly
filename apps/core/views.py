
from django.views.generic import TemplateView
from datetime import date
class HomeView(TemplateView):
    template_name = "ui/home_menu.html"
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["today"] = date.today()
        # Ejemplo KPIs mock
        ctx["kpis"] = {
            "hembras_activas": 120,
            "hembras_prenadas": 85,
            "tasa_partos": 88.5,
            "destetados_por_cerda": 11.8,
            "ica_engorde": 2.6,
        }
        # Series demo
        ctx["series_prod"] = [
            {"periodo": "Jan", "partos": 52, "destetados": 580},
            {"periodo": "Feb", "partos": 49, "destetados": 560},
            {"periodo": "Mar", "partos": 55, "destetados": 615},
            {"periodo": "Abr", "partos": 60, "destetados": 670},
        ]
        return ctx
