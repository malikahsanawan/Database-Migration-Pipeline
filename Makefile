.PHONY: help setup install test clean docker-up docker-down docker-logs run-migration run-schema run-data run-validation run-cutover

help:
	@echo "Database Migration Pipeline - Makefile"
	@echo ""
	@echo "Available commands:"
	@echo "  make setup          - Setup the project (install dependencies, create config)"
	@echo "  make install        - Install Python dependencies"
	@echo "  make test           - Run tests"
	@echo "  make clean          - Clean up temporary files"
	@echo "  make docker-up      - Start Docker containers"
	@echo "  make docker-down    - Stop Docker containers"
	@echo "  make docker-logs    - View Docker logs"
	@echo "  make run-migration  - Run complete migration pipeline"
	@echo "  make run-schema     - Run schema migration only"
	@echo "  make run-data       - Run data migration only"
	@echo "  make run-validation - Run validation only"
	@echo "  make run-cutover    - Run cutover only"

setup:
	@bash scripts/setup.sh

install:
	@pip install -r requirements.txt

test:
	@pytest tests/ -v

clean:
	@bash scripts/cleanup.sh

docker-up:
	@docker-compose up -d
	@echo "Waiting for databases to be ready..."
	@sleep 5

docker-down:
	@docker-compose down

docker-logs:
	@docker-compose logs -f

run-migration:
	@python src/orchestrator.py

run-schema:
	@python src/schema_migration.py

run-data:
	@python src/data_migration.py

run-validation:
	@python src/validation.py

run-cutover:
	@python src/cutover.py

