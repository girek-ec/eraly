from decimal import Decimal
from django import forms
from django.forms import inlineformset_factory

from .models import (
    Unidad, Nutriente,
    Ingrediente, IngredienteNutriente,
    Racion, RacionIngrediente, RacionRestriccion,
    MovimientoAlimentoGrupo,
)
# apps/feed/forms.py
class BaseStyledForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for _n, f in self.fields.items():
            w = f.widget
            # clases compactas (daisyUI)
            if isinstance(w, forms.CheckboxInput):
                w.attrs.setdefault("class", "checkbox checkbox-primary")
            elif isinstance(w, (forms.Select, forms.SelectMultiple)):
                w.attrs.setdefault("class", "select select-bordered select-sm w-full")
            elif isinstance(w, forms.Textarea):
                w.attrs.setdefault("class", "textarea textarea-bordered textarea-sm w-full")
                w.attrs.setdefault("rows", 3)
                w.attrs.setdefault("placeholder", "Escribe una nota breve…")
            elif isinstance(w, forms.DateInput):
                w.attrs.setdefault("class", "input input-bordered input-sm w-full")
                w.input_type = "date"
            else:
                w.attrs.setdefault("class", "input input-bordered input-sm w-full")
                if isinstance(w, forms.NumberInput):
                    w.attrs.setdefault("step", "0.01")
            # placeholder genérico si no hay
            w.attrs.setdefault("placeholder", f.label if getattr(f, "label", None) else "")

# ------- Catálogos
class UnidadForm(BaseStyledForm):
    class Meta:
        model = Unidad
        fields = ["nombre", "simbolo"]

class NutrienteForm(BaseStyledForm):
    class Meta:
        model = Nutriente
        fields = ["nombre", "alias", "unidad"]


# ------- Ingredientes + composición
class IngredienteForm(BaseStyledForm):
    class Meta:
        model = Ingrediente
        fields = [
             "nombre", "alias",
            "tipo",                     # <-- nuevo en el form
            "unidad_compra",
            "precio_unitario",
            "proveedor",
            "inventario_kg",            # <-- nuevo en el form
            "activo",
        ]

IngredienteNutrienteFormSet = inlineformset_factory(
    Ingrediente, IngredienteNutriente,
    fields=["nutriente", "valor"],
    extra=1, can_delete=True
)


# ------- Raciones (items + restricciones)
class RacionForm(BaseStyledForm):
    class Meta:
        model = Racion
        fields = ["nombre", "alias", "precio"]

RacionItemFormSet = inlineformset_factory(
    Racion, RacionIngrediente,
    fields=["ingrediente", "inclusion_kg", "precio_unitario"],
    extra=1, can_delete=True
)

RacionRestriccionFormSet = inlineformset_factory(
    Racion, RacionRestriccion,
    fields=["nutriente", "minimo", "maximo"],
    extra=0, can_delete=True
)


# ------- Entrada alimento en grupo
class MovimientoAlimentoGrupoForm(BaseStyledForm):
    precio_unitario = forms.DecimalField(
        label="Precio unitario ($/kg)",
        max_digits=12, decimal_places=4,
        required=False, min_value=Decimal("0"),
        widget=forms.NumberInput(attrs={
            "placeholder": "Opcional: $ por kg",
            "class": "input input-bordered input-sm w-full",
            "step": "0.0001"
        })
    )

    class Meta:
        model = MovimientoAlimentoGrupo
        fields = [
            "fecha", "grupo",
            "proveedor", "documento", "lote", "descripcion",
            "cantidad_kg", "costo_total",
        ]
        labels = {
            "grupo": "Lote",
            "cantidad_kg": "Kg totales",
            "costo_total": "Costo total ($)"
        }
        help_texts = {
            "cantidad_kg": "Cantidad entregada hoy al lote.",
            "costo_total": "Se completa solo si indicas precio unitario."
        }
        widgets = {
            "fecha": forms.DateInput(attrs={"type": "date"}),
            "costo_total": forms.NumberInput(attrs={
                "readonly": "readonly",
                "class": "input input-bordered input-sm w-full"
            }),
            "descripcion": forms.Textarea(attrs={"rows": 2})
        }

    def clean(self):
        cleaned = super().clean()
        pu   = cleaned.get("precio_unitario")
        cant = cleaned.get("cantidad_kg")
        if pu and cant:
            cleaned["costo_total"] = (pu * cant).quantize(Decimal("0.01"))
        if not cleaned.get("costo_total"):
            self.add_error("costo_total", "Ingrese costo total o un precio unitario.")
        return cleaned