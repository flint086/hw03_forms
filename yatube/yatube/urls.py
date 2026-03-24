# yatube/urls.py
# Здесь импорты

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # импорт правил из приложения posts
    path('admin/', admin.site.urls),
    path('auth/', include('users.urls', namespace='users')),
    path('auth/', include('django.contrib.auth.urls')),
    path('', include('posts.urls', namespace='posts')),
    path('about/', include('about.urls', namespace='about')),
]

# Эта переменная говорит Django, какую функцию вызывать при 404
handler404 = 'core.views.page_not_found'
handler500 = 'core.views.server_error'