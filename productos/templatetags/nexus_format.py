from django import template
from decimal import Decimal, InvalidOperation
register = template.Library()

@register.filter
def dinero(value):
    try:
        return format(Decimal(str(value)), ",.2f")
    except (InvalidOperation, ValueError, TypeError):
        return "—"
