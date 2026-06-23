from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Retorna item de um dicionário pela chave. Uso: {{ dict|get_item:key }}"""
    return dictionary.get(key, [])
