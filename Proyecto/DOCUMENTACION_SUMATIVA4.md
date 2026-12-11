# Informe técnico — Evaluación Sumativa 4

## Introducción

El portal de cine y noticias da continuidad a la aplicación de Sumativa 3. Mantiene los mantenedores de categorías y géneros y la transacción de reservas asociada a usuarios y películas. Esta entrega agrega una API RESTful autenticada y documentada para integrar esos recursos con clientes externos.

## Arquitectura

```text
Navegador / cliente móvil
        │ HTTPS recomendado (HTTP en el laboratorio)
        ├── Web Django: cartelera, noticias y reservas
        └── API JSON + JWT + Swagger/OpenAPI
                  │
             Nginx → Gunicorn → Django / DRF
                                  ├── noticias: Categoría → Noticia
                                  ├── cine: Género → Película
                                  └── gestion: Usuario + Película → Reserva
                                           │ ORM Django
                                      MySQL en EC2
```

Nginx recibe las conexiones públicas de EC2 y las reenvía a Gunicorn. Django usa el ORM y las variables privadas del servidor para conectar a MySQL. El cliente recibe JSON en las rutas `/api/`; las páginas HTML existentes siguen funcionando para la navegación humana.

## Implementación REST

DRF se registra en `INSTALLED_APPS`; `REST_FRAMEWORK` fija JWT como autenticación, `IsAuthenticated` como permiso predeterminado, `JSONRenderer` y `JSONParser`, filtrado de búsqueda/orden y paginación. `api/serializers.py` convierte y valida instancias del ORM. `api/views.py` utiliza `ModelViewSet`; el router publica métodos HTTP estándar para cada recurso.

| Recurso | Rutas | Métodos | Control principal |
|---|---|---|---|
| Categorías (Mantenedor 1) | `/api/categorias/`, `/api/categorias/{id}/` | GET, POST, PUT, PATCH, DELETE | Lectura autenticada; escritura de Administrador/Supervisor |
| Géneros (Mantenedor 2) | `/api/generos/`, `/api/generos/{id}/` | GET, POST, PUT, PATCH, DELETE | Lectura autenticada; escritura de Administrador/Supervisor |
| Noticias | `/api/noticias/`, `/api/noticias/{id}/` | GET, POST, PUT, PATCH, DELETE | Solo perfiles gestores modifican |
| Películas | `/api/peliculas/`, `/api/peliculas/{id}/` | GET, POST, PUT, PATCH, DELETE | Solo perfiles gestores modifican |
| Reservas (transacción) | `/api/reservas/`, `/api/reservas/{id}/` | GET, POST, PUT, PATCH, DELETE | Administrativo ve solo las propias; gestores operan todas |

Las listas admiten `?search=` y `?ordering=` y se paginan en grupos de 20 (`?page=`). El identificador de categoría/género/película permite consultar el detalle. Cada serializer documenta sus campos y Swagger presenta ejemplos de solicitudes JSON. DRF devuelve `201` al crear, `200` al consultar/actualizar, `204` al borrar, `400` ante validación, `401` ante token ausente/inválido, `403` ante permiso insuficiente y `404` para identificadores inexistentes. Los errores no manejados en `/api/` devuelven un mensaje JSON genérico sin detalles internos.

Ejemplo de emisión de token:

```http
POST /api/token/
Content-Type: application/json

{"username":"<usuario>","password":"<contraseña>"}
```

La respuesta contiene `access` y `refresh`. En las siguientes solicitudes protegidas se envía `Authorization: Bearer <access>`. La renovación se realiza con `POST /api/token/refresh/` y `{"refresh":"<refresh>"}`. El access expira a los 15 minutos y el refresh a las 8 horas.

Ejemplo de consulta autenticada:

```http
GET /api/peliculas/?search=interstellar
Authorization: Bearer <access>
Accept: application/json
```

Ejemplo de creación de reserva:

```json
{
  "pelicula": 1,
  "fecha": "2026-12-20",
  "cantidad": 2
}
```

El usuario de bajo privilegio queda asociado a partir del JWT; no puede asignar una reserva a otra cuenta. Se rechazan fechas pasadas, cantidades fuera de 1–6 y duplicados para una función. El Administrador puede asignar `usuario` explícitamente.

## Seguridad y recomendaciones aplicadas

- DRF requiere autenticación para rutas de recursos y no ofrece el renderer HTML navegable; los resultados del API son JSON.
- SimpleJWT verifica credenciales y firmas con la clave privada de Django. El access token es breve y el refresh tiene vigencia limitada.
- Los permisos separan lectura, mantenimiento y operación transaccional por perfil. La consulta de reservas de Usuario/Administrativo queda limitada en el `queryset`, no solo en la interfaz.
- Los serializers públicos no incluyen correo, nombre personal ni credenciales. El serializer del Administrador añade solo usuario/correo necesarios para supervisar reservas. Ningún serializer devuelve el campo `password`.
- Se validan fecha, cantidad, rango de calificación/año y rutas locales de imágenes; no se aceptan URL arbitrarias ni rutas fuera de las carpetas del proyecto.
- Las respuestas internas de error son genéricas, no incluyen trazas ni información de conexión.
- Los secretos `SECRET_KEY`, credenciales MySQL y configuración SMTP residen en `.env` privado. `.env` está ignorado por Git; `.env.example` contiene solo marcadores no válidos.
- Swagger no persiste la autorización en el almacenamiento del navegador. La documentación de schema/Swagger es pública, pero no concede permisos para invocar recursos.

## Swagger/OpenAPI

`drf-spectacular` genera OpenAPI 3.0.3. Rutas: `/api/schema/` (esquema OpenAPI), `/api/docs/` (Swagger UI) y `/api/redoc/`. El esquema describe la autenticación HTTP Bearer JWT, los parámetros de búsqueda y orden, y los cuerpos JSON de cada operación. En Swagger, ejecuta `POST /api/token/` y copia el valor de `access`. En **Authorize**, pega solo ese valor, sin comillas ni el prefijo `Bearer`. Swagger agrega el prefijo al enviar la solicitud. Si el acceso vence, ejecuta `POST /api/token/refresh/` con `refresh` y autoriza con el nuevo `access`.

## Despliegue AWS

La aplicación se ejecuta en una instancia EC2 de AWS Academy, en `us-east-1`, con Ubuntu, entorno virtual Python, Gunicorn, Nginx y MySQL. Al 11 de diciembre de 2026, la IP comprobada es `44.200.228.54`. Los enlaces públicos son `http://44.200.228.54/cine/`, `http://44.200.228.54/api/docs/` y `http://44.200.228.54/api/schema/`. La IP puede cambiar al detener/iniciar la instancia; confirmar la dirección en EC2 antes de presentar.

Comprobaciones HTTP realizadas desde el equipo de trabajo el 11 de diciembre de 2026: `/api/docs/` respondió `200 text/html` y `/api/schema/` respondió `200 application/vnd.oai.openapi`. En la instancia se verificaron `/cine/` y Swagger con `200`, `/api/schema/` con `200`, y `/api/peliculas/` sin token con `401 application/json` (acceso protegido esperado). `/api/token/` con GET entrega `405` porque el endpoint acepta POST. La instancia fue actualizada desde la rama `sumativa4`, las dependencias se instalaron, las migraciones quedaron al día y Gunicorn fue reiniciado. No se incluyen credenciales ni datos secretos en el paquete.

## Uso de inteligencia artificial

Se solicitó apoyo para convertir la pauta en una lista de requisitos, bosquejar serializers/ViewSets, identificar límites de información por rol, documentar OpenAPI y revisar validaciones. Se aplicaron manualmente en el código estas recomendaciones: evitar `fields = "__all__"` en entidades sensibles, no serializar contraseñas, filtrar reservas a nivel de consulta, separar permisos, validar referencias y valores de entrada, limitar acceso a recursos y no filtrar errores internos. El resultado se revisó con el chequeo de Django y la validación del schema OpenAPI. La IA fue apoyo; la explicación presencial y las pruebas de funcionamiento corresponden al estudiante.

## Conclusiones

El sistema ofrece una capa REST para los dos mantenedores y la transacción de reservas, conserva la persistencia relacional existente y separa la autenticación JWT de los permisos por perfil. OpenAPI hace visible el contrato de integración y facilita revisar solicitudes, respuestas y autorización desde Swagger. En la demostración presencial se recomienda obtener el token, autorizar Swagger, consultar un listado, crear y luego modificar/eliminar un registro de demostración, y mostrar que un usuario Administrativo no consulta reservas ajenas.
