from django.urls import path
from . import views

app_name = "finances"

urlpatterns = [
    # Cuentas
    path("cuentas/", views.CuentaList.as_view(), name="cuentas_list"),
    path("cuentas/nuevo/", views.CuentaNew.as_view(), name="cuentas_new"),
    path("cuentas/<int:pk>/editar/", views.CuentaEdit.as_view(), name="cuentas_edit"),
    path("cuentas/<int:pk>/eliminar/", views.CuentaDel.as_view(), name="cuentas_del"),

    # Clientes
    path("clientes/", views.ClienteList.as_view(), name="clientes_list"),
    path("clientes/nuevo/", views.ClienteNew.as_view(), name="clientes_new"),
    path("clientes/<int:pk>/editar/", views.ClienteEdit.as_view(), name="clientes_edit"),
    path("clientes/<int:pk>/eliminar/", views.ClienteDel.as_view(), name="clientes_del"),

    # Proveedores
    path("proveedores/", views.ProveedoresList.as_view(), name="proveedores_list"),
    path("proveedores/nuevo/", views.ProveedorNew.as_view(), name="proveedores_new"),
    path("proveedores/<int:pk>/editar/", views.ProveedorEdit.as_view(), name="proveedores_edit"),
    path("proveedores/<int:pk>/eliminar/", views.ProveedorDel.as_view(), name="proveedores_del"),

    # Centros de costo
    path("centros/", views.CentroCostoList.as_view(), name="cc_list"),
    path("centros/nuevo/", views.CentroCostoNew.as_view(), name="cc_new"),
    path("centros/<int:pk>/editar/", views.CentroCostoEdit.as_view(), name="cc_edit"),
    path("centros/<int:pk>/eliminar/", views.CentroCostoDel.as_view(), name="cc_del"),

    # Asientos
    path("asientos/", views.AsientoList.as_view(), name="asientos"),
    path("asientos/nuevo/", views.AsientoNew.as_view(), name="asientos_new"),
    path("asientos/<int:pk>/editar/", views.AsientoEdit.as_view(), name="asientos_edit"),
    path("asientos/<int:pk>/eliminar/", views.AsientoDel.as_view(), name="asientos_del"),
]
