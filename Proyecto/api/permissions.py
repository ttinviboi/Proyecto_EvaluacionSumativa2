from rest_framework.permissions import BasePermission, SAFE_METHODS


ADMIN_GROUP = 'Administrador'
SUPERVISOR_GROUP = 'Supervisor'


def is_manager(user):
    """Administrator/supervisor role check shared by API viewsets."""
    return bool(
        user and user.is_authenticated and
        (user.is_superuser or user.groups.filter(name__in=(ADMIN_GROUP, SUPERVISOR_GROUP)).exists())
    )


class ManagerWriteOrAuthenticatedReadOnly(BasePermission):
    """Authenticated users can read public catalog fields; managers can write."""

    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and
            (request.method in SAFE_METHODS or is_manager(request.user))
        )


class ReservationAccess(BasePermission):
    """Users manage their own pending reservations; managers manage all."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if is_manager(request.user):
            return True
        if obj.usuario_id != request.user.pk:
            return False
        if request.method in SAFE_METHODS:
            return True
        return obj.estado == 'pendiente'
