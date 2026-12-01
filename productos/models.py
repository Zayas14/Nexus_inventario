from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from decimal import Decimal
class Categoria(models.Model):
    nombre=models.CharField(max_length=100,unique=True)
    class Meta: ordering=['nombre']
    def __str__(self): return self.nombre
class Proveedor(models.Model):
    nombre=models.CharField(max_length=150,unique=True)
    rnc=models.CharField(max_length=20,blank=True)
    telefono=models.CharField(max_length=30,blank=True)
    correo=models.EmailField(blank=True)
    def __str__(self): return self.nombre
class Ubicacion(models.Model):
    nombre=models.CharField(max_length=100,unique=True)
    def __str__(self): return self.nombre
class Producto(models.Model):
    sku=models.CharField(max_length=60,unique=True)
    nombre=models.CharField(max_length=180)
    descripcion=models.TextField(blank=True)
    marca=models.CharField(max_length=80,blank=True)
    modelo=models.CharField(max_length=80,blank=True)
    categoria=models.ForeignKey(Categoria,on_delete=models.PROTECT,null=True,blank=True)
    proveedor=models.ForeignKey(Proveedor,on_delete=models.PROTECT,null=True,blank=True)
    ubicacion=models.ForeignKey(Ubicacion,on_delete=models.PROTECT,null=True,blank=True)
    precio=models.DecimalField('Costo unitario (RD$)',max_digits=12,decimal_places=2,validators=[MinValueValidator(Decimal('0'))])
    cantidad=models.PositiveIntegerField(default=0)
    stock_minimo=models.PositiveIntegerField(default=5)
    imagen=models.ImageField(upload_to='productos/',blank=True)
    activo=models.BooleanField(default=True)
    fecha_registro=models.DateTimeField(auto_now_add=True)
    actualizado=models.DateTimeField(auto_now=True)
    class Meta:
        ordering=['nombre','pk']
        constraints=[models.CheckConstraint(condition=models.Q(precio__gte=0),name='precio_no_negativo'),models.CheckConstraint(condition=models.Q(cantidad__gte=0),name='stock_no_negativo')]
    @property
    def estado(self): return 'Agotado' if self.cantidad==0 else 'Stock bajo' if self.cantidad<=self.stock_minimo else 'Disponible'
    @property
    def valor(self): return self.precio*self.cantidad
    def __str__(self): return f'{self.sku} · {self.nombre}'
class Movimiento(models.Model):
    producto=models.ForeignKey(Producto,on_delete=models.PROTECT,related_name='movimientos')
    tipo=models.CharField(max_length=10,choices=[('entrada','Entrada'),('salida','Salida')])
    cantidad=models.PositiveIntegerField(validators=[MinValueValidator(1)])
    anterior=models.PositiveIntegerField()
    posterior=models.PositiveIntegerField()
    motivo=models.CharField(max_length=250)
    usuario=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    fecha=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-fecha','-pk']
class Auditoria(models.Model):
    usuario=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    accion=models.CharField(max_length=250)
    fecha=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-fecha','-pk']

class Articulo(models.Model):
    titulo=models.CharField(max_length=180)
    resumen=models.CharField(max_length=300)
    contenido=models.TextField()
    publicado=models.BooleanField(default=True)
    fecha=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-fecha','-pk']
    def __str__(self): return self.titulo
