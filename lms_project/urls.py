from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse

def home(request):
    return HttpResponse("""
        <h1>LMS API Server</h1>
        <p>Добро пожаловать! API доступно по следующим адресам:</p>
        <ul>
            <li><a href="/api/courses/">/api/courses/</a> - Курсы</li>
            <li><a href="/api/lessons/">/api/lessons/</a> - Уроки</li>
            <li><a href="/admin/">/admin/</a> - Админка</li>
        </ul>
    """)

urlpatterns = [
    path('', home),
    path('admin/', admin.site.urls),
    path('api/', include('materials.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
