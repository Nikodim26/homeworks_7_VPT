from rest_framework.permissions import BasePermission

from users.models import Payment

ACTION_PERM = {
    'GET': 'view', 'HEAD': 'view', 'OPTIONS': 'view',
    'POST': 'add', 'PUT': 'change', 'PATCH': 'change', 'DELETE': 'delete',
}


class CourseAccessPermission(BasePermission):
    message = 'Доступ есть только к купленным курсам.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        user = request.user

        # право из админки — у кого есть, тот и действует по нему
        perm = f'materials.{ACTION_PERM[request.method]}_course'
        if user.has_perm(perm):
            return True

        return Payment.objects.filter(user=user, paid_course=obj).exists()


class LessonAccessPermission(BasePermission):
    message = 'Доступ есть только к купленным урокам.'

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        user = request.user

        perm = f'materials.{ACTION_PERM[request.method]}_lesson'
        if user.has_perm(perm):
            return True

        course_paid = Payment.objects.filter(user=user, paid_course=obj.course).exists()
        lesson_paid = Payment.objects.filter(user=user, paid_lesson=obj).exists()
        return course_paid or lesson_paid
