from django.db.models import Q
from rest_framework import viewsets

from users.models import Payment
from .models import Course, Lesson
from .permissions import CourseAccessPermission, LessonAccessPermission
from .serializers import CourseSerializer, LessonSerializer


class CoursesViewSet(viewsets.ModelViewSet):
    serializer_class = CourseSerializer
    permission_classes = [CourseAccessPermission]

    def get_queryset(self):
        user = self.request.user

        if user.has_perm('materials.view_course'):
            return Course.objects.all()

        paid_course_ids = Payment.objects.filter(
            user=user,
            paid_course__isnull=False,
        ).values_list('paid_course_id', flat=True)
        return Course.objects.filter(id__in=paid_course_ids)


class LessonsViewSet(viewsets.ModelViewSet):
    serializer_class = LessonSerializer
    permission_classes = [LessonAccessPermission]

    def get_queryset(self):
        user = self.request.user

        if user.has_perm('materials.view_lesson'):
            return Lesson.objects.all()

        course_ids = Payment.objects.filter(
            user=user,
            paid_course__isnull=False,
        ).values_list('paid_course_id', flat=True)
        lesson_ids = Payment.objects.filter(
            user=user,
            paid_lesson__isnull=False,
        ).values_list('paid_lesson_id', flat=True)

        return Lesson.objects.filter(
            Q(course_id__in=course_ids) | Q(id__in=lesson_ids)
        ).distinct()
