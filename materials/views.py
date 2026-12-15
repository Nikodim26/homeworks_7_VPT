from django.db.models import Q
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from materials.models import Course, Lesson
from materials.permissions import IsSuperuser
from materials.serializers import CourseSerializer, LessonSerializer

class CoursesViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if self.request.query_params.get("purchased"):
            return qs.filter(payments__user=user).distinct()
        if user.is_superuser:
            return qs
        return qs

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsSuperuser()]
        return super().get_permissions()


class LessonsViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if self.request.query_params.get("purchased"):
            return qs.filter(
                Q(course__payments__user=user) | Q(payments__user=user)
            ).distinct()
        if user.is_superuser:
            return qs
        return qs

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsSuperuser()]
        return super().get_permissions()