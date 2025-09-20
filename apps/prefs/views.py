
from django.http import JsonResponse
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import UserPreference

class SetLayoutView(LoginRequiredMixin, View):
    def post(self, request):
        layout = request.POST.get("layout","side")
        pref, _ = UserPreference.objects.get_or_create(user=request.user)
        pref.layout = layout
        pref.save()
        request.session["ui_layout"] = layout
        return JsonResponse({"ok": True, "layout": layout})
