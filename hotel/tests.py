from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from django.test import TestCase, Client, TransactionTestCase, skipUnlessDBFeature
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.cache import cache
from django.db import close_old_connections
from django.urls import reverse
from django.utils import timezone
from .models import Habitacion,Huesped,Reserva
from . import services

class Base:
    def preparar(self):
        self.h=Habitacion.objects.create(numero='101',tipo='Doble',capacidad=2,tarifa=45000,caracteristicas='Wifi')
        self.g=Huesped.objects.create(nombre='Prueba',documento='DEMO',correo='p@example.com',telefono='123456789')
        self.hoy=timezone.localdate()
        self.d={'habitacion':self.h,'entrada':self.hoy,'salida':self.hoy+timedelta(days=2),'personas':2}
    def crear(self,**cambios): return services.crear({**self.d,**cambios},titular=self.g)

class ProcesosTests(Base,TestCase):
    def setUp(self): self.preparar()
    def test_crear_y_disponibilidad(self):
        r=self.crear();self.assertEqual(r.estado,'Confirmada')
        self.assertFalse(services.disponibles(self.hoy,self.d['salida'],2).exists())
    def test_solapamiento(self):
        self.crear()
        with self.assertRaises(ValidationError): self.crear()
        self.assertEqual(Reserva.objects.count(),1)
    def test_contiguas(self):
        self.crear();self.crear(entrada=self.d['salida'],salida=self.hoy+timedelta(days=3))
        self.assertEqual(Reserva.objects.count(),2)
    def test_fechas_invalidas(self):
        for d in [{'salida':self.hoy},{'entrada':self.hoy-timedelta(days=1)}]:
            with self.assertRaises(ValidationError): self.crear(**d)
    def test_capacidad(self):
        with self.assertRaises(ValidationError): self.crear(personas=3)
    def test_mantenimiento(self):
        self.h.estado='Mantenimiento';self.h.save()
        with self.assertRaises(ValidationError): self.crear()
    def test_cancelacion_libera(self):
        r=self.crear();services.transicion(r.pk,'cancelar')
        self.assertTrue(services.disponibles(self.hoy,self.d['salida'],2).exists())
        self.assertTrue(Reserva.objects.filter(pk=r.pk,estado='Cancelada').exists())
    def test_ciclo_completo(self):
        r=self.crear();services.transicion(r.pk,'entrada');self.h.refresh_from_db()
        self.assertEqual(self.h.estado,'Ocupada')
        services.transicion(r.pk,'salida');self.h.refresh_from_db();r.refresh_from_db()
        self.assertEqual(self.h.estado,'Limpieza');self.assertEqual(r.estado,'Finalizada')
    def test_no_cancelar_en_curso(self):
        r=self.crear();services.transicion(r.pk,'entrada')
        with self.assertRaises(ValidationError): services.transicion(r.pk,'cancelar')
    def test_no_checkout_sin_entrada(self):
        r=self.crear()
        with self.assertRaises(ValidationError): services.transicion(r.pk,'salida')
    def test_no_checkin_futuro(self):
        r=self.crear(entrada=self.hoy+timedelta(days=1))
        with self.assertRaises(ValidationError): services.transicion(r.pk,'entrada')
    def test_limpieza_impide_entrada(self):
        r=self.crear();self.h.estado='Limpieza';self.h.save()
        with self.assertRaises(ValidationError): services.transicion(r.pk,'entrada')
    def test_no_liberar_ocupada(self):
        r=self.crear();services.transicion(r.pk,'entrada')
        with self.assertRaises(ValidationError): services.guardar_habitacion({'estado':'Disponible','capacidad':2},self.h.pk)
    def test_modificar_propia(self):
        r=self.crear();services.modificar(r.pk,self.d);self.assertEqual(Reserva.objects.count(),1)
    def test_modificar_conflicto_conserva(self):
        r=self.crear();self.crear(entrada=self.d['salida'],salida=self.hoy+timedelta(days=4))
        with self.assertRaises(ValidationError): services.modificar(r.pk,{**self.d,'salida':self.hoy+timedelta(days=3)})
        r.refresh_from_db();self.assertEqual(r.salida,self.d['salida'])
    def test_publico_no_sobrescribe_titular(self):
        with self.assertRaises(ValidationError): services.crear({**self.d,'nombre':'Otro','documento':'DEMO','correo':'otro@example.com','telefono':'1'})
        self.g.refresh_from_db();self.assertEqual(self.g.nombre,'Prueba')

class WebTests(Base,TestCase):
    def setUp(self):
        cache.clear();self.preparar();self.r=self.crear()
        self.staff=get_user_model().objects.create_user('recepcion',password='ClavePrueba123!',is_staff=True)
    def test_publicas(self):
        for n in ['inicio','login','consultar','reservar']: self.assertEqual(self.client.get(reverse(n)).status_code,200)
    def test_anonimo_denegado(self):
        for n in ['panel','habitaciones','huespedes','reservas','reserva_nueva']: self.assertEqual(self.client.get(reverse(n)).status_code,302)
    def test_sin_rol_denegado(self):
        u=get_user_model().objects.create_user('cliente');self.client.force_login(u)
        self.assertEqual(self.client.get(reverse('panel')).status_code,403)
    def test_personal_paginas(self):
        self.client.force_login(self.staff)
        for n in ['panel','habitaciones','huespedes','reservas','reserva_nueva','habitacion_nueva','huesped_nuevo']: self.assertEqual(self.client.get(reverse(n)).status_code,200,n)
        for n,pk in [('habitacion_editar',self.h.pk),('huesped_editar',self.g.pk),('reserva_editar',self.r.pk)]: self.assertEqual(self.client.get(reverse(n,args=[pk])).status_code,200,n)
    def test_comprobante_protegido(self):
        self.assertEqual(self.client.get(reverse('comprobante',args=[self.r.codigo])).status_code,302)
    def test_consulta_valida(self):
        res=self.client.post(reverse('consultar'),{'codigo':self.r.codigo,'documento':'DEMO'},follow=True)
        self.assertContains(res,'Prueba');self.assertIn('no-store',res.headers['Cache-Control'])
    def test_consulta_incorrecta(self):
        res=self.client.post(reverse('consultar'),{'codigo':self.r.codigo,'documento':'OTRO'})
        self.assertContains(res,'No encontramos');self.assertNotIn('reserva_visible',self.client.session)
    def test_csrf(self):
        c=Client(enforce_csrf_checks=True);c.force_login(self.staff)
        self.assertEqual(c.post(reverse('accion',args=[self.r.pk,'cancelar'])).status_code,403)
    def test_get_no_modifica(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse('accion',args=[self.r.pk,'cancelar'])).status_code,405)
    def test_escape_html(self):
        self.g.nombre='<script>alert(1)</script>';self.g.save();self.client.force_login(self.staff)
        r=self.client.get(reverse('huespedes'));self.assertContains(r,'&lt;script&gt;');self.assertNotContains(r,'<script>alert(1)</script>')
    def test_limite_consulta(self):
        for _ in range(15): self.client.post(reverse('consultar'),{})
        self.assertEqual(self.client.post(reverse('consultar'),{}).status_code,429)
    def test_creacion_publica(self):
        d={**self.d,'habitacion':self.h.pk,'entrada':self.hoy+timedelta(days=3),'salida':self.hoy+timedelta(days=4),'nombre':'Ana Demo','documento':'OTRO','correo':'ana@example.com','telefono':'123456789'}
        r=self.client.post(reverse('reservar'),d,follow=True)
        self.assertContains(r,'Ana Demo');self.assertEqual(Reserva.objects.count(),2)

class ConcurrenciaTests(Base,TransactionTestCase):
    def setUp(self): self.preparar()
    @skipUnlessDBFeature('has_select_for_update')
    def test_dos_solicitudes_una_confirmacion(self):
        barrera=Barrier(2)
        def reservar(_):
            close_old_connections()
            try:
                barrera.wait(timeout=10)
                try: services.crear(self.d,titular=self.g);return 'ok'
                except ValidationError: return 'conflicto'
            finally: close_old_connections()
        with ThreadPoolExecutor(max_workers=2) as pool: resultados=list(pool.map(reservar,range(2)))
        self.assertCountEqual(resultados,['ok','conflicto']);self.assertEqual(Reserva.objects.count(),1)
