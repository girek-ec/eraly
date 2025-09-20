from django.db import models
from django.utils import timezone


class Unidad(models.Model):
    nombre  = models.CharField(max_length=60, unique=True)
    simbolo = models.CharField(max_length=10, blank=True)

    def __str__(self):
        return self.simbolo or self.nombre


class Nutriente(models.Model):
    nombre = models.CharField(max_length=60, unique=True)
    alias  = models.CharField(max_length=60, blank=True)
    unidad = models.ForeignKey(Unidad, on_delete=models.PROTECT, related_name="nutrientes")
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.alias or self.nombre


class Ingrediente(models.Model):
    TIPOS = [
        ("HN", "Hembras nuevas"),
        ("HG", "Hembras gestantes"),
        ("HL", "Hembras lactantes"),
        ("A1", "Alimento 1"),
        ("A2", "Alimento 2"),
        ("A3", "Alimento 3"),
        ("A4", "Alimento 4"),
        ("A5", "Alimento 5"),
    ]
    nombre = models.CharField(max_length=80)
    alias = models.CharField(max_length=80, blank=True)
    unidad_compra = models.ForeignKey(Unidad, on_delete=models.PROTECT, related_name="ingredientes")
    precio_unitario = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    proveedor = models.ForeignKey("finances.Proveedor", null=True, blank=True,
                                  on_delete=models.SET_NULL, related_name="ingredientes")
    tipo = models.CharField(max_length=3, choices=TIPOS, blank=True)  # <-- NUEVO
    inventario_kg = models.DecimalField(max_digits=12, decimal_places=2, default=0)  # opcional

    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class IngredienteNutriente(models.Model):
    ingrediente = models.ForeignKey(Ingrediente, on_delete=models.CASCADE, related_name="composicion")
    nutriente   = models.ForeignKey(Nutriente, on_delete=models.PROTECT)
    valor       = models.DecimalField(max_digits=12, decimal_places=4)  # % o g/kg

    class Meta:
        unique_together = ("ingrediente", "nutriente")

    def __str__(self):
        return f"{self.ingrediente} - {self.nutriente}"


class Racion(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    alias  = models.CharField(max_length=80, blank=True)
    precio = models.DecimalField(max_digits=12, decimal_places=4, default=0)

    def __str__(self):
        return self.alias or self.nombre

    def calcular_precio(self):
        total = 0
        for it in self.items.all():
            pu = it.precio_unitario if it.precio_unitario is not None else (
                it.ingrediente.precio_unitario if it.ingrediente else 0
            )
            total += (it.inclusion_kg or 0) * (pu or 0)
        return total


class RacionIngrediente(models.Model):
    racion         = models.ForeignKey(Racion, on_delete=models.CASCADE, related_name="items")
    ingrediente    = models.ForeignKey(Ingrediente, on_delete=models.PROTECT)
    inclusion_kg   = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    precio_unitario = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)

    def __str__(self):
        return f"{self.racion} - {self.ingrediente}"


class RacionRestriccion(models.Model):
    racion    = models.ForeignKey(Racion, on_delete=models.CASCADE, related_name="restricciones")
    nutriente = models.ForeignKey(Nutriente, on_delete=models.PROTECT)
    minimo    = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)
    maximo    = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True)

    class Meta:
        unique_together = ("racion", "nutriente")

    def __str__(self):
        return f"{self.racion} - {self.nutriente}"


class MovimientoAlimentoGrupo(models.Model):
    fecha = models.DateField()
    grupo = models.ForeignKey("groups.Grupo", on_delete=models.PROTECT)
    proveedor = models.CharField(max_length=120, blank=True, null=True)
    documento = models.CharField(max_length=60, blank=True, null=True)
    lote = models.CharField(max_length=60, blank=True, null=True)
    descripcion = models.CharField(max_length=160, blank=True, null=True)

    cantidad_kg = models.DecimalField(max_digits=12, decimal_places=3)
    costo_total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        ordering = ["-fecha"]

    def __str__(self):
        return f"{self.fecha} {self.grupo} {self.cantidad_kg} kg"


class FeedDelivery(models.Model):
    fecha = models.DateField(default=timezone.localdate)
    turno = models.CharField(max_length=2, choices=[('AM', 'AM'), ('PM', 'PM')])
    lote = models.ForeignKey("groups.Grupo", on_delete=models.CASCADE, related_name="entregas_alimento")
    racion = models.CharField(max_length=80)
    kg_totales = models.FloatField()
    cabezas_dia = models.PositiveIntegerField()
    observacion = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-fecha", "-id"]

    def __str__(self):
        return f"{self.fecha} {self.turno} {self.lote} {self.kg_totales}kg"

class FeedKardex(models.Model):
    fecha = models.DateField(default=timezone.localdate)
    producto = models.CharField(max_length=80)
    entrada_kg = models.FloatField(default=0)
    salida_kg = models.FloatField(default=0)
    saldo_kg = models.FloatField(default=0)
    ref_lote = models.ForeignKey("groups.Grupo", null=True, blank=True,
                                 on_delete=models.SET_NULL)
    nota = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-fecha", "-id"]

    def __str__(self):
        mov = self.entrada_kg or self.salida_kg
        return f"{self.fecha} {self.producto} {mov:+}kg"