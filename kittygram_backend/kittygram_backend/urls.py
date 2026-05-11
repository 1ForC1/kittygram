from rest_framework import routers
from django.contrib import admin
from django.urls import include, path, re_path
from django.conf import settings
from django.conf.urls.static import static

from cats.views import AchievementViewSet, CatViewSet
from tags.views import TagViewSet, CatTagViewSet, FilteredCatViewSet

# Импорты для Swagger
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions

# Настройка Swagger
schema_view = get_schema_view(
   openapi.Info(
      title="Kittygram API (Теги характера)",
      default_version='v1',
      description="Документация расширения «Теги характера» для Kittygram",
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)

router = routers.DefaultRouter()
router.register(r'cats', CatViewSet)                
router.register(r'achievements', AchievementViewSet)
router.register(r'tags', TagViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/', include('djoser.urls')),
    path('api/', include('djoser.urls.authtoken')),

    # Кастомные эндпоинты
    path('api/cats/<int:pk>/assign-tag/', CatTagViewSet.as_view({'post': 'assign_tag'}), name='assign-tag'),
    path('api/cats/<int:pk>/similar/', CatTagViewSet.as_view({'get': 'similar_cats'}), name='similar-cats'),
    path('api/cats_with_tags/', FilteredCatViewSet.as_view({'get': 'list'}), name='cats-filter'),

    # Swagger документация
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)