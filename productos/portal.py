from django import forms
from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage
from django.shortcuts import render, redirect, get_object_or_404
from .models import Articulo
import logging
logger=logging.getLogger(__name__)
class ContactoForm(forms.Form):
    nombre=forms.CharField(max_length=100)
    correo=forms.EmailField()
    asunto=forms.CharField(max_length=150)
    mensaje=forms.CharField(max_length=3000,widget=forms.Textarea(attrs={'rows':5}))
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for field in self.fields.values(): field.widget.attrs['class']='form-control'
def home(request): return render(request,'portal/home.html',{'articulos':Articulo.objects.filter(publicado=True)[:3]})
def nosotros(request): return render(request,'portal/nosotros.html')
def privacidad(request): return render(request,'portal/privacidad.html')
def articulos(request): return render(request,'portal/articulos.html',{'articulos':Articulo.objects.filter(publicado=True)})
def articulo(request,pk): return render(request,'portal/articulo.html',{'articulo':get_object_or_404(Articulo,pk=pk,publicado=True)})
def contacto(request):
    form=ContactoForm(request.POST if request.method=='POST' else None)
    if request.method=='POST' and form.is_valid():
        d=form.cleaned_data
        try:
            sent=EmailMessage('Nexus: '+d['asunto'],d['nombre']+' ('+d['correo']+')\n\n'+d['mensaje'],settings.DEFAULT_FROM_EMAIL,[settings.CONTACT_EMAIL],reply_to=[d['correo']]).send()
            if not sent: raise RuntimeError('Correo no enviado')
        except Exception:
            logger.exception('Error enviando contacto')
            messages.error(request,'No se pudo enviar el mensaje. Intenta nuevamente.')
        else:
            messages.success(request,'Mensaje enviado correctamente.' if settings.EMAIL_BACKEND.endswith('smtp.EmailBackend') else 'Mensaje de prueba generado en la consola. SMTP real no configurado.')
            return redirect('contacto')
    return render(request,'portal/contacto.html',{'form':form})
