from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from materials.models import Course, Lesson
from materials.permissions import IsSuperuser, IsSuperuserOrPurchased
from materials.serializers import CourseSerializer, LessonSerializer


class CoursesViewSet(ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_superuser:
            return qs
        return qs.filter(payments__user=user).distinct()

    def get_permissions(self):
        if self.action == "create":
            return [IsSuperuser()]
        if self.action in ("update", "partial_update", "destroy"):
            return [IsSuperuserOrPurchased()]
        return super().get_permissions()


class LessonsViewSet(ModelViewSet):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_superuser:
            return qs
        return qs.filter(Q(course__payments__user=user) | Q(payments__user=user)).distinct()

    def get_permissions(self):
        if self.action == "create":
            return [IsSuperuser()]
        if self.action in ("update", "partial_update", "destroy"):
            return [IsSuperuserOrPurchased()]
        return super().get_permissions()
