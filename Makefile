# Makefile for Geo Agent development

.PHONY: help setup install test lint format clean validate docs run-basic run-full

# Default target
help: ## Show this help message
	@echo "Geo Agent - Development Commands"
	@echo "================================"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Setup development environment
	@echo "🚀 Setting up development environment..."
	chmod +x setup.sh
	./setup.sh

install: ## Install dependencies
	@echo "📦 Installing dependencies..."
	pip install --upgrade pip setuptools wheel
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

test: ## Run tests
	@echo "🧪 Running tests..."
	python -m pytest tests/ -v --cov=src --cov-report=html --cov-report=term

lint: ## Run linting
	@echo "🔍 Running linting..."
	flake8 src/ tests/
	mypy src/

format: ## Format code
	@echo "✨ Formatting code..."
	black src/ tests/
	isort src/ tests/

validate: ## Validate setup
	@echo "✅ Validating setup..."
	python validate_setup.py

clean: ## Clean temporary files
	@echo "🧹 Cleaning temporary files..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .coverage htmlcov/ .pytest_cache/ .mypy_cache/

docs: ## Generate documentation
	@echo "📚 Generating documentation..."
	@echo "Documentation generation not yet implemented"

run-basic: ## Run basic demo
	@echo "🏃 Running basic demo..."
	python basic_demo.py

run-full: ## Run full demo
	@echo "🏃 Running full demo..."
	python full_demo.py

run-examples: ## Run example scripts
	@echo "🏃 Running examples..."
	python examples/demo.py

check: lint test validate ## Run all checks (lint, test, validate)
	@echo "✅ All checks completed"

dev-setup: setup install ## Complete development setup
	@echo "🎉 Development environment ready!"

# Database commands
db-setup: ## Setup PostgreSQL database
	@echo "🐘 Setting up PostgreSQL..."
	chmod +x setup_postgresql.sh
	./setup_postgresql.sh

# Virtual environment activation reminder
activate: ## Show activation command
	@echo "To activate virtual environment:"
	@echo "source venv/bin/activate"