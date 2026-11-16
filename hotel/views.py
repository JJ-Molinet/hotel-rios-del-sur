from functools import wraps
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied,ValidationError
from django.core.cache import cache
from django.db import IntegrityError
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from django.utils import timezone
from .models import Habitacion,Huesped,Reserva
from .forms import FechasForm,PublicaForm,RecepcionForm,ReservaForm,ConsultaForm,HuespedForm,HabitacionForm
from . import services

def limitado(request,ambito,limite):
    key=f"limite:{ambito}:{request.META.get('REMOTE_ADDR','local')}"
    cache.add(key,0,300)
    try: n=cache.incr(key)
    except ValueError: cache.set(key,1,300);n=1
    return n>limite

class AccesoView(LoginView):
    template_name='registration/login.html'
    def post(self,request,*args,**kwargs):
        if limitado(request,'login',15): return HttpResponse('Demasiados intentos. Espera cinco minutos.',status=429)
        return super().post(request,*args,**kwargs)

def personal(view):
    @login_required
    @never_cache
    @wraps(view)
    def wrapped(request,*args,**kwargs):
        if not request.user.is_staff: raise PermissionDenied
        return view(request,*args,**kwargs)
    return wrapped

def error_form(form,e):
    if isinstance(e,ValidationError): form.add_error(None,' '.join(e.messages))
    else: form.add_error(None,'No se pudo guardar: hay datos duplicados o un conflicto. Revisa e intenta nuevamente.')

def inicio(request):
    f=FechasForm(request.GET or None);habitaciones=None
    if f.is_bound and f.is_valid(): habitaciones=services.disponibles(**f.cleaned_data)
    return render(request,'hotel/inicio.html',{'form':f,'habitaciones':habitaciones})

@never_cache
def reservar(request):
    f=PublicaForm(request.POST or None,initial=request.GET.dict())
    if request.method=='POST' and f.is_valid():
        if limitado(request,'reservar',20): return HttpResponse('Espera cinco minutos antes de intentar nuevamente.',status=429)
        try:
            r=services.crear(f.cleaned_data)
            request.session['reserva_visible']=str(r.codigo)
            return redirect('comprobante',codigo=r.codigo)
        except (ValidationError,IntegrityError) as e: error_form(f,e)
    return render(request,'hotel/form.html',{'form':f,'titulo':'Reservar habitación','descripcion':'El pago se realiza en el hotel. Guarda tu código al confirmar. Tus datos se utilizan para gestionar la estadía.','boton':'Confirmar reserva'})

@never_cache
def consultar(request):
    f=ConsultaForm(request.POST or None)
    if request.method=='POST':
        if limitado(request,'consulta',15): return HttpResponse('Demasiados intentos. Espera cinco minutos.',status=429)
        if f.is_valid():
            r=Reserva.objects.filter(codigo=f.cleaned_data['codigo'],huesped__documento=f.cleaned_data['documento']).first()
            if r:
                request.session['reserva_visible']=str(r.codigo)
                return redirect('comprobante',codigo=r.codigo)
            f.add_error(None,'No encontramos una reserva con esos datos.')
    return render(request,'hotel/form.html',{'form':f,'titulo':'Consultar mi reserva','boton':'Consultar'})

@never_cache
def comprobante(request,codigo):
    autorizado=request.user.is_authenticated and request.user.is_staff
    if not autorizado and request.session.get('reserva_visible')!=str(codigo): return redirect('consultar')
    r=get_object_or_404(Reserva.objects.select_related('habitacion','huesped'),codigo=codigo)
    return render(request,'hotel/comprobante.html',{'r':r})

@personal
def panel(request):
    return render(request,'hotel/panel.html',{'total':Habitacion.objects.count(),'libres':Habitacion.objects.filter(estado='Disponible').count(),'ocupadas':Habitacion.objects.filter(estado='Ocupada').count(),'limpieza':Habitacion.objects.filter(estado='Limpieza').count(),'reservas':Reserva.objects.select_related('habitacion','huesped').filter(estado__in=services.ACTIVAS).order_by('entrada')[:12]})

@personal
def habitaciones(request):
    return render(request,'hotel/habitaciones.html',{'habitaciones':Habitacion.objects.all()})

@personal
def habitacion_editar(request,pk=None):
    obj=get_object_or_404(Habitacion,pk=pk) if pk else None
    f=HabitacionForm(request.POST or None,instance=obj)
    if request.method=='POST' and f.is_valid():
        try:
            services.guardar_habitacion(f.cleaned_data,pk)
            messages.success(request,'Habitación guardada.');return redirect('habitaciones')
        except (ValidationError,IntegrityError) as e: error_form(f,e)
    return render(request,'hotel/form.html',{'form':f,'titulo':'Editar habitación' if pk else 'Nueva habitación','boton':'Guardar habitación'})

@personal
def huespedes(request):
    q=request.GET.get('q','').strip()
    from django.db.models import Q
    qs=Huesped.objects.all()
    if q: qs=qs.filter(Q(nombre__icontains=q)|Q(documento__icontains=q))
    return render(request,'hotel/huespedes.html',{'huespedes':qs,'q':q})

@personal
def huesped_editar(request,pk=None):
    obj=get_object_or_404(Huesped,pk=pk) if pk else None
    f=HuespedForm(request.POST or None,instance=obj)
    if request.method=='POST' and f.is_valid():
        try:
            f.save();messages.success(request,'Huésped guardado.');return redirect('huespedes')
        except IntegrityError as e: error_form(f,e)
    return render(request,'hotel/form.html',{'form':f,'titulo':'Editar huésped' if pk else 'Nuevo huésped','boton':'Guardar huésped'})

@personal
def reservas(request):
    qs=Reserva.objects.select_related('habitacion','huesped').all()
    estado=request.GET.get('estado','')
    if estado: qs=qs.filter(estado=estado)
    return render(request,'hotel/reservas.html',{'reservas':qs,'estados':Reserva.Estado.choices,'estado':estado})

@personal
def reserva_nueva(request):
    f=RecepcionForm(request.POST or None)
    if request.method=='POST' and f.is_valid():
        try:
            r=services.crear(f.cleaned_data,request.user,f.cleaned_data['huesped'])
            messages.success(request,'Reserva confirmada.');return redirect('comprobante',codigo=r.codigo)
        except (ValidationError,IntegrityError) as e: error_form(f,e)
    return render(request,'hotel/form.html',{'form':f,'titulo':'Nueva reserva de recepción','descripcion':'Registra primero al huésped en la sección Huéspedes.','boton':'Confirmar reserva'})

@personal
def reserva_editar(request,pk):
    r=get_object_or_404(Reserva,pk=pk)
    if r.estado!='Confirmada':
        messages.error(request,'Solo se modifican reservas confirmadas.');return redirect('reservas')
    f=ReservaForm(request.POST or None,initial={'habitacion':r.habitacion_id,'entrada':r.entrada,'salida':r.salida,'personas':r.personas})
    if request.method=='POST' and f.is_valid():
        try:
            services.modificar(pk,f.cleaned_data);messages.success(request,'Reserva actualizada.');return redirect('reservas')
        except (ValidationError,IntegrityError) as e: error_form(f,e)
    return render(request,'hotel/form.html',{'form':f,'titulo':'Modificar reserva','boton':'Guardar cambios'})

@personal
@require_POST
def accion(request,pk,accion):
    get_object_or_404(Reserva,pk=pk)
    try:
        services.transicion(pk,accion);messages.success(request,'Operación realizada correctamente.')
    except ValidationError as e: messages.error(request,' '.join(e.messages))
    return redirect('reservas')
