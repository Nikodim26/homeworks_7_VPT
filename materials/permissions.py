from rest_framework.permissions import BasePermission
from django.db.models import Q

from materials.models import Lesson, Course
from users.models import Payment


class IsSuperuser(BasePermission):
    """Создание — только суперюзеру."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_superuser)


class IsSuperuserOrPurchased(BasePermission):
    """Просмотр, изменение, удаление: суперюзер — всё, юзер — купленное."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser:
            return True
        if isinstance(obj, Lesson):
            return Payment.objects.filter(
                Q(user=request.user) & (Q(paid_lesson=obj) | Q(paid_course=obj.course))).exists()
        if isinstance(obj, Course):
            return Payment.objects.filter(user=request.user, paid_course=obj).exists()
        return False
