from rest_framework.permissions import BasePermission


class IsSuperuser(BasePermission):
    """Создание, изменение и удаление — только суперюзеру."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_superuser)