# Lavalleja Filma

Sitio trilingüe de la Film Commission del departamento de Lavalleja. Astro sirve la portada y el catálogo. Flask gestiona el contenido editable, los servicios, las consultas, las solicitudes de rodaje y el panel administrativo.

## Demo estática en Coolify

Conectá el repositorio `IntendenciaDeLavalleja/lavalleja-filma-demo` y configurá la aplicación con estos valores. [Configuración de Dockerfile en Coolify](https://coolify.io/docs/applications/builds/dockerfile)

| Ajuste | Valor |
| --- | --- |
| Rama | `main` |
| Build Pack | `Dockerfile` |
| Base Directory | `/` |
| Dockerfile Location | `/Dockerfile` |
| Etapa de compilación | Predeterminada, con el selector de etapa vacío |
| Dominio | `https://demo.filma.lavalleja.uy` |
| Puerto interno (Ports Exposes) | `80` |

En **Healthcheck**, usá HTTP, método `GET`, puerto `80` y ruta `/health`. El resultado esperado es `200`. Guardá los cambios y seleccioná **Redeploy**. [Health checks de Coolify](https://coolify.io/docs/applications/configuration/health-checks)

La demo no requiere variables de entorno ni secretos. El argumento de compilación `SITE_URL` es opcional y usa `https://demo.filma.lavalleja.uy` por defecto para las URLs canónicas y el sitemap. Nginx sirve Astro y responde a `/health` en el mismo contenedor.

La portada y las locaciones usan el contenido del repositorio. Servicios muestra fichas de ejemplo. Los formularios se pueden recorrer y avisan que los datos ingresados no se envían.

### Prueba local de la demo

```bash
docker build -t lavalleja-filma-demo .
docker run --rm -p 127.0.0.1:8080:80 lavalleja-filma-demo
```

En otra terminal, consultá `http://localhost:8080/health` y abrí `http://localhost:8080/es/`. Podés comprobar el catálogo en `/es/locaciones/` y abrir cualquiera de sus fichas.

## Despliegue completo con Docker Compose

El archivo `compose.yaml` selecciona la etapa `full-stack` y levanta el sitio y la API bajo un mismo dominio. Nginx sirve la web y deriva `/api`, `/auth` y `/admin` a Flask. MariaDB guarda los datos en el volumen `database`.

1. Creá una aplicación desde [el repositorio](https://github.com/IntendenciaDeLavalleja/lavalleja-filma-demo), rama `main`. Si usás un repositorio privado con clave de despliegue, elegí **Private Repository (with deploy key)** y pegá `git@github.com:IntendenciaDeLavalleja/lavalleja-filma-demo.git`. Usá una [clave de solo lectura de Coolify](https://coolify.io/docs/applications/sources/deploy-keys).
2. Elegí **Docker Compose**. Usá `/` como directorio base y `/compose.yaml` como ubicación del archivo.
3. Asociá el dominio HTTPS al servicio `web`, puerto interno `80`. Configurá las cuatro variables obligatorias antes del despliegue.
4. Seleccioná **Deploy**. La primera ejecución crea las tablas y carga el contenido inicial. Las siguientes conservan las ediciones y los datos del panel.
5. Consultá `/health` para comprobar Nginx, Flask y su conexión con MariaDB. Probá la portada en `/es/`, el catálogo en `/es/locaciones/` y la entrada al panel en `/admin/login`.

| Variable obligatoria | Valor |
| --- | --- |
| `SITE_URL` | Origen público, como `https://filma.ejemplo.uy`. Se usa en el build de Astro y en Flask. |
| `SECRET_KEY` | Valor aleatorio para sesiones, CSRF y JWT. |
| `DB_PASSWORD` | Contraseña del usuario de la aplicación en MariaDB. |
| `DB_ROOT_PASSWORD` | Contraseña de administración de MariaDB, diferente de la anterior. |

Podés generar tres valores independientes con `openssl rand -hex 32`, ejecutado una vez por variable. Guardalos en **Environment Variables** de Coolify y mantenelos al redeplegar. Si cambiás `SITE_URL`, reconstruí la imagen. El proxy de Coolify maneja HTTPS en el servicio `web`.

Para habilitar el correo de las solicitudes, el contacto y el segundo factor, configurá `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_DEFAULT_SENDER` y `FILMA_NOTIFICATIONS_EMAIL`. Con STARTTLS usá `MAIL_USE_TLS=true` y `MAIL_USE_SSL=false`. Con TLS implícito usá los valores inversos y el puerto de tu servidor. Las cargas a MinIO desde la API administrativa usan las variables `MINIO_*` de [la plantilla](.env.example).

### Primer acceso al panel

Desde la terminal del servicio `backend` en Coolify, creá el administrador. El comando pide la contraseña de forma interactiva.

```bash
flask --app app:create_app create-admin "Nombre Apellido" admin@ejemplo.uy --super-admin
```

Ingresá en `/admin/login` con el correo y la contraseña elegidos. El código del segundo factor llega por SMTP. Para respaldar las solicitudes, mensajes, usuarios y contenido editorial, incluí el volumen de MariaDB en la estrategia de copias del despliegue.

## Prueba local del despliegue completo

Copiá `.env.example` a `.env.compose` y completá las tres claves del ejemplo. El archivo adicional publica la web solo en `localhost:8091`.

```bash
docker compose --env-file .env.compose -f compose.yaml -f compose.local.yaml up --build -d --wait
```

Abrí `http://localhost:8091/es/`. Para detener la prueba y conservar su base de datos, ejecutá el mismo comando con `down` en lugar de `up --build -d --wait`.

## Desarrollo

Para el frontend, usá Node 24.

```bash
npm ci
npm run dev
```

Astro escucha en `http://localhost:4321` y deriva la API al puerto `5000`. Para el backend, seguí el [arranque con Python 3.11 y Flask](backend/README.md#setup).

Las fotos publicadas están organizadas por lugar en `public/locaciones/`. Cada foto tiene un WebP de 1920 × 1080 y una copia liviana en `preview/`. Las portadas que se muestran en la grilla y en el rollo también tienen una miniatura WebP de 640 × 360 en `thumb/`, con el mismo nombre. Los textos y pies de foto en español, inglés y portugués están en `src/data/`.

## Indexación y rendimiento

Astro usa el origen público de `SITE_URL` al compilar para generar URLs canónicas, variantes por idioma y `/sitemap.xml`. El archivo `/robots.txt` anuncia el sitemap. Las páginas de solicitud con código quedan fuera del índice. Después de publicar, podés enviar `/sitemap.xml` desde Google Search Console.

Para repetir la auditoría, ejecutá Lighthouse en una compilación de producción detrás de Nginx. Usá el mismo perfil móvil y la misma URL para comparar la portada, el catálogo de locaciones y la guía de rodaje.
