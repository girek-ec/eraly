from django.apps import AppConfig

class FeedConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.feed"

    def ready(self):
        from django.db.models.signals import post_migrate
        from .signals import load_default_units
        post_migrate.connect(load_default_units, sender=self)
