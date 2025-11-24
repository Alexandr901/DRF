"""
Тесты для модели Course.
"""

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from django.contrib.auth.models import Group
from materials.models import Course, Lesson
from users.models import User


class CourseTestCase(APITestCase):
    """
    Тестовый случай для модели Course.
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
        self.moderator.groups.add(self.moderators_group)

        # Создаем курс
        self.course = Course.objects.create(
            title='Test Course',
            description='Test Description',
            owner=self.user
        )

        self.client = APIClient()

    def test_course_retrieve(self):
        """
        Тест получения курса.
        """
        self.client.force_authenticate(user=self.user)
        url = reverse('course-detail', args=[self.course.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], self.course.title)

    def test_course_create(self):
        """
        Тест создания курса.
        """
        self.client.force_authenticate(user=self.user)
        url = reverse('course-list')
        data = {
            'title': 'New Course',
            'description': 'New Course Description'
        }
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Course.objects.count(), 2)
        self.assertEqual(Course.objects.get(id=response.data['id']).title, 'New Course')

    def test_moderator_cannot_create_course(self):
        """
        Тест, что модератор не может создавать курсы.
        """
        self.client.force_authenticate(user=self.moderator)
        url = reverse('course-list')
        data = {
            'title': 'Moderator Course',
            'description': 'Moderator Course Description'
        }
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_moderator_can_update_course(self):
        """
        Тест, что модератор может обновлять курсы.
        """
        self.client.force_authenticate(user=self.moderator)
        url = reverse('course-detail', args=[self.course.id])
        data = {
            'title': 'Updated by Moderator'
        }
        response = self.client.patch(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.course.refresh_from_db()
        self.assertEqual(self.course.title, 'Updated by Moderator')

    def test_moderator_cannot_delete_course(self):
        """
        Тест, что модератор не может удалять курсы.
        """
        self.client.force_authenticate(user=self.moderator)
        url = reverse('course-detail', args=[self.course.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_owner_can_delete_course(self):
        """
        Тест, что владелец может удалять свой курс.
        """
        self.client.force_authenticate(user=self.user)
        url = reverse('course-detail', args=[self.course.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Course.objects.count(), 0)

    def test_course_lessons_count(self):
        """
        Тест поля lessons_count в сериализаторе курса.
        """
        # Создаем несколько уроков для курса
        Lesson.objects.create(
            title='Lesson 1',
            description='Description 1',
            course=self.course,
            owner=self.user,
            video_link='https://www.youtube.com/lesson1'
        )
        Lesson.objects.create(
            title='Lesson 2',
            description='Description 2',
            course=self.course,
            owner=self.user,
            video_link='https://www.youtube.com/lesson2'
        )

        self.client.force_authenticate(user=self.user)
        url = reverse('course-detail', args=[self.course.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['lessons_count'], 2)

    def test_anonymous_user_cannot_access_courses(self):
        """
        Тест, что анонимный пользователь не может получить доступ к курсам.
        """
        url = reverse('course-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
