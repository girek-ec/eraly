from django.apps import AppConfig

class GroupsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.groups'   # 👈 RUTA COMPLETA
    label = 'groups'       # 👈 app_label (está bien que sea "groups")
