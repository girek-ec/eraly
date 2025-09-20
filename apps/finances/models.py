from django.db import models

# Grupos de cuenta (puedes ampliar/editar libremente)
ACCOUNT_GROUP_CHOICES = [
    ("COMPRAS_ANIMALES", "Compras Animales"),
    ("COMPRAS_ORIGEN_PROPIO", "Compras Animales Origen Propio"),
    ("MEDICAMENTOS", "Medicamentos"),
    ("VETERINARIO", "Veterinario"),
    ("SUMINISTROS", "Suministros"),
    ("MANTENIMIENTO", "Mantenimiento"),
    ("ESTIERCOL", "Estiércol"),
    ("DEPRECIACION", "Depreciación Instalaciones"),
    ("EMPLEADOS", "Empleados"),
    ("GASTOS_FIN", "Gastos Financieros"),
    ("MANEJO", "Estabulación y Manejo"),
    ("OTROS_GASTOS", "Otros Gastos"),
    ("IA", "Inseminación Artificial"),
    ("ALIMENTO", "Alimento"),
    ("VENTAS_ANIMALES", "Ventas Animales"),
    ("VENTAS_PROPIOS", "Ventas Animales Propios"),
    ("VENTAS_LECHE", "Ventas leche"),
    ("OTROS_INGRESOS", "Otros Ingresos"),
]

class Cuenta(models.Model):
    TIPO = [("ING", "Ingreso"), ("GAS", "Gasto")]
    codigo       = models.CharField(max_length=20, unique=True)
    nombre       = models.CharField(max_length=80)
    descripcion  = models.CharField(max_length=200, blank=True)
    grupo        = models.CharField(max_length=40, choices=ACCOUNT_GROUP_CHOICES, blank=True)
    tipo         = models.CharField(max_length=3, choices=TIPO)
    parent       = models.ForeignKey("self", null=True, blank=True,
                                     on_delete=models.SET_NULL, related_name="subcuentas")
    activa       = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.codigo} — {self.nombre}"

class Cliente(models.Model):
    nombre = models.CharField(max_length=120)
    alias  = models.CharField(max_length=60, blank=True)
    activo = models.BooleanField(default=True)
    def __str__(self): return self.nombre

class Proveedor(models.Model):
    nombre = models.CharField(max_length=120)
    alias  = models.CharField(max_length=60, blank=True)
    ruc = models.CharField(max_length=50, blank=True, null=True)
    activo = models.BooleanField(default=True)

    @property
    def nit(self):
        # alias para compatibilidad con plantillas antiguas
        return self.ruc
    def __str__(self): return self.nombre


class CentroCosto(models.Model):
    nombre = models.CharField(max_length=120, unique=True, null=True, blank=True)
    alias  = models.CharField(max_length=60, blank=True)
    activo = models.BooleanField(default=True)
    def __str__(self): return self.nombre

class Asiento(models.Model):
    """Registro de cuentas (ingresos/gastos que no vienen de animales/alimento)."""
    fecha        = models.DateField()
    cuenta       = models.ForeignKey(Cuenta, on_delete=models.PROTECT, related_name="asientos")
    importe      = models.DecimalField(max_digits=12, decimal_places=2)
    descripcion  = models.CharField(max_length=200, blank=True)
    documento    = models.CharField(max_length=80, blank=True)

    # Vínculos opcionales
    proveedor    = models.ForeignKey(Proveedor, null=True, blank=True, on_delete=models.SET_NULL)
    cliente      = models.ForeignKey(Cliente,   null=True, blank=True, on_delete=models.SET_NULL)
    centro_costo = models.ForeignKey(CentroCosto, null=True, blank=True, on_delete=models.SET_NULL)
    grupo_lote   = models.ForeignKey("groups.Grupo", null=True, blank=True, on_delete=models.SET_NULL)

    creado_en    = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha", "-id"]

    def __str__(self):
        return f"{self.fecha} · {self.cuenta} · {self.importe}"
