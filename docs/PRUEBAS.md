# Resultados de pruebas del paquete

Se ejecutó `python manage.py test hotel --settings=config.test_settings` con Django 5.2.19 y Python 3.12 en un entorno aislado. Resultado: 29 pruebas detectadas, 28 aprobadas y 1 omitida. La omitida requiere bloqueo real de filas y debe ejecutarse con MySQL. La instalación objetivo del alumno utiliza Python 3.13 y MySQL 8.4.11; falta validar allí.

| Cobertura ejecutada | Resultado |
|---|---|
| Creación y exclusión de disponibilidad | Aprobado |
| Solapamiento rechazado; fechas contiguas permitidas | Aprobado |
| Fechas inválidas, pasado y capacidad | Aprobado |
| Mantenimiento y limpieza | Aprobado |
| Cancelación y conservación del historial | Aprobado |
| Check-in, check-out y estado Limpieza | Aprobado |
| Transiciones inválidas y liberación manual de ocupada | Aprobado |
| Modificación de reserva y conservación ante conflicto | Aprobado |
| Reserva pública sin sobrescribir otro titular | Aprobado |
| Pantallas públicas y privadas, redirección de anónimos | Aprobado |
| Usuario autenticado sin rol de recepción | Denegado correctamente |
| Consulta de comprobante y autorización de sesión | Aprobado |
| CSRF y rechazo de GET que intenta modificar | Aprobado |
| Escape HTML y límite de intentos | Aprobado |
| Creación pública y comprobante HTTP | Aprobado |
| Dos reservas simultáneas en MySQL | Pendiente: prueba incluida |

También se compiló el código Python sin errores. Se intentó una revisión visual automatizada, pero el navegador no pudo iniciarse por restricciones del entorno; no se presentan capturas ni se afirma validación visual. Las plantillas se comprobaron mediante solicitudes HTTP de prueba.

No hubo fallos funcionales en la ejecución final de esta batería. No se deben inventar errores o correcciones para completar el informe. Registra aparte cualquier incidencia observada en el equipo del alumno y su solución real.

Pendientes para la entrega: ejecución sobre MySQL, prueba en el navegador del alumno, capturas reales, prueba de restauración, mediciones de rendimiento/usabilidad si se afirma cumplir las metas previas, exportación de la base y publicación en GitHub.
