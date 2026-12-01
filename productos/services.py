from django.db import transaction
from django.db.models import F
from django.core.exceptions import ValidationError
from .models import Producto, Movimiento, Auditoria
@transaction.atomic
def mover(producto,tipo,cantidad,motivo,usuario):
    if tipo not in ('entrada','salida') or cantidad<=0: raise ValidationError('Movimiento inválido.')
    delta=cantidad if tipo=='entrada' else -cantidad
    qs=Producto.objects.filter(pk=producto.pk,activo=True)
    if delta<0: qs=qs.filter(cantidad__gte=cantidad)
    if not qs.update(cantidad=F('cantidad')+delta): raise ValidationError('Stock insuficiente o producto inactivo.')
    producto.refresh_from_db()
    m=Movimiento.objects.create(producto=producto,tipo=tipo,cantidad=cantidad,anterior=producto.cantidad-delta,posterior=producto.cantidad,motivo=motivo,usuario=usuario)
    Auditoria.objects.create(usuario=usuario,accion=f'{tipo}: {producto.sku} ({cantidad})')
    return m
