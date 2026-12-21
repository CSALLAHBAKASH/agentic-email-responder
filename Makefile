.PHONY: up down frontend backend clean

up:
	(cd backend/ && uvicorn main:app --reload) & (cd frontend/ && npm run dev) & wait

down:
	-fuser -k 8000/tcp 5173/tcp 2>/dev/null || true
	-pkill -f "uvicorn main:app" 2>/dev/null || true
	-pkill -f "vite" 2>/dev/null || true
	@$(MAKE) clean

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf frontend/.vite 2>/dev/null || true

frontend:
	cd frontend/ && npm run dev

backend:
	cd backend/ && uvicorn main:app --reload


render:
	curl -fsSL https://raw.githubusercontent.com/render-oss/cli/refs/heads/main/bin/install.sh | sh
	render login
