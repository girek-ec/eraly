
from django.urls import path
from .views import SetLayoutView
urlpatterns = [ path('set-layout/', SetLayoutView.as_view(), name='set_layout'), ]
