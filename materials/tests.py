from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User
from materials.models import Course, Lesson, Subscription


class LessonListCreateTestCase(APITestCase):
    """Список уроков и создание урока."""

    def setUp(self):
        self.user = User.objects.create(email="test@example.com")
        self.superuser = User.objects.create(
            email="admin@example.com", is_superuser=True
        )
        self.course = Course.objects.create(name="Курс")
        self.lesson = Lesson.objects.create(name="Урок", course=self.course)

    def test_list_authenticated(self):
        """Авторизованный пользователь видит список уроков."""
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/materials/lessons/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_list_unauthenticated(self):
        """Неавторизованный пользователь получает 401."""
        response = self.client.get("/materials/lessons/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_by_superuser(self):
        """Суперпользователь может создать урок."""
        self.client.force_authenticate(user=self.superuser)
        response = self.client.post(
            "/materials/lessons/",
            {"name": "Новый урок", "course": self.course.id},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Lesson.objects.count(), 2)

    def test_create_by_regular_user(self):
        """Обычный пользователь не может создать урок."""
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            "/materials/lessons/",
            {"name": "Чужой урок", "course": self.course.id},
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Lesson.objects.count(), 1)


class LessonRetrieveTestCase(APITestCase):
    """Просмотр одного урока."""

    def setUp(self):
        self.user = User.objects.create(email="test@example.com")
        self.course = Course.objects.create(name="Курс")
        self.lesson = Lesson.objects.create(name="Урок", course=self.course)

    def test_retrieve_by_authenticated(self):
        """Авторизованный пользователь видит урок."""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f"/materials/lessons/{self.lesson.pk}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["name"], "Урок")

    def test_retrieve_unauthenticated(self):
        """Неавторизованный пользователь получает 401."""
        response = self.client.get(f"/materials/lessons/{self.lesson.pk}/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class LessonUpdateTestCase(APITestCase):
    """Изменение урока."""

    def setUp(self):
        self.user = User.objects.create(email="test@example.com")
        self.superuser = User.objects.create(
            email="admin@example.com", is_superuser=True
        )
        self.course = Course.objects.create(name="Курс")
        self.lesson = Lesson.objects.create(name="Урок", course=self.course)

    def test_update_by_superuser(self):
        """Суперпользователь может изменить урок."""
        self.client.force_authenticate(user=self.superuser)
        response = self.client.patch(
            f"/materials/lessons/{self.lesson.pk}/",
            {"name": "Обновлённый урок"},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.name, "Обновлённый урок")

    def test_update_by_regular_user(self):
        """Обычный пользователь не может изменить урок."""
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            f"/materials/lessons/{self.lesson.pk}/",
            {"name": "Взлом"},
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.name, "Урок")


class LessonDeleteTestCase(APITestCase):
    """Удаление урока."""

    def setUp(self):
        self.user = User.objects.create(email="test@example.com")
        self.superuser = User.objects.create(
            email="admin@example.com", is_superuser=True
        )
        self.course = Course.objects.create(name="Курс")
        self.lesson = Lesson.objects.create(name="Урок", course=self.course)

    def test_delete_by_superuser(self):
        """Суперпользователь может удалить урок."""
        self.client.force_authenticate(user=self.superuser)
        response = self.client.delete(f"/materials/lessons/{self.lesson.pk}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Lesson.objects.count(), 0)

    def test_delete_by_regular_user(self):
        """Обычный пользователь не может удалить урок."""
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f"/materials/lessons/{self.lesson.pk}/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Lesson.objects.count(), 1)


class CourseListTestCase(APITestCase):
    """Список курсов с флагом подписки."""

    def setUp(self):
        self.user = User.objects.create(email="test@example.com")
        self.course = Course.objects.create(name="Курс")

    def test_list_authenticated(self):
        """Авторизованный пользователь видит список курсов с is_subscribed."""
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/materials/courses/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["results"][0]["is_subscribed"], False)

    def test_list_unauthenticated(self):
        """Неавторизованный пользователь получает 401."""
        response = self.client.get("/materials/courses/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class SubscriptionCreateTestCase(APITestCase):
    """Подписка на курс."""

    def setUp(self):
        self.user = User.objects.create(email="test@example.com")
        self.course = Course.objects.create(name="Курс")
        self.client.force_authenticate(user=self.user)

    def test_subscribe_unauthenticated(self):
        """Неавторизованный пользователь не может подписаться."""
        self.client.force_authenticate(user=None)
        response = self.client.put(
            "/materials/subscriptions/", {"course_id": self.course.id}
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Subscription.objects.count(), 0)

    def test_subscribe_nonexistent_course(self):
        """Подписка на несуществующий курс возвращает 404."""
        response = self.client.put(
            "/materials/subscriptions/", {"course_id": 99999}
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(Subscription.objects.count(), 0)

    def test_subscribe_creates_subscription(self):
        """Подписка на существующий курс создаёт запись в БД."""
        response = self.client.put(
            "/materials/subscriptions/", {"course_id": self.course.id}
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.json(), {"message": "подписка добавлена"})
        self.assertEqual(Subscription.objects.count(), 1)
        self.assertTrue(
            Subscription.objects.filter(user=self.user, course=self.course).exists()
        )


class SubscriptionDeleteTestCase(APITestCase):
    """Отписка от курса."""

    def setUp(self):
        self.user = User.objects.create(email="test@example.com")
        self.course = Course.objects.create(name="Курс")
        self.subscription = Subscription.objects.create(
            user=self.user, course=self.course
        )
        self.client.force_authenticate(user=self.user)

    def test_unsubscribe_unauthenticated(self):
        """Неавторизованный пользователь не может отписаться."""
        self.client.force_authenticate(user=None)
        response = self.client.put(
            "/materials/subscriptions/", {"course_id": self.course.id}
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Subscription.objects.count(), 1)

    def test_unsubscribe_nonexistent_course(self):
        """Отписка от несуществующего курса возвращает 404."""
        response = self.client.put(
            "/materials/subscriptions/", {"course_id": 99999}
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(Subscription.objects.count(), 1)

    def test_unsubscribe_deletes_subscription(self):
        """Отписка от существующего курса удаляет запись из БД."""
        response = self.client.put(
            "/materials/subscriptions/", {"course_id": self.course.id}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json(), {"message": "подписка удалена"})
        self.assertEqual(Subscription.objects.count(), 0)
