from django.contrib import admin
from .models import Producto,Categoria,Proveedor,Ubicacion,Movimiento,Auditoria
admin.site.site_header='Nexus | Administración'
admin.site.register([Categoria,Proveedor,Ubicacion])
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display=('sku','nombre','cantidad','activo')
    readonly_fields=('cantidad','activo')
    def has_delete_permission(self,request,obj=None): return False
    def has_add_permission(self,request): return False
@admin.register(Movimiento,Auditoria)
class HistorialAdmin(admin.ModelAdmin):
    def has_add_permission(self,request): return False
    def has_change_permission(self,request,obj=None): return False
    def has_delete_permission(self,request,obj=None): return False

from .models import Articulo
@admin.register(Articulo)
class ArticuloAdmin(admin.ModelAdmin):
    list_display=('titulo','publicado','fecha')
    list_filter=('publicado',)
    search_fields=('titulo','contenido')
