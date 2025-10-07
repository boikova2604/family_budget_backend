# GitHub Secrets Setup

This document describes how to set up GitHub Secrets for the CI/CD pipeline.

## Required Secrets

### Container Registry
- `REGISTRY` - Container registry URL (e.g., `ghcr.io/your-username`)
- `REGISTRY_USERNAME` - Registry username
- `REGISTRY_PASSWORD` - Registry password/token

### Database Configuration
- `POSTGRES_HOST` - PostgreSQL host (e.g., `localhost` for local, `postgres` for Docker)
- `POSTGRES_PORT` - PostgreSQL port (e.g., `5432`)
- `POSTGRES_USER` - PostgreSQL username (e.g., `postgres`)
- `POSTGRES_PASSWORD` - PostgreSQL password (e.g., `postgres`)
- `POSTGRES_DB` - PostgreSQL database name (e.g., `postgres`)

### Redis Configuration
- `REDIS_HOST` - Redis host (e.g., `localhost` for local, `redis` for Docker)
- `REDIS_PORT` - Redis port (e.g., `6379`)
- `REDIS_PASSWORD` - Redis password (e.g., `password`)

### JWT Configuration
- `JWT_SECRET` - JWT secret key (use a strong, random string)
- `JWT_ALG` - JWT algorithm (e.g., `HS256`)
- `ACCESS_TTL_SECONDS` - Access token TTL in seconds (e.g., `900`)
- `REFRESH_TTL_SECONDS` - Refresh token TTL in seconds (e.g., `604800`)

## How to Set Up Secrets

1. Go to your GitHub repository
2. Click on **Settings** tab
3. In the left sidebar, click on **Secrets and variables** → **Actions**
4. Click **New repository secret**
5. Add each secret with the name and value as specified above

## Example Values for Development

```
REGISTRY=ghcr.io/your-username
REGISTRY_USERNAME=your-username
REGISTRY_PASSWORD=ghp_your_token_here

POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=postgres

REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=password

JWT_SECRET=your-super-secret-jwt-key-here-make-it-long-and-random
JWT_ALG=HS256
ACCESS_TTL_SECONDS=900
REFRESH_TTL_SECONDS=604800
```

## Security Notes

- Never commit secrets to the repository
- Use strong, random values for JWT_SECRET
- Rotate secrets regularly
- Use least-privilege access for registry credentials
- Consider using GitHub Environments for different deployment stages
