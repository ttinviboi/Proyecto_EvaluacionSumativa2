# Documentación del uso de inteligencia artificial

## Propósito y supervisión

Se utilizó ChatGPT/Codex como apoyo para contrastar las pautas de las Evaluaciones Sumativas 2, 3 y 4 con el proyecto Django, identificar brechas, proponer ajustes de documentación y preparar datos de demostración. Las sugerencias se revisaron frente al código y el comportamiento del sitio. El estudiante mantiene la responsabilidad de explicar y defender el funcionamiento.

## Solicitudes representativas

- Evaluación Sumativa 2: “Revisa la pauta y el proyecto Django; identifica brechas de persistencia relacional, modelos, ORM, migraciones, variables de entorno, documentación y despliegue. Propón cambios concretos y evidencia verificable.”
- Evaluación Sumativa 3: “Contrasta el proyecto Django con la pauta; identifica brechas de login y recuperación por correo, perfiles y permisos, paneles, dos mantenedores CRUD, una transacción relacional, migraciones, despliegue y evidencias. Propón cambios concretos y documenta qué se implementó y cómo se verifica.”
- Evaluación Sumativa 4: “Extiende el proyecto con Django REST Framework y JWT; implementa CRUD REST para los mantenedores y la transacción, restringe los datos de reserva según el perfil, documenta la API con Swagger/OpenAPI y aplica validación y manejo seguro de errores. Sugiere mejoras del frontend de cartelera con estética de streaming sin usar logos de terceros.”

## Aplicación práctica

La asistencia se aplicó y revisó en:

- `gestion/models.py`: modelo `Reserva`, claves foráneas, estados y restricción única.
- `gestion/forms.py`: validación de cantidad, fecha, duplicados y formularios de mantenedores/cuentas.
- `gestion/views.py`: roles, autorización de vistas, paneles, mantenedores y reservas.
- `gestion/migrations/0001_initial.py`: creación de Reserva y relaciones con usuario y película.
- Rutas de cuentas, plantillas Django/Bootstrap, README e informe técnico.
- `api/serializers.py`: serialización JSON, validación de reserva, calificación, año y rutas locales de imágenes.
- `api/permissions.py` y `api/views.py`: acceso JWT, separación de Administrador/Supervisor/Administrativo, filtro de reservas por propietario y ViewSets CRUD.
- `api/urls.py`, `mi_proyecto/urls.py` y settings: rutas de token/refresh, Swagger/OpenAPI, JSON-only y expiraciones JWT.
- `mi_proyecto/middleware.py`: error interno genérico JSON para endpoints API.
- `static/css/site.css` y plantillas: interfaz de cartelera original en tema oscuro inspirada en catálogos de streaming, sin marca ni recursos gráficos de terceros.
- `DOCUMENTACION_SUMATIVA4.md`: arquitectura, endpoints, seguridad y flujo de autorización Swagger.

Se contrastaron las migraciones y vistas con el proyecto y se revisaron páginas en la instancia EC2. El estudiante informó haber completado satisfactoriamente el flujo de recuperación de contraseña, incluyendo el cambio de clave y el nuevo inicio de sesión.

## Correo de recuperación

El despliegue utiliza Gmail SMTP con STARTTLS en el puerto 587. La conexión autenticada se verificó en la instancia y el estudiante probó la recepción y el flujo de recuperación. La contraseña de aplicación y demás variables privadas permanecen en el archivo `.env` del servidor; no se incluyen en GitHub ni en esta documentación. El backend de consola se reserva para desarrollo local.

## Migraciones incluidas

- `noticias/migrations/0001_initial.py`: crea `Categoria` y `Noticia`.
- `cine/migrations/0001_initial.py`: crea `Genero` y `Pelicula`.
- `gestion/migrations/0001_initial.py`: crea `Reserva`, sus claves foráneas y su restricción de unicidad.

Comandos para revisar y aplicar el esquema desde `Proyecto/`:

```bash
python manage.py showmigrations
python manage.py migrate
```

Las respuestas de IA se trataron como propuestas y no como evidencia de ejecución. No se registran ni publican contraseñas, tokens de recuperación ni secretos SMTP.

## Revisión de seguridad de la API (Sumativa 4)

Recomendaciones aplicadas: exigir JWT a las rutas de recursos; limitar `queryset` de reservas al propietario para perfiles de menor privilegio; mantener las contraseñas fuera de los serializers; ocultar correo y otros campos personales a usuarios ordinarios; permitir administración global solo a roles gestores; validar fechas, cantidades, duplicados, calificaciones, años y rutas de imágenes; devolver errores genéricos sin trazas; mantener tokens temporales y no persistir la autorización de Swagger en el almacenamiento del navegador. La configuración Django se revisó con `manage.py check` y el esquema se generó/validó con `manage.py spectacular --validate`.
