import secrets
from pathlib import Path
from django.conf import settings
from django.core.management.base import BaseCommand,CommandError
class Command(BaseCommand):
    help='Agrega una clave Django local al .env sin cambiar la contraseña MySQL.'
    def handle(self,*args,**kwargs):
        p=Path(settings.BASE_DIR)/'.env'
        if not p.exists(): raise CommandError('Falta .env. Copia .env.example y configura tu conexión.')
        contenido=p.read_text(encoding='utf-8-sig')
        if not any(line.strip().startswith('DJANGO_SECRET_KEY=') for line in contenido.splitlines()):
            with p.open('a',encoding='utf-8') as f: f.write('\nDJANGO_SECRET_KEY='+secrets.token_urlsafe(50)+'\n')
        self.stdout.write(self.style.SUCCESS('Configuración local preparada.'))
