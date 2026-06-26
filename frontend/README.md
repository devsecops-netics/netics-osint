# NETICS OSINT Monitor — Frontend

Dashboard React para monitorear menciones en redes sociales. Consume la API REST del backend FastAPI.

## Stack

| Tecnología | Versión | Rol |
|---|---|---|
| React | 18.3 | UI framework |
| TypeScript | 5.5 | Tipado estático |
| Vite | 5.3 | Build tool y dev server |
| TanStack Query | 5.x | Data fetching, caché y mutaciones |
| Recharts | 2.x | Gráficos (donut chart de sentimiento) |
| React Router | 6.x | Navegación |
| date-fns | 3.x | Formateo de fechas |

## Estructura

```
frontend/
├── src/
│   ├── lib/
│   │   └── api.ts              # Cliente HTTP tipado — tipos e interfaces de todos los endpoints
│   ├── hooks/
│   │   └── useOsint.ts         # React Query hooks (useMentions, useStats, useNLQuery, ...)
│   ├── components/
│   │   ├── ui.tsx              # Primitivos UI: Badge, MetricCard, Spinner, EmptyState
│   │   ├── MentionCard.tsx     # Card de mención con análisis IA inline y botón "Analizar"
│   │   ├── KeywordsPanel.tsx   # CRUD de keywords con toggle por plataforma
│   │   ├── NLQueryBox.tsx      # Cuadro de consulta en lenguaje natural con sugerencias
│   │   └── SentimentChart.tsx  # Donut chart — distribución de sentimiento del día
│   ├── pages/
│   │   └── Dashboard.tsx       # Vista principal: métricas, filtros, lista de menciones
│   ├── App.tsx                 # Router y layout raíz
│   └── main.tsx                # Entry point — QueryClientProvider + RouterProvider
├── package.json
├── tsconfig.json
└── vite.config.ts
```

## Desarrollo

```bash
npm install
npm run dev        # http://localhost:5173
```

Requiere el backend corriendo en `http://localhost:8000`. El cliente HTTP en `src/lib/api.ts` apunta a `/api/v1` — Vite proxea las peticiones al backend en desarrollo.

> Si el puerto difiere, editar `vite.config.ts` → `server.proxy`.

## Build de producción

```bash
npm run build      # genera dist/
npm run preview    # sirve dist/ localmente para verificar
```

El directorio `dist/` se puede servir con nginx. En el stack Docker del proyecto, nginx ya está configurado para servir el frontend y hacer proxy al backend.

## Cliente HTTP (`src/lib/api.ts`)

Wrapper tipado sobre `fetch`. Expone un objeto `api` con tres namespaces:

```ts
api.mentions.list(filters?)       // GET /mentions — paginado con filtros
api.mentions.get(id)              // GET /mentions/:id
api.mentions.analyze(id)          // POST /mentions/:id/analyze — dispara análisis Claude
api.mentions.query(question)      // POST /mentions/query — consulta NL
api.mentions.stats()              // GET /mentions/stats

api.keywords.list()               // GET /keywords
api.keywords.create(kw, platforms)// POST /keywords
api.keywords.delete(id)           // DELETE /keywords/:id
api.keywords.toggle(id)           // PATCH /keywords/:id/toggle

api.collector.triggerX()          // POST /collector/x/trigger — recolección manual
api.collector.taskStatus(taskId)  // GET /collector/x/task/:taskId
```

Todos los tipos están exportados desde `api.ts`: `Mention`, `Stats`, `Keyword`, `NLQueryResponse`, `Platform`, `Sentiment`, `Intent`.

## Hooks React Query (`src/hooks/useOsint.ts`)

| Hook | Tipo | Descripción |
|---|---|---|
| `useMentions(filters?)` | Query | Lista menciones — refresca cada 60 s |
| `useStats()` | Query | Métricas del día — refresca cada 60 s |
| `useKeywords()` | Query | Lista keywords activas |
| `useAnalyzeMention()` | Mutation | Dispara análisis IA + invalida caché |
| `useNLQuery()` | Mutation | Consulta en lenguaje natural |
| `useCreateKeyword()` | Mutation | Crea keyword + invalida caché |
| `useDeleteKeyword()` | Mutation | Elimina keyword + invalida caché |
| `useToggleKeyword()` | Mutation | Activa/desactiva keyword + invalida caché |
| `useTriggerCollection()` | Mutation | Recolección manual X + refresca menciones tras 3 s |

## Componentes principales

### `Dashboard.tsx`

Vista raíz. Orquesta el layout: métricas en la parte superior, filtros (plataforma, sentimiento, ventana horaria), lista paginada de `MentionCard` y panel lateral con `KeywordsPanel` y `NLQueryBox`.

### `MentionCard.tsx`

Muestra el texto de la mención, handle del autor, fecha y badges de plataforma/sentimiento/intención. Si `processed=true`, muestra el resumen y la acción recomendada por Claude. Si `processed=false`, expone el botón "Analizar" que dispara `useAnalyzeMention`.

### `SentimentChart.tsx`

Donut chart con Recharts. Consume `useStats()` y visualiza la distribución `positive / negative / neutral` de las últimas 24h.

### `KeywordsPanel.tsx`

Lista las keywords almacenadas. Permite crearlas, eliminarlas y activar/desactivar por keyword individual. Cada keyword muestra las plataformas en las que está activa.

### `NLQueryBox.tsx`

Input de texto libre con sugerencias predefinidas. Llama a `useNLQuery()` y renderiza la respuesta de Claude en Markdown.
