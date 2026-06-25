# netics-osint

Sistema de monitoreo OSINT de redes sociales con análisis por IA (Claude).

```
netics-osint/
├── backend/        FastAPI + MongoDB + Celery + X API v2
├── frontend/       React + TypeScript + Vite
├── .gitignore
└── README.md
```

## Arranque rápido

```bash
# 1. backend
cd backend
cp .env.example .env      # agregar ANTHROPIC_API_KEY
make up

# 2. seed mock (sin X API)
make seed-mock

# 3. frontend
cd ../frontend
npm install
npm run dev               # http://localhost:3000
```

Docs completas en cada subcarpeta.
