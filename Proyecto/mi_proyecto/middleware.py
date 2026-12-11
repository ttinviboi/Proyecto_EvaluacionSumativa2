from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin


class ApiJsonExceptionMiddleware(MiddlewareMixin):
    """Return a generic JSON 500 body for unhandled API errors without leaking details."""

    def process_exception(self, request, exception):
        if request.path.startswith('/api/'):
            return JsonResponse(
                {'detail': 'Error interno del servidor. Intenta nuevamente más tarde.'},
                status=500,
            )
        return None
