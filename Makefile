# Night Market Queue - Docker Compose Commands
ifneq ("$(wildcard ./.env)", "")
	include .env
	export
endif

# Docker Compose file
COMPOSE_FILE := docker-compose.yml

.PHONY: help build up down restart logs shell migrate sample-data test clean status

help: ## Show this help message
	@echo "Night Market Queue - Available Commands:"
	@echo ""
	@echo "  build           Build Docker images"
	@echo "  up              Start services in detached mode"
	@echo "  down            Stop and remove services"
	@echo "  restart         Restart all services"
	@echo "  logs            View logs from all services"
	@echo "  logs-web        View logs from web service only"
	@echo "  logs-db         View logs from database service only"
	@echo "  status          Show status of all services"
	@echo "  shell           Open shell in web container"
	@echo "  shell-db        Open PostgreSQL shell"
	@echo "  migrate         Run database migrations"
	@echo "  makemigrations  Create new migrations"
	@echo "  sample-data     Create sample vendor and queue data"
	@echo "  superuser       Create Django superuser"
	@echo "  collectstatic   Collect static files"
	@echo "  test            Run tests"
	@echo "  check           Run Django system checks"
	@echo "  setup           Full setup: build, start, migrate, and create sample data"
	@echo "  reset-db        Reset database (WARNING: destroys all data)"
	@echo "  clean           Remove containers, networks, and volumes"
	@echo "  clean-volumes   Remove only volumes (keeps images)"

build: ## Build Docker images
	docker compose -f $(COMPOSE_FILE) up --build -d --remove-orphans

up: ## Start services in detached mode
	docker compose -f $(COMPOSE_FILE) up -d

down: ## Stop and remove services
	docker compose -f $(COMPOSE_FILE) down

restart: ## Restart all services
	docker compose -f $(COMPOSE_FILE) restart

logs: ## View logs from all services
	docker compose -f $(COMPOSE_FILE) logs -f

logs-web: ## View logs from web service only
	docker compose -f $(COMPOSE_FILE) logs -f web

logs-db: ## View logs from database service only  
	docker compose -f $(COMPOSE_FILE) logs -f db

status: ## Show status of all services
	docker compose -f $(COMPOSE_FILE) ps

shell: ## Open shell in web container
	docker compose -f $(COMPOSE_FILE) exec web bash

shell-db: ## Open PostgreSQL shell
	docker compose -f $(COMPOSE_FILE) exec db psql -U postgres -d night_market

migrate: ## Run database migrations
	docker compose -f $(COMPOSE_FILE) exec web poetry run python manage.py migrate --noinput

makemigrations: ## Create new migrations
	docker compose -f $(COMPOSE_FILE) exec web poetry run python manage.py makemigrations

sample-data: ## Create sample vendor and queue data
	docker compose -f $(COMPOSE_FILE) exec web poetry run python manage.py create_sample_data

superuser: ## Create Django superuser
	docker compose -f $(COMPOSE_FILE) exec web poetry run python manage.py createsuperuser

collectstatic: ## Collect static files
	docker compose -f $(COMPOSE_FILE) exec web poetry run python manage.py collectstatic --noinput

test: ## Run tests
	docker compose -f $(COMPOSE_FILE) exec web poetry run python manage.py test

check: ## Run Django system checks
	docker compose -f $(COMPOSE_FILE) exec web poetry run python manage.py check

setup: build migrate sample-data ## Full setup: build, start, migrate, and create sample data
	@echo "Setup complete! Visit http://localhost:8000"

reset-db: ## Reset database (WARNING: destroys all data)
	docker compose -f $(COMPOSE_FILE) down -v
	docker compose -f $(COMPOSE_FILE) up -d db
	sleep 5
	docker compose -f $(COMPOSE_FILE) exec web poetry run python manage.py migrate --noinput
	docker compose -f $(COMPOSE_FILE) exec web poetry run python manage.py create_sample_data

clean: ## Remove containers, networks, and volumes
	docker compose -f $(COMPOSE_FILE) down --volumes --rmi all
	docker container prune -f
	docker network prune -f

clean-volumes: ## Remove only volumes (keeps images)
	docker compose -f $(COMPOSE_FILE) down -v

dev-install: ## Install dependencies locally for development
	poetry install

dev-run: ## Run development server locally (without Docker)
	poetry run python manage.py runserver

dev-migrate: ## Run migrations locally
	poetry run python manage.py migrate

dev-sample-data: ## Create sample data locally
	poetry run python manage.py create_sample_data
