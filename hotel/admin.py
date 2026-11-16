from django.contrib import admin
from .models import Habitacion,Huesped,Reserva
admin.site.site_header='Hotel Ríos del Sur'
admin.site.site_title='Administración del hotel'
class SoloLectura(admin.ModelAdmin):
    def has_add_permission(self,request): return False
    def has_change_permission(self,request,obj=None): return False
    def has_delete_permission(self,request,obj=None): return False
@admin.register(Habitacion)
class HabitacionAdmin(SoloLectura):
    list_display=('numero','tipo','capacidad','tarifa','estado')
    list_filter=('tipo','estado')
    search_fields=('numero',)
@admin.register(Huesped)
class HuespedAdmin(SoloLectura):
    list_display=('nombre','documento','correo','telefono')
    search_fields=('nombre','documento')
@admin.register(Reserva)
class ReservaAdmin(SoloLectura):
    list_display=('codigo','huesped','habitacion','entrada','salida','estado')
    list_filter=('estado',)
