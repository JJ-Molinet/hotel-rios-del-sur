"""Preparación e inicio local. Ejecutar con el Python del entorno virtual."""
import os
import subprocess
import sys
from pathlib import Path
raiz=Path(__file__).resolve().parent
os.chdir(raiz)
if not (raiz/'.env').exists():
    print('Falta .env. Copia .env.example a .env y coloca tu contraseña de MySQL.');sys.exit(1)
for args in [('preparar_local',),('check',),('makemigrations','hotel'),('migrate',),('datos_demo',)]:
    resultado=subprocess.run([sys.executable,'manage.py',*args])
    if resultado.returncode:
        print('Se detuvo la preparación. Copia el error para revisarlo.');sys.exit(resultado.returncode)
print('\nAbre http://127.0.0.1:8000/ y entra a Acceso personal con tu usuario.\n')
subprocess.run([sys.executable,'manage.py','runserver'])
