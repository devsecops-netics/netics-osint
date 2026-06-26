# NETICS OSINT Monitor

Sistema de monitoreo de reputación en redes sociales para NETICS. Recolecta menciones desde X (Twitter), las analiza con Claude (Anthropic) y presenta los resultados en un dashboard React.

```
netics-osint/
├── backend/    FastAPI · MongoDB · Celery · X API v2 · Claude
└── frontend/   React 18 · TypeScript · Vite · TanStack Query
```

## Flujo de datos

```
X API v2 (Tweepy)
  └─► search_recent() cada 15 min  ──► MongoDB (processed=false)
                                         └─► Celery worker
                                               └─► Claude analyze_mention()
                                                     └─► sentiment · intent · alerta
                                                           └─► Dashboard React
```

## Requisitos

- Docker Desktop 4.x+
- API key de Anthropic (`sk-ant-...`)
- X API Bearer Token (opcional — el sistema funciona sin él usando datos mock)

## Arranque rápido (desarrollo)

```bash
# 1. Configurar entorno
cd backend
cp .env.example .env
# Editar .env: agregar ANTHROPIC_API_KEY y X_BEARER_TOKEN

# 2. Levantar backend completo (API + MongoDB + Redis)
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build -d mongo redis api

# 3. Levantar frontend
cd ../frontend
npm install
npm run dev        # http://localhost:5173
```

La API queda disponible en `http://localhost:8000`. Swagger UI en `http://localhost:8000/docs`.

## Levantar el stack completo

```bash
cd backend

# Desarrollo (hot reload, mongo-express, flower sin auth)
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build -d

# Producción
docker compose up --build -d
```

| Servicio | URL | Descripción |
|---|---|---|
| API | `http://localhost:8000` | FastAPI REST |
| Swagger | `http://localhost:8000/docs` | Documentación interactiva |
| Mongo Express | `http://localhost:8081` | Inspector de BD (solo dev) |
| Flower | `http://localhost:5555` | Monitor de tareas Celery (solo dev) |
| Frontend | `http://localhost:5173` | Dashboard React (dev) |

## Variables de entorno requeridas

| Variable | Descripción |
|---|---|
| `ANTHROPIC_API_KEY` | API key de Anthropic para análisis con Claude |
| `X_BEARER_TOKEN` | Bearer token de X API v2 para recolección de tweets |
| `MONGODB_URL` | URL de conexión MongoDB (default: `mongodb://mongo:27017`) |
| `REDIS_URL` | URL de Redis para Celery (default: `redis://redis:6379/0`) |

Ver [`backend/.env.example`](backend/.env.example) para la lista completa.

## Documentación por módulo

- [Backend — FastAPI + Celery + Claude](backend/README.md)
- [Frontend — React + TypeScript + Vite](frontend/README.md)
