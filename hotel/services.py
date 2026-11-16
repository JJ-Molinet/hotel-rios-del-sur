"""Única vía de escritura para reservas y estados de habitaciones.
En MySQL/InnoDB se bloquean las habitaciones en orden de PK dentro de la
transacción. Este protocolo conservador serializa la operación del prototipo.
"""
from django.db import transaction
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Habitacion, Huesped, Reserva

ACTIVAS = ['Confirmada','EnCurso']
def bloquear_habitaciones():
    return list(Habitacion.objects.select_for_update().order_by('pk'))

def disponibles(entrada, salida, personas):
    conflictos=Reserva.objects.filter(estado__in=ACTIVAS,entrada__lt=salida,salida__gt=entrada).values('habitacion_id')
    qs=Habitacion.objects.filter(capacidad__gte=personas).exclude(estado='Mantenimiento').exclude(pk__in=conflictos)
    if entrada <= timezone.localdate():
        qs=qs.filter(estado='Disponible')
    return qs

def validar(h, entrada, salida, personas, excluir=None):
    hoy=timezone.localdate()
    if entrada < hoy: raise ValidationError('La entrada no puede ser anterior a hoy.')
    if salida <= entrada: raise ValidationError('La salida debe ser posterior a la entrada.')
    if personas < 1 or personas > h.capacidad: raise ValidationError('La cantidad de personas supera la capacidad o no es válida.')
    if h.estado == 'Mantenimiento': raise ValidationError('La habitación está en mantenimiento.')
    if entrada == hoy and h.estado != 'Disponible': raise ValidationError('La habitación no está preparada para una entrada hoy.')
    qs=Reserva.objects.filter(habitacion=h,estado__in=ACTIVAS,entrada__lt=salida,salida__gt=entrada)
    if excluir: qs=qs.exclude(pk=excluir)
    if qs.exists(): raise ValidationError('La habitación ya tiene una reserva para esas fechas. Selecciona otra opción.')

@transaction.atomic
def crear(datos, usuario=None, titular=None):
    bloquear_habitaciones()
    h=Habitacion.objects.get(pk=datos['habitacion'].pk)
    validar(h,datos['entrada'],datos['salida'],datos['personas'])
    if titular is None:
        campos={k:datos[k].strip() for k in ['nombre','documento','correo','telefono']}
        titular=Huesped.objects.filter(documento=campos['documento']).first()
        if titular:
            if any(getattr(titular,k).strip().casefold()!=v.casefold() for k,v in campos.items()):
                raise ValidationError('No fue posible validar los datos del titular. Revisa los datos o contacta a recepción.')
        else:
            titular=Huesped(**campos); titular.full_clean(); titular.save()
    r=Reserva(huesped=titular,habitacion=h,entrada=datos['entrada'],salida=datos['salida'],personas=datos['personas'],recepcionista=usuario)
    r.full_clean(); r.save()
    return r

@transaction.atomic
def modificar(pk,datos):
    bloquear_habitaciones()
    r=Reserva.objects.select_for_update().get(pk=pk)
    if r.estado!='Confirmada': raise ValidationError('Solo se modifican reservas confirmadas.')
    h=Habitacion.objects.get(pk=datos['habitacion'].pk)
    validar(h,datos['entrada'],datos['salida'],datos['personas'],r.pk)
    r.habitacion=h; r.entrada=datos['entrada'];r.salida=datos['salida'];r.personas=datos['personas']
    r.full_clean();r.save()
    return r

@transaction.atomic
def transicion(pk,accion):
    bloquear_habitaciones()
    r=Reserva.objects.select_for_update().select_related('habitacion').get(pk=pk)
    h=r.habitacion
    if accion=='cancelar':
        if r.estado!='Confirmada': raise ValidationError('Solo se cancelan reservas confirmadas.')
        r.estado='Cancelada'
    elif accion=='entrada':
        if r.estado!='Confirmada' or h.estado!='Disponible': raise ValidationError('Se requiere reserva confirmada y habitación disponible.')
        if not r.entrada <= timezone.localdate() < r.salida: raise ValidationError('El check-in debe realizarse dentro de las fechas reservadas.')
        if Reserva.objects.filter(habitacion=h,estado='EnCurso').exists(): raise ValidationError('Ya existe una estadía en curso.')
        r.estado='EnCurso';h.estado='Ocupada';h.save(update_fields=['estado'])
    elif accion=='salida':
        if r.estado!='EnCurso': raise ValidationError('Solo se hace check-out de una estadía en curso.')
        r.estado='Finalizada';h.estado='Limpieza';h.save(update_fields=['estado'])
    else: raise ValidationError('Acción no válida.')
    r.save(update_fields=['estado'])
    return r

@transaction.atomic
def guardar_habitacion(datos,pk=None):
    bloquear_habitaciones()
    h=Habitacion.objects.get(pk=pk) if pk else Habitacion()
    if pk:
        ocupada=Reserva.objects.filter(habitacion=h,estado='EnCurso').exists()
        if ocupada and datos['estado']!='Ocupada': raise ValidationError('Realiza el check-out antes de cambiar el estado de esta habitación.')
        if not ocupada and datos['estado']=='Ocupada': raise ValidationError('El estado Ocupada se asigna mediante check-in.')
        if Reserva.objects.filter(habitacion=h,estado__in=ACTIVAS,personas__gt=datos['capacidad']).exists(): raise ValidationError('La capacidad no puede ser menor que la de sus reservas activas.')
    elif datos['estado']=='Ocupada': raise ValidationError('El estado Ocupada se asigna mediante check-in.')
    for k,v in datos.items(): setattr(h,k,v)
    h.full_clean();h.save();return h
