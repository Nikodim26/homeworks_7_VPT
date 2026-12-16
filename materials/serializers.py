from django.db.models import Q
from rest_framework import serializers
from materials.models import Lesson, Course
from materials.validators import validate_no_external_links
from users.models import Payment


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = "__all__"
        extra_kwargs = {
            "video_link": {"validators": [validate_no_external_links]},
            "description": {"validators": [validate_no_external_links]},
        }

    def _has_access(self, user, lesson):
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        return Payment.objects.filter(Q(user=user) & (Q(paid_lesson=lesson) | Q(paid_course=lesson.course))).exists()

    def to_representation(self, instance):
        data = super().to_representation(instance)
        user = self.context.get("request").user if self.context.get("request") else None
        if not self._has_access(user, instance):
            data["video_link"] = "Видео доступно при покупке"
        return data


class CourseSerializer(serializers.ModelSerializer):
    lessons_count = serializers.SerializerMethodField()
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = "__all__"
        extra_kwargs = {
            "description": {"validators": [validate_no_external_links]},
        }

    def get_lessons_count(self, obj):
        return obj.lessons.count()
