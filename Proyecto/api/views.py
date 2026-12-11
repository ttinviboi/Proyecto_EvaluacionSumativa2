from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import OpenApiExample, extend_schema, extend_schema_view

from cine.models import Genero, Pelicula
from gestion.models import Reserva
from noticias.models import Categoria, Noticia
from .permissions import ManagerWriteOrAuthenticatedReadOnly, ReservationAccess, is_manager
from .serializers import (
    CategoriaSerializer, GeneroSerializer, NoticiaSerializer,
    PeliculaSerializer, ReservaAdministradorSerializer, ReservaUsuarioSerializer,
)


@extend_schema_view(
    list=extend_schema(summary='Listar categorías', tags=['Mantenedores']),
    retrieve=extend_schema(summary='Obtener una categoría', tags=['Mantenedores']),
    create=extend_schema(summary='Crear categoría', tags=['Mantenedores']),
    update=extend_schema(summary='Reemplazar categoría', tags=['Mantenedores']),
    partial_update=extend_schema(summary='Modificar categoría', tags=['Mantenedores']),
    destroy=extend_schema(summary='Eliminar categoría', tags=['Mantenedores']),
)
class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    permission_classes = (IsAuthenticated, ManagerWriteOrAuthenticatedReadOnly)
    search_fields = ('nombre',)

    @extend_schema(examples=[OpenApiExample('Nueva categoría', value={'nombre': 'Ciencia ficción'}, request_only=True)])
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)


@extend_schema_view(
    list=extend_schema(summary='Listar géneros', tags=['Mantenedores']),
    retrieve=extend_schema(summary='Obtener un género', tags=['Mantenedores']),
    create=extend_schema(summary='Crear género', tags=['Mantenedores']),
    update=extend_schema(summary='Reemplazar género', tags=['Mantenedores']),
    partial_update=extend_schema(summary='Modificar género', tags=['Mantenedores']),
    destroy=extend_schema(summary='Eliminar género', tags=['Mantenedores']),
)
class GeneroViewSet(viewsets.ModelViewSet):
    queryset = Genero.objects.all()
    serializer_class = GeneroSerializer
    permission_classes = (IsAuthenticated, ManagerWriteOrAuthenticatedReadOnly)
    search_fields = ('nombre',)

    @extend_schema(examples=[OpenApiExample('Nuevo género', value={'nombre': 'Drama'}, request_only=True)])
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)


@extend_schema_view(
    list=extend_schema(summary='Listar noticias', tags=['Contenido']),
    retrieve=extend_schema(summary='Obtener noticia', tags=['Contenido']),
    create=extend_schema(summary='Crear noticia', tags=['Contenido']),
    update=extend_schema(summary='Reemplazar noticia', tags=['Contenido']),
    partial_update=extend_schema(summary='Modificar noticia', tags=['Contenido']),
    destroy=extend_schema(summary='Eliminar noticia', tags=['Contenido']),
)
class NoticiaViewSet(viewsets.ModelViewSet):
    queryset = Noticia.objects.select_related('categoria').all()
    serializer_class = NoticiaSerializer
    permission_classes = (IsAuthenticated, ManagerWriteOrAuthenticatedReadOnly)
    search_fields = ('titulo', 'resumen', 'contenido')
    ordering_fields = ('fecha', 'titulo')

    @extend_schema(examples=[OpenApiExample(
        'Nueva noticia', value={
            'titulo': 'Estreno de la semana', 'categoria': 1, 'fecha': '2026-12-11',
            'resumen': 'Resumen breve para la portada.', 'contenido': 'Contenido completo de la noticia.',
            'destacado': True, 'imagen': 'noticias/estreno.jpg',
        }, request_only=True,
    )])
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)


@extend_schema_view(
    list=extend_schema(summary='Listar películas', tags=['Contenido']),
    retrieve=extend_schema(summary='Obtener película', tags=['Contenido']),
    create=extend_schema(summary='Crear película', tags=['Contenido']),
    update=extend_schema(summary='Reemplazar película', tags=['Contenido']),
    partial_update=extend_schema(summary='Modificar película', tags=['Contenido']),
    destroy=extend_schema(summary='Eliminar película', tags=['Contenido']),
)
class PeliculaViewSet(viewsets.ModelViewSet):
    queryset = Pelicula.objects.select_related('genero').all()
    serializer_class = PeliculaSerializer
    permission_classes = (IsAuthenticated, ManagerWriteOrAuthenticatedReadOnly)
    search_fields = ('titulo', 'director', 'sinopsis')
    ordering_fields = ('anio', 'calificacion', 'titulo')

    @extend_schema(examples=[OpenApiExample(
        'Nueva película', value={
            'titulo': 'Horizonte', 'director': 'A. Ejemplo', 'genero': 1, 'anio': 2026,
            'calificacion': '8.2', 'sinopsis': 'Una historia de ciencia ficción.',
            'estreno': True, 'imagen': 'cine/horizonte.jpg',
        }, request_only=True,
    )])
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)


@extend_schema_view(
    list=extend_schema(summary='Listar reservas permitidas por perfil', tags=['Transacciones']),
    retrieve=extend_schema(summary='Obtener reserva', tags=['Transacciones']),
    create=extend_schema(summary='Crear reserva', tags=['Transacciones']),
    update=extend_schema(summary='Reemplazar reserva', tags=['Transacciones']),
    partial_update=extend_schema(summary='Modificar reserva', tags=['Transacciones']),
    destroy=extend_schema(summary='Eliminar reserva', tags=['Transacciones']),
)
class ReservaViewSet(viewsets.ModelViewSet):
    queryset = Reserva.objects.select_related('usuario', 'pelicula').all()
    permission_classes = (IsAuthenticated, ReservationAccess)
    search_fields = ('pelicula__titulo', 'estado')
    ordering_fields = ('fecha', 'creada', 'estado')

    def get_queryset(self):
        queryset = super().get_queryset()
        if is_manager(self.request.user):
            return queryset
        return queryset.filter(usuario=self.request.user)

    def get_serializer_class(self):
        if is_manager(self.request.user):
            return ReservaAdministradorSerializer
        return ReservaUsuarioSerializer

    def perform_create(self, serializer):
        if is_manager(self.request.user) and serializer.validated_data.get('usuario'):
            serializer.save()
        else:
            serializer.save(usuario=self.request.user)

    @extend_schema(
        description=(
            'Usuarios autenticados crean y consultan sus propias reservas. '
            'La identidad se toma del token. Administrador y Supervisor pueden ver y administrar todas; '
            'solo Administrador recibe los campos de correo del usuario.'
        ),
        examples=[OpenApiExample(
            'Nueva reserva', value={'pelicula': 1, 'fecha': '2026-12-20', 'cantidad': 2}, request_only=True,
        )],
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
