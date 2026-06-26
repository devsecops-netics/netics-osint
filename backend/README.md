# NETICS OSINT Monitor — Backend

API REST construida con FastAPI. Recolecta menciones de X (Twitter) vía Tweepy, las almacena en MongoDB y las analiza con Claude (Anthropic) usando Celery como cola de tareas.

## Stack

| Tecnología | Versión | Rol |
|---|---|---|
| Python | 3.11 | Runtime |
| FastAPI | 0.111 | Framework HTTP async |
| Motor | 3.6 | Driver MongoDB async |
| MongoDB | 7.0 | Base de datos principal |
| Celery | 5.4 | Cola y scheduler de tareas |
| Redis | 7.2 | Broker y backend de Celery |
| Anthropic SDK | 0.28 | Análisis IA con Claude |
| Tweepy | 4.14 | Cliente X API v2 |

## Estructura

```
backend/
├── app/
│   ├── api/v1/
│   │   └── endpoints/
│   │       ├── mentions.py      # GET·POST /mentions, /mentions/query
│   │       ├── keywords.py      # CRUD /keywords
│   │       └── collector.py     # POST /collector/x/trigger
│   ├── core/
│   │   ├── config.py            # Settings via pydantic-settings + .env
│   │   └── database.py          # Motor client singleton
│   ├── models/
│   │   └── mention.py           # MentionModel · KeywordModel · AlertModel
│   ├── schemas/
│   │   └── mention.py           # DTOs de request/response
│   ├── services/
│   │   ├── ai_service.py        # Claude: analyze_mention() · nl_query() · assess_alert_priority()
│   │   ├── mention_repo.py      # Data access layer MongoDB
│   │   └── x_collector.py       # Tweepy: search_recent() · stream · sync_stream_rules()
│   ├── workers/
│   │   ├── celery_app.py        # Celery app + task process_unanalyzed_mentions
│   │   └── x_task.py            # Task collect_x_mentions (beat cada 15 min)
│   └── main.py                  # FastAPI app + CORS + lifespan
├── docker/
│   ├── mongo-init.js            # Índices y TTL de MongoDB
│   └── nginx.conf               # Reverse proxy (producción)
├── docker-compose.yml           # Stack de producción
├── docker-compose.dev.yml       # Overrides de desarrollo (hot reload, mongo-express)
├── Dockerfile
├── requirements.txt
└── .env.example
```

## Configuración

```bash
cp .env.example .env
```

| Variable | Requerida | Descripción |
|---|---|---|
| `ANTHROPIC_API_KEY` | Sí | API key de Anthropic |
| `X_BEARER_TOKEN` | Para recolección | Bearer token X API v2 |
| `X_API_KEY` / `X_API_SECRET` | Para streaming | Credenciales OAuth X |
| `X_ACCESS_TOKEN` / `X_ACCESS_SECRET` | Para streaming | Access token OAuth X |
| `MONGODB_URL` | Sí | `mongodb://mongo:27017` en Docker |
| `REDIS_URL` | Sí | `redis://redis:6379/0` en Docker |
| `SCRAPE_INTERVAL_MINUTES` | No | Intervalo de recolección (default: 15) |
| `ALERT_CHECK_INTERVAL_MINUTES` | No | Intervalo de alertas (default: 5) |

## Desarrollo local

### Con Docker (recomendado)

```bash
# Solo la infraestructura (Mongo + Redis) + API con hot reload
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build -d mongo redis api

# Stack completo dev (incluye mongo-express en :8081 y flower en :5555)
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build -d
```

El código de `app/` se monta como volumen — los cambios se reflejan sin rebuild.

### Sin Docker

```bash
# Requiere MongoDB y Redis locales (o cambiar URLs en .env)
pip install -r requirements.txt

# API
uvicorn app.main:app --reload --port 8000

# Worker (nueva terminal)
celery -A app.workers.celery_app worker --loglevel=info --concurrency=2

# Beat scheduler (nueva terminal)
celery -A app.workers.celery_app beat --loglevel=info
```

## Endpoints

### Menciones

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/api/v1/mentions` | Lista menciones paginada con filtros |
| `GET` | `/api/v1/mentions/stats` | Métricas de las últimas 24h |
| `GET` | `/api/v1/mentions/{id}` | Detalle de una mención |
| `POST` | `/api/v1/mentions/{id}/analyze` | Fuerza análisis IA de una mención |
| `POST` | `/api/v1/mentions/query` | Consulta en lenguaje natural sobre menciones |

**Parámetros de `GET /mentions`:**

| Param | Tipo | Descripción |
|---|---|---|
| `platform` | `x \| linkedin \| facebook` | Filtrar por plataforma |
| `sentiment` | `positive \| negative \| neutral` | Filtrar por sentimiento |
| `since_hours` | int (1–168) | Ventana temporal en horas (default: 24) |
| `page` | int | Número de página (default: 1) |
| `page_size` | int (1–100) | Tamaño de página (default: 20) |

### Keywords

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/api/v1/keywords` | Lista todas las keywords |
| `POST` | `/api/v1/keywords` | Crea una keyword nueva |
| `DELETE` | `/api/v1/keywords/{id}` | Elimina una keyword |
| `PATCH` | `/api/v1/keywords/{id}/toggle` | Activa o desactiva una keyword |

### Collector

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/v1/collector/x/trigger` | Dispara recolección manual desde X API |
| `GET` | `/api/v1/collector/x/task/{task_id}` | Consulta estado de una tarea Celery |

Swagger UI disponible en `http://localhost:8000/docs`.

## Modelos de datos

### MentionModel

| Campo | Tipo | Descripción |
|---|---|---|
| `external_id` | `str` | ID original de la plataforma (upsert key) |
| `platform` | `x \| linkedin \| facebook` | Plataforma de origen |
| `text` | `str` | Texto de la mención |
| `author_handle` | `str` | Handle del autor (`@usuario`) |
| `author_followers` | `int` | Seguidores del autor (para calcular alcance) |
| `sentiment` | `positive \| negative \| neutral \| null` | Asignado por Claude |
| `intent` | `lead \| risk \| neutral \| complaint \| praise \| null` | Intención detectada por Claude |
| `ai_summary` | `str \| null` | Resumen en español generado por Claude |
| `ai_action` | `str \| null` | Acción recomendada por Claude |
| `processed` | `bool` | `true` cuando Claude ya analizó la mención |

### AlertModel

Las alertas se crean automáticamente cuando Claude detecta:
- `sentiment=negative` con `followers >= 1000` → `priority=high`
- `sentiment=negative` con `intent in (risk, complaint)` → `priority=high`
- `sentiment=negative` (resto) → `priority=medium`
- `intent=lead` → `priority=medium`

## Índices MongoDB

Definidos en `docker/mongo-init.js`. Se ejecutan automáticamente en el primer arranque:

- Índice único `external_id + platform` (previene duplicados en upsert)
- Índice `collected_at DESC` (consultas de lista)
- Índices compuestos `platform + collected_at` y `sentiment + collected_at` (filtros)
- Índice `processed + collected_at` (batch del worker Celery)
- TTL 90 días en `collected_at` (limpieza automática)

## Pipeline de análisis

```
MongoDB (processed=false)
  └─► Celery beat (cada 15 min)
        └─► process_unanalyzed_mentions (batch de 50)
              └─► ai_service.analyze_mention(mention)
                    └─► Claude claude-sonnet-4-6
                          └─► { sentiment, intent, summary, action }
                                └─► mention_repo.mark_processed()
                                └─► alert si assess_alert_priority() != None
```

## Tests

```bash
pytest tests/ -v
pytest tests/ -v --tb=short   # traceback corto
```
