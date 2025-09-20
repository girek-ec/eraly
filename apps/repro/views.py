# apps/repro/views.py
# =========================================================
# IMPORTS BÁSICOS
# =========================================================
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, CreateView, View
from django.urls import reverse_lazy, reverse
from django.utils import timezone
from django.contrib import messages
from django.views.decorators.http import require_http_methods, require_POST
from django.db import transaction
from django import forms  # usado para detectar ChoiceField de forms

from apps.animals.models import Hembra, Individuo, FASE_INDIVIDUO
from apps.groups.models import Grupo, GroupActionLog  # log de acciones en grupo

from .models import (
    IngresoHembra, Servicio, ChequeoGestacion, MovimientoHembra,
    Parto, Destete, CondicionCorporal, EventoSalud
)
from .forms import (
    IngresoForm, ServicioForm, ChequeoForm, MovimientoForm,
    PartoForm, DesteteForm, BCSForm, SaludForm,HembraDesteteBulkHeaderForm, HembraDesteteRowForm
)

# =========================================================
# 1) HELPERS: TIPOS DE FIELDS Y COALESCE
# =========================================================
# Estos imports permiten inspeccionar los tipos de fields del modelo
from django.db.models import (
    CharField, TextField, BooleanField,
    IntegerField, PositiveIntegerField, FloatField,
    ForeignKey,   # 🔧 NECESARIO para detectar FK y asignar *_id
)

def _coalesce_field_value(model_instance, field_name, value):
    """
    Normaliza el valor según el tipo y nullabilidad del field:
      - Si el field permite NULL (null=True), retorna el valor tal cual.
      - Si NO permite NULL y value es None:
          * Char/Text  -> ""
          * Boolean    -> False
          * Numéricos  -> 0
          * Otros      -> None (ajusta si necesitas otro default)
    """
    try:
        field = model_instance._meta.get_field(field_name)
    except Exception:
        return value  # si no existe el field, no tocamos

    if getattr(field, "null", False):
        return value  # puede ser None

    if value is None:
        if isinstance(field, (CharField, TextField)):
            return ""
        if isinstance(field, BooleanField):
            return False
        if isinstance(field, (IntegerField, PositiveIntegerField, FloatField)):
            return 0
        return value
    return value


# 🔧 Helper centralizado: asigna a un objeto de modelo manejando FKs, numéricos, etc.
def _assign_field_value(obj, field_name, raw_value):
    """
    Asigna un valor 'raw' a obj.<field_name> con reglas:
      - Si el field es ForeignKey -> asigna a <field_name>_id (acepta ''/None como NULL)
      - Si es entero/float -> intenta convertir; respeta nullabilidad
      - En otros casos -> usa _coalesce_field_value
    """
    # Si el atributo no existe, salimos silenciosamente
    if not hasattr(obj, field_name):
        return

    # Intentamos inspeccionar el Field real
    try:
        field = obj._meta.get_field(field_name)
    except Exception:
        # Sin inspección, asignamos tal cual (fallback)
        setattr(obj, field_name, raw_value)
        return

    # --- ForeignKey: usar *_id y aceptar string/int/uuid ---
    if isinstance(field, ForeignKey):
        if raw_value in (None, "", "None"):
            setattr(obj, f"{field_name}_id", None)
        else:
            # Si tu PK es entero, int() funcionará; si es UUID, cae al except
            try:
                setattr(obj, f"{field_name}_id", int(raw_value))
            except (TypeError, ValueError):
                setattr(obj, f"{field_name}_id", raw_value)
        return

    # --- Numéricos: intentar cast y respetar null=True ---
    if isinstance(field, (IntegerField, PositiveIntegerField)):
        if raw_value in (None, ""):
            val = None
        else:
            try:
                val = int(raw_value)
            except (TypeError, ValueError):
                val = None
        setattr(obj, field_name, _coalesce_field_value(obj, field_name, val))
        return

    if isinstance(field, FloatField):
        if raw_value in (None, ""):
            val = None
        else:
            try:
                val = float(raw_value)
            except (TypeError, ValueError):
                val = None
        setattr(obj, field_name, _coalesce_field_value(obj, field_name, val))
        return

    # --- Cualquier otro tipo ---
    setattr(obj, field_name, _coalesce_field_value(obj, field_name, raw_value))


# =========================================================
# 2) FICHA / EVENTOS INDIVIDUALES
# =========================================================

class HembraDetalleView(DetailView):
    model = Hembra
    template_name = "repro/hembra_detalle.html"
    context_object_name = "hembra"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        h = self.object
        ultimo_serv = h.ev_servicios.order_by("-fecha").first()
        fpp = ultimo_serv.fpp if ultimo_serv else None
        ultimo_parto = h.ev_partos.order_by("-fecha").first()
        ultimo_destete = h.ev_destetes.order_by("-fecha").first()

        # Timeline unificado de eventos
        eventos = []
        for qs, tipo in [
            (h.ev_ingresos.all(), "Ingreso"),
            (h.ev_servicios.all(), "Servicio"),
            (h.ev_chequeos.all(), "Chequeo"),
            (h.ev_movimientos.all(), "Movimiento"),
            (h.ev_partos.all(), "Parto"),
            (h.ev_destetes.all(), "Destete"),
            (h.ev_bcs.all(), "BCS"),
            (h.ev_salud.all(), "Salud"),
        ]:
            for e in qs:
                eventos.append((e.fecha, tipo, e))
        eventos.sort(key=lambda x: x[0], reverse=True)

        ctx.update({
            "kpi_fpp": fpp,
            "kpi_partos_previos": h.partos_previos or 0,
            "kpi_ultimo_parto": ultimo_parto.fecha if ultimo_parto else None,
            "kpi_ultimo_destete": ultimo_destete.fecha if ultimo_destete else None,
            "eventos": eventos,
        })
        return ctx


class BaseNuevoEvento(CreateView):
    template_name = "repro/evento_form.html"

    def get_success_url(self):
        return reverse_lazy("repro:hembra_detalle", args=[self.kwargs["hembra_id"]])

    def dispatch(self, request, *args, **kwargs):
        self.hembra = get_object_or_404(Hembra, pk=kwargs["hembra_id"])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        # Vincula la hembra y opcionalmente el usuario que crea
        obj = form.save(commit=False)
        obj.hembra = self.hembra
        user = getattr(self.request, "user", None)
        if user and user.is_authenticated and hasattr(obj, "creado_por"):
            obj.creado_por = user
        obj.save()  # Cada modelo puede actualizar estado en save()
        return redirect(self.get_success_url())


class NuevoIngreso(BaseNuevoEvento):
    model = IngresoHembra
    form_class = IngresoForm
    extra_context = {"titulo": "Ingreso / Adaptación", "icono": "🛬"}


class NuevoServicio(BaseNuevoEvento):
    model = Servicio
    form_class = ServicioForm
    extra_context = {"titulo": "Servicio (IA/Monta)", "icono": "💉"}


class NuevoChequeo(BaseNuevoEvento):
    model = ChequeoGestacion
    form_class = ChequeoForm
    extra_context = {"titulo": "Chequeo de gestación", "icono": "🩺"}


class NuevoMovimiento(BaseNuevoEvento):
    model = MovimientoHembra
    form_class = MovimientoForm
    extra_context = {"titulo": "Movimiento de hembra", "icono": "🚚"}


class NuevoParto(BaseNuevoEvento):
    model = Parto
    form_class = PartoForm
    extra_context = {"titulo": "Parto", "icono": "👶🐖"}


class NuevoDestete(BaseNuevoEvento):
    model = Destete
    form_class = DesteteForm
    extra_context = {"titulo": "Destete", "icono": "📦"}


class NuevoBCS(BaseNuevoEvento):
    model = CondicionCorporal
    form_class = BCSForm
    extra_context = {"titulo": "Condición corporal (BCS)", "icono": "⚖️"}


class NuevoSalud(BaseNuevoEvento):
    model = EventoSalud
    form_class = SaludForm
    extra_context = {"titulo": "Evento de salud", "icono": "➕"}


# =========================================================
# 3) HELPERS: CAMBIOS DE ESTADO (post-guardar evento)
# =========================================================

def _apply_estado_servicio(h, data):
    h.estado = "SERVIDA"
    h.save(update_fields=["estado"])

def _apply_estado_chequeo(h, data):
    res = str(data.get("resultado") or "").upper()
    if "GEST" in res:
        h.estado = "GESTACION"
    elif "VAC" in res:
        h.estado = "VACIA"
    h.save(update_fields=["estado"])

def _apply_estado_mov(h, data):
    destino = (data.get("hacia") or "").upper()
    mapa = {
        "GESTACION": "GESTACION",
        "MATERNIDAD": "PREPARTO",
        "LACTANCIA": "LACTANCIA",
        "CUARENTENA": "ADAPTACION",
        "ADAPTACION": "ADAPTACION",
    }
    h.estado = mapa.get(destino, h.estado)
    h.save(update_fields=["estado"])

def _apply_estado_parto(h, data):
    h.partos_previos = (h.partos_previos or 0) + 1
    h.estado = "LACTANCIA"
    h.save(update_fields=["partos_previos", "estado"])

def _apply_estado_destete(h, data):
    h.estado = "DESTETADA"
    h.save(update_fields=["estado"])


# =========================================================
# 4) FLUJO MASIVO “BÁSICO” (compatibilidad)
# =========================================================

@require_http_methods(["POST"])
def hembra_bulk_start(request):
    ids = request.POST.getlist("ids")
    if not ids:
        messages.warning(request, "No seleccionaste hembras.")
        return redirect("animals:hembras_list")

    hembras = Hembra.objects.filter(id__in=ids).order_by("codigo")
    hoy = timezone.localdate()
    sugerido = f"G-{hoy.strftime('%y%m%d')}-{hembras.count()}"

    ctx = {
        "ids": ids,
        "hembras": hembras[:30],
        "total": hembras.count(),
        "codigo_sugerido": sugerido,
        "hoy": hoy,
        "grupo": None,
    }
    return render(request, "repro/bulk_start.html", ctx)


@require_http_methods(["POST"])
@transaction.atomic
def hembra_bulk_apply(request):
    ids = request.POST.getlist("ids")
    if not ids:
        messages.error(request, "No hay hembras seleccionadas.")
        return redirect("groups:list")

    crear_grupo   = request.POST.get("crear_grupo") == "on"
    usar_grupo_id = request.POST.get("usar_grupo_id") or ""
    accion        = request.POST.get("accion") or ""

    grupo_obj = None
    if crear_grupo:
        codigo = (request.POST.get("codigo") or "").strip() or f"G-{timezone.now():%y%m%d%H%M}"
        fase = request.POST.get("fase") or "REC"
        fecha_inicio = request.POST.get("fecha_inicio") or str(timezone.localdate())
        n = Hembra.objects.filter(id__in=ids).count()
        grupo_obj = Grupo.objects.create(
            codigo=codigo,
            fase=fase,
            fecha_inicio=fecha_inicio,
            animales_iniciales=n,
            animales_actuales=n,
            tipo="HEMBRAS",
        )
    elif usar_grupo_id.isdigit():
        grupo_obj = get_object_or_404(Grupo, pk=int(usar_grupo_id))

    if grupo_obj:
        Hembra.objects.filter(id__in=ids).update(grupo_animal=grupo_obj)
        grupo_obj.animales_actuales = Hembra.objects.filter(grupo_animal=grupo_obj, activa=True).count()
        grupo_obj.save(update_fields=["animales_actuales"])

    if accion:
        qs = "&".join([f"ids={i}" for i in ids])
        url = f"{reverse('repro:hembra_bulk_mass', args=[accion])}?{qs}"
        if grupo_obj:
            url += f"&gid={grupo_obj.id}"
        return redirect(url)

    return redirect("groups:list" if grupo_obj else "animals:hembras_list")


# =========================================================
# 5) DESDE GRUPO → PUENTE A LA PANTALLA MASIVA
# =========================================================

@require_POST
def hembra_bulk_from_group(request, grupo_id):
    grupo = get_object_or_404(Grupo, pk=grupo_id, tipo="HEMBRAS")
    ids = request.POST.getlist("ids")
    if not ids:
        ids = list(Hembra.objects.filter(grupo_animal=grupo).values_list("id", flat=True))
    if not ids:
        return redirect("groups:detail", pk=grupo.id)

    accion = (request.POST.get("accion") or "").lower()
    if not accion:
        messages.info(request, "Selecciona una acción.")
        return redirect("groups:detail", pk=grupo.id)

    # >>> Para destete, ir a la pantalla especial
    if accion == "destete":
        qs = "&".join([f"ids={i}" for i in ids]) + f"&gid={grupo.id}"
        return redirect(f"{reverse('repro:hembra_bulk_destete')}?{qs}")

    # Resto de acciones usan la masiva genérica
    qs = "&".join([f"ids={i}" for i in ids]) + f"&gid={grupo.id}"
    return redirect(f"{reverse('repro:hembra_bulk_mass', args=[accion])}?{qs}")

# =========================================================
# 6) CAPTURA MASIVA EN TABLA (ENCABEZADO + OVERRIDES)
# =========================================================

class HembraBulkMassActionView(View):
    """
    GET  /repro/hembras/bulk/mass/<accion>/?ids=..&gid=<grupo_id>
    POST /repro/hembras/bulk/mass/<accion>/
    Template: templates/repro/bulk_action_mass.html
    """
    ACTIONS = {
        "servicio":  (Servicio,         ServicioForm, "Servicio (IA / Monta)"),
        "chequeo":   (ChequeoGestacion, ChequeoForm,  "Chequeo de gestación"),
        "movimiento":(MovimientoHembra, MovimientoForm,"Movimiento"),
        "parto":     (Parto,            PartoForm,     "Parto"),
        "destete":   (Destete,          DesteteForm,   "Destete"),
        "bcs":       (CondicionCorporal,BCSForm,       "Condición corporal (BCS)"),
        "salud":     (EventoSalud,      SaludForm,     "Evento de salud"),
    }
    template_name = "repro/bulk_action_mass.html"

    def get_ids(self, request):
        ids = request.GET.getlist("ids") or request.POST.getlist("ids")
        return [i for i in ids if str(i).isdigit()]

    def get(self, request, accion):
        accion = (accion or "").lower()
        if accion not in self.ACTIONS:
            messages.error(request, "Acción masiva no válida.")
            return redirect("animals:hembras_list")

        ids = self.get_ids(request)
        if not ids:
            messages.error(request, "No hay hembras seleccionadas para la acción.")
            return redirect("animals:hembras_list")

        _, __, title = self.ACTIONS[accion]
        hembras = Hembra.objects.filter(id__in=ids).order_by("codigo")

        (header_fields, row_fields, choices_by_field,
         row_numeric_fields, row_date_fields, header_date_fields) = _bulk_fields_config(accion)

        ctx = {
            "accion": accion,
            "title": f"Acción masiva: {title}",
            "ids": ids,
            "hembras": hembras[:300],
            "total": hembras.count(),
            "grupo_id": request.GET.get("gid") or request.POST.get("gid"),
            "header_fields": header_fields,
            "row_fields": row_fields,
            "choices_by_field": choices_by_field,  # aquí están los options de <select>
            "row_numeric_fields": row_numeric_fields,
            "row_date_fields": row_date_fields,
            "header_date_fields": header_date_fields,
            "today": timezone.localdate(),
        }
        return render(request, self.template_name, ctx)

    @transaction.atomic
    def post(self, request, accion):
        """
        Guarda en modo "todo-o-algo" con SAVEPOINT por fila.
        Además, tras crear el evento, aplica el cambio de estado con helpers.
        """
        accion = (accion or "").lower()
        if accion not in self.ACTIONS:
            messages.error(request, "Acción masiva no válida.")
            return redirect("animals:hembras_list")

        ids = self.get_ids(request)
        if not ids:
            messages.error(request, "No hay hembras seleccionadas para la acción.")
            return redirect("animals:hembras_list")

        Model, __, title = self.ACTIONS[accion]

        (header_fields, row_fields, choices_by_field,
         row_numeric_fields, row_date_fields, header_date_fields) = _bulk_fields_config(accion)

        # Defaults del encabezado (lo que pones arriba para aplicar a varias filas)
        header_defaults = {}
        for f in header_fields:
            if f == "asistido":
                header_defaults[f] = request.POST.get(f) == "on"
            else:
                val = (request.POST.get(f) or "").strip()
                header_defaults[f] = None if val == "" else val

        # Función de actualización de estado por tipo de evento
        estado_updaters = {
            "servicio": _apply_estado_servicio,
            "chequeo": _apply_estado_chequeo,
            "movimiento": _apply_estado_mov,
            "parto": _apply_estado_parto,
            "destete": _apply_estado_destete,
        }
        updater = estado_updaters.get(accion)

        hembras = Hembra.objects.filter(id__in=ids).order_by("codigo")
        aplicadas, fallidas, errores, afectados_ids = 0, 0, [], []

        for h in hembras:
            include = request.POST.get(f"row-{h.id}-include", "on") == "on"
            if not include:
                continue

            # Payload final por fila (override -> header -> None)
            payload = {}
            for f in row_fields:
                key = f"row-{h.id}-{f}"
                if f == "asistido":
                    payload[f] = (request.POST.get(key) == "on") if (key in request.POST) else header_defaults.get(f)
                else:
                    row_val = (request.POST.get(key) or "").strip()
                    payload[f] = row_val if row_val != "" else header_defaults.get(f)

            # Crea instancia del evento y vincúlala a la hembra
            obj = Model()
            obj.hembra = h

            # 🔧 Asigna cada campo del payload con manejo de FK/numéricos
            for k, v in payload.items():
                _assign_field_value(obj, k, v)

            # Creador (si tu modelo lo soporta)
            u = getattr(request, "user", None)
            if u and u.is_authenticated and hasattr(obj, "creado_por"):
                obj.creado_por = u

            # Guardado con savepoint por fila
            sid = transaction.savepoint()
            try:
                obj.save()

                # Aplica cambio de estado si hay regla definida
                if updater:
                    try:
                        updater(h, payload)
                    except Exception as e:
                        # Si al actualizar estado falla, revertimos solo esta fila
                        transaction.savepoint_rollback(sid)
                        fallidas += 1
                        errores.append(f"{h.codigo}: {e}")
                        continue

                aplicadas += 1
                afectados_ids.append(h.id)
                transaction.savepoint_commit(sid)
            except Exception as e:
                transaction.savepoint_rollback(sid)
                fallidas += 1
                errores.append(f"{h.codigo}: {e}")

        # Historial del grupo (si viene gid)
        gid = request.POST.get("gid")
        if gid and str(gid).isdigit():
            try:
                grupo = get_object_or_404(Grupo, pk=int(gid))
                GroupActionLog.objects.create(
                    grupo=grupo,
                    accion=accion,
                    fecha=timezone.now(),
                    usuario=request.user if getattr(request, "user", None) and request.user.is_authenticated else None,
                    total_seleccionadas=len(ids),
                    total_aplicadas=aplicadas,
                    total_fallidas=fallidas,
                    miembros_afectados=afectados_ids,
                    parametros_comunes=header_defaults,
                )
            except Exception:
                pass

        if aplicadas:
            messages.success(request, f"{aplicadas} {title} creados correctamente.")
        if fallidas:
            messages.warning(request, f"{fallidas} no se pudieron crear.")
            if errores:
                messages.info(request, " | ".join(errores[:8]))

        if gid and str(gid).isdigit():
            return redirect("groups:detail", pk=int(gid))
        return redirect("animals:hembras_list")


# =========================================================
# 7) CONFIGURACIÓN DE CAMPOS POR ACCIÓN (HEADER + FILAS)
# =========================================================
def _model_choices(model_cls, field_name):
    """Devuelve choices definidos en el modelo, o [] si no existen."""
    try:
        return list(model_cls._meta.get_field(field_name).choices or [])
    except Exception:
        return []

def _fk_options(model_cls, field_name, label_attr=None, order_by=None, filters=None):
    """
    Devuelve opciones [(pk, label)] para un campo ForeignKey de model_cls.
    Si label_attr no se da, usa str(obj). No requiere importar el modelo relacionado.
    """
    try:
        field = model_cls._meta.get_field(field_name)
        rel = getattr(field, "remote_field", None)
        if not rel or not rel.model:
            return []
        rel_model = rel.model
        qs = rel_model.objects.all()
        if filters:
            qs = qs.filter(**filters)
        if order_by:
            qs = qs.order_by(order_by)
        opciones = []
        for obj in qs:
            label = getattr(obj, label_attr) if (label_attr and hasattr(obj, label_attr)) else str(obj)
            opciones.append((str(obj.pk), label))
        return opciones
    except Exception:
        return []


def _bulk_fields_config(accion: str):
    """
    Devuelve:
      header_fields, row_fields, choices_by_field,
      row_numeric_fields, row_date_fields, header_date_fields
    """
    from django import forms as djforms  # evitar sombra con forms propios
    accion = (accion or "").lower()

    choices_by_field = {}
    row_numeric_fields = set()
    row_date_fields = set()
    header_date_fields = set()

    # ---- SERVICIO ----------------------------------------------------------
    if accion == "servicio":
        form = ServicioForm()
        header_fields = ["fecha", "tipo", "semen", "macho", "dosis", "fpp", "observacion"]
        row_fields    = ["fecha", "tipo", "semen", "macho", "dosis", "fpp", "observacion"]

        # tipo (choices del form o del modelo)
        f = form.fields.get("tipo")
        if isinstance(f, djforms.ChoiceField):
            choices_by_field["tipo"] = list(f.choices)
        else:
            choices_by_field["tipo"] = _model_choices(Servicio, "tipo")

        # semen / macho (FK → construir opciones a partir del modelo relacionado)
        choices_by_field["semen"] = _fk_options(Servicio, "semen")   # [(id, label)]
        choices_by_field["macho"] = _fk_options(Servicio, "macho")   # [(id, label)]

        row_numeric_fields.update({"dosis"})
        header_date_fields.update({"fecha", "fpp"})
        row_date_fields.update({"fecha", "fpp"})

    # ---- CHEQUEO -----------------------------------------------------------
    elif accion == "chequeo":
        form = ChequeoForm()
        header_fields = ["fecha", "metodo", "resultado", "observacion"]
        row_fields    = ["fecha", "metodo", "resultado", "observacion"]

        f_m = form.fields.get("metodo")
        if isinstance(f_m, djforms.ChoiceField):
            choices_by_field["metodo"] = list(f_m.choices)
        else:
            choices_by_field["metodo"] = _model_choices(ChequeoGestacion, "metodo")

        f_r = form.fields.get("resultado")
        if isinstance(f_r, djforms.ChoiceField):
            choices_by_field["resultado"] = list(f_r.choices)
        else:
            choices_by_field["resultado"] = _model_choices(ChequeoGestacion, "resultado")

        header_date_fields.add("fecha")
        row_date_fields.add("fecha")

    # ---- MOVIMIENTO --------------------------------------------------------
    elif accion == "movimiento":
        form = MovimientoForm()
        header_fields = ["fecha", "desde", "hacia", "observacion"]
        row_fields    = ["fecha", "desde", "hacia", "observacion"]

        f_desde = form.fields.get("desde")
        if isinstance(f_desde, djforms.ChoiceField):
            choices_by_field["desde"] = list(f_desde.choices)
        else:
            choices_by_field["desde"] = _model_choices(MovimientoHembra, "desde")

        f_hacia = form.fields.get("hacia")
        if isinstance(f_hacia, djforms.ChoiceField):
            choices_by_field["hacia"] = list(f_hacia.choices)
        else:
            choices_by_field["hacia"] = _model_choices(MovimientoHembra, "hacia")

        header_date_fields.add("fecha")
        row_date_fields.add("fecha")

    # ---- PARTO -------------------------------------------------------------
    elif accion == "parto":
        form = PartoForm()
        header_fields = ["fecha", "asistido", "observacion"]
        row_fields    = ["fecha", "asistido", "nacidos_totales", "nacidos_vivos",
                         "nacidos_muertos", "momias", "adopciones_in", "adopciones_out", "observacion"]
        row_numeric_fields.update({
            "nacidos_totales", "nacidos_vivos", "nacidos_muertos",
            "momias", "adopciones_in", "adopciones_out"
        })
        header_date_fields.add("fecha")
        row_date_fields.add("fecha")

    # ---- DESTETE -----------------------------------------------------------
    elif accion == "destete":
        form = DesteteForm()
        header_fields = ["fecha", "lechones", "peso_prom", "grupo_destino", "observacion"]
        row_fields    = ["fecha", "lechones", "peso_prom", "grupo_destino", "observacion"]
        row_numeric_fields.update({"lechones", "peso_prom"})

        # Puede ser FK o CharField con choices; soportamos ambos casos
        f_gd = form.fields.get("grupo_destino")
        if isinstance(f_gd, djforms.ChoiceField):
            choices_by_field["grupo_destino"] = list(f_gd.choices)
        else:
            choices = _model_choices(Destete, "grupo_destino")
            if choices:
                choices_by_field["grupo_destino"] = choices
            else:
                choices_by_field["grupo_destino"] = _fk_options(Destete, "grupo_destino")

        header_date_fields.add("fecha")
        row_date_fields.add("fecha")

    # ---- BCS ---------------------------------------------------------------
    elif accion == "bcs":
        form = BCSForm()
        header_fields = ["fecha", "bcs", "observacion"]
        row_fields    = ["fecha", "bcs", "observacion"]
        row_numeric_fields.update({"bcs"})
        header_date_fields.add("fecha")
        row_date_fields.add("fecha")

    # ---- SALUD -------------------------------------------------------------
    elif accion == "salud":
        form = SaludForm()
        header_fields = ["fecha", "tipo", "tratamiento", "observacion"]
        row_fields    = ["fecha", "tipo", "tratamiento", "observacion"]

        f_t = form.fields.get("tipo")
        if isinstance(f_t, djforms.ChoiceField):
            choices_by_field["tipo"] = list(f_t.choices)
        else:
            choices_by_field["tipo"] = _model_choices(EventoSalud, "tipo")

        header_date_fields.add("fecha")
        row_date_fields.add("fecha")

    # ---- fallback ----------------------------------------------------------
    else:
        header_fields = ["fecha", "observacion"]
        row_fields    = ["fecha", "observacion"]
        header_date_fields.add("fecha")
        row_date_fields.add("fecha")

    # Limpia opciones vacías
    for k, vals in list(choices_by_field.items()):
        choices_by_field[k] = [(v, l) for (v, l) in vals if (str(v) != "" and v is not None)]

    return (
        header_fields, row_fields, choices_by_field,
        row_numeric_fields, row_date_fields, header_date_fields
    )



class HembraDesteteBulkView(View):
    template_name = "repro/hembra_destete_bulk.html"

    def get(self, request):
        ids = [i for i in request.GET.getlist("ids") if str(i).isdigit()]
        if not ids:
            messages.error(request, "No se recibieron hembras.")
            return redirect("groups:list")

        hembras = Hembra.objects.filter(id__in=ids, activa=True).order_by("codigo")
        header_initial = {
            "fecha": timezone.localdate(),
            "crear_nuevo_grupo": True,
            "fecha_inicio": timezone.localdate(),
            "prefijo_ind": "IND",
            "correlativo_desde": 1,
            "fase_inicial": "DESTETE_PREINICIADOR",
        }
        header_form = HembraDesteteBulkHeaderForm(initial=header_initial)

        row_forms = [(h, HembraDesteteRowForm(prefix=f"row-{h.id}")) for h in hembras]

        ctx = {
            "header_form": header_form,
            "row_forms": row_forms,
            "ids": ids,
            "grupo_id": request.GET.get("gid"),
        }
        return render(request, self.template_name, ctx)

    @transaction.atomic
    def post(self, request):
        ids = [i for i in request.POST.getlist("ids") if str(i).isdigit()]
        if not ids:
            messages.error(request, "No se recibieron hembras.")
            return redirect("groups:list")

        hembras = list(Hembra.objects.filter(id__in=ids, activa=True).order_by("codigo"))
        header_form = HembraDesteteBulkHeaderForm(request.POST)
        if not header_form.is_valid():
            messages.error(request, "Revisa los datos del encabezado.")
            return render(request, self.template_name, {
                "header_form": header_form,
                "row_forms": [(h, HembraDesteteRowForm(prefix=f"row-{h.id}", data=request.POST)) for h in hembras],
                "ids": ids,
                "grupo_id": request.POST.get("gid"),
            })

        hd = header_form.cleaned_data
        fecha = hd["fecha"]
        crear_nuevo = hd["crear_nuevo_grupo"]
        grupo_destino = hd["grupo_destino"]
        codigo_grupo = hd["codigo_grupo"]
        fecha_inicio = hd.get("fecha_inicio") or fecha
        nave = hd.get("nave") or ""
        corral = hd.get("corral") or ""
        prefijo = (hd["prefijo_ind"] or "IND").strip().upper()
        corr_from = hd["correlativo_desde"] or 1
        fase_inicial = hd["fase_inicial"] or "DESTETE_PREINICIADOR"
        obs_header = hd.get("observacion") or ""
        peso_header = hd.get("peso_promedio")

        # 1) resolver grupo destino
        if crear_nuevo:
            if not codigo_grupo:
                messages.error(request, "Debes indicar el 'Código del nuevo grupo'.")
                return render(request, self.template_name, {
                    "header_form": header_form,
                    "row_forms": [(h, HembraDesteteRowForm(prefix=f"row-{h.id}", data=request.POST)) for h in hembras],
                    "ids": ids,
                    "grupo_id": request.POST.get("gid"),
                })
            destino = Grupo.objects.create(
                codigo=codigo_grupo,
                tipo="INDIVIDUOS",
                fase="WEAN",  # catálogo de grupos; Individuo usa FASE_INDIVIDUO
                fecha_inicio=fecha_inicio,
                animales_iniciales=0,
                animales_actuales=0,
                nave=nave or None,
                corral=corral or None,
            )
            created_group = True
        else:
            destino = grupo_destino
            if not destino:
                messages.error(request, "Selecciona un grupo destino existente o marca 'Crear nuevo grupo'.")
                return render(request, self.template_name, {
                    "header_form": header_form,
                    "row_forms": [(h, HembraDesteteRowForm(prefix=f"row-{h.id}", data=request.POST)) for h in hembras],
                    "ids": ids,
                    "grupo_id": request.POST.get("gid"),
                })
            created_group = False

        # 2) procesar filas
        row_forms = [(h, HembraDesteteRowForm(prefix=f"row-{h.id}", data=request.POST)) for h in hembras]
        ya_usados = set(Individuo.objects.values_list("codigo", flat=True))

        def siguiente_codigo(prefijo_local, start, usados):
            n = start
            while True:
                code = f"{prefijo_local}{str(n).zfill(3)}"
                if code not in usados:
                    usados.add(code)
                    yield code
                n += 1

        gen_code = siguiente_codigo(prefijo, corr_from, ya_usados)
        total_creados, detalles = 0, []

        for h, rf in row_forms:
            if not rf.is_valid():
                messages.error(request, f"Fila {h.codigo}: datos inválidos.")
                raise transaction.TransactionManagementError("Abortado por fila inválida.")

            data = rf.cleaned_data
            n = data.get("destetados")
            if not n or n < 1:
                continue

            peso_fila = data.get("peso_promedio") or peso_header
            destino_fila = data.get("grupo_destino") or destino

            for _ in range(n):
                codigo = next(gen_code)
                Individuo.objects.create(
                    codigo=codigo,
                    registro=None,
                    nombre=None,
                    sexo="U",
                    fecha_llegada=fecha,
                    fecha_nac=None,
                    genetica=h.genetica,
                    documento_entrada=None,
                    grupo_animal=destino_fila,
                    tipo_origen="NACIMIENTO",
                    origen=f"Destete de {h.codigo}",
                    ubicacion_inicial=(destino_fila.corral or ""),
                    madre=h,
                    padre=None,
                    fase=fase_inicial,
                    peso=peso_fila,
                    precio=None,
                    comentario=(data.get("observacion") or "") or obs_header,
                    activo=True,
                )
                total_creados += 1

            detalles.append({"madre": h.codigo, "creados": n})

        # 3) actualizar conteos del grupo destino
        if created_group:
            destino.animales_iniciales = total_creados
        destino.animales_actuales = destino.individuos_fk.filter(activo=True).count()
        destino.save()

        # 4) log al grupo de origen
        gid_src = request.POST.get("gid")
        src = None
        if gid_src and gid_src.isdigit():
            src = Grupo.objects.filter(pk=int(gid_src)).first()
        if src:
            GroupActionLog.objects.create(
                grupo=src,
                accion="DESTETE",
                fecha=timezone.now(),
                usuario=request.user if getattr(request, "user", None) and request.user.is_authenticated else None,
                n_animales=total_creados,
                payload={
                    "creado_nuevo_grupo": created_group,
                    "grupo_destino": destino.codigo,
                    "fase_inicial_individuo": fase_inicial,
                    "prefijo": prefijo,
                    "correlativo_desde": corr_from,
                    "detalles": detalles,
                },
            )

        messages.success(
            request,
            f"Destete registrado: {total_creados} individuos creados en {destino.codigo}."
        )
        return redirect("groups:detail", pk=destino.id if created_group else (src.id if src else destino.id))
