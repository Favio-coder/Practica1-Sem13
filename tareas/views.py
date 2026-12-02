from django.contrib.auth.models import User
from django.db.models import Count
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.response import Response

from .filters import TareaFilter
from .models import Proyecto, Tarea
from .permissions import IsResponsableOrReadOnly
from .serializers import ProyectoSerializer, TareaSerializer, UserSerializer


class ProyectoViewSet(viewsets.ModelViewSet):
    """CRUD de proyectos. GET→list/retrieve, POST→create, PUT/PATCH→update, DELETE→destroy."""

    # select_related/prefetch_related evitan el problema N+1 (QuerySet perezoso optimizado)
    queryset = Proyecto.objects.select_related('responsable').prefetch_related('tareas')
    serializer_class = ProyectoSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsResponsableOrReadOnly]
    search_fields = ['nombre', 'descripcion']
    ordering_fields = ['nombre', 'created']

    def perform_create(self, serializer):
        serializer.save(responsable=self.request.user)

    @action(detail=True, methods=['get'])
    def resumen(self, request, pk=None):
        """Endpoint custom: /api/proyectos/{id}/resumen/ → conteo de tareas por estado."""
        proyecto = self.get_object()
        conteo = proyecto.tareas.values('status').annotate(total=Count('id')).order_by('status')
        return Response({
            'proyecto': proyecto.nombre,
            'por_estado': {fila['status']: fila['total'] for fila in conteo},
        })


class TareaViewSet(viewsets.ModelViewSet):
    queryset = Tarea.objects.select_related('proyecto')
    serializer_class = TareaSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsResponsableOrReadOnly]
    # Los filter_backends vienen de settings (DEFAULT_FILTER_BACKENDS)
    filterset_class = TareaFilter
    search_fields = ['titulo', 'descripcion', 'proyecto__nombre']
    ordering_fields = ['created', 'prioridad', 'fecha_limite', 'titulo']

    @action(detail=False, methods=['get'], pagination_class=LimitOffsetPagination)
    def pendientes(self, request):
        """/api/tareas/pendientes/?limit=3&offset=0 → usa LimitOffsetPagination."""
        qs = self.filter_queryset(self.get_queryset()).exclude(status=Tarea.Estado.COMPLETADO)
        page = self.paginate_queryset(qs)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    @action(detail=True, methods=['post'])
    def completar(self, request, pk=None):
        """POST /api/tareas/{id}/completar/ → marca la tarea como completada."""
        tarea = self.get_object()
        tarea.status = Tarea.Estado.COMPLETADO
        tarea.save(update_fields=['status', 'updated'])
        return Response(self.get_serializer(tarea).data, status=status.HTTP_200_OK)


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all().order_by('id')
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ['username']


# Se usa @api_view (y no un ViewSet) porque no es un recurso REST, sino un
# endpoint utilitario para que una SPA obtenga la cookie/token CSRF.
@extend_schema(responses={200: dict})
@api_view(['GET'])
@permission_classes([permissions.AllowAny])
@ensure_csrf_cookie
def csrf_token(request):
    # IA: [SPA en localhost:3000 recibía 403 "CSRF token missing" al hacer POST con sesión]
    # → Solución manual: exponer este endpoint con ensure_csrf_cookie, leer la cookie
    #   'csrftoken' en el cliente y enviarla en el header X-CSRFToken junto con
    #   credentials: 'include' (CORS_ALLOW_CREDENTIALS=True + origen en CSRF_TRUSTED_ORIGINS).
    return Response({'csrfToken': get_token(request)})
