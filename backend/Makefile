.PHONY: up down dev dev-down logs ps test build clean add-keyword list-keywords collect stats

# --- producción ---
up:
	docker compose up -d

down:
	docker compose down

build:
	docker compose build --no-cache

logs:
	docker compose logs -f api worker beat

ps:
	docker compose ps

# --- desarrollo (hot reload + mongo-express) ---
dev:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up

dev-down:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml down

# --- utilidades ---
test:
	docker compose run --rm api pytest tests/ -v

# Agrega una keyword interactivamente
# uso: make add-keyword
add-keyword:
	@read -p "Keyword: " kw; \
	read -p "Plataformas (x,linkedin,facebook) [todas]: " plats; \
	plats=$${plats:-x,linkedin,facebook}; \
	json_plats=$$(echo $$plats | python3 -c "import sys,json; print(json.dumps([p.strip() for p in sys.stdin.read().split(',')]))"); \
	curl -s -X POST http://localhost:8000/api/v1/keywords \
		-H "Content-Type: application/json" \
		-d "{\"keyword\": \"$$kw\", \"platforms\": $$json_plats}" | python3 -m json.tool

# Lista todas las keywords activas
list-keywords:
	curl -s http://localhost:8000/api/v1/keywords | python3 -m json.tool

# Dispara colección manual desde X
collect:
	curl -s -X POST http://localhost:8000/api/v1/collector/x/trigger | python3 -m json.tool

# Stats del día
stats:
	curl -s http://localhost:8000/api/v1/mentions/stats | python3 -m json.tool

clean:
	docker compose down -v
	docker image rm netics-osint-api netics-osint-worker 2>/dev/null || true

# Seed mock (sin X API) — pide keywords interactivamente
seed-mock:
	docker compose run --rm api python seed_mock.py --count 40

# Analiza las menciones sin procesar (requiere ANTHROPIC_API_KEY en .env)
collect-analyze:
	curl -s -X POST http://localhost:8000/api/v1/collector/x/trigger | python3 -m json.tool

# Ver logs del worker en tiempo real
logs-worker:
	docker compose logs -f worker
