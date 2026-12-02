"""python manage.py poblar_datos -> crea usuarios, proyectos y tareas de prueba."""
from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from rest_framework.authtoken.models import Token

from tareas.models import Proyecto, Tarea

# Credenciales SOLO para el entorno local de desarrollo
USUARIOS = [
    ('admin', 'admin12345', True),
    ('docente', 'docente12345', False),
]

PROYECTOS = {
    'Portal Académico': ['Diseñar modelo de datos', 'Crear endpoints de notas', 'Integrar login SSO',
                         'Pruebas de carga', 'Documentar API'],
    'App Biblioteca': ['Catálogo de libros', 'Módulo de préstamos', 'Notificaciones por correo',
                       'Reporte de multas'],
    'Microservicios S14': ['Dockerizar API', 'Configurar docker-compose', 'Pipeline CI/CD'],
}
ESTADOS = ['pendiente', 'activo', 'completado']


class Command(BaseCommand):
    help = 'Pobla la base de datos con datos de prueba'

    def handle(self, *args, **options):
        users = {}
        for username, pwd, is_admin in USUARIOS:
            u, _ = User.objects.get_or_create(username=username, defaults={'email': f'{username}@example.com'})
            u.set_password(pwd)
            u.is_staff = u.is_superuser = is_admin
            u.save()
            Token.objects.get_or_create(user=u)
            users[username] = u

        # get_or_create -> el comando es idempotente (se puede ejecutar varias veces)
        i = 0
        for nombre, tareas in PROYECTOS.items():
            p, _ = Proyecto.objects.get_or_create(
                nombre=nombre,
                defaults={'descripcion': f'Proyecto de práctica: {nombre}', 'responsable': users['docente']})
            for titulo in tareas:
                Tarea.objects.get_or_create(
                    proyecto=p, titulo=titulo,
                    defaults={'descripcion': f'Tarea "{titulo}" del proyecto {nombre}',
                              'status': ESTADOS[i % 3], 'prioridad': (i % 5) + 1,
                              'fecha_limite': date.today() + timedelta(days=3 + i * 2)})
                i += 1
        self.stdout.write(self.style.SUCCESS(
            f'OK -> usuarios: {User.objects.count()}, proyectos: {Proyecto.objects.count()}, '
            f'tareas: {Tarea.objects.count()}'))
