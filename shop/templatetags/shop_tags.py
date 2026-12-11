from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def euro(value):
    """39.5 -> '39,50 €' (deutsche Schreibweise, Tausenderpunkt)."""
    if value is None or value == "":
        return ""
    amount = Decimal(value).quantize(Decimal("0.01"))
    whole, cents = f"{amount:,.2f}".split(".")
    return f"{whole.replace(',', '.')},{cents} €"
