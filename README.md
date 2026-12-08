# Catálogo de documentos – Proyecto DevOps (Tarea Unidad 2, Set A)

Solución web local para una unidad administrativa que consulta documentos desde carpetas
compartidas y correos con versiones distintas. Muestra un **catálogo simulado de documentos**
(con categoría, versión y estado) y permite **comprobar el estado del servicio**.

| Servicio | Tecnología | Función | Exposición |
|----------|------------|---------|------------|
| `frontend` | Nginx (alpine) | Interfaz web y proxy hacia la API | `http://localhost:8080` (8080:80) |
| `api` | Python Flask + gunicorn | Endpoints `/health`, `/api/documentos`, `/api/categorias` | Solo interno (puerto 5000) |

Flujo: **Navegador → frontend (Nginx) → api (Flask)**, usando el nombre de servicio `api`
dentro de la red `app-net` de Docker Compose.

## Estructura

```
s6-proyecto-devops/
├── frontend/ (src/, Dockerfile)
├── api/ (src/, tests/, Dockerfile, requirements*.txt)
├── config/nginx.conf
├── .github/workflows/ci-pipeline.yml
├── compose.yaml
├── .env.example
├── .gitignore
├── README.md
└── evidencias/
```

## Requisitos

- Docker Desktop con Docker Compose v2 (`docker --version`, `docker compose version`)
- Git (`git --version`)
- Un navegador web
- (Opcional) Python 3.12 para ejecutar las pruebas fuera de Docker

## Instalación y configuración

```bash
git clone https://github.com/rist1694/s6-proyecto-devops.git
cd s6-proyecto-devops

# Crear el archivo de variables de entorno local (NO se versiona)
cp .env.example .env          # en PowerShell: Copy-Item .env.example .env
```

Ajuste los valores de `.env` si lo necesita (por ejemplo `FRONTEND_PORT`).

## Ejecución

```bash
docker compose config --quiet          # valida compose.yaml
docker compose up -d --build           # construye y levanta los servicios
docker compose ps                      # estado y healthchecks (deben figurar "healthy")
```

Abra **http://localhost:8080** en el navegador: debe verse el catálogo y el indicador
«API operativa».

## Verificación

```bash
curl http://localhost:8080/health                       # estado de la API (vía Nginx)
curl http://localhost:8080/api/documentos               # catálogo completo
curl "http://localhost:8080/api/documentos?categoria=ti"

# Comunicación interna por nombre de servicio (no localhost):
docker compose exec frontend wget -qO- http://api:5000/health

# La API NO debe responder desde el anfitrión (puerto no publicado):
curl http://localhost:5000/health                       # debe fallar
```

Logs y detención ordenada:

```bash
docker compose logs --tail=20 api
docker compose logs --tail=20 frontend
docker compose down                    # detiene y elimina contenedores y red
```

## Pruebas

```bash
pip install -r api/requirements-dev.txt
python -m pytest api/tests -v
```

En GitHub Actions (`.github/workflows/ci-pipeline.yml`) se ejecutan, en cada push o
pull request hacia `main`: **build → test → validación de compose → deploy simulado**.

## Seguridad: evitar publicar credenciales

- El repositorio incluye solo `.env.example` con **valores ficticios**.
- `.gitignore` excluye `.env` y cualquier `*.env` (salvo `.env.example`).
- Los valores sensibles se leen desde variables de entorno (`env_file` y `environment`).
- La API no se publica en el anfitrión y el contenedor corre con usuario sin privilegios.
- Antes de cada commit: `git status` y comprobar que `.env` no aparece.

## Solución de problemas

| Síntoma | Causa probable | Solución |
|---------|----------------|----------|
| `env file ... .env not found` | No se creó `.env` | `cp .env.example .env` |
| Puerto 8080 ocupado | Otro proceso lo usa | Cambiar `FRONTEND_PORT` en `.env` |
| Frontend queda en `starting` | API aún no sana | Esperar y revisar `docker compose logs api` |
