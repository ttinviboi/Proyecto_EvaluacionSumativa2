# Portal de cine y noticias — Evaluación Sumativa 4

Proyecto Django que integra las entregas anteriores de noticias, cartelera y reservas, y las expone mediante una API REST JSON protegida con JWT. La cartelera usa una interfaz oscura original inspirada en catálogos de streaming; no emplea marca ni logo de terceros.

## Componentes

- Django 6.1.1 y MySQL en el despliegue AWS (SQLite se puede usar localmente).
- Django REST Framework para recursos REST y respuestas JSON.
- SimpleJWT: access token de 15 minutos y refresh token de 8 horas.
- drf-spectacular: esquema OpenAPI, Swagger UI y ReDoc.
- Gunicorn detrás de Nginx en Amazon EC2.

## Rutas

| Servicio | Ruta |
|---|---|
| Aplicación web | `/cine/`, `/noticias/` |
| Swagger UI | `/api/docs/` |
| OpenAPI JSON | `/api/schema/` |
| ReDoc | `/api/redoc/` |
| Obtener par JWT | `POST /api/token/` |
| Renovar access token | `POST /api/token/refresh/` |
| CRUD categorías | `/api/categorias/` y `/api/categorias/{id}/` |
| CRUD géneros | `/api/generos/` y `/api/generos/{id}/` |
| CRUD noticias | `/api/noticias/` y `/api/noticias/{id}/` |
| CRUD películas | `/api/peliculas/` y `/api/peliculas/{id}/` |
| CRUD reservas | `/api/reservas/` y `/api/reservas/{id}/` |

Las rutas de recursos ofrecen `GET`, `POST`, `PUT`, `PATCH` y `DELETE` según el permiso del perfil. La lista admite `search`, `ordering` y paginación (`page`). Todas las respuestas de la API usan JSON.

## Autenticación y perfiles

En Swagger, ejecuta `POST /api/token/` con `username` y `password`. Pulsa **Authorize** y pega solo el valor de `access`, sin comillas ni el prefijo `Bearer`. Swagger agrega el prefijo al enviar la solicitud. Para renovar, envía `{ "refresh": "<refresh>" }` a `/api/token/refresh/` y autoriza con el nuevo `access`.

- **Administrador:** administra catálogos y todas las reservas; en reservas puede ver el correo asociado. Django nunca serializa contraseñas.
- **Supervisor:** puede administrar catálogos y todas las reservas, sin campos de correo.
- **Administrativo/Usuario:** consulta catálogos, crea y consulta sus propias reservas, y solo puede modificar o borrar una reserva propia pendiente. Su respuesta omite correo y otros datos personales.

Las reservas validan fecha futura o actual, de 1 a 6 entradas y unicidad de usuario, película y función. Los nombres e imágenes de recursos se validan y las imágenes solo pueden referirse a rutas locales dentro de `static/img/noticias/` o `static/img/cine/`.

## Instalación local

Requiere Python compatible con el proyecto y pip.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

En `.env`, define una clave secreta propia y conserva `DB_ENGINE=sqlite3` para desarrollo local. Luego:

```powershell
python manage.py migrate
python manage.py crear_perfiles
python manage.py cargar_noticias
python manage.py cargar_peliculas
python manage.py createsuperuser
python manage.py runserver
```

Abre `http://127.0.0.1:8000/cine/` o `/api/docs/`. La configuración del servidor real usa `.env` privado, `DB_ENGINE=mysql`, `DEBUG=False` y `ALLOWED_HOSTS` acotado al dominio/IP vigente. No publiques `.env`, claves ni tokens.

## Estructura y datos

- `noticias/`: categoría, noticia, páginas y migración.
- `cine/`: género, película, cartelera y migración.
- `gestion/`: roles, perfiles, reservas y migración.
- `api/`: serializers, permisos, ViewSets y rutas REST.
- `mi_proyecto/`: settings, rutas, JWT, Swagger y manejo de errores JSON.
- `DOCUMENTACION_SUMATIVA4.md`: arquitectura, endpoints, seguridad y guía de demostración.
- `DOCUMENTACION_IA.md`: alcance y revisión del apoyo de IA.

Las migraciones de negocio son `noticias/migrations/0001_initial.py`, `cine/migrations/0001_initial.py` y `gestion/migrations/0001_initial.py`. DRF, SimpleJWT y Swagger no agregan tablas de negocio.
