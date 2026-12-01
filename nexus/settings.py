import os
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
DEBUG=os.getenv('NEXUS_DEBUG','1')=='1'
SECRET_KEY=os.getenv('NEXUS_SECRET_KEY','django-insecure-local-demo-only') if DEBUG else os.environ['NEXUS_SECRET_KEY']
ALLOWED_HOSTS=os.getenv('NEXUS_HOSTS','localhost,127.0.0.1').split(',')
INSTALLED_APPS=['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','productos']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF='nexus.urls'
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3'}}
AUTH_PASSWORD_VALIDATORS=[{'NAME':'django.contrib.auth.password_validation.'+x} for x in ['UserAttributeSimilarityValidator','MinimumLengthValidator','CommonPasswordValidator','NumericPasswordValidator']]
LANGUAGE_CODE='es-do'
TIME_ZONE='America/Santo_Domingo'
USE_I18N=True
USE_TZ=True
STATIC_URL='/static/'
STATICFILES_DIRS=[BASE_DIR/'static']
STATIC_ROOT=BASE_DIR/'staticfiles'
MEDIA_URL='/media/'
MEDIA_ROOT=BASE_DIR/'media'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
LOGIN_URL='login'
LOGIN_REDIRECT_URL='inicio'
LOGOUT_REDIRECT_URL='login'
SESSION_COOKIE_SECURE=not DEBUG
CSRF_COOKIE_SECURE=not DEBUG
SECURE_SSL_REDIRECT=not DEBUG

# SMTP: configurar variables de entorno antes de arrancar.
EMAIL_BACKEND='django.core.mail.backends.smtp.EmailBackend' if os.getenv('NEXUS_SMTP_HOST') else 'django.core.mail.backends.console.EmailBackend'
EMAIL_HOST=os.getenv('NEXUS_SMTP_HOST','localhost')
EMAIL_PORT=int(os.getenv('NEXUS_SMTP_PORT','587'))
EMAIL_HOST_USER=os.getenv('NEXUS_SMTP_USER','')
EMAIL_HOST_PASSWORD=os.getenv('NEXUS_SMTP_PASSWORD','')
EMAIL_USE_TLS=os.getenv('NEXUS_SMTP_TLS','1')=='1'
EMAIL_TIMEOUT=15
DEFAULT_FROM_EMAIL=os.getenv('NEXUS_SMTP_FROM',EMAIL_HOST_USER or 'nexus@example.invalid')
CONTACT_EMAIL=os.getenv('NEXUS_CONTACT_EMAIL','nexus@example.invalid')
LOGOUT_REDIRECT_URL='home'
