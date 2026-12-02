from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Proyecto, Tarea


class TareaAPITests(APITestCase):
    def setUp(self):
        cache.clear()  # reinicia contadores de throttling entre pruebas
        self.user = User.objects.create_user('tester', password='tester12345')
        self.proyecto = Proyecto.objects.create(nombre='Proyecto Test', responsable=self.user)
        for i in range(7):
            Tarea.objects.create(proyecto=self.proyecto, titulo=f'Tarea {i}',
                                 status='activo' if i % 2 else 'pendiente', prioridad=(i % 5) + 1)

    def test_listado_paginado(self):
        r = self.client.get('/api/tareas/')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.data['count'], 7)
        self.assertEqual(len(r.data['results']), 5)
        self.assertIsNotNone(r.data['next'])

    def test_filtro_por_status(self):
        r = self.client.get('/api/tareas/?status=activo')
        self.assertTrue(all(t['status'] == 'activo' for t in r.data['results']))

    def test_anonimo_no_puede_crear(self):
        r = self.client.post('/api/tareas/', {'titulo': 'x'})
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_validacion_fecha_pasada(self):
        self.client.force_authenticate(self.user)
        r = self.client.post('/api/tareas/', {
            'proyecto': f'http://testserver/api/proyectos/{self.proyecto.pk}/',
            'titulo': 'Vencida', 'prioridad': 2,
            'fecha_limite': (date.today() - timedelta(days=1)).isoformat(),
        })
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('fecha_limite', r.data)

    def test_action_completar(self):
        self.client.force_authenticate(self.user)
        tarea = Tarea.objects.first()
        r = self.client.post(f'/api/tareas/{tarea.pk}/completar/')
        self.assertEqual(r.data['status'], 'completado')

    def test_hateoas_links(self):
        r = self.client.get(f'/api/proyectos/{self.proyecto.pk}/')
        self.assertIn('resumen', r.data['links'])
        self.assertTrue(r.data['url'].startswith('http://testserver/'))
