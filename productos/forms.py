from django import forms
from .models import Producto, Movimiento, Categoria, Proveedor, Ubicacion
class ProductoForm(forms.ModelForm):
    cantidad_inicial=forms.IntegerField(min_value=0,initial=0,required=False)
    class Meta:
        model=Producto
        fields=['sku','nombre','descripcion','marca','modelo','categoria','proveedor','ubicacion','precio','stock_minimo','imagen']
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        if self.instance.pk: self.fields.pop('cantidad_inicial')
    def clean_imagen(self):
        f=self.cleaned_data.get('imagen')
        if f and f.size>5*1024*1024: raise forms.ValidationError('Máximo 5 MB.')
        if f and hasattr(f,'image') and f.image.format not in ('JPEG','PNG','WEBP'): raise forms.ValidationError('Utiliza JPG, PNG o WebP.')
        return f
class MovimientoForm(forms.ModelForm):
    class Meta:
        model=Movimiento
        fields=['producto','tipo','cantidad','motivo']
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['producto'].queryset=Producto.objects.filter(activo=True)
