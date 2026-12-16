from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .apps import CoursesConfig
from .views import CoursesViewSet, LessonsViewSet, SubscriptionViewSet

app_name = CoursesConfig.name

router = DefaultRouter()
router.register(r'courses', CoursesViewSet, basename='courses')
router.register(r'lessons', LessonsViewSet, basename='lessons')
router.register(r'subscriptions', SubscriptionViewSet, basename="subscriptions")


urlpatterns = [
    path('', include(router.urls)),
]
