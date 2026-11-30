"""Lógica de precios reutilizada por ambas variantes."""
from .datos import CUPONES


def calcular_total(precio, cupon=None, descuentos_activos=False):
    """Devuelve el total a pagar. El cupón solo aplica si la variante tiene descuentos."""
    if not descuentos_activos or not cupon:
        return round(precio, 2)
    porcentaje = CUPONES.get(cupon.upper(), 0)
    return round(precio * (1 + porcentaje), 2)
