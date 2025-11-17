from rest_framework import permissions


class IsModerator(permissions.BasePermission):
    """
    Проверяет, является ли пользователь модератором.

    Модератор - пользователь, состоящий в группе 'moderators'.
    """

    def has_permission(self, request, view):
        """
        Проверяет права доступа для запроса.

        Args:
            request (Request): Объект запроса
            view (View): Объект представления

        Returns:
            bool: True если пользователь модератор, иначе False
        """
        return request.user.groups.filter(name="moderators").exists()


class IsOwner(permissions.BasePermission):
    """
    Проверяет, является ли пользователь владельцем объекта.

    Объект должен иметь атрибут 'owner' или 'user', ссылающийся на пользователя.
    """

    def has_object_permission(self, request, view, obj):
        """
        Проверяет права доступа для конкретного объекта.

        Args:
            request (Request): Объект запроса
            view (View): Объект представления
            obj: Объект для проверки

        Returns:
            bool: True если пользователь владелец объекта, иначе False
        """
        # Проверяем разные возможные названия поля владельца
        if hasattr(obj, "owner"):
            return obj.owner == request.user
        elif hasattr(obj, "user"):
            return obj.user == request.user
        return False
