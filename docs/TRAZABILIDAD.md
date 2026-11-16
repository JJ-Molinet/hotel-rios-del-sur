# Relación con el análisis previo

| Requisito | Implementación |
|---|---|
| RF01 Disponibilidad por fechas y capacidad | inicio, FechasForm, services.disponibles |
| RF02 Reserva web y recepción | reservar, reserva_nueva, services.crear |
| RF03 Evitar solapamientos | services.validar, transacciones y bloqueos MySQL |
| RF04 Comprobante y código | UUID en Reserva, comprobante |
| RF05 Consulta código y documento | consultar, permiso de sesión para comprobante |
| RF06 Modificación atómica | reserva_editar, services.modificar |
| RF07 Cancelación sin borrar historial | services.transicion cancelar |
| RF08 Gestión de titulares | HuespedForm, vistas de huéspedes, documento único |
| RF09 Check-in y check-out | services.transicion entrada/salida |
| RF10 Estados operativos | guardar_habitacion y transiciones de reserva |
| RF11 Acceso interno autorizado | decorador personal, sesión y usuario is_staff |

La Evaluación 3 también pide administración de habitaciones: HabitacionForm permite registrarlas y editarlas con validaciones del servicio. Las clases de dominio Cliente y Recepcionista se representan mediante Huesped y el usuario autenticado de Django respectivamente. Una reserva pertenece a una habitación y un titular; recepcionista puede ser nulo en reservas web. No se alteró el alcance de pagos en el hotel.

Reserva: Confirmada → EnCurso → Finalizada, o Confirmada → Cancelada.
Habitación: check-in → Ocupada; check-out → Limpieza; preparación manual → Disponible. Mantenimiento se establece desde recepción.

Los intervalos se consideran [entrada, salida): una salida el día 12 permite una nueva reserva desde el día 12. La habitación debe estar preparada antes del check-in. Las reservas futuras se calculan por sus fechas y no solo por el estado actual de la habitación.
