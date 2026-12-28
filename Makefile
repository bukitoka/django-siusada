COMPOSE := docker compose
RUN     := $(COMPOSE) run --rm web

.DEFAULT_GOAL := help
.PHONY: help up start down build logs shell dbshell migrate migrations superuser seed test lint format typecheck check lock upgrade css reset-db

help: ## Show this help
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

up: ## Start the app at http://localhost:8000 (foreground)
	$(COMPOSE) up --build

start: ## Start the app in the background
	$(COMPOSE) up --build -d

down: ## Stop the containers (database is kept)
	$(COMPOSE) down

build: ## Rebuild the images
	$(COMPOSE) build

logs: ## Follow the app logs
	$(COMPOSE) logs -f web

shell: ## Django shell
	$(RUN) python manage.py shell

dbshell: ## PostgreSQL shell
	$(COMPOSE) exec db sh -c 'psql -U $$POSTGRES_USER -d $$POSTGRES_DB'

migrate: ## Apply database migrations
	$(RUN) python manage.py migrate

migrations: ## Create new migrations
	$(RUN) python manage.py makemigrations

superuser: ## Create an admin user
	$(RUN) python manage.py createsuperuser

seed: ## Load demo vendor, customer and products
	$(RUN) sh -c "python manage.py migrate --noinput && python manage.py seed_demo"

test: ## Run the tests
	$(RUN) python manage.py test

lint: ## Lint with ruff
	$(RUN) sh -c "ruff check . && ruff format --check ."

format: ## Auto-fix and format with ruff
	$(RUN) sh -c "ruff check --fix . && ruff format ."

typecheck: ## Type check with ty
	$(RUN) ty check

check: lint typecheck test ## Lint, type check and test

lock: ## Refresh uv.lock after editing pyproject.toml
	uv lock

upgrade: ## Upgrade dependencies within the allowed ranges
	uv lock --upgrade

css: ## Rebuild Bootstrap from frontend/siusada.scss
	docker run --rm -v "$(CURDIR)":/app -w /tmp node:24-alpine sh -c "npm install --silent --no-save bootstrap@5.3.9 sass@1.109.0 && npx sass --load-path=node_modules --style=compressed --quiet --no-source-map /app/frontend/siusada.scss /app/static/css/bootstrap.min.css"

reset-db: ## Delete the database volume (destroys local data)
	$(COMPOSE) down --volumes
