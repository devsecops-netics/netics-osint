# NETICS OSINT Monitor — Backend

FastAPI + MongoDB + Celery. Análisis de menciones en redes sociales con Claude.

## Estructura

```
netics-osint/
├── app/
│   ├── api/v1/endpoints/
│   │   ├── mentions.py      # GET/POST /mentions, /mentions/query
│   │   └── keywords.py      # CRUD /keywords
│   ├── core/
│   │   ├── config.py        # Settings (pydantic-settings)
│   │   └── database.py      # Motor async MongoDB
│   ├── models/
│   │   └── mention.py       # MentionModel, KeywordModel, AlertModel
│   ├── schemas/
│   │   └── mention.py       # Request/response schemas
│   ├── services/
│   │   ├── ai_service.py    # Anthropic Claude — análisis y NL query
│   │   └── mention_repo.py  # Data access layer MongoDB
│   ├── workers/
│   │   └── celery_app.py    # Celery beat — proceso batch cada 15 min
│   └── main.py              # FastAPI app + lifespan
├── tests/
│   └── test_mentions.py
├── .env.example
└── requirements.txt
```

## Arrancar en desarrollo

```bash
cp .env.example .env
# editar .env con tus API keys

pip install -r requirements.txt

# API
uvicorn app.main:app --reload --port 8000

# Worker (en otra terminal)
celery -A app.workers.celery_app worker --loglevel=info

# Beat scheduler (en otra terminal)
celery -A app.workers.celery_app beat --loglevel=info
```

## Endpoints principales

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | /api/v1/mentions | Lista menciones con filtros |
| GET | /api/v1/mentions/stats | Métricas del día |
| GET | /api/v1/mentions/{id} | Detalle de una mención |
| POST | /api/v1/mentions/{id}/analyze | Fuerza análisis IA |
| POST | /api/v1/mentions/query | Consulta NL sobre menciones |
| GET | /api/v1/keywords | Lista keywords activas |
| POST | /api/v1/keywords | Agrega keyword |
| DELETE | /api/v1/keywords/{id} | Elimina keyword |
| PATCH | /api/v1/keywords/{id}/toggle | Activa/desactiva keyword |

Swagger UI: http://localhost:8000/docs

## Tests

```bash
pytest tests/ -v
```

## Siguiente paso

Integración X API v2 con Tweepy — ver `app/services/x_collector.py` (próximo módulo).
