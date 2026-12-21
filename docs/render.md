# Render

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