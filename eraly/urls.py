
from django.contrib import admin
from django.urls import path, include
from apps.core.views import HomeView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),
    path('', HomeView.as_view(), name='home'),
    path('prefs/', include('apps.prefs.urls')),
    path("entrada/", include(("apps.dataentry.urls", "dataentry"), namespace="dataentry")),
    path("animales/", include(("apps.animals.urls", "animals"), namespace="animals")),
    path("grupos/", include(("apps.groups.urls", "groups"), namespace="groups")),


    path("reportes/", include(("apps.reports.urls", "reports"), namespace="reports")),

    path("finanzas/", include(("apps.finances.urls", "finances"), namespace="finances")),
    path("alimentacion/", include(("apps.feed.urls", "feed"), namespace="feed")),
    path("prefs/", include(("apps.prefs.urls", "prefs"), namespace="prefs")),

    path("repro/", include(("apps.repro.urls", "repro"), namespace="repro")),
    # ruta raíz/home (como la tengas)
    path("", include(("apps.core.urls", "core"), namespace="core")),

]
