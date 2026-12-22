# Render

# Render CLI & API Reference

## 1. Installation & Authentication (Initial Setup)
```bash
brew tap render-oss/render && brew install render (# Install Render CLI on macOS via Homebrew:)
curl -fsSL https://githubusercontent.com | sh (# Install Render CLI on Linux or macOS via script:)
render --version (# Verify Render CLI version:)
render login (# Authenticate Render CLI via browser:)
render workspace set (# Select your active Render workspace:)
```

## 2. Before Deployment (Blueprints & Validation)
```bash
render blueprints validate render.yaml (# Validate render.yaml Blueprint syntax before pushing:)
```

## 3. Deployment (Trigger & Monitor)
```bash
render deploys create <SERVICE_ID> --wait (# Trigger a new deployment and wait until live:)
render deploys list <SERVICE_ID> (# List recent deployment history and statuses:)
```

## 4. Current Project Metadata & Status
```bash
render (# Open interactive terminal UI for services, logs, and deploys:)
render services (# List all services and get Service IDs in table format:)
render services -o json --confirm (# Output all services metadata in JSON format:)
curl -s "https://render.com<SERVICE_ID>" -H "Authorization: Bearer \$RENDER_API_KEY" (# Fetch full service metadata and status via REST API:)
```

## 5. After Deployment (Logs, Restart, Suspend & Teardown)
```bash
render logs -r <SERVICE_ID> --tail (# Stream live runtime and build logs:)
render restart <SERVICE_ID> (# Restart the running service container:)
render ssh <SERVICE_ID> (# Open an interactive SSH shell inside the running container:)
curl -X POST "https://render.com<SERVICE_ID>/suspend" -H "Authorization: Bearer \$RENDER_API_KEY" (# Suspend service temporarily (stops usage/billing, keeps settings):)
curl -X POST "https://render.com<SERVICE_ID>/resume" -H "Authorization: Bearer \$RENDER_API_KEY" (# Resume a suspended service:)
curl -X DELETE "https://render.com<SERVICE_ID>" -H "Authorization: Bearer \$RENDER_API_KEY" (# Delete the Render service permanently:)
```

## Tried below 2 approached in makefile but manual approach is better
```
render_service_create:
	render ea blueprints create --path backend/render.yaml
	render blueprints plan exs-dcl16v7avr4c73e5cuf0
	render blueprints approve exs-dcl16v7avr4c73e5cuf0
```
```
render_service_create:
	@OUTPUT=$$(render ea blueprints create --name agentic-email-responder2 --path backend/render.yaml --auto-sync --confirm); \
	echo "$$OUTPUT"; \
	BLUEPRINT_ID=$$(echo "$$OUTPUT" | grep -oE 'exs-[a-z0-9]{20}' | head -n 1); \
	if [ -z "$$BLUEPRINT_ID" ]; then \
		echo "Failed to extract Blueprint ID"; exit 1; \
	fi; \
	echo "Captured Blueprint ID: $$BLUEPRINT_ID"; \
	render blueprints plan "$$BLUEPRINT_ID"; \
	render blueprints approve "$$BLUEPRINT_ID" --confirm
# 	render blueprints approve "$$BLUEPRINT_ID" --manual-env-vars-file secrets.json --confirm
```


## render cli

```
Interact with resources on Render

USAGE
  render <subcommand> [flags]

SUBCOMMANDS
Core
  deploys              List, create, and cancel deploys
  jobs                 Create and manage one-off jobs
  keyvalues            Manage Render Key Value instances (alias: kv)
  logs                 View logs for services and datastores
  postgres             Manage Render Postgres databases (alias: pg)
  restart              Restart a service by resource ID
  sandbox-groups       Manage sandbox groups
  sandboxes            Manage sandboxes
  services             List services and datastores for the active workspace
  shared-filesystems   Manage shared filesystems
  workflows            Manage Render Workflows in your workspace
  workspaces           List workspaces available to your account

Auth
  login                Log in to Render using the Render Dashboard
  logout               Log out of Render
  whoami               Display information about the current user
  workspace            Manage the CLI's active workspace

Session
  kv-cli               Open a session for a Render Key Value instance
  pgcli                Open a pgcli session to a Render Postgres database instance
  psql                 Open a psql session to a Render Postgres database
  ssh                  SSH into a service instance

Management
  blueprints           Manage Blueprints, which define your infrastructure as code
  environments         List project environments by project ID
  projects             List projects in the active workspace

Additional Commands:
  completion           Generate the autocompletion script for the specified shell
  docs                 Open the Render docs in your browser
  ea                   Use early access commands
  help                 Help about any command
  skills               Manage Render agent skills for AI coding tools

FLAGS
      --confirm           Skip all confirmation prompts

  -h, --help              Show help for this command

  -o, --output <FORMAT>   Set output format to interactive, json, yaml, or text.
                          Auto-switches to text on non-TTY (default:
                          "interactive")

  -v, --version           version for render

EXAMPLES
  # List services in the active workspace
  render services

  # Output services as JSON
  render services --output json

```

![alt text](image-2.png)
![alt text](image-3.png)
![alt text](image-4.png)
![alt text](image-5.png)
![alt text](image-6.png)