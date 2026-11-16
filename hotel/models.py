import uuid
from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator

class Habitacion(models.Model):
    class Tipo(models.TextChoices):
        INDIVIDUAL='Individual','Individual'
        DOBLE='Doble','Doble'
        FAMILIAR='Familiar','Familiar'
    class Estado(models.TextChoices):
        DISPONIBLE='Disponible','Disponible'
        OCUPADA='Ocupada','Ocupada'
        LIMPIEZA='Limpieza','Limpieza'
        MANTENIMIENTO='Mantenimiento','Mantenimiento'
    numero=models.CharField('Número',max_length=10,unique=True)
    tipo=models.CharField(max_length=20,choices=Tipo.choices)
    capacidad=models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    tarifa=models.DecimalField('Tarifa por noche (CLP)',max_digits=10,decimal_places=0,validators=[MinValueValidator(1)])
    caracteristicas=models.TextField('Características')
    estado=models.CharField(max_length=20,choices=Estado.choices,default=Estado.DISPONIBLE)
    class Meta:
        verbose_name='Habitación'
        verbose_name_plural='Habitaciones'
        ordering=['numero']
    def __str__(self): return f'Habitación {self.numero} - {self.tipo}'

class Huesped(models.Model):
    nombre=models.CharField('Nombre completo',max_length=150)
    documento=models.CharField('Documento de identidad',max_length=30,unique=True)
    correo=models.EmailField('Correo electrónico')
    telefono=models.CharField('Teléfono',max_length=20)
    class Meta:
        verbose_name='Huésped'
        verbose_name_plural='Huéspedes'
        ordering=['nombre']
    def __str__(self): return f'{self.nombre} - {self.documento}'

class Reserva(models.Model):
    class Estado(models.TextChoices):
        CONFIRMADA='Confirmada','Confirmada'
        EN_CURSO='EnCurso','En curso'
        CANCELADA='Cancelada','Cancelada'
        FINALIZADA='Finalizada','Finalizada'
    codigo=models.UUIDField('Código de consulta',default=uuid.uuid4,unique=True,editable=False)
    huesped=models.ForeignKey(Huesped,on_delete=models.PROTECT,related_name='reservas',verbose_name='Huésped')
    habitacion=models.ForeignKey(Habitacion,on_delete=models.PROTECT,related_name='reservas',verbose_name='Habitación')
    entrada=models.DateField('Fecha de entrada')
    salida=models.DateField('Fecha de salida')
    personas=models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    estado=models.CharField(max_length=20,choices=Estado.choices,default=Estado.CONFIRMADA)
    recepcionista=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,blank=True,related_name='reservas_registradas')
    creada=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=['-creada']
        constraints=[models.CheckConstraint(condition=models.Q(salida__gt=models.F('entrada')),name='reserva_salida_posterior_entrada'),models.CheckConstraint(condition=models.Q(personas__gte=1),name='reserva_minimo_una_persona')]
    def __str__(self): return f'Reserva {self.codigo} - Habitación {self.habitacion.numero}'
