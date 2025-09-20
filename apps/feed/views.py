# apps/feed/views.py
from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView
from django.shortcuts import redirect, render, get_object_or_404

from .models import Unidad, Nutriente, Ingrediente, Racion, FeedDelivery, FeedKardex, MovimientoAlimentoGrupo
from .forms import (
    UnidadForm, NutrienteForm,
    IngredienteForm, IngredienteNutrienteFormSet,
    RacionForm, RacionItemFormSet, RacionRestriccionFormSet,
    MovimientoAlimentoGrupoForm,
)

class FeedHomeView(TemplateView):
    template_name = "feed/home.html"


# ------- Entrada de alimento en grupo
class EntradaAlimentoGrupoCreateView(CreateView):
    form_class = MovimientoAlimentoGrupoForm
    template_name = "feed/entrada_grupo.html"
    success_url = reverse_lazy("feed:home")


# ------- Unidades
class UnidadList(ListView):
    model = Unidad
    template_name = "feed/unidades_list.html"
    context_object_name = "items"

class UnidadCreate(CreateView):
    model = Unidad
    form_class = UnidadForm
    template_name = "feed/unidades_form.html"
    success_url = reverse_lazy("feed:unidades-list")

class UnidadUpdate(UpdateView):
    model = Unidad
    form_class = UnidadForm
    template_name = "feed/unidades_form.html"
    success_url = reverse_lazy("feed:unidades-list")

class UnidadDelete(DeleteView):
    model = Unidad
    template_name = "feed/confirm_delete.html"
    success_url = reverse_lazy("feed:unidades-list")


# ------- Nutrientes
class NutrienteList(ListView):
    model = Nutriente
    template_name = "feed/nutrientes_list.html"
    context_object_name = "items"

class NutrienteCreate(CreateView):
    model = Nutriente
    form_class = NutrienteForm
    template_name = "feed/nutrientes_form.html"
    success_url = reverse_lazy("feed:nutrientes-list")

class NutrienteUpdate(UpdateView):
    model = Nutriente
    form_class = NutrienteForm
    template_name = "feed/nutrientes_form.html"
    success_url = reverse_lazy("feed:nutrientes-list")

class NutrienteDelete(DeleteView):
    model = Nutriente
    template_name = "feed/confirm_delete.html"
    success_url = reverse_lazy("feed:nutrientes-list")


# ------- Ingredientes (con composición)
class IngredienteList(ListView):
    model = Ingrediente
    template_name = "feed/ingredientes_list.html"
    context_object_name = "items"

def ingrediente_create(request):
    if request.method == "POST":
        form = IngredienteForm(request.POST)
        formset = IngredienteNutrienteFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            obj = form.save()
            formset.instance = obj
            formset.save()
            return redirect("feed:ingredientes-list")
    else:
        form = IngredienteForm()
        formset = IngredienteNutrienteFormSet()
    return render(request, "feed/ingredientes_form.html", {"form": form, "formset": formset})

def ingrediente_update(request, pk):
    obj = get_object_or_404(Ingrediente, pk=pk)
    if request.method == "POST":
        form = IngredienteForm(request.POST, instance=obj)
        formset = IngredienteNutrienteFormSet(request.POST, instance=obj)  # OJO: request.POST
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            return redirect("feed:ingredientes-list")
    else:
        form = IngredienteForm(instance=obj)
        formset = IngredienteNutrienteFormSet(instance=obj)
    return render(request, "feed/ingredientes_form.html", {"form": form, "formset": formset})

class IngredienteDelete(DeleteView):
    model = Ingrediente
    template_name = "feed/confirm_delete.html"
    success_url = reverse_lazy("feed:ingredientes-list")




# ------- Raciones (ESTO FALTABA A NIVEL DE MÓDULO)
class RacionList(ListView):
    model = Racion
    template_name = "feed/raciones_list.html"
    context_object_name = "items"

def racion_create(request):
    if request.method == "POST":
        form = RacionForm(request.POST)
        items = RacionItemFormSet(request.POST)
        rest = RacionRestriccionFormSet(request.POST)
        if form.is_valid() and items.is_valid() and rest.is_valid():
            r = form.save()
            items.instance = r
            rest.instance = r
            items.save(); rest.save()
            if hasattr(r, "calcular_precio"):
                r.precio = r.calcular_precio()
                r.save(update_fields=["precio"])
            return redirect("feed:raciones-list")
    else:
        form = RacionForm()
        items = RacionItemFormSet()
        rest = RacionRestriccionFormSet()
    return render(request, "feed/raciones_form.html", {"form": form, "items": items, "rest": rest})

def racion_update(request, pk):
    r = get_object_or_404(Racion, pk=pk)
    if request.method == "POST":
        form = RacionForm(request.POST, instance=r)
        items = RacionItemFormSet(request.POST, instance=r)
        rest = RacionRestriccionFormSet(request.POST, instance=r)
        if form.is_valid() and items.is_valid() and rest.is_valid():
            form.save(); items.save(); rest.save()
            if hasattr(r, "calcular_precio"):
                r.precio = r.calcular_precio()
                r.save(update_fields=["precio"])
            return redirect("feed:raciones-list")
    else:
        form = RacionForm(instance=r)
        items = RacionItemFormSet(instance=r)
        rest = RacionRestriccionFormSet(instance=r)
    return render(request, "feed/raciones_form.html", {"form": form, "items": items, "rest": rest})

class RacionDelete(DeleteView):
    model = Racion
    template_name = "feed/confirm_delete.html"
    success_url = reverse_lazy("feed:raciones-list")



# -------   ENTREGA DE COMIDA )

class FeedDeliveryCreate(CreateView):
    model = FeedDelivery
    fields = ["fecha","turno","lote","racion","kg_totales","cabezas_dia","observacion"]
    template_name = "feed/delivery_form.html"
    success_url = reverse_lazy("feed:delivery_list")

    def get_initial(self):
        ini = super().get_initial()
        gid = self.request.GET.get("grupo")
        turno = self.request.GET.get("turno")
        if gid:
            ini["lote"] = gid
        if turno in ("AM","PM"):
            ini["turno"] = turno
        return ini

class FeedDeliveryList(ListView):
    model = FeedDelivery
    template_name = "feed/delivery_list.html"
    context_object_name = "items"

class FeedKardexList(ListView):
    model = FeedKardex
    template_name = "feed/kardex_list.html"
    context_object_name = "items"

class MovimientoCreateView(CreateView):
    model = MovimientoAlimentoGrupo
    form_class = MovimientoAlimentoGrupoForm
    template_name = "feed/movimiento_form.html"
    success_url = reverse_lazy("feed:movimientos-list")  # o a donde prefieras