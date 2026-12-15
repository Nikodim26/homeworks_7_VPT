from rest_framework.permissions import BasePermission


class CanRegisterOrAdmin(BasePermission):
    """открыт анонимам (регистрация) и суперу.
    Залогиненный обычный юзер создавать новых пользователей не может."""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return True
        return request.user.is_superuser

class IsAdminUserOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.user.is_superuser
