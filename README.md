# Hotel Ríos del Sur

Prototipo académico con Django 5.2 y MySQL 8.4. Incluye interfaz pública y recepción, habitaciones, huéspedes, disponibilidad por fechas, reserva, comprobante, consulta privada, modificación, cancelación, check-in y check-out.

## Actualizar el proyecto que ya creaste

1. Detén el servidor con Ctrl+C.
2. Extrae el ZIP. Copia el contenido de la carpeta hotel_rios_del_sur sobre tu carpeta original (la que contiene manage.py). Acepta reemplazar los archivos coincidentes. Combina las carpetas: no borres las originales.
3. Conserva .env, .venv y los archivos que ya existen en hotel/migrations. El ZIP no contiene contraseñas ni migraciones numeradas, para no reemplazar tu historial local. arrancar.py generará las migraciones necesarias.
4. Desde la terminal de tu carpeta original ejecuta:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe arrancar.py
```

5. Abre http://127.0.0.1:8000/. En Acceso personal usa el superusuario que ya creaste. Tu contraseña de acceso al sitio es distinta de la contraseña MySQL de .env.

Los datos demo se agregan solo si no existen. No se reinicia la base de datos. Desde ahora administra el hotel en /recepcion/; /admin/ muestra los datos del hotel en modo consulta para evitar saltarse las validaciones operativas.

## Instalación nueva

Requisitos: Python 3.13, MySQL 8.4 operativo y una base vacía. El servidor usado en el desarrollo del alumno es 127.0.0.1:3307.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Configura .env con tu usuario y contraseña. En MySQL, con una cuenta administradora, crea la base con utf8mb4 y un usuario limitado a esta base. No uses la contraseña de ejemplo.

```sql
CREATE DATABASE hotel_rios_del_sur CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'hotel_app'@'127.0.0.1' IDENTIFIED BY 'CAMBIAR_POR_UNA_CLAVE_PROPIA';
GRANT ALL PRIVILEGES ON hotel_rios_del_sur.* TO 'hotel_app'@'127.0.0.1';
```

Luego:

```powershell
.\.venv\Scripts\python.exe manage.py preparar_local
.\.venv\Scripts\python.exe manage.py makemigrations hotel
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py datos_demo
.\.venv\Scripts\python.exe manage.py runserver
```

Incluye las migraciones generadas en tu repositorio GitHub. No subas .env ni .venv. El archivo .env.example documenta la configuración sin secretos.

## Demostración rápida

1. Entra a Acceso personal con tu superusuario. Observa el resumen.
2. Revisa habitaciones y registra un huésped ficticio.
3. Crea una reserva con entrada HOY y salida MAÑANA. Guarda su código.
4. Intenta reservar la misma habitación en esas fechas: se rechaza.
5. Abre la portada: esa habitación no aparece disponible para esas fechas.
6. En Reservas realiza check-in: la habitación pasa a Ocupada.
7. Realiza check-out: la reserva pasa a Finalizada y la habitación a Limpieza.
8. En Habitaciones edita el estado a Disponible cuando esté preparada.
9. Crea otra reserva futura, modifica sus fechas y cancélala. Se conserva en el historial.
10. En una ventana privada consulta una reserva con código y documento. Prueba también un documento incorrecto.

Para una cuenta de recepción nueva, un administrador crea el usuario en /admin/ y activa 'Es staff'. En este prototipo ese indicador otorga el rol operativo de recepción. Solo el superusuario administra usuarios y permisos. No se ofrecen registros públicos de cuentas.

## Pruebas

Pruebas de lógica y HTTP sin requerir permisos sobre otra base MySQL:

```powershell
.\.venv\Scripts\python.exe manage.py test hotel --settings=config.test_settings
```

Esta configuración usa SQLite temporal y omite explícitamente la prueba concurrente; no acredita bloqueos MySQL. No es la configuración de uso normal ni contiene credenciales.

Para ejecutar todas las pruebas con MySQL, se necesita permiso para crear la base de pruebas test_hotel_rios_del_sur. En el MySQL local de demostración, el administrador puede conceder permiso solo sobre esa base:

```sql
GRANT ALL PRIVILEGES ON test_hotel_rios_del_sur.* TO 'hotel_app'@'127.0.0.1';
```

Después:

```powershell
.\.venv\Scripts\python.exe manage.py test hotel
```

Django crea y elimina una base de pruebas separada. Usa una instancia local de desarrollo. Si ya existe una base con ese nombre, comprueba su contenido antes de autorizar su eliminación. Tras probar puedes revocar el permiso de pruebas.

## Base de datos y entrega

El esquema se reconstruye con los modelos y migraciones. Para entregar también los datos ficticios, usa Workbench: Server → Data Export → selecciona exclusivamente hotel_rios_del_sur → Export to Self-Contained File → Start Export. Guarda el resultado como base_datos.sql. No exportes datos de otros proyectos ni datos reales de huéspedes. No se incluye un volcado de tu equipo porque todavía no se ha realizado esa exportación.

## Seguridad y límites

- Contraseñas de usuarios gestionadas por Django con hash; contraseña MySQL y clave de sesión en .env.
- Sesiones, autorización de recepción en el servidor, CSRF, cambios mediante POST y escape de HTML en las plantillas. ORM con parámetros, sin construir SQL con datos del usuario.
- Consulta de reserva requiere UUID aleatorio y documento. El comprobante se habilita para esa sesión y no se almacena en caché HTTP. No muestra documento, correo ni teléfono.
- Límite local de intentos para login, consulta y reservas públicas, en ventanas de cinco minutos. El caché en memoria se reinicia con el proceso; una instalación con varios procesos requiere un caché compartido y límites en el proxy.
- Las transacciones y select_for_update() protegen las escrituras en MySQL/InnoDB. Se bloquean las habitaciones en orden de PK: decisión conservadora adecuada a un prototipo, pero limita el rendimiento a escala. Todas las escrituras de reserva y estado operativo pasan por services.py; el administrador es de solo lectura para estas entidades.
- No hay calendario de mantenimiento ni pagos en línea. Una habitación en Mantenimiento no recibe nuevas reservas; las reservas preexistentes deben ser gestionadas por recepción. Limpieza impide entrada inmediata.
- runserver y DEBUG=True son para uso local. Un despliegue requiere HTTPS, DEBUG=False, dominios autorizados, servidor WSGI/ASGI, respaldos, restauración comprobada, monitoreo, límites compartidos y revisión de seguridad. No se afirma cumplimiento legal completo ni certificación OWASP.
- Las pruebas no validan los objetivos de carga, disponibilidad mensual, restauración ni usabilidad del informe previo; deben medirse en un entorno acordado.

El informe técnico final con capturas de tu instalación, el repositorio GitHub y la presentación siguen siendo entregables pendientes. Usa docs/TRAZABILIDAD.md y docs/PRUEBAS.md como apoyo, sin presentarlos como evidencia de pruebas no ejecutadas.
