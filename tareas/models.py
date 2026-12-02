from django.conf import settings
from django.db import models


class Proyecto(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    descripcion = models.TextField(blank=True)
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='proyectos'
    )
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return self.nombre


class Tarea(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = 'pendiente', 'Pendiente'
        ACTIVO = 'activo', 'Activo'
        COMPLETADO = 'completado', 'Completado'

    proyecto = models.ForeignKey(Proyecto, on_delete=models.CASCADE, related_name='tareas')
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=Estado.choices, default=Estado.PENDIENTE)
    prioridad = models.PositiveSmallIntegerField(default=3)  # 1 (alta) - 5 (baja)
    fecha_limite = models.DateField(null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created']
        # Índices en los campos que se filtran/ordenan con más frecuencia
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['created']),
        ]

    def __str__(self):
        return f'{self.titulo} ({self.status})'
