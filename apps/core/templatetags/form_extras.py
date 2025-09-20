# apps/core/templatetags/form_extras.py
from django import template

register = template.Library()

@register.filter
def add_class(field, css):
    attrs = field.field.widget.attrs
    current = attrs.get("class", "")
    return field.as_widget(attrs={**attrs, "class": (current + " " + css).strip()})

@register.filter
def widget_type(field):
    return field.field.widget.__class__.__name__

@register.filter
def is_checkbox(field):
    return field.field.widget.__class__.__name__ in ("CheckboxInput", "RadioSelect")

@register.filter
def is_select(field):
    return field.field.widget.__class__.__name__ in ("Select", "SelectMultiple")

@register.filter
def is_textarea(field):
    return field.field.widget.__class__.__name__ == "Textarea"

@register.filter
def as_control(field, variant="primary"):
    """
    Renderiza el campo con clases DaisyUI bonitas (input/select/textarea/checkbox)
    y usa estado de error si el campo tiene errores.
    """
    t = field.field.widget.__class__.__name__
    err = bool(field.errors)
    if t == "CheckboxInput":
        # toggle vistoso
        return field.as_widget(attrs={"class": "toggle toggle-%s" % variant})
    if t in ("Select", "SelectMultiple"):
        css = "select select-bordered select-%s w-full" % ("error" if err else variant)
        return field.as_widget(attrs={"class": css})
    if t == "Textarea":
        css = "textarea textarea-bordered textarea-%s w-full" % ("error" if err else variant)
        return field.as_widget(attrs={"class": css})
    # inputs por defecto
    css = "input input-bordered input-%s w-full" % ("error" if err else variant)
    return field.as_widget(attrs={"class": css})
