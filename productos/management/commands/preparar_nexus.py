from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group,Permission
from productos.models import Categoria,Proveedor,Ubicacion,Producto
class Command(BaseCommand):
    help='Crea grupos y datos de demostración (sin contraseñas predeterminadas).'
    def handle(self,*args,**kwargs):
        for nombre,codigos in {'Operador':['add_producto','change_producto','add_movimiento','view_producto','view_movimiento','view_categoria','view_proveedor','view_ubicacion'],'Consulta':['view_producto','view_movimiento','view_categoria','view_proveedor','view_ubicacion']}.items():
            g,_=Group.objects.get_or_create(name=nombre);g.permissions.set(Permission.objects.filter(content_type__app_label='productos',codename__in=codigos))
        u,_=Ubicacion.objects.get_or_create(nombre='Almacén principal')
        prov,_=Proveedor.objects.get_or_create(nombre='Proveedor de demostración')
        for sku,n,costo,cat in [('NB-001','Dell Latitude 5540',42500,'Computadoras'),('FW-001','FortiGate 60F',38000,'Seguridad'),('SW-001','Cisco Catalyst',65000,'Redes'),('SSD-001','Samsung 990 EVO',5900,'Almacenamiento'),('MON-001','Samsung ViewFinity',18500,'Periféricos')]:
            c,_=Categoria.objects.get_or_create(nombre=cat);Producto.objects.get_or_create(sku=sku,defaults={'nombre':n,'precio':costo,'categoria':c,'proveedor':prov,'ubicacion':u})
        self.stdout.write(self.style.SUCCESS('Grupos y catálogo preparados. Registra entradas desde Nexus.'))

        from productos.models import Articulo
        for titulo,resumen,contenido in [
            ('Cómo organizar un inventario tecnológico','Buenas prácticas para identificar y clasificar activos.','Asigna un código único a cada referencia, organiza categorías y registra las ubicaciones. Revisa periódicamente las cantidades disponibles.'),
            ('Por qué registrar entradas y salidas','La trazabilidad permite conocer el origen de los cambios.','Registra cada movimiento con su cantidad, motivo y responsable. Compara el stock físico con el registrado para detectar diferencias.'),
            ('Seguridad en la gestión de activos','Protege el acceso a la información del inventario.','Usa cuentas individuales, permisos según responsabilidades y copias de seguridad. No compartas credenciales ni publiques datos sensibles.')]:
            Articulo.objects.get_or_create(titulo=titulo,defaults={'resumen':resumen,'contenido':contenido})
