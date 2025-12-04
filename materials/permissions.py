from rest_framework import permissions


class IsModerator(permissions.BasePermission):
    """
    Проверяет, является ли пользователь модератором.
    """

    def has_permission(self, request, view):
        return request.user.groups.filter(name="moderators").exists()


class IsOwner(permissions.BasePermission):
    """
    Проверяет, является ли пользователь владельцем объекта.
    """

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


class CoursePermissions(permissions.BasePermission):
    """
    Комплексные права доступа для курсов.
    """

    def has_permission(self, request, view):
        """
        Проверяет права доступа для запроса.
        """
        if request.method == "POST":
            # Создавать курсы могут только авторизованные пользователи, но не модераторы
            return (
                request.user.is_authenticated
                and not request.user.groups.filter(name="moderators").exists()
            )
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        """
        Проверяет права доступа для конкретного объекта курса.
        """
        if request.method == "GET":
            # Просмотр доступен всем авторизованным пользователям
            return True

        if request.method in ["PUT", "PATCH"]:
            # Редактировать могут модераторы или владельцы
            return (
                request.user.groups.filter(name="moderators").exists()
                or obj.owner == request.user
            )

        if request.method == "DELETE":
            # Удалять могут только владельцы (не модераторы)
            return obj.owner == request.user

        return False


class LessonPermissions(permissions.BasePermission):
    """
    Комплексные права доступа для уроков.
    """

    def has_permission(self, request, view):
        """
        Проверяет права доступа для запроса.
        """
        if request.method == "POST":
            # Создавать уроки могут только авторизованные пользователи, но не модераторы
            return (
                request.user.is_authenticated
                and not request.user.groups.filter(name="moderators").exists()
            )
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        """
        Проверяет права доступа для конкретного объекта урока.
        """
        if request.method == "GET":
            # Просмотр доступен всем авторизованным пользователям
            return True

        if request.method in ["PUT", "PATCH"]:
            # Редактировать могут модераторы или владельцы
            return (
                request.user.groups.filter(name="moderators").exists()
                or obj.owner == request.user
            )

        if request.method == "DELETE":
            # Удалять могут только владельцы (не модераторы)
            return obj.owner == request.user

        return False
