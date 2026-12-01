from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.db import transaction
from productos.models import Producto
from productos.services import mover

class Command(BaseCommand):
    help = 'Registra existencias ficticias solo para productos demo sin historial.'
    def add_arguments(self, parser):
        parser.add_argument('usuario')
    @transaction.atomic
    def handle(self, *args, **options):
        user = get_user_model().objects.filter(username=options['usuario'], is_superuser=True, is_active=True).first()
        if not user:
            raise CommandError('Se requiere un administrador activo.')
        for sku, cantidad in {'NB-001':15,'FW-001':2,'SW-001':8,'SSD-001':12,'MON-001':10}.items():
            p = Producto.objects.filter(sku=sku, activo=True, cantidad=0).first()
            if p and not p.movimientos.exists():
                mover(p, 'entrada', cantidad, 'Existencias ficticias de demostracion', user)
                self.stdout.write(f'{sku}: {cantidad} unidades demo')
