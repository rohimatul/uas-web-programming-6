from decimal import (
    Decimal,
    InvalidOperation,
    ROUND_HALF_UP,
)

from django import template

register = template.Library()


@register.filter
def rupiah(value):
    try:
        num = Decimal(str(value)).quantize(
            Decimal('0.00'),
            rounding=ROUND_HALF_UP
        )
    except (TypeError, ValueError, InvalidOperation):
        return value

    bagian_int = int(num)
    bagian_dec = int((num - bagian_int) * 100)

    terbalik = str(abs(bagian_int))[::-1]
    pisah = []
    for i in range(0, len(terbalik), 3):
        pisah.append(terbalik[i:i+3])
    ribuan = '.'.join(pisah)[::-1]

    if bagian_int < 0:
        ribuan = '-' + ribuan

    return f'Rp {ribuan},{bagian_dec:02d}'