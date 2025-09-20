# apps/animals/forms.py  (ANEXO D — archivo completo)
from django import forms
from .models import (
    Hembra, Macho, Individuo, Semen,
    GENETICA_CHOICES, DEFAULT_GENETICA
)

# Optgroups opcionales (fallback)
try:
    from .constants import GENETICA_GROUPED
except Exception:
    GENETICA_GROUPED = [("Otros", [("OTRO", "OTRO")])]

class BaseStyledModelForm(forms.ModelForm):
    date_inputs = ('fecha_entrada','fecha_nac','fecha_llegada','fecha_recoleccion','fecha_eliminacion','fecha')
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            w = field.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs.setdefault('class', 'checkbox checkbox-primary'); continue
            if isinstance(w, (forms.Select, forms.SelectMultiple)):
                w.attrs.setdefault('class', 'select select-bordered w-full'); continue
            if isinstance(w, forms.Textarea):
                w.attrs.setdefault('class', 'textarea textarea-bordered w-full'); continue
            if name in self.date_inputs or isinstance(w, forms.DateInput):
                w.input_type = 'date'
                w.attrs.setdefault('class', 'input input-bordered w-full'); continue
            if isinstance(w, (forms.NumberInput, forms.TextInput, forms.EmailInput, forms.URLInput, forms.PasswordInput)):
                w.attrs.setdefault('class', 'input input-bordered w-full'); continue
            w.attrs.setdefault('class', 'input input-bordered w-full')
            w.attrs.setdefault('placeholder', getattr(field, "label", name))

        for fk in ("madre","padre","grupo_animal"):
            if fk in self.fields and hasattr(self.fields[fk], "empty_label"):
                self.fields[fk].empty_label = "—"

        if 'tipo_origen' in self.fields:
            ch = list(self.fields['tipo_origen'].choices or [])
            ch = [(c,l) for (c,l) in ch if str(c) != ""]
            self.fields['tipo_origen'].choices = [("", "—")] + ch
            self.fields['tipo_origen'].required = False

    def clean_genetica(self):
        val = self.cleaned_data.get("genetica")
        return val or DEFAULT_GENETICA

# ---- CRUD existentes ----

class HembraForm(BaseStyledModelForm):
    genetica = forms.ChoiceField(label="Genética", choices=GENETICA_GROUPED, required=False,
                                 initial=DEFAULT_GENETICA, widget=forms.Select())
    class Meta:
        model = Hembra
        fields = ['codigo','registro','nombre','eid','fecha_entrada','fecha_nac','genetica',
                  'documento_entrada','grupo_animal','tipo_origen','origen','ubicacion',
                  'estado','partos_previos','precio','comentario','activa']
        widgets = {'fecha_entrada': forms.DateInput(format='%Y-%m-%d'),
                   'fecha_nac': forms.DateInput(format='%Y-%m-%d'),
                   'comentario': forms.Textarea(attrs={'rows':3})}

class MachoForm(BaseStyledModelForm):
    genetica = forms.ChoiceField(label="Genética", choices=GENETICA_GROUPED, required=False,
                                 initial=DEFAULT_GENETICA, widget=forms.Select())
    class Meta:
        model = Macho
        fields = ['codigo','registro','nombre','eid','fecha_entrada','fecha_nac','genetica',
                  'documento_entrada','grupo_animal','tipo_origen','origen','ubicacion',
                  'precio','comentario','activo']
        widgets = {'fecha_entrada': forms.DateInput(format='%Y-%m-%d'),
                   'fecha_nac': forms.DateInput(format='%Y-%m-%d'),
                   'comentario': forms.Textarea(attrs={'rows':3})}


class SemenForm(BaseStyledModelForm):
    genetica = forms.ChoiceField(label="Genética", choices=GENETICA_GROUPED, required=False,
                                 initial=DEFAULT_GENETICA, widget=forms.Select())
    class Meta:
        model = Semen
        fields = ['codigo','macho_donante','dosis_iniciales','dosis_disponibles','genetica',
                  'fecha_recoleccion','fecha_eliminacion','comentario']
        widgets = {'fecha_recoleccion': forms.DateInput(format='%Y-%m-%d'),
                   'fecha_eliminacion': forms.DateInput(format='%Y-%m-%d'),
                   'comentario': forms.Textarea(attrs={'rows':3})}


class IndividuoForm(BaseStyledModelForm):
    genetica = forms.ChoiceField(label="Genética", choices=GENETICA_GROUPED, required=False,
                                 initial=DEFAULT_GENETICA, widget=forms.Select())
    class Meta:
        model = Individuo
        fields = ['codigo','registro','nombre','sexo','fecha_llegada','fecha_nac','genetica',
                  'documento_entrada','grupo_animal','tipo_origen','origen','ubicacion_inicial',
                  'madre','padre','peso','precio','comentario','fase','activo']
        widgets = {'fecha_llegada': forms.DateInput(format='%Y-%m-%d'),
                   'fecha_nac': forms.DateInput(format='%Y-%m-%d'),
                   'comentario': forms.Textarea(attrs={'rows':3})}

# apps/animals/forms.py  (bloque de formularios para eventos INDIVIDUO)
from django import forms
from .models import (
    Individuo,
    PesajeInd, TratamientoInd, MovimientoFaseInd,
    MortalidadInd, TransferenciaInd, VentaInd,
    FASE_INDIVIDUO
)

class BaseStyledForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, f in self.fields.items():
            w = f.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs.setdefault("class", "checkbox checkbox-primary")
            elif isinstance(w, (forms.Select, forms.SelectMultiple)):
                w.attrs.setdefault("class", "select select-bordered w-full")
            elif isinstance(w, forms.Textarea):
                w.attrs.setdefault("class", "textarea textarea-bordered w-full")
                w.attrs.setdefault("rows", 3)
            elif isinstance(w, forms.DateInput):
                w.input_type = "date"
                w.attrs.setdefault("class", "input input-bordered w-full")
            elif isinstance(w, (forms.NumberInput, forms.TextInput)):
                w.attrs.setdefault("class", "input input-bordered w-full")
            else:
                w.attrs.setdefault("class", "input input-bordered w-full")

class PesajeIndForm(BaseStyledForm):
    class Meta:
        model = PesajeInd
        fields = ["fecha", "peso", "observacion"]

class TratamientoIndForm(BaseStyledForm):
    class Meta:
        model = TratamientoInd
        fields = ["fecha", "tipo", "producto", "dosis", "via", "observacion"]

class MovimientoFaseIndForm(BaseStyledForm):
    # OJO: no incluimos "individuo" aquí; lo setea la vista con commit=False
    class Meta:
        model = MovimientoFaseInd
        fields = [
            "fecha",
            "desde_fase",
            "hacia_fase",
            "grupo_destino",
            "observacion",
        ]
        widgets = {
            "fecha": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "observacion": forms.Textarea(attrs={"rows": 2}),
        }

class MortalidadIndForm(BaseStyledForm):
    class Meta:
        model = MortalidadInd
        fields = ["fecha", "causa", "peso_aprox", "observacion"]

class TransferenciaIndForm(BaseStyledForm):
    # OJO: no incluimos "individuo" aquí; lo setea la vista con commit=False
    class Meta:
        model = TransferenciaInd
        fields = [
            "fecha",
            "grupo_origen",
            "grupo_destino",
            "fase_destino",
            "observacion",
        ]
        widgets = {
            "fecha": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
            "observacion": forms.Textarea(attrs={"rows": 2}),
        }

class VentaIndForm(BaseStyledForm):
    # ✅ Estos nombres EXISTEN en el modelo: destino, peso, precio
    class Meta:
        model = VentaInd
        fields = ["fecha", "destino", "peso", "precio", "observacion"]
