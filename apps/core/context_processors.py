
def ui_layout(request):
    return {
        "ui_layout": request.session.get("ui_layout", "side"),
        "app_name": "ERALY",
    }
