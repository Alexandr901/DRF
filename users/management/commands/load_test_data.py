"""
Кастомная команда для загрузки всех тестовых данных.
"""

from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.contrib.auth.models import Group
from materials.models import Course, Lesson
from users.models import User, Payment
from datetime import datetime


class Command(BaseCommand):
    """
    Команда для загрузки всех тестовых данных в систему.

    Создает пользователей, курсы, уроки и платежи для тестирования.
    """

    help = "Загружает все тестовые данные (пользователи, курсы, уроки, платежи)"

    def handle(self, *args, **options):
        """
        Основной метод выполнения команды.
        """
        self.stdout.write("🚀 Начало загрузки тестовых данных...")

        # Создаем группы
        self.create_groups()

        # Создаем пользователей
        self.create_users()

        # Создаем курсы и уроки
        self.create_courses_and_lessons()

        # Создаем платежи
        self.create_payments()

        self.stdout.write(
            self.style.SUCCESS("✅ Все тестовые данные успешно загружены!")
        )

    def create_groups(self):
        """Создает группы пользователей."""
        moderators_group, created = Group.objects.get_or_create(name="moderators")
        if created:
            self.stdout.write('✅ Группа "модераторы" создана')
        else:
            self.stdout.write('ℹ️ Группа "модераторы" уже существует')

    def create_users(self):
        """Создает тестовых пользователей."""
        # Создаем группу модераторов
        moderators_group, created = Group.objects.get_or_create(name='moderators')

        users_data = [
            {
                'email': 'admin@example.com',
                'first_name': 'Администратор',
                'last_name': 'Системы',
                'is_staff': True,
                'is_superuser': True
            },
            {
                'email': 'user1@example.com',
                'first_name': 'Иван',
                'last_name': 'Петров',
                'is_staff': False,
                'is_superuser': False
            },
            {
                'email': 'user2@example.com',
                'first_name': 'Мария',
                'last_name': 'Сидорова',
                'is_staff': False,
                'is_superuser': False
            },
            {
                'email': 'moderator@example.com',
                'first_name': 'Модератор',
                'last_name': 'Системы',
                'is_staff': False,
                'is_superuser': False
            }
        ]

        for user_data in users_data:
            user, created = User.objects.get_or_create(
                email=user_data['email'],
                defaults=user_data
            )
            if created:
                user.set_password('12345')
                user.save()
                self.stdout.write(f'✅ Пользователь {user.email} создан')
            else:
                self.stdout.write(f'ℹ️ Пользователь {user.email} уже существует')

        # Назначаем пользователя moderator@example.com модератором
        moderator = User.objects.get(email='moderator@example.com')
        moderator.groups.add(moderators_group)
        self.stdout.write('✅ Пользователь moderator@example.com назначен модератором')

    def create_courses_and_lessons(self):
        """Создает тестовые курсы и уроки."""
        user1 = User.objects.get(email="user1@example.com")
        user2 = User.objects.get(email="user2@example.com")

        # Создаем курсы
        courses_data = [
            {
                "title": "Python для начинающих",
                "description": "Основы программирования на Python",
                "owner": user1,
            },
            {
                "title": "Django Web Framework",
                "description": "Создание веб-приложений на Django",
                "owner": user1,
            },
            {
                "title": "JavaScript и React",
                "description": "Фронтенд разработка на JavaScript и React",
                "owner": user2,
            },
        ]

        courses = []
        for course_data in courses_data:
            course, created = Course.objects.get_or_create(
                title=course_data["title"], defaults=course_data
            )
            if created:
                courses.append(course)
                self.stdout.write(f'✅ Курс "{course.title}" создан')
            else:
                courses.append(course)
                self.stdout.write(f'ℹ️ Курс "{course.title}" уже существует')

        # Создаем уроки
        lessons_data = [
            {
                "title": "Введение в Python",
                "description": "Первое знакомство с языком Python",
                "video_link": "https://youtube.com/example/python-intro",
                "course": courses[0],
                "owner": user1,
            },
            {
                "title": "Основы Django",
                "description": "Создание первого Django приложения",
                "video_link": "https://youtube.com/example/django-basics",
                "course": courses[1],
                "owner": user1,
            },
            {
                "title": "React Components",
                "description": "Работа с компонентами в React",
                "video_link": "https://youtube.com/example/react-components",
                "course": courses[2],
                "owner": user2,
            },
        ]

        for lesson_data in lessons_data:
            lesson, created = Lesson.objects.get_or_create(
                title=lesson_data["title"],
                course=lesson_data["course"],
                defaults=lesson_data,
            )
            if created:
                self.stdout.write(f'✅ Урок "{lesson.title}" создан')
            else:
                self.stdout.write(f'ℹ️ Урок "{lesson.title}" уже существует')

    def create_payments(self):
        """Создает тестовые платежи."""
        user1 = User.objects.get(email="user1@example.com")
        user2 = User.objects.get(email="user2@example.com")
        user3 = User.objects.get(email="moderator@example.com")

        course1 = Course.objects.get(title="Python для начинающих")
        course2 = Course.objects.get(title="Django Web Framework")
        lesson1 = Lesson.objects.get(title="Введение в Python")
        lesson3 = Lesson.objects.get(title="React Components")

        payments_data = [
            {
                "user": user1,
                "paid_course": course1,
                "paid_lesson": None,
                "amount": 15000.00,
                "payment_method": "transfer",
            },
            {
                "user": user1,
                "paid_course": None,
                "paid_lesson": lesson1,
                "amount": 2000.00,
                "payment_method": "cash",
            },
            {
                "user": user2,
                "paid_course": course2,
                "paid_lesson": None,
                "amount": 12000.00,
                "payment_method": "transfer",
            },
            {
                "user": user3,
                "paid_course": None,
                "paid_lesson": lesson3,
                "amount": 1500.00,
                "payment_method": "cash",
            },
        ]

        for payment_data in payments_data:
            # Проверяем, существует ли уже такой платеж
            if Payment.objects.filter(
                user=payment_data["user"],
                paid_course=payment_data["paid_course"],
                paid_lesson=payment_data["paid_lesson"],
            ).exists():
                self.stdout.write(
                    f'ℹ️ Платеж для пользователя {payment_data["user"].email} уже существует'
                )
                continue

            payment = Payment.objects.create(**payment_data)
            self.stdout.write(f"✅ Платеж {payment.id} создан для {payment.user.email}")
