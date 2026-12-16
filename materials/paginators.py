from rest_framework.pagination import PageNumberPagination


class CoursesPaginator(PageNumberPagination):
    page_size = 1
    page_size_query_param = "page_size"
    max_page_size = 10


class LessonsPaginator(PageNumberPagination):
    page_size = 2
    page_size_query_param = "page_size"
    max_page_size = 20
