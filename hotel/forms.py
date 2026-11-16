from django import forms
from django.utils import timezone
from .models import Habitacion,Huesped
class FechasForm(forms.Form):
    entrada=forms.DateField(label='Entrada',widget=forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d'))
    salida=forms.DateField(label='Salida',widget=forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d'))
    personas=forms.IntegerField(min_value=1,max_value=30,initial=1)
    def clean(self):
        d=super().clean();e=d.get('entrada');s=d.get('salida')
        if e and e<timezone.localdate(): self.add_error('entrada','Selecciona hoy o una fecha futura.')
        if e and s and s<=e: self.add_error('salida','La salida debe ser posterior a la entrada.')
        return d
class ReservaForm(FechasForm):
    habitacion=forms.ModelChoiceField(label='Habitación',queryset=Habitacion.objects.all())
class PublicaForm(ReservaForm):
    nombre=forms.CharField(label='Nombre completo',max_length=150)
    documento=forms.CharField(label='Documento de identidad',max_length=30)
    correo=forms.EmailField(label='Correo electrónico')
    telefono=forms.CharField(label='Teléfono',max_length=20)
class RecepcionForm(ReservaForm):
    huesped=forms.ModelChoiceField(label='Huésped',queryset=Huesped.objects.all())
class ConsultaForm(forms.Form):
    codigo=forms.UUIDField(label='Código de reserva')
    documento=forms.CharField(label='Documento del titular',max_length=30)
class HuespedForm(forms.ModelForm):
    class Meta:
        model=Huesped
        fields=['nombre','documento','correo','telefono']
class HabitacionForm(forms.ModelForm):
    class Meta:
        model=Habitacion
        fields=['numero','tipo','capacidad','tarifa','caracteristicas','estado']
        widgets={'caracteristicas':forms.Textarea(attrs={'rows':3})}
