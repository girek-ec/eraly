from django import forms
from django.utils import timezone
from .models import Grupo

class GrupoForm(forms.ModelForm):
    class Meta:
        model = Grupo
        fields = [
            "codigo", "fase", "fecha_inicio", "fecha_fin",
            "animales_iniciales", "animales_actuales",
            "peso_inicial_prom", "peso_actual_prom",
            "alimento_kg", "costo_alimento", "costo_otros",
        ]
        widgets = {
            # IMPORTANTE: incluir format='%Y-%m-%d' y type='date'
            "fecha_inicio": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date", "class": "input input-bordered w-full"},
            ),
            "fecha_fin": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date", "class": "input input-bordered w-full"},
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Estilo a los demás campos
        for name, field in self.fields.items():
            if not isinstance(field.widget, forms.DateInput):
                css = field.widget.attrs.get("class", "")
                field.widget.attrs["class"] = (css + " input input-bordered w-full").strip()

        # Asegura que al recibir POST en cualquier idioma, Django entienda el ISO.
        for n in ("fecha_inicio", "fecha_fin"):
            if n in self.fields:
                self.fields[n].input_formats = ["%Y-%m-%d", "%d/%m/%Y"]

class ChecklistSelectorForm(forms.Form):
    fecha = forms.DateField(
        initial=timezone.localdate,
        widget=forms.DateInput(attrs={"type": "date", "class": "input input-bordered w-full"})
    )
    turno = forms.ChoiceField(
        choices=[("AM","AM"),("PM","PM")],
        initial="AM",
        widget=forms.Select(attrs={"class": "select select-bordered w-full"})
    )
    grupo = forms.ModelChoiceField(
        queryset=Grupo.objects.order_by("codigo"),
        label="Lote / Grupo",
        widget=forms.Select(attrs={"class": "select select-bordered w-full"})
    )

class ChecklistHistFilterForm(forms.Form):
    grupo = forms.ModelChoiceField(
        queryset=Grupo.objects.order_by("codigo"),
        required=False, label="Lote / Grupo",
        widget=forms.Select(attrs={"class": "select select-bordered"})
    )
    desde = forms.DateField(
        required=False, widget=forms.DateInput(attrs={"type": "date", "class": "input input-bordered"})
    )
    hasta = forms.DateField(
        required=False, widget=forms.DateInput(attrs={"type": "date", "class": "input input-bordered"})
    )