.PHONY: setup run-api run-frontend clean help

help:
	@echo "Available commands:"
	@echo "  make setup        - Initial setup (creates venv, installs dependencies)"
	@echo "  make run-api      - Start the API server"
	@echo "  make run-frontend - Start the frontend dev server"
	@echo "  make clean        - Remove venv and cache files"

setup:
	@echo "Running setup..."
	./setup.sh

run-api:
	@echo "Starting API server..."
	@echo ""
	@bash -c "source venv/bin/activate && python -m website_schema_extractor.api"

run-frontend:
	@cd frontend && npm run dev

clean:
	rm -rf venv
	find . -type d -name "__pycache__" -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
