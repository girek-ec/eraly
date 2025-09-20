from django.db.models import Q
from django.views.generic import ListView, DetailView
from apps.groups.models import Grupo
from .models import *


class HembraList(ListView):
    model = Hembra
    template_name = "animals/hembras_list.html"
    context_object_name = "items"

class MachoList(ListView):
    model = Macho
    template_name = "animals/machos_list.html"
    context_object_name = "items"

class IndividuoList(ListView):
    model = Individuo
    template_name = "animals/individuos_list.html"
    context_object_name = "items"
    paginate_by = 50  # opcional


class SemenList(ListView):
    model = Semen
    template_name = "animals/semen_list.html"
    context_object_name = "items"


# apps/animals/views.py
from django.urls import reverse_lazy
from django.contrib import messages
from django.views.generic import CreateView, UpdateView, DeleteView
from .models import Hembra, Macho, Individuo, Semen
from .forms import HembraForm, MachoForm, IndividuoForm, SemenForm

# --- HEMBRAS ---
class HembraCreate(CreateView):
    model = Hembra
    form_class = HembraForm
    template_name = "ui/generic_form.html"
    success_url = reverse_lazy("animals:hembras_list")
    extra_context = {"title": "Añadir Hembra", "submit_label": "Guardar"}

    def form_valid(self, form):
        messages.success(self.request, "Hembra creada correctamente.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # ejemplo: si antes hacías {{ objeto.tags|split:"," }}
        texto = getattr(self.object, "tags", "") if hasattr(self, "object") else ""
        ctx["tags_list"] = [t for t in str(texto).split(",") if t]
        return ctx

class HembraUpdate(UpdateView):
    model = Hembra
    form_class = HembraForm
    template_name = "ui/generic_form.html"
    success_url = reverse_lazy("animals:hembras_list")
    extra_context = {"title": "Editar Hembra", "submit_label": "Actualizar"}

    def form_valid(self, form):
        messages.success(self.request, "Hembra actualizada.")
        return super().form_valid(form)

class HembraDelete(DeleteView):
    model = Hembra
    template_name = "ui/confirm_delete.html"
    success_url = reverse_lazy("animals:hembras_list")
    extra_context = {"title": "Eliminar Hembra"}



class HembraList(ListView):
    model = Hembra
    template_name = "animals/hembras_list.html"
    context_object_name = "items"

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get("q")
        g = self.request.GET.get("grupo")
        if q:
            qs = qs.filter(Q(codigo__icontains=q) | Q(registro__icontains=q) | Q(eid__icontains=q))
        if g and g.isdigit():
            qs = qs.filter(grupo_animal_id=int(g))
        return qs.order_by("-fecha_entrada","codigo")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["grupos"] = Grupo.objects.all().order_by("-fecha_inicio")
        return ctx


# --- MACHOS ---
class MachoCreate(CreateView):
    model = Macho
    form_class = MachoForm
    template_name = "ui/generic_form.html"
    success_url = reverse_lazy("animals:machos_list")
    extra_context = {"title": "Añadir Macho", "submit_label": "Guardar"}

class MachoUpdate(UpdateView):
    model = Macho
    form_class = MachoForm
    template_name = "ui/generic_form.html"
    success_url = reverse_lazy("animals:machos_list")
    extra_context = {"title": "Editar Macho", "submit_label": "Actualizar"}

class MachoDelete(DeleteView):
    model = Macho
    template_name = "ui/confirm_delete.html"
    success_url = reverse_lazy("animals:machos_list")
    extra_context = {"title": "Eliminar Macho"}

# --- INDIVIDUOS ---
class IndividuoCreate(CreateView):
    model = Individuo
    form_class = IndividuoForm
    template_name = "ui/generic_form.html"
    success_url = reverse_lazy("animals:individuos_list")
    extra_context = {"title": "Añadir Individuo", "submit_label": "Guardar"}

class IndividuoUpdate(UpdateView):
    model = Individuo
    form_class = IndividuoForm
    template_name = "ui/generic_form.html"
    success_url = reverse_lazy("animals:individuos_list")
    extra_context = {"title": "Editar Individuo", "submit_label": "Actualizar"}

class IndividuoDelete(DeleteView):
    model = Individuo
    template_name = "ui/confirm_delete.html"
    success_url = reverse_lazy("animals:individuos_list")
    extra_context = {"title": "Eliminar Individuo"}


class IndividuoDetail(DetailView):
    model = Individuo
    template_name = "animals/individuo_detail.html"
    context_object_name = "ind"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ind: Individuo = self.object

        # Timeline de eventos (ordenado desc por fecha)
        eventos = []
        for qs, tipo in [
            (ind.eventos_pesajes.all(), "Pesaje"),
            (ind.eventos_tratamientos.all(), "Tratamiento"),
            (ind.eventos_mov_fase.all(), "Movimiento de fase"),
            (ind.eventos_transferencia.all(), "Transferencia"),
            (ind.eventos_mortalidades.all(), "Mortalidad"),
            (ind.eventos_ventas.all(), "Venta/Salida"),
        ]:
            for e in qs:
                eventos.append((e.fecha, tipo, e))
        eventos.sort(key=lambda x: (x[0], getattr(x[2], "id", 0)), reverse=True)

        ctx.update({
            "eventos": eventos,
            "hoy": timezone.localdate(),
        })
        return ctx




# --- SEMEN ---
class SemenCreate(CreateView):
    model = Semen
    form_class = SemenForm
    template_name = "ui/generic_form.html"
    success_url = reverse_lazy("animals:semen_list")
    extra_context = {"title": "Añadir Semen", "submit_label": "Guardar"}

class SemenUpdate(UpdateView):
    model = Semen
    form_class = SemenForm
    template_name = "ui/generic_form.html"
    success_url = reverse_lazy("animals:semen_list")
    extra_context = {"title": "Editar Semen", "submit_label": "Actualizar"}

class SemenDelete(DeleteView):
    model = Semen
    template_name = "ui/confirm_delete.html"
    success_url = reverse_lazy("animals:semen_list")
    extra_context = {"title": "Eliminar Semen"}





# apps/animals/views.py (añadir imports y vistas masivas de Individuos)
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.urls import reverse, reverse_lazy
from django.db import transaction
from django.utils import timezone
from django.views.generic import View, ListView, CreateView, UpdateView, DeleteView

from apps.groups.models import Grupo, GroupActionLog
from .models import Individuo, FASE_INDIVIDUO
from .forms import (
    IndividuoForm,
    PesajeIndForm, TratamientoIndForm, MovimientoFaseIndForm,
    MortalidadIndForm, TransferenciaIndForm, VentaIndForm
)
from django import forms


# ================
# Helpers internos
# ================
def _get_ids(req):
    ids = req.GET.getlist("ids") or req.POST.getlist("ids")
    return [i for i in ids if str(i).isdigit()]

def _refresh_group_counts(grupo):
    try:
        grupo.animales_actuales = grupo.individuos_fk.filter(activo=True).count()
        grupo.save(update_fields=["animales_actuales"])
    except Exception:
        pass


# ============================
# Bridge: desde grupo -> masivo
# ============================
from django.views.decorators.http import require_POST

@require_POST
def ind_bulk_from_group(request, grupo_id):
    grupo = get_object_or_404(Grupo, pk=grupo_id, tipo="INDIVIDUOS")
    ids = request.POST.getlist("ids")
    if not ids:
        ids = list(grupo.individuos_fk.values_list("id", flat=True))
    if not ids:
        return redirect("groups:detail", pk=grupo.id)

    accion = request.POST.get("accion") or ""
    if accion == "":
        messages.info(request, "Selecciona una acción para Individuos.")
        return redirect("groups:detail", pk=grupo.id)

    # Redirige por GET (ids + gid)
    qs = "&".join([f"ids={i}" for i in ids]) + f"&gid={grupo.id}"
    return redirect(f"{reverse('animals:ind_bulk_mass', args=[accion])}?{qs}")


# ============================
# Config campos por acción
# ============================
def _ind_bulk_fields_config(accion):
    """
    Devuelve:
      header_fields, row_fields, choices_by_field, row_numeric_fields, row_date_fields, header_date_fields
    """
    accion = (accion or "").lower()

    choices_by_field = {}
    row_numeric_fields = set()
    row_date_fields = {"fecha"}
    header_date_fields = {"fecha"}

    if accion == "pesaje":
        header_fields = ["fecha", "peso", "observacion"]
        row_fields    = ["fecha", "peso", "observacion"]
        row_numeric_fields.update({"peso"})

    elif accion == "tratamiento":
        # tipo (TRAT/VAC), producto, dosis, via
        header_fields = ["fecha", "tipo", "producto", "dosis", "via", "observacion"]
        row_fields    = ["fecha", "tipo", "producto", "dosis", "via", "observacion"]
        choices_by_field["tipo"] = [("TRAT", "Tratamiento"), ("VAC", "Vacunación")]

    elif accion == "mov_fase":
        # mover de fase A -> B, opcionalmente a grupo_destino
        header_fields = ["fecha", "desde_fase", "hacia_fase", "grupo_destino", "observacion"]
        row_fields    = ["fecha", "desde_fase", "hacia_fase", "grupo_destino", "observacion"]
        choices_by_field["desde_fase"] = list(FASE_INDIVIDUO)
        choices_by_field["hacia_fase"] = list(FASE_INDIVIDUO)
        # grupos INDIVIDUOS como choices
        grupos = Grupo.objects.filter(tipo="INDIVIDUOS").order_by("-fecha_inicio")
        choices_by_field["grupo_destino"] = [(g.id, g.codigo) for g in grupos]

    elif accion == "mortalidad":
        header_fields = ["fecha", "causa", "peso_aprox", "observacion"]
        row_fields    = ["fecha", "causa", "peso_aprox", "observacion"]
        choices_by_field["causa"] = [("ENF","Enfermedad"), ("ACC","Accidente"), ("OTR","Otros")]
        row_numeric_fields.update({"peso_aprox"})

    elif accion == "transferencia":
        # mover de grupo origen a destino, opcional fase_destino
        header_fields = ["fecha", "grupo_destino", "fase_destino", "observacion"]
        row_fields    = ["fecha", "grupo_destino", "fase_destino", "observacion"]
        grupos = Grupo.objects.filter(tipo="INDIVIDUOS").order_by("-fecha_inicio")
        choices_by_field["grupo_destino"] = [(g.id, g.codigo) for g in grupos]
        choices_by_field["fase_destino"] = list(FASE_INDIVIDUO)


    elif accion == "venta":

        header_fields = ["fecha", "destino", "peso", "precio", "observacion"]

        row_fields = ["fecha", "destino", "peso", "precio", "observacion"]

        row_numeric_fields.update({"peso"})

    else:
        header_fields = ["fecha", "observacion"]
        row_fields    = ["fecha", "observacion"]

    # limpia opciones vacías
    for k, vals in list(choices_by_field.items()):
        choices_by_field[k] = [(v, l) for (v, l) in vals if (str(v) != "" and v is not None)]

    return (header_fields, row_fields, choices_by_field,
            row_numeric_fields, row_date_fields, header_date_fields)


# ============================
# Vista masiva: Individuos
# ============================
class IndividuoBulkMassActionView(View):
    """
    GET  /animals/individuos/bulk/mass/<accion>/?ids=..&gid=<grupo_id>
    POST /animals/individuos/bulk/mass/<accion>/
    Template: templates/animals/ind_bulk_action_mass.html
    """
    ACTIONS = {
        "pesaje":        ("Pesaje (Individuos)", PesajeIndForm),
        "tratamiento":   ("Tratamiento/Vacunación", TratamientoIndForm),
        "mov_fase":      ("Movimiento de fase", MovimientoFaseIndForm),
        "mortalidad":    ("Mortalidad", MortalidadIndForm),
        "transferencia": ("Transferencia de grupo", TransferenciaIndForm),
        "venta":         ("Venta/Salida", VentaIndForm),
    }
    template_name = "animals/ind_bulk_action_mass.html"

    def get(self, request, accion):
        accion = (accion or "").lower()
        if accion not in self.ACTIONS:
            messages.error(request, "Acción masiva no válida para Individuos.")
            return redirect("animals:individuos_list")

        ids = _get_ids(request)
        if not ids:
            messages.error(request, "No hay individuos seleccionados.")
            return redirect("animals:individuos_list")

        title, _ = self.ACTIONS[accion]
        individuos = Individuo.objects.filter(id__in=ids, activo=True).order_by("codigo")

        (header_fields, row_fields, choices_by_field,
         row_numeric_fields, row_date_fields, header_date_fields) = _ind_bulk_fields_config(accion)

        ctx = {
            "accion": accion,
            "title": f"Acción masiva: {title}",
            "ids": ids,
            "individuos": individuos[:500],
            "total": individuos.count(),
            "grupo_id": request.GET.get("gid") or request.POST.get("gid"),
            "header_fields": header_fields,
            "row_fields": row_fields,
            "choices_by_field": choices_by_field,
            "row_numeric_fields": row_numeric_fields,
            "row_date_fields": row_date_fields,
            "header_date_fields": header_date_fields,
            "today": timezone.localdate(),
        }
        return render(request, self.template_name, ctx)

    @transaction.atomic
    def post(self, request, accion):
        accion = (accion or "").lower()
        if accion not in self.ACTIONS:
            messages.error(request, "Acción masiva no válida para Individuos.")
            return redirect("animals:individuos_list")

        ids = _get_ids(request)
        if not ids:
            messages.error(request, "No hay individuos seleccionados.")
            return redirect("animals:individuos_list")

        title, FormCls = self.ACTIONS[accion]
        (header_fields, row_fields, choices_by_field,
         row_numeric_fields, row_date_fields, header_date_fields) = _ind_bulk_fields_config(accion)

        # 1) Leer encabezado (defaults)
        header_defaults = {}
        for f in header_fields:
            val = (request.POST.get(f) or "").strip()
            header_defaults[f] = None if val == "" else val

        # >>> AÑADE ESTO: si falta fecha en el encabezado, usa hoy
        from django.utils import timezone
        if "fecha" in header_defaults and not header_defaults["fecha"]:
            header_defaults["fecha"] = timezone.localdate().isoformat()




        # 2) Iterar filas
        individuos = Individuo.objects.filter(id__in=ids, activo=True).order_by("codigo")
        aplicadas, fallidas, errores = 0, 0, []
        afectados = []

        # Si en transferencia el header no tiene destino y el usuario marcó "crear nuevo grupo",
        # podrías soportarlo aquí (omito por brevedad; este ejemplo usa un destino ya existente).
        # Si quieres, luego agregamos "crear_grupo" en el header y lo damos de alta antes del loop.

        for ind in individuos:
            include = request.POST.get(f"row-{ind.id}-include", "on") == "on"
            if not include:
                continue

            payload = {}
            for f in row_fields:
                key = f"row-{ind.id}-{f}"
                row_val = (request.POST.get(key) or "").strip()
                payload[f] = row_val if row_val != "" else header_defaults.get(f)

            try:
                if accion == "pesaje":
                    obj = FormCls(data={
                        "fecha": payload.get("fecha"),
                        "peso": payload.get("peso"),
                        "observacion": payload.get("observacion", ""),
                    })
                    if obj.is_valid():
                        ev = obj.save(commit=False)
                        ev.individuo = ind
                        u = getattr(request, "user", None)
                        if u and u.is_authenticated:
                            ev.creado_por = u
                        ev.save()
                        aplicadas += 1
                        afectados.append(ind.id)
                    else:
                        raise ValueError(obj.errors.as_json())

                elif accion == "tratamiento":
                    obj = FormCls(data={
                        "fecha": payload.get("fecha"),
                        "tipo": payload.get("tipo"),
                        "producto": payload.get("producto"),
                        "dosis": payload.get("dosis", ""),
                        "via": payload.get("via", ""),
                        "observacion": payload.get("observacion", ""),
                    })
                    if obj.is_valid():
                        ev = obj.save(commit=False)
                        ev.individuo = ind
                        u = getattr(request, "user", None)
                        if u and u.is_authenticated:
                            ev.creado_por = u
                        ev.save()
                        aplicadas += 1
                        afectados.append(ind.id)
                    else:
                        raise ValueError(obj.errors.as_json())

                elif accion == "mov_fase":
                    obj = FormCls(data={
                        "fecha": payload.get("fecha"),
                        "desde_fase": payload.get("desde_fase") or ind.fase,
                        "hacia_fase": payload.get("hacia_fase"),
                        "grupo_destino": payload.get("grupo_destino"),
                        "observacion": payload.get("observacion", ""),
                    })
                    if obj.is_valid():
                        ev = obj.save(commit=False)
                        ev.individuo = ind
                        u = getattr(request, "user", None)
                        if u and u.is_authenticated:
                            ev.creado_por = u
                        ev.save()  # actualiza fase / grupo en save()
                        aplicadas += 1
                        afectados.append(ind.id)
                    else:
                        raise ValueError(obj.errors.as_json())

                elif accion == "mortalidad":
                    obj = FormCls(data={
                        "fecha": payload.get("fecha"),
                        "causa": payload.get("causa"),
                        "peso_aprox": payload.get("peso_aprox"),
                        "observacion": payload.get("observacion", ""),
                    })
                    if obj.is_valid():
                        ev = obj.save(commit=False)
                        ev.individuo = ind
                        u = getattr(request, "user", None)
                        if u and u.is_authenticated:
                            ev.creado_por = u
                        ev.save()  # desactiva y saca del grupo
                        aplicadas += 1
                        afectados.append(ind.id)
                    else:
                        raise ValueError(obj.errors.as_json())

                elif accion == "transferencia":
                    # grupo_origen es el actual del individuo
                    obj = FormCls(data={
                        "fecha": payload.get("fecha"),
                        "grupo_origen": ind.grupo_animal.id if ind.grupo_animal else None,
                        "grupo_destino": payload.get("grupo_destino"),
                        "fase_destino": payload.get("fase_destino"),
                        "observacion": payload.get("observacion", ""),
                    })
                    if obj.is_valid():
                        ev = obj.save(commit=False)
                        ev.individuo = ind
                        u = getattr(request, "user", None)
                        if u and u.is_authenticated:
                            ev.creado_por = u
                        ev.save()  # mueve de grupo y opcionalmente cambia fase
                        aplicadas += 1
                        afectados.append(ind.id)
                    else:
                        raise ValueError(obj.errors.as_json())


                elif accion == "venta":

                    obj = FormCls(data={

                        "fecha": payload.get("fecha"),

                        "destino": payload.get("destino", ""),

                        "peso": payload.get("peso"),

                        "precio": payload.get("precio"),

                        "observacion": payload.get("observacion", ""),

                    })

                    if obj.is_valid():

                        ev = obj.save(commit=False)

                        ev.individuo = ind

                        u = getattr(request, "user", None)

                        if u and u.is_authenticated:
                            ev.creado_por = u

                        ev.save()  # desactiva y saca del grupo (si luego agregas lógica en save())

                        aplicadas += 1

                        afectados.append(ind.id)

                    else:

                        raise ValueError(obj.errors.as_json())

            except Exception as e:
                fallidas += 1
                errores.append(f"{ind.codigo}: {e}")

        # 3) Log de grupo
        gid = request.POST.get("gid")
        if gid and str(gid).isdigit():
            try:
                grupo = get_object_or_404(Grupo, pk=int(gid))
                GroupActionLog.objects.create(
                    grupo=grupo,
                    accion=accion.upper() if accion != "mov_fase" else "MOV_FASE",
                    fecha=timezone.now(),
                    usuario=request.user if getattr(request, "user", None) and request.user.is_authenticated else None,
                    n_animales=len(afectados),
                    payload={
                        "header": header_defaults,
                        "afectados_ids": afectados,
                        "fallidas": fallidas,
                        "errores": errores[:8],
                    },
                )
                # refresca conteo si aplica
                _refresh_group_counts(grupo)
            except Exception:
                pass

        if aplicadas:
            messages.success(request, f"{aplicadas} {title} aplicados.")
        if fallidas:
            messages.warning(request, f"{fallidas} no se pudieron crear.")
            if errores:
                messages.info(request, " | ".join(errores[:8]))

        if gid and str(gid).isdigit():
            return redirect("groups:detail", pk=int(gid))
        return redirect("animals:individuos_list")

