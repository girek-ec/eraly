from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import FeedDelivery, FeedKardex

@receiver(post_save, sender=FeedDelivery)
def kardex_salida_por_entrega(sender, instance, created, **kwargs):
    if not created:
        return
    FeedKardex.objects.create(
        fecha=instance.fecha,
        producto=instance.racion,
        salida_kg=instance.kg_totales,
        ref_lote=instance.lote,
        nota=f"Salida por entrega {instance.turno}",
    )



from django.db import transaction
from .models import Unidad

UNITS = ['kIU/kg','mg/kg','mcg/kg','g/kg','mEq/kg','kcal/kg','MJ/kg','kJ/kg','ppm','%','IU/kg']

def load_default_units(sender, **kwargs):
    with transaction.atomic():
        for s in UNITS:
            Unidad.objects.get_or_create(simbolo=s, defaults={'nombre': s})
