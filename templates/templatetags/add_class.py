from django import template
register = template.Library()

@register.filter
def add_class(field, css):
    field.field.widget.attrs["class"] = (
        field.field.widget.attrs.get("class","") + " " + css
    ).strip()
    return field