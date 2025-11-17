from rest_framework import permissions
from users.permissions import IsModerator, IsOwner


class IsCourseOwner(permissions.BasePermission):
    """
    Проверяет, является ли пользователь владельцем курса.
    """

    def has_object_permission(self, request, view, obj):
        """
        Проверяет права доступа для конкретного объекта курса.

        Args:
            request (Request): Объект запроса
            view (View): Объект представления
            obj: Объект курса для проверки

        Returns:
            bool: True если пользователь владелец курса, иначе False
        """
        return obj.owner == request.user


class IsLessonOwner(permissions.BasePermission):
    """
    Проверяет, является ли пользователь владельцем урока.
    """

    def has_object_permission(self, request, view, obj):
        """
        Проверяет права доступа для конкретного объекта урока.

        Args:
            request (Request): Объект запроса
            view (View): Объект представления
            obj: Объект урока для проверки

        Returns:
            bool: True если пользователь владелец урока, иначе False
        """
        return obj.owner == request.user


class CoursePermissions(permissions.BasePermission):
    """
    Комплексные права доступа для курсов.

    - Модераторы: могут просматривать и редактировать любые курсы, но не могут создавать и удалять
    - Владельцы: могут выполнять любые действия со своими курсами
    - Обычные пользователи: могут только просматривать
    """

    def has_permission(self, request, view):
        """
        Проверяет права доступа для запроса.

        Args:
            request (Request): Объект запроса
            view (View): Объект представления

        Returns:
            bool: True если доступ разрешен, иначе False
        """
        if view.action == "create":
            # Создавать курсы могут только авторизованные пользователи, но не модераторы
            return (
                request.user.is_authenticated
                and not request.user.groups.filter(name="moderators").exists()
            )
        return True

    def has_object_permission(self, request, view, obj):
        """
        Проверяет права доступа для конкретного объекта курса.

        Args:
            request (Request): Объект запроса
            view (View): Объект представления
            obj: Объект курса для проверки

        Returns:
            bool: True если доступ разрешен, иначе False
        """
        if view.action in ["retrieve", "list"]:
            # Просмотр доступен всем авторизованным пользователям
            return request.user.is_authenticated

        if view.action in ["update", "partial_update"]:
            # Редактировать могут модераторы или владельцы
            return (
                request.user.groups.filter(name="moderators").exists()
                or obj.owner == request.user
            )

        if view.action == "destroy":
            # Удалять могут только владельцы (не модераторы)
            return obj.owner == request.user

        return False


class LessonPermissions(permissions.BasePermission):
    """
    Комплексные права доступа для уроков.

    - Модераторы: могут просматривать и редактировать любые уроки, но не могут создавать и удалять
    - Владельцы: могут выполнять любые действия со своими уроками
    - Обычные пользователи: могут только просматривать
    """

    def has_permission(self, request, view):
        """
        Проверяет права доступа для запроса.

        Args:
            request (Request): Объект запроса
            view (View): Объект представления

        Returns:
            bool: True если доступ разрешен, иначе False
        """
        if view.action == "create":
            # Создавать уроки могут только авторизованные пользователи, но не модераторы
            return (
                request.user.is_authenticated
                and not request.user.groups.filter(name="moderators").exists()
            )
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        """
        Проверяет права доступа для конкретного объекта урока.

        Args:
            request (Request): Объект запроса
            view (View): Объект представления
            obj: Объект урока для проверки

        Returns:
            bool: True если доступ разрешен, иначе False
        """
        if view.action in ["retrieve", "list"]:
            # Просмотр доступен всем авторизованным пользователям
            return True

        if view.action in ["update", "partial_update"]:
            # Редактировать могут модераторы или владельцы
            return (
                request.user.groups.filter(name="moderators").exists()
                or obj.owner == request.user
            )

        if view.action == "destroy":
            # Удалять могут только владельцы (не модераторы)
            return obj.owner == request.user

        return False
