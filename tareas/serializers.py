from datetime import date

from django.contrib.auth.models import User
from rest_framework import serializers

from .models import Proyecto, Tarea


class UserSerializer(serializers.HyperlinkedModelSerializer):
    """Solo campos públicos: nunca se exponen password, is_staff ni is_superuser."""

    class Meta:
        model = User
        fields = ('id', 'url', 'username', 'first_name', 'last_name')


class TareaSerializer(serializers.HyperlinkedModelSerializer):
    # ReadOnlyField: lee un atributo del objeto relacionado sin permitir escritura
    proyecto_nombre = serializers.ReadOnlyField(source='proyecto.nombre')
    # SerializerMethodField: valor calculado en get_<campo>()
    dias_restantes = serializers.SerializerMethodField()
    esta_vencida = serializers.SerializerMethodField()

    class Meta:
        model = Tarea
        fields = (
            'id', 'url', 'proyecto', 'proyecto_nombre', 'titulo', 'descripcion',
            'status', 'prioridad', 'fecha_limite', 'dias_restantes', 'esta_vencida',
            'created', 'updated',
        )
        read_only_fields = ('created', 'updated')

    def get_dias_restantes(self, obj) -> int | None:
        if obj.fecha_limite is None:
            return None
        return (obj.fecha_limite - date.today()).days

    def get_esta_vencida(self, obj) -> bool:
        return bool(obj.fecha_limite and obj.fecha_limite < date.today()
                    and obj.status != Tarea.Estado.COMPLETADO)

    # Validación a nivel de campo
    def validate_prioridad(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError('La prioridad debe estar entre 1 (alta) y 5 (baja).')
        return value

    # Validación a nivel de objeto (varios campos a la vez)
    def validate(self, attrs):
        # Evita que un usuario autenticado agregue tareas a proyectos ajenos.
        proyecto = attrs.get('proyecto', getattr(self.instance, 'proyecto', None))
        request = self.context.get('request')
        if proyecto and request and request.user.is_authenticated:
            if proyecto.responsable_id != request.user.id and not request.user.is_staff:
                raise serializers.ValidationError({
                    'proyecto': 'Solo el responsable del proyecto puede crear o modificar sus tareas.'
                })
        fecha = attrs.get('fecha_limite', getattr(self.instance, 'fecha_limite', None))
        status = attrs.get('status', getattr(self.instance, 'status', Tarea.Estado.PENDIENTE))
        if fecha and fecha < date.today() and status != Tarea.Estado.COMPLETADO:
            raise serializers.ValidationError(
                {'fecha_limite': 'Una tarea no completada no puede tener fecha límite en el pasado.'}
            )
        return attrs


class TareaResumenSerializer(serializers.HyperlinkedModelSerializer):
    """Representación anidada y compacta de una tarea dentro de un proyecto."""

    class Meta:
        model = Tarea
        fields = ('id', 'url', 'titulo', 'status')


class ProyectoSerializer(serializers.HyperlinkedModelSerializer):
    responsable = serializers.ReadOnlyField(source='responsable.username')
    total_tareas = serializers.SerializerMethodField()
    tareas = TareaResumenSerializer(many=True, read_only=True)
    # HATEOAS: enlaces de navegación hacia recursos relacionados
    links = serializers.SerializerMethodField()

    class Meta:
        model = Proyecto
        fields = ('id', 'url', 'nombre', 'descripcion', 'responsable',
                  'total_tareas', 'tareas', 'links', 'created')

    def get_total_tareas(self, obj) -> int:
        return obj.tareas.count()

    def get_links(self, obj) -> dict[str, str]:
        request = self.context.get('request')
        base = request.build_absolute_uri('/api/') if request else '/api/'
        return {
            'self': f'{base}proyectos/{obj.pk}/',
            'tareas': f'{base}tareas/?proyecto={obj.pk}',
            'resumen': f'{base}proyectos/{obj.pk}/resumen/',
        }

    def validate_nombre(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError('El nombre debe tener al menos 3 caracteres.')
        return value.strip()
