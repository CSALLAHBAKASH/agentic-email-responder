.PHONY: frontend backend

frontend:
	 cd frontend/ && npm run dev

backend:
	cd backend/ && uvicorn main:app --reload



render:
	curl -fsSL https://raw.githubusercontent.com/render-oss/cli/refs/heads/main/bin/install.sh | sh
	render login
