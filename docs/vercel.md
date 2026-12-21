

![alt text](image-13.png)
![alt text](image-12.png)

# Vercel CLI Reference

## 1. Installation & Authentication (Initial Setup)
```bash
npm install -g vercel (# Install Vercel CLI globally:)
vercel login (# Log in to your Vercel account:)
vercel whoami (# Check currently logged-in user:)
vercel switch (# Switch active team or scope:)
```

## 2. Before Deployment (Linking & Configuration)
```bash
vercel link --project agentic-email-responder --yes (# Link local folder to a Vercel project (creates it if missing):)
vercel env add VITE_API_URL production (# Add an environment variable for production:)
vercel env pull .env.local (# Pull cloud environment variables down to a local .env.local file:)
vercel env ls (# List all configured environment variables:)
vercel build (# Test a local Vercel build environment before pushing:)
```

## 3. Deployment (Preview & Production)
```bash
vercel (# Deploy a preview build for testing changes:)
vercel --prod (# Deploy directly to production:)
vercel --prod --name agentic-email-responder --yes (# Deploy with an explicit project name (useful if unlinked):)
```

## 4. Current Project Metadata & Status
```bash
cat .vercel/project.json (# View local link metadata (Project ID, Org ID, Project Name):)
vercel project ls (# List all projects in your Vercel account:)
vercel ls (# List all deployments (preview & production) for the current project:)
vercel inspect <deployment-url> (# Inspect build details and aliases for a specific deployment URL:)
vercel domains ls (# Check custom domains attached to your account:)
```

## 5. After Deployment (Logs, Rollbacks & Teardown)
```bash
vercel logs <deployment-url> (# Stream live runtime logs from a deployment:)
vercel promote <deployment-url> (# Promote an older preview deployment to production (instant rollback):)
vercel remove <deployment-url> --yes (# Remove a single deployment (keeps project & env vars intact):)
vercel project rm agentic-email-responder --confirm-name agentic-email-responder (# Delete the entire Vercel project permanently (wipes deployments & env vars):)
```
