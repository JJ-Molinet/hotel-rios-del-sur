import os

os.environ.setdefault('DJANGO_SECRET_KEY', 'clave-de-pruebas-no-produccion')
os.environ.setdefault('DEBUG', 'True')

from .settings import *

ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'testserver']
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}
PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']
