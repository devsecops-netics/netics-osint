# NETICS OSINT Monitor — Frontend

React + TypeScript + Vite. Consume el backend FastAPI.

## Estructura

```
src/
├── lib/
│   └── api.ts              # cliente HTTP tipado — todos los endpoints
├── hooks/
│   └── useOsint.ts         # React Query hooks (useMentions, useStats, etc.)
├── components/
│   ├── ui.tsx              # Badge, MetricCard, Spinner, EmptyState
│   ├── MentionCard.tsx     # Card de mención con análisis IA inline
│   ├── KeywordsPanel.tsx   # CRUD de keywords con toggle por plataforma
│   ├── NLQueryBox.tsx      # Consulta en lenguaje natural con sugerencias
│   └── SentimentChart.tsx  # Donut chart de distribución de sentimiento
└── pages/
    └── Dashboard.tsx       # Vista principal con filtros y paginación
```

## Arrancar

```bash
npm install
npm run dev
# http://localhost:3000
```

Requiere el backend corriendo en puerto 8000 (o `make dev` desde netics-osint/).

## Build producción

```bash
npm run build
# dist/ → servir con nginx o copiar al contenedor nginx del backend
```
