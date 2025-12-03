from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """
    Custom template filter to get an item from a dictionary using a variable key
    Usage: {{ my_dict|get_item:key_variable }}
    """
    try:
        return dictionary.get(key)
    except:
        return None