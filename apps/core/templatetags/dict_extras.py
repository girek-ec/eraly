# templates/templatetags/ui_extras.py
from django import template
register = template.Library()

@register.filter
def get_item(d, k):
    try:
        return d.get(k)
    except Exception:
        return None

@register.filter
def uspace(s):
    try:
        return str(s).replace("_", " ")
    except Exception:
        return s

@register.filter
def isin(value, seq):
    try:
        return value in seq
    except Exception:
        return False