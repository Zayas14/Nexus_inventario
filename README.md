# Nexus 3.0 — Inventario tecnológico
Versión reconstruida a partir del ZIP de correcciones original, para demostración académica local. Python 3.11+ recomendado.

## Windows
Abrir PowerShell en esta carpeta (donde está manage.py):

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py makemigrations productos
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py preparar_nexus
.\.venv\Scripts\python.exe manage.py test
.\.venv\Scripts\python.exe manage.py runserver
```
Abrir http://127.0.0.1:8000/ e iniciar sesión con el usuario creado. Los productos de demostración empiezan en cero; registra entradas para probar el historial. En /admin/ puedes crear usuarios y asignar grupos Operador y Consulta. El superusuario administra todo.

## Alcance
Dashboard, catálogo, filtros, paginación, imágenes locales, entradas/salidas, stock mínimo, historial, desactivación/reactivación, autenticación, grupos, auditoría básica de productos y movimientos, exportaciones de inventario PDF/XLSX/CSV/JSON, modo oscuro y vista tarjetas/tabla.

## Límites
No se recibió la base ni los modelos originales; esta versión crea una base nueva. No copiar encima del proyecto existente. No incluye aún QR, activos serializados, transferencias entre almacenes, garantías, recuperación de contraseña ni informes históricos exportables. Las ubicaciones son una ubicación por referencia. La auditoría no cubre cambios administrativos externos. Los catálogos se crean desde Nexus y se editan desde Django Admin. La búsqueda no implementa normalización de acentos. Las pruebas están incluidas pero no se ejecutaron en el entorno de generación por falta de Django y acceso a PyPI. Se verificó sintaxis Python. No usar en producción sin pruebas, configuración segura, respaldos y revisión de concurrencia y permisos.

## Nexus 3.0 — portal público
La página principal es `/`; el dashboard privado es `/dashboard/`. Bootstrap 5.3.6 está incluido localmente. El comando `preparar_nexus` crea artículos de ejemplo. El administrador puede editarlos desde `/admin/`.

### Correo real (PowerShell)
Antes de ejecutar runserver, configure valores reales en estas variables de entorno:
```powershell
$env:NEXUS_SMTP_HOST = "smtp.example.com"
$env:NEXUS_SMTP_PORT = "587"
$env:NEXUS_SMTP_USER = "cuenta@example.com"
$env:NEXUS_SMTP_PASSWORD = "contraseña-de-aplicacion"
$env:NEXUS_SMTP_FROM = $env:NEXUS_SMTP_USER
$env:NEXUS_CONTACT_EMAIL = "destinatario@example.com"
```
Sin SMTP el formulario imprime el correo en la terminal y muestra un aviso de prueba, no un envío real. Cambie los enlaces genéricos de redes en `productos/templates/portal/social.html` por los perfiles reales del equipo si los tienen. Cree el administrador mediante `createsuperuser`. Suba el código a su repositorio GitHub, sin credenciales ni base de datos real, y entregue su URL junto con el PPTX. Las ilustraciones SVG son conceptuales, no capturas de ejecución.
