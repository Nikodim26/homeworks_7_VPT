from django.db.models import Q, Count
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from materials.models import Course, Lesson, Subscription
from materials.paginators import CoursesPaginator, LessonsPaginator
from materials.permissions import IsSuperuser
from materials.serializers import CourseSerializer, LessonSerializer, SubscriptionSerializer
from django.db.models import Exists, OuterRef


class CoursesViewSet(ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CoursesPaginator

    def get_queryset(self):
        qs = Course.objects.annotate(
            lessons_count=Count("lessons"),
            is_subscribed=Exists(
                Subscription.objects.filter(
                    user=self.request.user,
                    course=OuterRef("pk"),
                )
            ),
        )
        if self.request.query_params.get("purchased"):
            qs = qs.filter(payments__user=self.request.user).distinct()
        return qs

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsSuperuser()]
        return super().get_permissions()


class LessonsViewSet(ModelViewSet):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = LessonsPaginator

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

class SubscriptionViewSet(ModelViewSet):
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["post", "delete", "get", "head", "options"]

    def get_queryset(self):
        return Subscription.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)