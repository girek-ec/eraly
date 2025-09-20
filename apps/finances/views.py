from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView  # <-- agrega DeleteView
from .models import Cuenta, Cliente, Proveedor, CentroCosto, Asiento
from .forms import CuentaForm, ClienteForm, ProveedorForm, CentroCostoForm, AsientoForm

# Cuentas
class CuentaList(ListView):
    model = Cuenta
    paginate_by = 25
    ordering = ("codigo",)
    template_name = "finances/cuentas_list.html"

class CuentaNew(CreateView):
    model = Cuenta
    form_class = CuentaForm
    success_url = reverse_lazy("finances:cuentas_list")

class CuentaEdit(UpdateView):
    model = Cuenta
    form_class = CuentaForm
    success_url = reverse_lazy("finances:cuentas_list")

class CuentaDel(DeleteView):
    model = Cuenta
    template_name = "finances/confirm_delete.html"
    success_url = reverse_lazy("finances:cuentas_list")


# Clientes
class ClienteList(ListView):
    model = Cliente
    paginate_by = 25
    template_name = "finances/clientes_list.html"

class ClienteNew(CreateView):
    model = Cliente
    form_class = ClienteForm
    success_url = reverse_lazy("finances:clientes_list")

class ClienteEdit(UpdateView):
    model = Cliente
    form_class = ClienteForm
    success_url = reverse_lazy("finances:clientes_list")

class ClienteDel(DeleteView):
    model = Cliente
    template_name = "finances/confirm_delete.html"
    success_url = reverse_lazy("finances:clientes_list")


# Proveedores
class ProveedoresList(ListView):
    model = Proveedor
    paginate_by = 25

class ProveedorNew(CreateView):
    model = Proveedor
    form_class = ProveedorForm
    success_url = reverse_lazy("finances:proveedores_list")

class ProveedorEdit(UpdateView):
    model = Proveedor
    form_class = ProveedorForm
    success_url = reverse_lazy("finances:proveedores_list")

class ProveedorDel(DeleteView):
    model = Proveedor
    template_name = "finances/confirm_delete.html"
    success_url = reverse_lazy("finances:proveedores_list")


# Centro de costo
class CentroCostoList(ListView):
    model = CentroCosto
    paginate_by = 25

class CentroCostoNew(CreateView):
    model = CentroCosto
    form_class = CentroCostoForm
    success_url = reverse_lazy("finances:cc_list")

class CentroCostoEdit(UpdateView):
    model = CentroCosto
    form_class = CentroCostoForm
    success_url = reverse_lazy("finances:cc_list")

class CentroCostoDel(DeleteView):
    model = CentroCosto
    template_name = "finances/confirm_delete.html"
    success_url = reverse_lazy("finances:cc_list")


# Registro de cuentas (Asientos)
class AsientoList(ListView):
    model = Asiento
    paginate_by = 25

class AsientoNew(CreateView):
    model = Asiento
    form_class = AsientoForm
    success_url = reverse_lazy("finances:asientos")

class AsientoEdit(UpdateView):
    model = Asiento
    form_class = AsientoForm
    success_url = reverse_lazy("finances:asientos")

class AsientoDel(DeleteView):
    model = Asiento
    template_name = "finances/confirm_delete.html"
    success_url = reverse_lazy("finances:asientos")
