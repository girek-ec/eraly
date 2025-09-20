# apps/repro/forms.py
from django import forms
from django.utils.timezone import localdate

from .models import (
    IngresoHembra, Servicio, ChequeoGestacion, MovimientoHembra,
    Parto, Destete, CondicionCorporal, EventoSalud,
    METODO_DIAGNOSTICO_GESTACION, RESULTADO_PREÑEZ
)
from apps.animals.models import Macho, Semen
from apps.groups.models import Grupo

# ---------- Estilo base ----------
class BaseStyledForm(forms.ModelForm):
    """
    Aplica clases CSS de forma consistente.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for _n, f in self.fields.items():
            w = f.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs.setdefault("class", "checkbox checkbox-primary")
            elif isinstance(w, (forms.Select, forms.SelectMultiple)):
                w.attrs.setdefault("class", "select select-bordered w-full")
            elif isinstance(w, forms.Textarea):
                w.attrs.setdefault("class", "textarea textarea-bordered w-full")
            elif isinstance(w, forms.DateInput):
                w.attrs.setdefault("class", "input input-bordered w-full")
                w.input_type = "date"
            else:
                w.attrs.setdefault("class", "input input-bordered w-full")

# ---------- Formularios individuales (ModelForm) ----------
class IngresoForm(BaseStyledForm):
    class Meta:
        model = IngresoHembra
        fields = ["fecha", "origen", "cuarentena_dias", "observacion"]

class ServicioForm(BaseStyledForm):
    class Meta:
        model = Servicio
        fields = ["fecha", "tipo", "semen", "macho", "dosis", "fpp", "observacion"]

class ChequeoForm(forms.ModelForm):
    """
    ModelForm de Chequeo.
    Como el modelo define choices en 'metodo' y 'resultado', Django renderiza <select>.
    """
    class Meta:
        model = ChequeoGestacion
        fields = ["fecha", "metodo", "resultado", "observacion", "servicio"]
        widgets = {
            "fecha": forms.DateInput(attrs={"type": "date"}),
            "metodo": forms.Select(attrs={"class": "form-select"}),
            "resultado": forms.Select(attrs={"class": "form-select"}),
            "observacion": forms.Textarea(attrs={"rows": 2}),
        }

class MovimientoForm(BaseStyledForm):
    class Meta:
        model = MovimientoHembra
        fields = ["fecha", "desde", "hacia", "observacion"]

class PartoForm(BaseStyledForm):
    class Meta:
        model = Parto
        fields = [
            "fecha", "asistido", "nacidos_totales", "nacidos_vivos",
            "nacidos_muertos", "momias", "adopciones_in", "adopciones_out",
            "observacion"
        ]

class DesteteForm(BaseStyledForm):
    class Meta:
        model = Destete
        fields = ["fecha", "lechones", "peso_prom", "grupo_destino", "observacion"]

class BCSForm(BaseStyledForm):
    class Meta:
        model = CondicionCorporal
        fields = ["fecha", "bcs", "observacion"]

class SaludForm(BaseStyledForm):
    class Meta:
        model = EventoSalud
        fields = ["fecha", "tipo", "tratamiento", "observacion"]

# ---------- Formularios “bulk” (opcionales) ----------
# Útiles si quieres pantallas dedicadas a masivos. Tu vista masiva actual
# genera inputs dinámicos, pero estos pueden servirte en otras pantallas.
class BaseBulkForm(forms.Form):
    hembra_ids = forms.CharField(widget=forms.HiddenInput)  # CSV de IDs

    def get_ids(self):
        raw = self.cleaned_data["hembra_ids"]
        return [int(x) for x in raw.split(",") if x.strip().isdigit()]

class ServicioBulkForm(BaseBulkForm):
    fecha = forms.DateField(initial=localdate, widget=forms.DateInput(attrs={"type": "date"}))
    tipo = forms.ChoiceField(choices=[("IA", "Inseminación Artificial"), ("MONTA", "Monta")], initial="IA")
    semen = forms.ModelChoiceField(
        required=False,
        queryset=Semen.objects.all(),
        empty_label="---------",
        widget=forms.Select(attrs={"class": "form-select"})
    )
    macho = forms.ModelChoiceField(
        required=False,
        queryset=Macho.objects.all(),
        empty_label="---------",
        widget=forms.Select(attrs={"class": "form-select"})
    )
    dosis = forms.IntegerField(min_value=1, initial=1, required=False)
    fpp = forms.DateField(label="Fecha probable de parto", required=False, widget=forms.DateInput(attrs={"type": "date"}))
    observacion = forms.CharField(widget=forms.Textarea(attrs={"rows":2}), required=False)

class ChequeoBulkForm(BaseBulkForm):
    fecha = forms.DateField(initial=localdate, widget=forms.DateInput(attrs={"type": "date"}))
    metodo = forms.ChoiceField(
        required=False,
        choices=METODO_DIAGNOSTICO_GESTACION,
        widget=forms.Select(attrs={"class": "form-select"})
    )
    resultado = forms.ChoiceField(
        required=False,
        choices=RESULTADO_PREÑEZ,
        widget=forms.Select(attrs={"class": "form-select"})
    )
    observacion = forms.CharField(widget=forms.Textarea(attrs={"rows":2}), required=False)

class MovimientoBulkForm(BaseBulkForm):
    fecha = forms.DateField(initial=localdate, widget=forms.DateInput(attrs={"type": "date"}))
    destino = forms.ChoiceField(choices=[
        ("GESTACION","Gestación"),
        ("MATERNIDAD","Maternidad"),
        ("LACTANCIA","Lactancia"),
        ("CUARENTENA","Cuarentena"),
        ("ADAPTACION","Adaptación"),
    ], initial="GESTACION")
    observacion = forms.CharField(widget=forms.Textarea(attrs={"rows":2}), required=False)

class PartoBulkForm(BaseBulkForm):
    fecha = forms.DateField(initial=localdate, widget=forms.DateInput(attrs={"type": "date"}))
    nacidos_totales = forms.IntegerField(min_value=0, initial=0)
    nacidos_vivos = forms.IntegerField(min_value=0, initial=0)
    nacidos_muertos = forms.IntegerField(min_value=0, initial=0)
    momias = forms.IntegerField(min_value=0, initial=0, required=False)
    asistido = forms.BooleanField(required=False)
    observacion = forms.CharField(widget=forms.Textarea(attrs={"rows":2}), required=False)

class DesteteBulkForm(BaseBulkForm):
    fecha = forms.DateField(initial=localdate, widget=forms.DateInput(attrs={"type": "date"}))
    lechones = forms.IntegerField(min_value=0, initial=0, label="Lechones destetados")
    peso_prom = forms.FloatField(min_value=0, required=False, label="Peso promedio (kg)")
    grupo_destino = forms.ModelChoiceField(queryset=Grupo.objects.all(), required=False, help_text="Opcional: lote destino")
    observacion = forms.CharField(widget=forms.Textarea(attrs={"rows":2}), required=False)


# ejemplos de tus forms de destete
from django import forms
from apps.groups.models import Grupo
from apps.animals.models import FASE_INDIVIDUO

# apps/repro/forms.py
class HembraDesteteBulkHeaderForm(forms.Form):
    # (asegúrate de definir los campos abajo; ver punto 2)
    fecha = forms.DateField(required=False)
    crear_nuevo_grupo = forms.BooleanField(required=False)
    grupo_destino = forms.ModelChoiceField(
        queryset=Grupo.objects.filter(tipo="INDIVIDUOS"),
        required=False,
        empty_label="—"
    )
    codigo_grupo = forms.CharField(required=False, max_length=32)
    fecha_inicio = forms.DateField(required=False)
    nave = forms.CharField(required=False, max_length=32)
    corral = forms.CharField(required=False, max_length=32)

    # Individuos
    prefijo_ind = forms.CharField(required=False, max_length=10, initial="IND")
    correlativo_desde = forms.IntegerField(required=False, initial=1, min_value=1)
    fase_inicial = forms.ChoiceField(choices=FASE_INDIVIDUO, required=False)
    peso_promedio = forms.FloatField(required=False, min_value=0)
    observacion = forms.CharField(required=False, widget=forms.Textarea)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        def stylize(name, *, small=True, textarea=False, select=False, date=False):
            f = self.fields.get(name)
            if not f:
                return  # <- evita KeyError si el campo no existe
            w = f.widget
            base = "w-full"
            if textarea:
                cls = f"textarea textarea-bordered {'textarea-sm' if small else ''} {base}"
                w.attrs.setdefault("rows", 2)
            elif select:
                cls = f"select select-bordered {'select-sm' if small else ''} {base}"
            else:
                cls = f"input input-bordered {'input-sm' if small else ''} {base}"
            if date:
                w.attrs["type"] = "date"
            w.attrs["class"] = f"{w.attrs.get('class', '')} {cls}".strip()

        # --- aplica estilos (solo si existen) ---
        stylize("fecha", date=True)
        stylize("codigo_grupo")
        stylize("fecha_inicio", date=True)
        stylize("nave")
        stylize("corral")
        stylize("prefijo_ind")
        stylize("correlativo_desde")
        stylize("fase_inicial", select=True)
        stylize("peso_promedio")
        stylize("observacion", textarea=True)
        stylize("grupo_destino", select=True)

        if "crear_nuevo_grupo" in self.fields:
            self.fields["crear_nuevo_grupo"].widget.attrs.update(
                {"class": "checkbox checkbox-primary checkbox-sm"}
            )

        # placeholders útiles (solo si existen)
        if "codigo_grupo" in self.fields:
            self.fields["codigo_grupo"].widget.attrs.setdefault("placeholder", "p.ej. L-250919-A")
        if "prefijo_ind" in self.fields:
            self.fields["prefijo_ind"].widget.attrs.setdefault("placeholder", "IND")
        if "correlativo_desde" in self.fields:
            self.fields["correlativo_desde"].widget.attrs.setdefault("placeholder", "1")
        if "peso_promedio" in self.fields:
            self.fields["peso_promedio"].widget.attrs.update({"step": "0.01", "placeholder": "peso prom."})

class HembraDesteteRowForm(forms.Form):
    destetados = forms.IntegerField(required=False, min_value=0)
    peso_promedio = forms.FloatField(required=False, min_value=0)
    grupo_destino = forms.ModelChoiceField(
        queryset=Grupo.objects.filter(tipo="INDIVIDUOS"),
        required=False,
        empty_label="—"
    )
    observacion = forms.CharField(required=False, widget=forms.Textarea)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["destetados"].widget.attrs.update(
            {"class":"input input-bordered input-sm w-full","placeholder":"0","min":"0"}
        )
        self.fields["peso_promedio"].widget.attrs.update(
            {"class":"input input-bordered input-sm w-full","step":"0.01","placeholder":"peso prom."}
        )
        self.fields["grupo_destino"].widget.attrs.update(
            {"class":"select select-bordered select-sm w-full"}
        )
        self.fields["observacion"].widget.attrs.update(
            {"class":"textarea textarea-bordered textarea-sm w-full","rows":"2"}
        )