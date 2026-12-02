import django_filters

from .models import Tarea


class TareaFilter(django_filters.FilterSet):
    """Filtros por query params: ?status=activo&prioridad__lte=2&fecha_limite__gte=2026-12-01"""

    titulo = django_filters.CharFilter(lookup_expr='icontains')

    class Meta:
        model = Tarea
        fields = {
            'status': ['exact'],
            'proyecto': ['exact'],
            'prioridad': ['exact', 'lte', 'gte'],
            'fecha_limite': ['gte', 'lte'],
        }
