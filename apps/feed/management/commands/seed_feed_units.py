# apps/feed/management/commands/seed_feed_units.py
from django.core.management.base import BaseCommand
from apps.feed.models import Unidad

UNITS = [
    "kIU/kg", "mg/kg", "mcg/kg", "g/kg", "mEq/kg", "kcal/kg",
    "MJ/kg", "kJ/kg", "ppm", "%", "IU/kg"
]

class Command(BaseCommand):
    help = "Carga unidades típicas para nutrientes/ingredientes"

    def handle(self, *args, **kwargs):
        created = 0
        for simb in UNITS:
            obj, was_created = Unidad.objects.get_or_create(simbolo=simb, defaults={"nombre": simb})
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Unidades listas. Nuevas creadas: {created}"))
