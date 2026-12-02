from django.contrib import admin

from .models import Proyecto, Tarea


@admin.register(Proyecto)
class ProyectoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'responsable', 'created')


@admin.register(Tarea)
class TareaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'proyecto', 'status', 'prioridad', 'fecha_limite')
    list_filter = ('status', 'proyecto')
