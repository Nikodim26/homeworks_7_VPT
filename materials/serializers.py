from django.db.models import Q
from rest_framework import serializers
from materials.models import Lesson, Course
from materials.validators import validate_no_external_links
from users.models import Payment


class LessonSerializer(serializers.ModelSerializer):
    video_link = serializers.SerializerMethodField()
    # description = serializers.CharField(validators=[validate_no_external_links])

    class Meta:
        model = Lesson
        fields = "__all__"

    def get_video_link(self, obj):
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated:
            return "видео доступно при покупке"
        if user.is_superuser or Payment.objects.filter(
            Q(user=user) & (Q(paid_lesson=obj) | Q(paid_course=obj.course))
        ).exists():
            return obj.video_link
        return "Видео доступно при покупке"


class CourseSerializer(serializers.ModelSerializer):
    lessons_count = serializers.SerializerMethodField()
    lessons = LessonSerializer(many=True, read_only=True)
    # description = serializers.CharField(validators=[validate_no_external_links])

    class Meta:
        model = Course
        fields = "__all__"

    def get_lessons_count(self, obj):
        return obj.lessons.count()
