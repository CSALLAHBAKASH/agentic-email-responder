-include .env
export

.PHONY: up down frontend backend clean \
        vercel_deploy vercel_remove vercel_destroy \
        render_install render_suspend render_resume render_destroy \
        deploy_up deploy_down deploy_destroy

# ==========================================
# Local Development
# ==========================================
up:
	(cd backend/ && source .venv/bin/activate && uvicorn main:app --reload) & (cd frontend/ && npm run dev) & wait

down:
	-lsof -ti:8000,5173 | xargs kill -9 2>/dev/null || true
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

# ==========================================
# Vercel (Frontend)
# ==========================================
vercel_deploy:
	cd frontend/ && vercel --prod --name agentic-email-responder --yes

vercel_remove:
	cd frontend/ && vercel list --prod | awk '/https:\/\// {print $$2; exit}' | xargs -I {} vercel remove {} --confirm-name agentic-email-responder

vercel_destroy:
	-cd frontend/ && vercel project rm agentic-email-responder --confirm-name agentic-email-responder
	-rm -rf .vercel frontend/.vercel

# ==========================================
# Render (Backend)
# ==========================================
render_install:
	curl -fsSL https://githubusercontent.com | sh
	export PATH="$$PATH:$$HOME/.local/bin" && render login

render_validate:
	render blueprints validate backend/render.yaml

render_suspend:
	@test -n "$(RENDER_API_KEY)" || (echo "Error: RENDER_API_KEY is not set" && exit 1)
	@test -n "$(RENDER_SERVICE_ID)" || (echo "Error: RENDER_SERVICE_ID is not set" && exit 1)
	curl --request POST \
		--url https://api.render.com/v1/services/$(RENDER_SERVICE_ID)/suspend \
		--header 'accept: application/json' \
		--header 'authorization: Bearer $(RENDER_API_KEY)'


render_resume:
	@test -n "$(RENDER_API_KEY)" || (echo "Error: RENDER_API_KEY is not set" && exit 1)
	@test -n "$(RENDER_SERVICE_ID)" || (echo "Error: RENDER_SERVICE_ID is not set" && exit 1)
	@curl -sS --request POST \
		--url https://api.render.com/v1/services/$(RENDER_SERVICE_ID)/resume \
		--header "accept: application/json" \
		--header "authorization: Bearer $(RENDER_API_KEY)"


render_destroy:
	@test -n "$(RENDER_API_KEY)" || (echo "Error: RENDER_API_KEY is not set" && exit 1)
	@test -n "$(RENDER_SERVICE_ID)" || (echo "Error: RENDER_SERVICE_ID is not set" && exit 1)
	curl --request DELETE \
		--url https://api.render.com/v1/services/$(RENDER_SERVICE_ID) \
		--header 'accept: application/json' \
		--header 'authorization: Bearer $(RENDER_API_KEY)'


# ==========================================
# Full Stack Shortcuts (Render + Vercel)
# ==========================================
deploy_up: render_resume vercel_deploy

deploy_down: vercel_remove render_suspend

deploy_destroy: vercel_destroy render_destroy

