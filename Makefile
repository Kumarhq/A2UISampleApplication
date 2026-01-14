.PHONY: help install dev build docker-build docker-up docker-down clean

help:
	@echo "South Indian Restaurant - A2UI Application"
	@echo ""
	@echo "Usage:"
	@echo "  make install      - Install all dependencies"
	@echo "  make dev          - Run development servers"
	@echo "  make build        - Build for production"
	@echo "  make docker-build - Build Docker images"
	@echo "  make docker-up    - Start Docker containers"
	@echo "  make docker-down  - Stop Docker containers"
	@echo "  make clean        - Clean build artifacts"

install:
	@echo "Installing backend dependencies..."
	cd backend && python -m venv venv && . venv/bin/activate && pip install -r requirements.txt
	@echo "Installing frontend dependencies..."
	cd frontend && npm install

dev-backend:
	@echo "Starting backend server..."
	cd backend && . venv/bin/activate && uvicorn main:app --reload --port 8000

dev-frontend:
	@echo "Starting frontend server..."
	cd frontend && npm run dev

dev:
	@echo "Run 'make dev-backend' in one terminal and 'make dev-frontend' in another"

build:
	@echo "Building frontend..."
	cd frontend && npm run build

docker-build:
	@echo "Building Docker images..."
	docker-compose build

docker-up:
	@echo "Starting Docker containers..."
	docker-compose up -d
	@echo "Application running at http://localhost:3000"

docker-down:
	@echo "Stopping Docker containers..."
	docker-compose down

docker-logs:
	docker-compose logs -f

clean:
	@echo "Cleaning build artifacts..."
	rm -rf frontend/dist
	rm -rf backend/__pycache__
	rm -rf backend/**/__pycache__
	rm -rf data/*.db
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
