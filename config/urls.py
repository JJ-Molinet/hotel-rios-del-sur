from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import path
from hotel import views as v
urlpatterns=[
 path('admin/',admin.site.urls),
 path('',v.inicio,name='inicio'),
 path('acceso/',v.AccesoView.as_view(),name='login'),
 path('salir/',LogoutView.as_view(),name='logout'),
 path('reservar/',v.reservar,name='reservar'),
 path('mi-reserva/',v.consultar,name='consultar'),
 path('comprobante/<uuid:codigo>/',v.comprobante,name='comprobante'),
 path('recepcion/',v.panel,name='panel'),
 path('recepcion/habitaciones/',v.habitaciones,name='habitaciones'),
 path('recepcion/habitaciones/nueva/',v.habitacion_editar,name='habitacion_nueva'),
 path('recepcion/habitaciones/<int:pk>/',v.habitacion_editar,name='habitacion_editar'),
 path('recepcion/huespedes/',v.huespedes,name='huespedes'),
 path('recepcion/huespedes/nuevo/',v.huesped_editar,name='huesped_nuevo'),
 path('recepcion/huespedes/<int:pk>/',v.huesped_editar,name='huesped_editar'),
 path('recepcion/reservas/',v.reservas,name='reservas'),
 path('recepcion/reservas/nueva/',v.reserva_nueva,name='reserva_nueva'),
 path('recepcion/reservas/<int:pk>/editar/',v.reserva_editar,name='reserva_editar'),
 path('recepcion/reservas/<int:pk>/<str:accion>/',v.accion,name='accion'),
]
