import re
from django.utils import timezone
from rest_framework import serializers

from cine.models import Genero, Pelicula
from gestion.models import Reserva
from noticias.models import Categoria, Noticia


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ('id', 'nombre')


class GeneroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genero
        fields = ('id', 'nombre')


class NoticiaSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)

    class Meta:
        model = Noticia
        fields = ('id', 'titulo', 'categoria', 'categoria_nombre', 'fecha', 'resumen', 'contenido', 'destacado', 'imagen')

    def validate_imagen(self, value):
        if not re.fullmatch(r'noticias/[A-Za-z0-9_-]+\.(?:jpg|jpeg|png|webp|gif|jfif)', value, flags=re.IGNORECASE):
            raise serializers.ValidationError('Usa una ruta local dentro de static/img/noticias/.')
        return value


class PeliculaSerializer(serializers.ModelSerializer):
    genero_nombre = serializers.CharField(source='genero.nombre', read_only=True)

    class Meta:
        model = Pelicula
        fields = ('id', 'titulo', 'director', 'genero', 'genero_nombre', 'anio', 'calificacion', 'sinopsis', 'estreno', 'imagen')

    def validate_imagen(self, value):
        if not re.fullmatch(r'cine/[A-Za-z0-9_-]+\.(?:jpg|jpeg|png|webp|gif|jfif)', value, flags=re.IGNORECASE):
            raise serializers.ValidationError('Usa una ruta local dentro de static/img/cine/.')
        return value

    def validate_calificacion(self, value):
        if not 0 <= value <= 10:
            raise serializers.ValidationError('La calificación debe estar entre 0 y 10.')
        return value

    def validate_anio(self, value):
        if not 1888 <= value <= timezone.localdate().year + 2:
            raise serializers.ValidationError('Ingresa un año de película válido.')
        return value


class ReservaBaseSerializer(serializers.ModelSerializer):
    pelicula_titulo = serializers.CharField(source='pelicula.titulo', read_only=True)

    class Meta:
        model = Reserva
        fields = ('id', 'pelicula', 'pelicula_titulo', 'fecha', 'cantidad', 'estado', 'creada')
        read_only_fields = ('id', 'estado', 'creada')

    def validate_cantidad(self, value):
        if not 1 <= value <= 6:
            raise serializers.ValidationError('La cantidad debe estar entre 1 y 6 entradas.')
        return value

    def validate_fecha(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError('La fecha de función no puede estar en el pasado.')
        return value

    def validate(self, attrs):
        request = self.context.get('request')
        user = getattr(self.instance, 'usuario', None) or (request.user if request else None)
        pelicula = attrs.get('pelicula', getattr(self.instance, 'pelicula', None))
        fecha = attrs.get('fecha', getattr(self.instance, 'fecha', None))
        if user and pelicula and fecha:
            duplicate = Reserva.objects.filter(usuario=user, pelicula=pelicula, fecha=fecha)
            if self.instance:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                raise serializers.ValidationError({'non_field_errors': ['Ya existe una reserva para esta película en esa fecha.']})
        return attrs


class ReservaUsuarioSerializer(ReservaBaseSerializer):
    """Public operational fields only; no email, password or personal user fields."""


class ReservaAdministradorSerializer(ReservaBaseSerializer):
    usuario = serializers.PrimaryKeyRelatedField(
        queryset=Reserva._meta.get_field('usuario').remote_field.model.objects.all(), required=False
    )
    usuario_nombre = serializers.CharField(source='usuario.username', read_only=True)
    usuario_correo = serializers.EmailField(source='usuario.email', read_only=True)

    class Meta(ReservaBaseSerializer.Meta):
        fields = ReservaBaseSerializer.Meta.fields + ('usuario', 'usuario_nombre', 'usuario_correo')
