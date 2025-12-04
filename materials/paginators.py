"""
Пагинаторы для приложения materials.
"""

from rest_framework.pagination import PageNumberPagination


class LessonPaginator(PageNumberPagination):
    """
    Пагинатор для уроков.

    Attributes:
        page_size (int): Количество элементов на странице по умолчанию
        page_size_query_param (str): Параметр запроса для размера страницы
        max_page_size (int): Максимальное количество элементов на странице
    """

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50


class CoursePaginator(PageNumberPagination):
    """
    Пагинатор для курсов.

    Attributes:
        page_size (int): Количество элементов на странице по умолчанию
        page_size_query_param (str): Параметр запроса для размера страницы
        max_page_size (int): Максимальное количество элементов на странице
    """

    page_size = 5
    page_size_query_param = "page_size"
    max_page_size = 20
