from django import forms
from .models import Cuenta, Cliente, Proveedor, CentroCosto, Asiento

class BaseStyledForm(forms.ModelForm):
    def __init__(self,*a,**k):
        super().__init__(*a,**k)
        for f in self.fields.values():
            w=f.widget
            if isinstance(w, forms.Select):
                w.attrs.setdefault("class","select select-bordered w-full")
            elif isinstance(w, forms.CheckboxInput):
                w.attrs.setdefault("class","checkbox checkbox-primary")
            elif isinstance(w, forms.DateInput):
                w.input_type="date"; w.attrs.setdefault("class","input input-bordered w-full")
            else:
                w.attrs.setdefault("class","input input-bordered w-full")

class CuentaForm(BaseStyledForm):
    class Meta: model=Cuenta; fields="__all__"

class ClienteForm(BaseStyledForm):
    class Meta: model=Cliente; fields="__all__"

class ProveedorForm(BaseStyledForm):
    class Meta: model=Proveedor; fields="__all__"

class CentroCostoForm(BaseStyledForm):
    class Meta: model=CentroCosto; fields="__all__"

class AsientoForm(BaseStyledForm):
    class Meta:
        model = Asiento
        fields = ["fecha","cuenta","importe","descripcion","documento",
                  "proveedor","cliente","centro_costo","grupo_lote"]
        widgets = {"fecha": forms.DateInput()}
