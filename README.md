# Semana 13 – API RESTful con Django REST Framework

API de gestión de **Proyectos** y **Tareas** que aplica: serialización avanzada, HATEOAS,
ViewSets + Router, filtrado, paginación, throttling, CORS/CSRF y documentación OpenAPI.

## Instalación

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py poblar_datos      # usuarios, proyectos y tareas de prueba
python manage.py runserver
```

Usuarios de prueba (solo entorno local): `admin / admin12345` (superusuario) y `docente / docente12345`.

## Endpoints principales

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/` | Raíz navegable generada por `DefaultRouter` |
| GET/POST | `/api/proyectos/` | Listar / crear proyectos |
| GET/PUT/PATCH/DELETE | `/api/proyectos/{id}/` | Detalle con tareas anidadas y `links` (HATEOAS) |
| GET | `/api/proyectos/{id}/resumen/` | `@action` – conteo de tareas por estado |
| GET/POST | `/api/tareas/` | Listar / crear tareas |
| GET | `/api/tareas/?status=activo&page=2&ordering=-created` | Filtrado + paginación + ordenamiento |
| GET | `/api/tareas/?search=api&prioridad__lte=2` | Búsqueda y filtros por rango |
| GET | `/api/tareas/pendientes/?limit=3&offset=0` | `@action` con `LimitOffsetPagination` |
| POST | `/api/tareas/{id}/completar/` | `@action` – marca la tarea como completada |
| GET | `/api/usuarios/` | Usuarios (solo campos públicos) |
| POST | `/api/auth/token/` | Obtener token (`username`, `password`) |
| GET | `/api/csrf/` | Cookie/token CSRF para SPA con sesión |
| GET | `/api/docs/` · `/api/redoc/` · `/api/schema/` | Swagger UI, ReDoc y esquema OpenAPI 3 |

## Configuración destacada (`config/settings.py`)

- `REST_FRAMEWORK`: autenticación Token + Session, `IsAuthenticatedOrReadOnly`, `PageNumberPagination`
  (`PAGE_SIZE=5`), `DjangoFilterBackend` + `SearchFilter` + `OrderingFilter`,
  `AnonRateThrottle` (20/min) y `UserRateThrottle` (100/min).
- `CORS_ALLOWED_ORIGINS` explícitos (`localhost:3000`, `127.0.0.1:5500`), sin `CORS_ALLOW_ALL_ORIGINS`.
- `SPECTACULAR_SETTINGS` para la documentación.

## Pruebas

```powershell
python manage.py test tareas
```

La carpeta `cliente_cors/` contiene una página SPA mínima para probar CORS desde
`http://127.0.0.1:5500` (`python -m http.server 5500 --bind 127.0.0.1` dentro de esa carpeta).

Las evidencias (capturas de cada fase) están en `Capturas/`.
