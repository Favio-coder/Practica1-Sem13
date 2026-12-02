# API RESTful de proyectos y tareas

Aplicación académica desarrollada con Django 5.2 y Django REST Framework. Permite administrar proyectos y tareas mediante una API REST con autenticación, permisos por responsable, filtros, paginación, CORS/CSRF, throttling y documentación OpenAPI.

## Requisitos

- Python 3.10 o superior.
- Windows PowerShell (los comandos de esta guía están escritos para Windows).

## Instalación y ejecución

Desde la carpeta raíz del proyecto:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py poblar_datos
python manage.py runserver
```

Si PowerShell bloquea la activación del entorno, permite scripts solo en la ventana actual y vuelve a activarlo:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

El servidor queda en `http://127.0.0.1:8000/`. Para detenerlo, presiona `Ctrl+C`.

### Cliente de prueba CORS

Con Django ejecutándose, abre otra ventana de PowerShell:

```powershell
cd cliente_cors
python -m http.server 5500 --bind 127.0.0.1
```

Visita `http://127.0.0.1:5500/`. El origen `127.0.0.1:5500` está permitido en la configuración CORS/CSRF.

## Accesos de desarrollo

- Admin: `http://127.0.0.1:8000/admin/`
- API navegable: `http://127.0.0.1:8000/api/`
- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`
- Esquema OpenAPI: `http://127.0.0.1:8000/api/schema/`

El comando `poblar_datos` crea las cuentas locales `admin / admin12345` y `docente / docente12345`, además de proyectos, tareas y tokens de prueba. Son credenciales públicas de demostración: no las uses en una instancia accesible desde Internet.

## Endpoints principales

| Método | Ruta | Función |
|---|---|---|
| GET | `/api/` | Índice navegable de recursos |
| GET, POST | `/api/proyectos/` | Listar proyectos o crear uno |
| GET, PUT, PATCH, DELETE | `/api/proyectos/{id}/` | Consultar o administrar un proyecto |
| GET | `/api/proyectos/{id}/resumen/` | Conteo de tareas por estado |
| GET, POST | `/api/tareas/` | Listar tareas o crear una |
| GET, PUT, PATCH, DELETE | `/api/tareas/{id}/` | Consultar o administrar una tarea |
| GET | `/api/tareas/pendientes/?limit=3&offset=0` | Listar tareas no completadas con límite/desplazamiento |
| POST | `/api/tareas/{id}/completar/` | Marcar tarea como completada |
| POST | `/api/auth/token/` | Obtener token con `username` y `password` |
| GET | `/api/csrf/` | Obtener cookie y token CSRF para cliente con sesión |

Ejemplos de filtros: `/api/tareas/?status=activo&ordering=-created`, `/api/tareas/?search=api` y `/api/tareas/?prioridad__lte=2`.

## Autenticación y permisos

Las lecturas de proyectos y tareas son públicas. Para crear, editar o eliminar, autentícate con un token (header `Authorization: Token <token>`) o sesión. Solo el responsable del proyecto —o un usuario staff— puede modificar el proyecto y sus tareas. Las tareas nuevas también validan que el usuario tenga permiso sobre el proyecto seleccionado.

El endpoint de usuarios requiere autenticación y solo serializa campos públicos. Las operaciones con autenticación de sesión desde una SPA deben enviar `X-CSRFToken` y credenciales; el cliente CORS incluido sirve para probar este flujo.

## Configuración

La configuración local usa SQLite (`db.sqlite3`). Variables opcionales:

| Variable | Uso | Valor local predeterminado |
|---|---|---|
| `DJANGO_SECRET_KEY` | Clave secreta de Django | Clave fija solo para desarrollo local |
| `DJANGO_DEBUG` | Activa mensajes de depuración (`True`/`False`) | `True` |
| `DJANGO_ALLOWED_HOSTS` | Hosts separados por comas | `localhost,127.0.0.1,[::1]` |

Antes de desplegar, configura una clave secreta privada, `DJANGO_DEBUG=False`, hosts explícitos y credenciales seguras. No expongas las cuentas de demostración.

## Verificaciones

```powershell
python manage.py check
python manage.py showmigrations
python manage.py test tareas
```

## Capturas de la práctica

Las evidencias siguientes están guardadas en `Capturas/` y muestran la configuración, endpoints, documentación, autenticación, CORS/CSRF y throttling.
### 01_entorno_virtual_venv

![ 01_entorno_virtual_venv ](Capturas/01_entorno_virtual_venv.png)

### 02_estructura_proyecto

![ 02_estructura_proyecto ](Capturas/02_estructura_proyecto.png)

### 03_settings_installed_apps_middleware

![ 03_settings_installed_apps_middleware ](Capturas/03_settings_installed_apps_middleware.png)

### 04_settings_rest_framework_cors_spectacular

![ 04_settings_rest_framework_cors_spectacular ](Capturas/04_settings_rest_framework_cors_spectacular.png)

### 05_check_migraciones_datos

![ 05_check_migraciones_datos ](Capturas/05_check_migraciones_datos.png)

### 06_serializers

![ 06_serializers ](Capturas/06_serializers.png)

### 07_views_viewsets

![ 07_views_viewsets ](Capturas/07_views_viewsets.png)

### 08_urls_router_y_filtros

![ 08_urls_router_y_filtros ](Capturas/08_urls_router_y_filtros.png)

### 09_api_root_browsable

![ 09_api_root_browsable ](Capturas/09_api_root_browsable.png)

### 10_proyecto_detalle_hateoas

![ 10_proyecto_detalle_hateoas ](Capturas/10_proyecto_detalle_hateoas.png)

### 11_filtrado_status_ordering

![ 11_filtrado_status_ordering ](Capturas/11_filtrado_status_ordering.png)

### 12_paginacion_page2

![ 12_paginacion_page2 ](Capturas/12_paginacion_page2.png)

### 13_action_pendientes_limitoffset

![ 13_action_pendientes_limitoffset ](Capturas/13_action_pendientes_limitoffset.png)

### 14_swagger_api_docs

![ 14_swagger_api_docs ](Capturas/14_swagger_api_docs.png)

### 15_redoc

![ 15_redoc ](Capturas/15_redoc.png)

### 16_autenticacion_token

![ 16_autenticacion_token ](Capturas/16_autenticacion_token.png)

### 17_post_validacion_y_action

![ 17_post_validacion_y_action ](Capturas/17_post_validacion_y_action.png)

### 18_cors_preflight_options

![ 18_cors_preflight_options ](Capturas/18_cors_preflight_options.png)

### 19_cors_cliente_spa_permitido

![ 19_cors_cliente_spa_permitido ](Capturas/19_cors_cliente_spa_permitido.png)

### 20_cors_origen_bloqueado

![ 20_cors_origen_bloqueado ](Capturas/20_cors_origen_bloqueado.png)

### 21_csrf_token_spa

![ 21_csrf_token_spa ](Capturas/21_csrf_token_spa.png)

### 22_csrf_vista_comentario_IA

![ 22_csrf_vista_comentario_IA ](Capturas/22_csrf_vista_comentario_IA.png)

### 23_openapi_schema_y_tests

![ 23_openapi_schema_y_tests ](Capturas/23_openapi_schema_y_tests.png)

### 24_throttling_429

![ 24_throttling_429 ](Capturas/24_throttling_429.png)

