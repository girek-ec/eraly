from django.db.models import Sum
from apps.feed.models import FeedDelivery
from .models import Weighing

def kpis_lote(grupo):
    ini = grupo.animales_iniciales
    bajas = grupo.bajas.aggregate(total=Sum("cantidad"))["total"] or 0
    fin = grupo.animales_actuales or max(ini - bajas, 0)
    cabezas_prom = (ini + fin)/2 if ini and fin else max(ini, fin)

    cons_total = FeedDelivery.objects.filter(lote=grupo).aggregate(kg=Sum("kg_totales"))["kg"] or 0
    cons_cab = cons_total / cabezas_prom if cabezas_prom else 0

    p_ini = Weighing.objects.filter(lote=grupo).order_by("fecha").first()
    p_fin = Weighing.objects.filter(lote=grupo).order_by("-fecha").first()
    adg = fcr = 0
    if p_ini and p_fin and p_fin.fecha >= p_ini.fecha:
        dias = (p_fin.fecha - p_ini.fecha).days or 1
        adg = (p_fin.peso_promedio - p_ini.peso_promedio) / dias
        gan = max(p_fin.peso_promedio - p_ini.peso_promedio, 0)
        fcr = (cons_cab / gan) if gan else 0

    mort_pct = (bajas / (cabezas_prom or 1)) * 100

    return dict(
        poblacion_actual=fin,
        consumo_total_kg=cons_total,
        consumo_cab_kg=cons_cab,
        adg=adg,
        fcr=fcr,
        mortalidad_pct=mort_pct,
    )
