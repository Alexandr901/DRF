"""
Тесты для приложения materials.
"""

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from django.contrib.auth.models import Group
from materials.models import Course, Lesson, Subscription
from users.models import User


class LessonTestCase(APITestCase):
    """
    Тестовый случай для модели Lesson.
    """

    def setUp(self):
        """
        Настройка тестовых данных.
        """
        # Создаем группу модераторов
        self.moderators_group, created = Group.objects.get_or_create(name='moderators')

        # Создаем обычного пользователя
        self.user = User.objects.create(
            email='testuser@example.com',
            first_name='Test',
            last_name='User'
        )
        self.user.set_password('12345')
        self.user.save()

        # Создаем модератора и добавляем в группу
        self.moderator = User.objects.create(
            email='moderator@example.com',
            first_name='Moderator',
            last_name='User'
        )
        self.moderator.set_password('12345')
        self.moderator.save()
        self.moderator.groups.add(self.moderators_group)  # Добавляем в группу модераторов

        # Создаем курс
        self.course = Course.objects.create(
            title='Test Course',
            description='Test Description',
            owner=self.user
        )

        # Создаем урок
        self.lesson = Lesson.objects.create(
            title='Test Lesson',
            description='Test Lesson Description',
            course=self.course,
            owner=self.user,
            video_link='https://www.youtube.com/test'
        )

        self.client = APIClient()

    def test_lesson_retrieve(self):
        """
        Тест получения урока.
        """
        self.client.force_authenticate(user=self.user)
        url = reverse('lesson-detail', args=[self.lesson.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], self.lesson.title)

    def test_lesson_create(self):
        """
        Тест создания урока.
        """
        self.client.force_authenticate(user=self.user)
        url = reverse('lesson-list-create')
        data = {
            'title': 'New Lesson',
            'description': 'New Lesson Description',
            'course': self.course.id,
            'video_link': 'https://www.youtube.com/new'
        }
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Lesson.objects.count(), 2)
        self.assertEqual(Lesson.objects.get(id=response.data['id']).title, 'New Lesson')

    def test_lesson_create_validation_error(self):
        """
        Тест валидации при создании урока с неверной ссылкой.
        """
        self.client.force_authenticate(user=self.user)
        url = reverse('lesson-list-create')
        data = {
            'title': 'New Lesson',
            'description': 'New Lesson Description',
            'course': self.course.id,
            'video_link': 'https://vimeo.com/test'  # Не YouTube ссылка
        }
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('video_link', response.data)

    def test_lesson_update(self):
        """
        Тест обновления урока.
        """
        self.client.force_authenticate(user=self.user)
        url = reverse('lesson-detail', args=[self.lesson.id])
        data = {
            'title': 'Updated Lesson'
        }
        response = self.client.patch(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.title, 'Updated Lesson')

    def test_lesson_delete(self):
        """
        Тест удаления урока.
        """
        self.client.force_authenticate(user=self.user)
        url = reverse('lesson-detail', args=[self.lesson.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Lesson.objects.count(), 0)

    def test_moderator_cannot_create_lesson(self):
        """
        Тест, что модератор не может создавать уроки.
        """
        self.client.force_authenticate(user=self.moderator)
        url = reverse('lesson-list-create')
        data = {
            'title': 'Moderator Lesson',
            'description': 'Moderator Lesson Description',
            'course': self.course.id,
            'video_link': 'https://www.youtube.com/moderator'
        }
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_moderator_can_update_lesson(self):
        """
        Тест, что модератор может обновлять уроки.
        """
        self.client.force_authenticate(user=self.moderator)
        url = reverse('lesson-detail', args=[self.lesson.id])
        data = {
            'title': 'Updated by Moderator'
        }
        response = self.client.patch(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.title, 'Updated by Moderator')

    def test_moderator_cannot_delete_lesson(self):
        """
        Тест, что модератор не может удалять уроки.
        """
        self.client.force_authenticate(user=self.moderator)
        url = reverse('lesson-detail', args=[self.lesson.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_anonymous_user_cannot_access_lessons(self):
        """
        Тест, что анонимный пользователь не может получить доступ к урокам.
        """
        url = reverse('lesson-list-create')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class SubscriptionTestCase(APITestCase):
    """
    Тестовый случай для модели Subscription.
    """

    def setUp(self):
        """
        Настройка тестовых данных.
        """
        # Создаем группу модераторов
        self.moderators_group, created = Group.objects.get_or_create(name='moderators')

        self.user = User.objects.create(
            email='testuser@example.com',
            first_name='Test',
            last_name='User'
        )
        self.user.set_password('12345')
        self.user.save()

        # Создаем модератора и добавляем в группу
        self.moderator = User.objects.create(
            email='moderator@example.com',
            first_name='Moderator',
            last_name='User'
        )
        self.moderator.set_password('12345')
        self.moderator.save()
        self.moderator.groups.add(self.moderators_group)

        self.course = Course.objects.create(
            title='Test Course',
            description='Test Description',
            owner=self.user
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_subscribe_to_course(self):
        """
        Тест подписки на курс.
        """
        url = reverse('subscription')
        data = {
            'course_id': self.course.id
        }
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'Подписка добавлена')
        self.assertTrue(Subscription.objects.filter(user=self.user, course=self.course).exists())

    def test_unsubscribe_from_course(self):
        """
        Тест отписки от курса.
        """
        # Сначала создаем подписку
        Subscription.objects.create(user=self.user, course=self.course)

        url = reverse('subscription')
        data = {
            'course_id': self.course.id
        }
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'Подписка удалена')
        self.assertFalse(Subscription.objects.filter(user=self.user, course=self.course).exists())

    def test_is_subscribed_field(self):
        """
        Тест поля is_subscribed в сериализаторе курса.
        """
        # Создаем подписку
        Subscription.objects.create(user=self.user, course=self.course)

        url = reverse('course-detail', args=[self.course.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['is_subscribed'])

    def test_is_not_subscribed_field(self):
        """
        Тест поля is_subscribed, когда пользователь не подписан.
        """
        url = reverse('course-detail', args=[self.course.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['is_subscribed'])

    def test_subscription_without_course_id(self):
        """
        Тест подписки без указания course_id.
        """
        url = reverse('subscription')
        data = {}  # Не передаем course_id
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)

    def test_moderator_can_view_subscriptions(self):
        """
        Тест, что модератор может просматривать подписки.
        """
        # Создаем подписку от обычного пользователя
        Subscription.objects.create(user=self.user, course=self.course)

        # Авторизуемся как модератор
        self.client.force_authenticate(user=self.moderator)

        # Проверяем, что модератор видит подписку в списке курсов
        url = reverse('course-detail', args=[self.course.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Модератор не подписан на курс, поэтому is_subscribed должен быть False
        self.assertFalse(response.data['is_subscribed'])
