from rest_framework import permissions


class IsResponsableOrReadOnly(permissions.BasePermission):
    """Lectura para cualquiera; escritura solo para el responsable del proyecto."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        proyecto = getattr(obj, 'proyecto', obj)
        return proyecto.responsable == request.user or request.user.is_staff
