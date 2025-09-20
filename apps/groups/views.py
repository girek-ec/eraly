from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.db import transaction
from django.views.decorators.http import require_POST
from django.db.models import Count, Sum, Q
from django.contrib import messages

from apps.animals.models import Hembra, Macho, Individuo

import datetime

from .forms import (
    GrupoForm,
    ChecklistSelectorForm,
    ChecklistHistFilterForm,
)
from .models import (
    Grupo,
    ChecklistTemplate, ChecklistItem,
    DailyChecklistMark,
    GroupActionLog,
)

# ----------------------- Utils -----------------------

def _gen_codigo(prefix="G"):
    today = timezone.localdate().strftime("%y%m%d")
    base = f"{prefix}-{today}"
    i = 1
    codigo = base
    while Grupo.objects.filter(codigo=codigo).exists():
        i += 1
        codigo = f"{base}-{i}"
    return codigo

def _parse_fecha(s: str):
    if not s:
        return timezone.localdate()
    try:
        return datetime.date.fromisoformat(s)
    except ValueError:
        return timezone.localdate()

def _model_for_group(grupo):
    t = (grupo.tipo or "").upper()
    if t == "HEMBRAS":
        return Hembra
    if t == "MACHOS":
        return Macho
    return Individuo

def _search_filter(qs, q):
    if not q:
        return qs
    return qs.filter(Q(codigo__icontains=q) | Q(registro__icontains=q) | Q(nombre__icontains=q))

# --------------------- Checklist helpers ---------------------

def _seed_default_template():
    tpl, _ = ChecklistTemplate.objects.get_or_create(
        nombre="Checklist diario",
        defaults={"frecuencia": "DIARIA", "activo": True},
    )
    if tpl.items.count() == 0:
        base = [
            "Alimento entregado (kg totales / kg/cabeza)*",
            "Agua (flujo/bebederos)",
            "Recorrido sanitario (cojera/tos/diarrea)",
            "Bajas registradas (cantidad)*",
            "Aislamientos / tratamientos realizados",
            "Ambiente (°C / %HR / ventilación)*",
            "Limpieza puntual (pasillos/bebederos/comederos)",
            "Observaciones",
        ]
        numeric_idx = {1, 4, 6}
        for i, txt in enumerate(base, start=1):
            ChecklistItem.objects.get_or_create(
                template=tpl, orden=i,
                defaults={"texto": txt, "es_numero": i in numeric_idx},
            )
    return tpl

def _ensure_marks_for_today(grupo, template, fecha, turno):
    for item in template.items.all():
        DailyChecklistMark.objects.get_or_create(
            grupo=grupo, template=template, item=item,
            fecha=fecha, turno=turno
        )

# --------------------- Checklist views ---------------------

def checklist_select(request):
    gid = request.GET.get("grupo")
    if gid:
        try:
            gid = int(gid)
            base = reverse("groups:checklist_hoy_default", args=[gid])
            qs = request.GET.urlencode()
            return redirect(f"{base}?{qs}" if qs else base)
        except (TypeError, ValueError):
            pass

    grupo = Grupo.objects.order_by("codigo", "id").first()
    if not grupo:
        return redirect("groups:list")

    base = reverse("groups:checklist_hoy_default", args=[grupo.id])
    qs = request.GET.urlencode()
    return redirect(f"{base}?{qs}" if qs else base)

@transaction.atomic
def checklist_hoy(request, grupo_id, plantilla_id):
    selected_gid = request.GET.get("grupo")
    turno = request.GET.get("turno", "AM")
    if turno not in ("AM", "PM"):
        turno = "AM"
    fecha = _parse_fecha(request.GET.get("fecha"))

    if selected_gid and str(selected_gid) != str(grupo_id):
        try:
            new_gid = int(selected_gid)
        except ValueError:
            new_gid = grupo_id
        url = reverse("groups:checklist_hoy", args=[new_gid, plantilla_id])
        return redirect(f"{url}?turno={turno}&fecha={fecha.isoformat()}")

    grupo = get_object_or_404(Grupo, pk=grupo_id)
    try:
        template = ChecklistTemplate.objects.get(pk=plantilla_id)
    except ChecklistTemplate.DoesNotExist:
        return redirect("groups:checklist_hoy_default", grupo_id=grupo.id)

    _ensure_marks_for_today(grupo, template, fecha, turno)

    if request.method == "POST":
        for item in template.items.order_by("orden"):
            prefix = f"item_{item.id}"
            done = request.POST.get(f"{prefix}_done") == "on"
            obs = (request.POST.get(f"{prefix}_obs") or "").strip()
            val = request.POST.get(f"{prefix}_val")

            mark = DailyChecklistMark.objects.get(
                grupo=grupo, template=template, item=item,
                fecha=fecha, turno=turno
            )
            mark.done = done
            mark.observacion = obs
            if item.es_numero:
                try:
                    mark.valor_numerico = float(val) if val not in (None, "") else None
                except ValueError:
                    mark.valor_numerico = None
            else:
                mark.valor_numerico = None
            mark.save()

        return redirect(f"{request.path}?grupo={grupo.id}&turno={turno}&fecha={fecha.isoformat()}")

    marks = (DailyChecklistMark.objects
             .filter(grupo=grupo, template=template, fecha=fecha, turno=turno)
             .select_related("item").order_by("item__orden"))

    selector_form = ChecklistSelectorForm(initial={
        "grupo": grupo.id, "turno": turno, "fecha": fecha
    })

    return render(request, "groups/checklist_hoy.html", {
        "grupo": grupo,
        "template": template,
        "marks": marks,
        "turno": turno,
        "hoy": fecha,
        "selector": selector_form,
    })

def checklist_hoy_default(request, grupo_id):
    grupo = get_object_or_404(Grupo, pk=grupo_id)
    template = ChecklistTemplate.objects.filter(activo=True).order_by("id").first()
    if template is None:
        template = _seed_default_template()

    qs = []
    turno = request.GET.get("turno")
    fecha = request.GET.get("fecha")
    if turno in ("AM", "PM"):
        qs.append(f"turno={turno}")
    if fecha:
        qs.append(f"fecha={fecha}")
    suffix = ("?" + "&".join(qs)) if qs else ""
    return redirect(f"{reverse('groups:checklist_hoy', args=[grupo.id, template.id])}{suffix}")

def checklist_historial(request):
    form = ChecklistHistFilterForm(request.GET or None)
    rows = (DailyChecklistMark.objects
            .values("grupo_id","grupo__codigo","template_id","template__nombre","fecha","turno")
            .annotate(total=Count("id"), hechos=Sum(1, filter=Q(done=True)))
            .order_by("-fecha","-turno","grupo__codigo"))

    if form.is_valid():
        g = form.cleaned_data.get("grupo")
        d = form.cleaned_data.get("desde")
        h = form.cleaned_data.get("hasta")
        if g:
            rows = rows.filter(grupo_id=g.id)
        if d:
            rows = rows.filter(fecha__gte=d)
        if h:
            rows = rows.filter(fecha__lte=h)

    return render(request, "groups/checklist_hist.html", {"rows": rows, "form": form})

@require_POST
def toggle_marca(request, marca_id):
    mark = get_object_or_404(DailyChecklistMark, pk=marca_id)
    mark.done = not mark.done
    mark.save(update_fields=["done"])
    if request.headers.get("HX-Request") == "true":
        return render(request, "groups/_marca_row.html", {"m": mark})
    return redirect("groups:checklist_hoy_default", grupo_id=mark.grupo_id)

# ---------------------- CRUD de Grupos ----------------------

class GruposListView(ListView):
    model = Grupo
    template_name = "groups/grupos_list.html"
    context_object_name = "items"

class GrupoCreateView(CreateView):
    model = Grupo
    form_class = GrupoForm
    template_name = "groups/grupo_form.html"
    success_url = reverse_lazy("groups:list")

class GrupoUpdateView(UpdateView):
    model = Grupo
    form_class = GrupoForm
    template_name = "groups/grupo_form.html"
    success_url = reverse_lazy("groups:list")

class GrupoDeleteView(DeleteView):
    model = Grupo
    template_name = "groups/grupo_confirm_delete.html"
    success_url = reverse_lazy("groups:list")

class GrupoDetailView(DetailView):
    model = Grupo
    template_name = "groups/grupo_detail.html"
    context_object_name = "grupo"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        g: Grupo = self.object

        # ⚠️ Usa los related_name definidos en tus modelos (FK)
        if g.tipo == "HEMBRAS":
            members = g.hembras_fk.all().order_by("codigo")
            tipo_label = "Hembras"
        elif g.tipo == "MACHOS":
            members = g.machos_fk.all().order_by("codigo")
            tipo_label = "Machos"
        else:
            members = g.individuos_fk.all().order_by("codigo")
            tipo_label = "Individuos"

        # (Opcional) logs
        logs = getattr(g, "action_logs", GroupActionLog.objects.none()).all().select_related("usuario").order_by("-fecha")

        ctx.update({
            "members": members,
            "tipo_label": tipo_label,
            "action_logs": logs,
        })
        return ctx

def grupo_history(request, pk):
    grupo = get_object_or_404(Grupo, pk=pk)
    logs = grupo.action_logs.all().select_related("usuario")
    return render(request, "groups/grupo_history.html", {"grupo": grupo, "logs": logs})

# ------------------ Crear grupo desde selección ------------------

@require_POST
def crear_grupo_desde_seleccion(request, tipo: str):
    tipo = (tipo or "").upper()
    ids = request.POST.getlist("ids")
    if not ids:
        messages.error(request, "No seleccionaste elementos.")
        return redirect(request.META.get("HTTP_REFERER", reverse("groups:list")))

    g = Grupo.objects.create(
        codigo=_gen_codigo("G"),
        tipo=tipo,
        fase="REC",
        fecha_inicio=timezone.localdate(),
    )

    num = 0
    if tipo == "HEMBRAS":
        qs = Hembra.objects.filter(id__in=ids)
        qs.update(grupo_animal=g)
        num = qs.count()
    elif tipo == "MACHOS":
        qs = Macho.objects.filter(id__in=ids)
        qs.update(grupo_animal=g)
        num = qs.count()
    elif tipo == "INDIVIDUOS":
        qs = Individuo.objects.filter(id__in=ids)
        qs.update(grupo_animal=g)
        num = qs.count()
    else:
        g.delete()
        messages.error(request, "Tipo de grupo inválido.")
        return redirect(request.META.get("HTTP_REFERER", reverse("groups:list")))

    g.animales_iniciales = num
    g.animales_actuales = num
    g.save(update_fields=["animales_iniciales", "animales_actuales"])

    messages.success(request, f"Grupo {g.codigo} creado con {num} miembros.")
    return redirect("groups:detail", pk=g.pk)

# -------------------- Gestión de miembros (FK) --------------------

def grupo_members_add(request, pk):
    """
    Lista candidatos (de la misma clase) que aún NO pertenecen a este grupo.
    POST: asigna por FK (grupo_animal) a este grupo.
    """
    grupo = get_object_or_404(Grupo, pk=pk)
    Model = _model_for_group(grupo)

    # Candidatos: activos y que NO están en este grupo
    base = Model.objects.all()
    if hasattr(Model, "activo"):
        base = base.filter(activo=True)

    candidatos = base.exclude(grupo_animal=grupo)

    q = (request.GET.get("q") or "").strip()
    candidatos = _search_filter(candidatos, q).order_by("codigo")[:1000]

    if request.method == "POST":
        ids = request.POST.getlist("ids")
        if not ids:
            messages.info(request, "No seleccionaste ningún miembro.")
            return redirect("groups:members_add", pk=grupo.id)

        Model.objects.filter(id__in=ids).update(grupo_animal=grupo)
        # refresca conteo
        if grupo.tipo == "HEMBRAS":
            grupo.animales_actuales = grupo.hembras_fk.filter(activa=True).count()
        elif grupo.tipo == "MACHOS":
            grupo.animales_actuales = grupo.machos_fk.filter(activo=True).count()
        else:
            grupo.animales_actuales = grupo.individuos_fk.filter(activo=True).count()
        if not grupo.animales_iniciales:
            grupo.animales_iniciales = grupo.animales_actuales
        grupo.save(update_fields=["animales_actuales", "animales_iniciales"])

        messages.success(request, f"Se añadieron {len(ids)} miembro(s) al grupo {grupo.codigo}.")
        return redirect("groups:detail", pk=grupo.id)

    return render(request, "groups/grupo_members_add.html", {
        "grupo": grupo,
        "candidatos": candidatos,
        "q": q,
        "tipo_label": grupo.get_tipo_display() if hasattr(grupo, "get_tipo_display") else grupo.tipo,
    })

@require_POST
def grupo_member_remove(request, pk, animal_id):
    """
    Quita un miembro del grupo (FK -> None).
    """
    grupo = get_object_or_404(Grupo, pk=pk)
    Model = _model_for_group(grupo)
    obj = get_object_or_404(Model, pk=animal_id)

    Model.objects.filter(pk=obj.pk, grupo_animal=grupo).update(grupo_animal=None)

    # refresca conteo
    if grupo.tipo == "HEMBRAS":
        grupo.animales_actuales = grupo.hembras_fk.filter(activa=True).count()
    elif grupo.tipo == "MACHOS":
        grupo.animales_actuales = grupo.machos_fk.filter(activo=True).count()
    else:
        grupo.animales_actuales = grupo.individuos_fk.filter(activo=True).count()
    grupo.save(update_fields=["animales_actuales"])

    messages.success(request, f"{obj.codigo} fue retirado del grupo.")
    return redirect("groups:detail", pk=grupo.id)

@require_POST
def grupo_members_bulk_remove(request, pk):
    """
    Quita varios miembros (FK -> None). Espera inputs name='ids'.
    """
    grupo = get_object_or_404(Grupo, pk=pk)
    Model = _model_for_group(grupo)
    ids = request.POST.getlist("ids")
    if not ids:
        messages.info(request, "No seleccionaste ningún miembro para retirar.")
        return redirect("groups:detail", pk=grupo.id)

    Model.objects.filter(id__in=ids, grupo_animal=grupo).update(grupo_animal=None)

    if grupo.tipo == "HEMBRAS":
        grupo.animales_actuales = grupo.hembras_fk.filter(activa=True).count()
    elif grupo.tipo == "MACHOS":
        grupo.animales_actuales = grupo.machos_fk.filter(activo=True).count()
    else:
        grupo.animales_actuales = grupo.individuos_fk.filter(activo=True).count()
    grupo.save(update_fields=["animales_actuales"])

    messages.success(request, f"Se retiraron {len(ids)} miembro(s) del grupo.")
    return redirect("groups:detail", pk=grupo.id)
