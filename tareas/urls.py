from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

# DefaultRouter genera automáticamente las rutas list/detail + la vista raíz navegable
router = DefaultRouter()
router.register(r'proyectos', views.ProyectoViewSet, basename='proyecto')
router.register(r'tareas', views.TareaViewSet, basename='tarea')
router.register(r'usuarios', views.UserViewSet, basename='user')

urlpatterns = [
    path('csrf/', views.csrf_token, name='csrf-token'),
    path('', include(router.urls)),
]
