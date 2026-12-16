from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from materials.models import Course, Lesson, Subscription


User = get_user_model()


class MaterialsTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create(email="user@test.com")
        self.admin = User.objects.create(email="admin@test.com", is_superuser=True)
        self.course = Course.objects.create(name="Тестовый курс")
        self.lesson = Lesson.objects.create(name="Тестовый урок", course=self.course)
        self.client.force_authenticate(user=self.user)

    def test_lesson_create_denied_for_regular_user(self):
        """Обычный пользователь не может создать урок, суперпользователь может."""
        data = {"name": "Новый урок", "course": self.course.pk}

        response = self.client.post("/materials/lessons/", data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Lesson.objects.count(), 1)

        self.client.force_authenticate(user=self.admin)
        response = self.client.post("/materials/lessons/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Lesson.objects.count(), 2)

    def test_subscription_create_and_delete(self):
        """Подписка создаётся, повторная — отписывает."""
        response = self.client.post("/materials/subscriptions/", {"course": self.course.pk})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Subscription.objects.filter(user=self.user, course=self.course).exists())

        response = self.client.post("/materials/subscriptions/", {"course": self.course.pk})
        self.assertFalse(Subscription.objects.filter(user=self.user, course=self.course).exists())

    def test_is_subscribed_flag(self):
        """Флаг is_subscribed в списке курсов отражает подписку."""
        response = self.client.get("/materials/courses/")
        course_data = next(item for item in response.data["results"] if item["id"] == self.course.pk)
        self.assertFalse(course_data["is_subscribed"])

        Subscription.objects.create(user=self.user, course=self.course)
        response = self.client.get("/materials/courses/")
        course_data = next(item for item in response.data["results"] if item["id"] == self.course.pk)
        self.assertTrue(course_data["is_subscribed"])
