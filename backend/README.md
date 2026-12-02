# Lavalleja Filma – Backend

Backend Flask + MariaDB para la Film Commission del departamento de Lavalleja.
Construido siguiendo la arquitectura del backend de referencia
`../sample-backend`: misma estructura, mismas extensiones, mismo sistema
de autenticación con 2FA, mismas convenciones.

El frontend Astro sigue siendo estático. Este backend expone dos
superficies HTTP:

- **API pública** (`/api/public/*`) — sin autenticación, consumida por el
  frontend estático.
- **API administrativa** (`/api/admin/*`) — protegida con JWT + 2FA por
  email, para el panel de gestión de contenidos.
- **Panel HTML** (`/admin/*`) — autenticación con sesión Flask-Login +
  2FA, para que el equipo pueda operar sin construir un frontend.

## Stack

| Capa | Tecnología |
|---|---|
| Framework | Flask 3.1 |
| ORM | Flask-SQLAlchemy + Alembic (Flask-Migrate) |
| Auth | Flask-JWT-Extended (JWT + 2FA por email) + Flask-Login (sesión admin) |
| DB | MariaDB (driver `mariadb`) |
| Correo | Flask-Mail (Argon2 para 2FA) |
| Limiter | Flask-Limiter (Redis opcional) |
| CSRF | Flask-WTF (solo en panel admin HTML; la API JSON está exenta) |

## Estructura

```
backend/
  app/
    __init__.py        # application factory
    config.py          # configuración por env vars
    extensions.py      # db, migrate, mail, jwt, limiter, login, csrf
    health.py          # /health
    commands.py        # flask create-admin / init-db / seed-filma / repair-alembic
    api/               # Blueprints REST (auth, users, public, admin_api)
    admin/             # Blueprint HTML (login, 2FA, dashboard, etc.)
    models/            # ORM
      user.py          # User, TwoFactorCode, ActivityLog
      content.py       # Page, Location, LocalService, PermitRequest, Contact, SiteSetting + traducciones
    services/
      email_service.py # 2FA, bienvenida, solicitudes, contacto
    templates/         # admin/ (login, dashboard, etc.) + errors/
    utils/             # logging_helper
  public/              # archivos estáticos servidos en /static
  app.py               # entrypoint dev
  wsgi.py              # arranque alternativo
  requirements.txt
  example-env.txt
  Dockerfile
  entrypoint.sh
  gunicorn.conf.py
```

## Setup

Para producción, seguí el [despliegue con Docker Compose](../README.md#despliegue-en-coolify).
Estos pasos son para ejecutar Flask en desarrollo.

### 1. Entorno virtual

```bash
cd backend
python -m venv venv
# Windows
.\venv\Scripts\Activate.ps1
# Linux / Mac
source venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Variables de entorno

Copiar `example-env.txt` a `.env` y completar. Las claves importantes:

```env
SECRET_KEY=...
JWT_SECRET_KEY=...
DATABASE_URI=sqlite:///lavalleja_filma.db

FRONTEND_URL=http://localhost:4321
CORS_ORIGINS=http://localhost:4321,http://localhost:5173

MAIL_SERVER=...
MAIL_PORT=...
MAIL_USE_TLS=False
MAIL_USE_SSL=True
MAIL_USERNAME=...
MAIL_PASSWORD=...
MAIL_DEFAULT_SENDER=...
```

`CORS_ORIGINS` es una lista separada por comas. Si está vacía, se usa
`FRONTEND_URL` como fallback.

### 4. Inicializar la base de datos

```bash
flask --app app:create_app init-db
```

Para usar MariaDB local, creá la base y configurá su URI antes de inicializar las tablas.

### 5. Sembrar contenido base

```bash
flask --app app:create_app seed-filma --if-empty
```

Crea:

- 9 categorías de locación con traducciones
- 5 locaciones con traducciones
- 15 categorías de servicio con traducciones
- 5 servicios locales con traducciones
- Página "home" con 5 secciones (hero + paneles) con traducciones
- 4 site settings base (`contact_email`, `contact_address`,
  `site_institutional`, `site_tagline`)

### 6. Crear el primer administrador

```bash
flask --app app:create_app create-admin "Nombre Apellido" admin@ejemplo.com --super-admin
```

El comando pide la contraseña de forma interactiva.

### 7. Levantar el servidor

Desarrollo:

```bash
flask --app app:create_app run --host 127.0.0.1 --port 5000
```

Producción:

```bash
gunicorn -c gunicorn.conf.py 'app:create_app()'
```

## API

### Endpoints públicos (sin autenticación)

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/public/home?lang=es` | Bundle de la home: página + secciones |
| GET | `/api/public/pages?lang=es` | Listado de slugs de páginas activas |
| GET | `/api/public/pages/<slug>?lang=es` | Detalle de una página |
| GET | `/api/public/location-categories?lang=es` | Categorías de locación |
| GET | `/api/public/locations?lang=es[&category=sierras]` | Locaciones, opcionalmente filtradas |
| GET | `/api/public/locations/<slug>?lang=es` | Detalle de una locación |
| GET | `/api/public/service-categories?lang=es` | Categorías de servicio |
| GET | `/api/public/services?lang=es[&category=catering]` | Servicios locales |
| GET | `/api/public/settings?lang=es` | Configuración pública del sitio |
| POST | `/api/public/contact` | Formulario de contacto |
| POST | `/api/public/permit/request-token` | Paso 1: registrar correo y aceptar |
| POST | `/api/public/permit/application` | Paso 2: enviar la solicitud completa |
| GET | `/api/public/permit/validate-token` | Reservado (responde 200) |

### Endpoints de autenticación

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/api/auth/login` | Paso 1 (credenciales → código 2FA) |
| POST | `/api/auth/verify-2fa` | Paso 2 (código 2FA → access_token) |
| GET | `/api/auth/me` | Perfil del usuario autenticado |
| POST | `/api/auth/logout` | Logout (registra la acción) |
| PUT | `/api/auth/change-password` | Cambiar la contraseña propia |

### Endpoints administrativos (JWT + 2FA, rol `admin` o `super_admin`)

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/admin/dashboard` | Resumen con KPIs y actividad reciente |
| GET | `/api/admin/logs` | Auditoría (solo `super_admin`) |
| GET / POST | `/api/admin/pages` | Listar / crear páginas |
| PUT / DELETE | `/api/admin/pages/<id>` | Editar / eliminar página |
| GET / POST | `/api/admin/location-categories` | Listar / crear categorías de locación |
| PUT / DELETE | `/api/admin/location-categories/<id>` | Editar / eliminar |
| GET / POST | `/api/admin/locations` | Listar / crear locaciones |
| PUT / DELETE | `/api/admin/locations/<id>` | Editar / eliminar |
| GET / POST | `/api/admin/service-categories` | Listar / crear categorías de servicio |
| PUT / DELETE | `/api/admin/service-categories/<id>` | Editar / eliminar |
| GET / POST | `/api/admin/services` | Listar / crear servicios locales |
| PUT / DELETE | `/api/admin/services/<id>` | Editar / eliminar |
| GET / POST | `/api/admin/settings` | Listar / crear site settings |
| PUT / DELETE | `/api/admin/settings/<id>` | Editar / eliminar |
| GET | `/api/admin/permit-requests` | Listar solicitudes (paginado, filtros) |
| GET | `/api/admin/permit-requests/<id>` | Detalle de una solicitud |
| PATCH | `/api/admin/permit-requests/<id>/status` | Cambiar estado / notas |
| DELETE | `/api/admin/permit-requests/<id>` | Eliminar solicitud |
| GET | `/api/admin/contact-messages` | Listar mensajes de contacto |
| PATCH | `/api/admin/contact-messages/<id>/read` | Marcar como leído |
| DELETE | `/api/admin/contact-messages/<id>` | Eliminar |
| GET | `/api/admin/users` | Listar usuarios (admin+) |
| POST | `/api/admin/users` | Crear usuario |
| GET / PUT | `/api/admin/users/<id>` | Ver / editar usuario |
| DELETE | `/api/admin/users/<id>` | Desactivar usuario |
| PUT | `/api/admin/users/<id>/reset-password` | Resetear contraseña |

### Estados de solicitud de permiso

`new` · `in_review` · `needs_more_info` · `approved` · `rejected` · `archived`

### Idiomas soportados

`es`, `en`, `pt`. Todas las entidades de contenido (páginas, locaciones,
servicios, settings) aceptan `?lang=` para devolver el texto localizado.

## Panel administrativo HTML

Disponible en `/admin/`:

- `/admin/login` — Login con captcha matemático → código 2FA por correo.
- `/admin/2fa` — Verificación 2FA → sesión Flask-Login.
- `/admin/dashboard` — KPIs y actividad reciente.
- `/admin/permits` — Listado de solicitudes de permiso.
- `/admin/users` — Listado de usuarios administradores.
- `/admin/logs` — Auditoría de actividad (sólo `super_admin`).

## Conectar el frontend Astro

El frontend (en la raíz del repo) consume las APIs públicas
`/api/public/*`. La URL del backend se configura con la variable de
entorno `PUBLIC_API_BASE_URL` (ver `astro.config.mjs` y `src/lib/api.ts`).

Por defecto, el frontend usa rutas del mismo origen. Astro en desarrollo
y Nginx en producción se encargan de derivarlas a Flask.

Los componentes que antes dependían de datos hardcodeados
(`LocationsExplorer`, `ServicesExplorer`, `BigHome`, `SmallHome`) ahora
siguen este orden de prioridad:

1. Si la API responde OK → usan los datos del backend.
2. Si la API falla, devuelve error, o el backend no está disponible →
   usan los datos locales de `src/data/*.ts` como fallback.

De esta forma la web sigue funcionando en desarrollo sin necesidad de
tener el backend levantado, pero al desplegar se alimenta de Flask.

## Comandos CLI personalizados

```bash
flask create-admin nombre email password [true|false]  # crea admin/super_admin
flask init-db                                       # crea todas las tablas
flask seed-filma [--force]                          # sembrado trilingüe
flask repair-alembic                                # re-stampa alembic
flask routes                                        # muestra rutas registradas
```

## Notas de seguridad

- Las contraseñas se almacenan con **Argon2** (idéntico al backend de
  referencia), con fallback a PBKDF2 heredado para migraciones.
- Los códigos 2FA se hashean también con Argon2 y expiran a los 10 minutos.
- Los endpoints administrativos distinguen entre token `2fa_pending` y
  token `access` completo. Un token pendiente no puede acceder a
  recursos administrativos.
- CORS se valida con la lista explícita `CORS_ORIGINS` (o el fallback
  `FRONTEND_URL`). No se permiten orígenes no listados.
- La API JSON está exenta de CSRF (sólo se aplica al panel HTML).
- Las acciones administrativas relevantes se registran en `activity_logs`.

## Estructura de traducciones

El modelo de datos sigue el patrón de "tabla de traducciones": cada
entidad traducible tiene una tabla base (`pages`, `locations`, etc.) y
una tabla satélite (`page_translations`, `location_translations`, etc.)
que guarda el texto por idioma. La unicidad se garantiza con
`UniqueConstraint(parent_id, language)`.

Para agregar un nuevo idioma en el futuro basta con:

1. Agregar el código a `SUPPORTED_LANGUAGES` en
   `app/models/content.py`.
2. Cargar traducciones en ese idioma desde el panel admin o vía
   `flask seed-filma`.
