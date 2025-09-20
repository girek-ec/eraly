
from django.db import models
from django.contrib.auth import get_user_model

class UserPreference(models.Model):
    LAYOUT_CHOICES = (("side","Lateral"),("bottom","Inferior"),("grid","Grid"))
    user = models.OneToOneField(get_user_model(), on_delete=models.CASCADE, related_name="preference")
    layout = models.CharField(max_length=10, choices=LAYOUT_CHOICES, default="side")
    theme = models.CharField(max_length=20, default="light")
    def __str__(self):
        return f"Prefs({self.user})"
