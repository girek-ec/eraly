from django import template

register = template.Library()

@register.filter
def split(value, sep=","):
    """
    {{ "a,b,c"|split:"," }} -> ["a","b","c"]
    Si value es None, devuelve [].
    """
    if value is None:
        return []
    return [s for s in str(value).split(sep)]

@register.filter(name="get")
def get_attr(obj, name):
    """
    - Formularios: {{ form|get:"campo" }} -> BoundField (form["campo"])
    - Objetos/dicts: getattr/obj[name] si aplica
    """
    # BoundField en formularios
    try:
        return obj[name]
    except Exception:
        pass
    # Dict
    try:
        return obj.get(name)
    except Exception:
        pass
    # Atributo normal
    return getattr(obj, name, None)

@register.filter
def in_list(value, csv):
    """
    {{ "campo"|in_list:"a,b,c" }} -> True/False
    Compara por igualdad exacta (sin espacios alrededor).
    """
    if csv is None:
        return False
    items = [s.strip() for s in str(csv).split(",") if s.strip() != ""]
    return str(value).strip() in items

@register.filter
def get_item(d, key):
    """Accede a un dict por clave desde plantillas: {{ dict|get_item:"clave" }}"""
    try:
        return d.get(key)
    except Exception:
        return None

@register.filter
def uspace(value):
    """snake_case -> 'snake case' (reemplaza '_' por espacio para headers/tablas)."""
    if value is None:
        return ""
    return str(value).replace("_", " ")

@register.filter
def isin(value, seq):
    """
    Devuelve True si 'value' está en 'seq' (lista/tupla).
    Útil en plantillas: {% if f|isin:row_numeric_fields %}...
    """
    try:
        return value in seq
    except Exception:
        return False