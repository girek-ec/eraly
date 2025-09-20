from apps.groups.models import Grupo
from apps.groups.services import kpis_lote

def resumen_por_lotes():
    data = []
    for g in Grupo.objects.all():
        data.append({"grupo": g, **kpis_lote(g)})
    return data
