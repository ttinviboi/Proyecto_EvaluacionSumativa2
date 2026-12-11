from drf_spectacular.utils import extend_schema
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


class ApiTokenObtainPairView(TokenObtainPairView):
    @extend_schema(
        tags=['Autenticación'],
        summary='Obtener access y refresh token',
        description='Envía username y password. Usa el access token como `Bearer <token>` en Swagger Authorize.',
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class ApiTokenRefreshView(TokenRefreshView):
    @extend_schema(
        tags=['Autenticación'],
        summary='Renovar access token',
        description='Envía el refresh token vigente para recibir un access token nuevo.',
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)
