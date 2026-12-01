from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse
from .models import Producto,Movimiento
from .services import mover
class NexusTests(TestCase):
    def setUp(self):
        self.u=get_user_model().objects.create_user('prueba',password='test-only-123')
        self.p=Producto.objects.create(sku='T1',nombre='Prueba',precio=10)
    def test_login(self): self.assertEqual(self.client.get(reverse('inicio')).status_code,302)
    def test_permission(self):
        self.client.force_login(self.u);self.assertEqual(self.client.get(reverse('nuevo')).status_code,403)
    def test_movimiento(self):
        mover(self.p,'entrada',5,'Prueba',self.u);mover(self.p,'salida',2,'Prueba',self.u);self.p.refresh_from_db();self.assertEqual(self.p.cantidad,3);self.assertEqual(Movimiento.objects.count(),2)
    def test_stock_insuficiente(self):
        with self.assertRaises(ValidationError): mover(self.p,'salida',1,'Prueba',self.u)
        self.assertEqual(Movimiento.objects.count(),0)
    def test_pages(self):
        self.client.force_login(self.u)
        for name in ('inicio','lista_productos','movimientos','reportes'): self.assertEqual(self.client.get(reverse(name)).status_code,200)

    def test_public_pages(self):
        for name in ('home','nosotros','privacidad','contacto','articulos','login'):
            self.assertEqual(self.client.get(reverse(name)).status_code,200)
    def test_contact(self):
        from django.core import mail
        from django.test import override_settings
        with override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'):
            response=self.client.post(reverse('contacto'),{'nombre':'Prueba','correo':'test@example.com','asunto':'Consulta','mensaje':'Mensaje de prueba'})
            self.assertEqual(response.status_code,302)
            self.assertEqual(len(mail.outbox),1)
            self.assertEqual(mail.outbox[0].reply_to,['test@example.com'])
    def test_article_visibility(self):
        from .models import Articulo
        a=Articulo.objects.create(titulo='Borrador',resumen='Resumen',contenido='Contenido',publicado=False)
        self.assertEqual(self.client.get(reverse('articulo',args=[a.pk])).status_code,404)
