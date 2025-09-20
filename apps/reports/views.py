from django.shortcuts import render

def kpis(request):
    """
    Página placeholder para KPIs generales.
    No depende de ningún modelo, evita errores de importación.
    """
    return render(request, "reports/kpis.html", {})

def report_produccion(request):
    """
    Página placeholder para el reporte de producción.
    Tampoco depende de modelos.
    """
    return render(request, "reports/report_produccion.html", {})
