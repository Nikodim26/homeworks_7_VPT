from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from materials.models import Course, Lesson, Subscription
from materials.paginators import CoursesPaginator, LessonsPaginator
from materials.permissions import IsSuperuser
from materials.serializers import CourseSerializer, LessonSerializer
from django.db.models import Exists, OuterRef

from users.tasks import sending_an_email


class CoursesViewSet(ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CoursesPaginator

    def get_queryset(self):
        return Course.objects.annotate(
            is_subscribed=Exists(
                Subscription.objects.filter(
                    user=self.request.user,
                    course=OuterRef("pk"),
                )
            )
        ).order_by("id")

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


class SubscriptionToggleView(APIView):

    def put(self, request):
        course_id = request.data.get("course_id")

        if not course_id:
            return Response(
                {"course_id": ["Обязательное поле"]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not Course.objects.filter(pk=course_id).exists():
            return Response(
                {"course_id": ["Курс не найден"]},
                status=status.HTTP_404_NOT_FOUND,
            )

        subscription, created = Subscription.objects.get_or_create(
            user=request.user, course_id=course_id
        )

        course = Course.objects.get(pk=course_id)

        if not created:
            subscription.delete()
            sending_an_email.delay(request.user.email,f'Удалена подписка на курс "{course.name}"')
            return Response({"message": "подписка удалена"})

        sending_an_email.delay(request.user.email,f'Добавлена подписка на курс "{course.name}"')
        return Response({"message": "подписка добавлена" }, status=status.HTTP_201_CREATED)