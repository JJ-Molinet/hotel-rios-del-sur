from django.core.management.base import BaseCommand
from hotel.models import Habitacion,Huesped
class Command(BaseCommand):
    help='Agrega datos ficticios sin sobrescribir registros existentes.'
    def handle(self,*args,**kwargs):
        for numero,tipo,capacidad,tarifa in [('101','Doble',2,45000),('102','Individual',1,30000),('201','Familiar',4,75000),('202','Doble',2,50000)]:
            Habitacion.objects.get_or_create(numero=numero,defaults={'tipo':tipo,'capacidad':capacidad,'tarifa':tarifa,'caracteristicas':'Baño privado, wifi y calefacción.','estado':'Disponible'})
        Huesped.objects.get_or_create(documento='DEMO-001',defaults={'nombre':'Cliente de Prueba','correo':'cliente@example.com','telefono':'+56900000000'})
        self.stdout.write(self.style.SUCCESS('Datos de demostración disponibles.'))
