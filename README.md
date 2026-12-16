# Sistema Hospitalario Integral

Aplicación web en Django para administración hospitalaria. Incluye panel, pacientes, citas, consultas clínicas, hospitalización, farmacia, reportes y administración de usuarios y médicos. Los permisos se validan en el servidor y la navegación muestra las opciones disponibles para cada rol.

## Requisitos

- Python 3.11 o posterior.
- Django 5.2.
- SQLite para pruebas locales. Para producción, configura un motor administrado y respaldado; el proyecto incluye soporte opcional para SQL Server mediante `requirements-mssql.txt`.

## Preparar un entorno local

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

En `.env`, configura `DEBUG=1`, `ALLOWED_HOSTS=localhost,127.0.0.1` y una clave de desarrollo privada. Luego ejecuta:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Abre `http://127.0.0.1:8000/`. El superusuario entra al panel de la aplicación; el admin de Django se mantiene en `/admin/` para operaciones técnicas.

## Crear usuarios y perfiles

1. Inicia sesión como administrador de la aplicación.
2. Abre **Administración → Usuarios → Crear usuario** y asigna el rol requerido.
3. Para un médico, abre **Administración → Médicos → Registrar médico** y vincula la cuenta con cédula, especialidad y consultorio.
4. El médico inicia sesión desde `/entrar/`; sus opciones de trabajo aparecen en el panel. Las cuentas médicas no deben utilizar `/admin/`.

## Roles

- **Administrador:** módulos de la aplicación y administración de usuarios, médicos y bitácora.
- **Recepción:** pacientes, citas y agenda; consulta de módulos clínicos permitidos.
- **Médico:** agenda propia, pacientes en consulta y captura de consultas clínicas.
- **Enfermería:** consulta de pacientes, agenda e ingresos.
- **Farmacia:** consulta y mantenimiento del catálogo de medicamentos.
- **Caja:** acceso al panel y reportes disponibles; el flujo de caja aún no está implementado.

Los permisos del servidor son la autoridad; ocultar enlaces no reemplaza la autorización de cada vista.

## Verificar cambios

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Los tests usan una base temporal y no alteran `db.sqlite3`.

## Preparar producción

1. Usa un servidor de aplicación (WSGI/ASGI) detrás de un proxy HTTPS; no uses `runserver`.
2. Crea un `.env` fuera del control de versiones con una `SECRET_KEY` aleatoria, única y privada. Define `DEBUG=0`, `ALLOWED_HOSTS` con el dominio real, `CSRF_TRUSTED_ORIGINS=https://tu-dominio` y `SECURE_SSL_REDIRECT=1`.
3. Configura HTTPS en el proxy. Si termina TLS antes de Django, define `SECURE_PROXY_SSL_HEADER` solo cuando el proxy confiable envíe `X-Forwarded-Proto` correctamente.
4. Usa una base de datos de producción con acceso de red restringido y respaldos cifrados probados. SQLite es útil para desarrollo y pruebas, no para operación hospitalaria concurrente.
5. Instala dependencias del motor elegido, aplica `python manage.py migrate` y ejecuta `python manage.py collectstatic` durante el despliegue. Sirve `staticfiles/` desde el proxy o almacenamiento estático.
6. Ejecuta `python manage.py check --deploy`, corrige todas las advertencias para tu infraestructura, prueba restauración de respaldos y valida cada rol en un entorno de staging.
7. No cargues datos reales de pacientes hasta completar revisión de seguridad, privacidad, cumplimiento normativo, continuidad operativa y aceptación clínica.

No publiques `.env`, `db.sqlite3`, expedientes, contraseñas ni copias de respaldo en el repositorio. La aplicación no sustituye la validación institucional de flujos clínicos ni incluye facturación, dispensación con descuento automático, lotes/caducidad, caja transaccional o interoperabilidad clínica.
