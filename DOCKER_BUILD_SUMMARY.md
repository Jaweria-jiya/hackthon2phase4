# Docker Build Summary

## ✅ Successfully Built Images

### Backend Image
- **Image Name**: `todo-backend:latest`
- **Base Image**: `python:3.11-slim`
- **Port**: 4000
- **Features**:
  - FastAPI application
  - PostgreSQL support (asyncpg)
  - JWT authentication
  - OpenAI integration
  - Health check endpoint
  - Non-root user (appuser)
  - Optimized for production

### Frontend Image
- **Image Name**: `todo-frontend:latest`
- **Base Image**: `node:18-alpine`
- **Port**: 3000
- **Features**:
  - Next.js 14 with App Router
  - Multi-stage build (deps → builder → runner)
  - Standalone output for minimal size
  - Non-root user (nextjs)
  - Production optimized

## 🚀 Running the Images

### Backend
```bash
docker run -d \
  --name todo-backend \
  -p 4000:4000 \
  -e BETTER_AUTH_SECRET="your-secret-key" \
  -e DATABASE_URL="postgresql+asyncpg://user:pass@host/db?ssl=require" \
  -e CORS_ORIGINS="http://localhost:3000" \
  -e OPENAI_API_KEY="your-openai-key" \
  -e OPENAI_DEFAULT_MODEL="gpt-4o-mini" \
  todo-backend:latest
```

Or with env file:
```bash
docker run -d \
  --name todo-backend \
  -p 4000:4000 \
  --env-file backend/.env \
  todo-backend:latest
```

### Frontend
```bash
docker run -d \
  --name todo-frontend \
  -p 3000:3000 \
  -e BETTER_AUTH_SECRET="your-secret-key" \
  -e NEXT_PUBLIC_API_URL="http://localhost:4000" \
  todo-frontend:latest
```

Or with env file:
```bash
docker run -d \
  --name todo-frontend \
  -p 3000:3000 \
  --env-file frontend/.env.local \
  todo-frontend:latest
```

## 🔗 Running Both Together

### Using Docker Network
```bash
# Create a network
docker network create todo-network

# Run backend
docker run -d \
  --name todo-backend \
  --network todo-network \
  -p 4000:4000 \
  --env-file backend/.env \
  todo-backend:latest

# Run frontend
docker run -d \
  --name todo-frontend \
  --network todo-network \
  -p 3000:3000 \
  -e BETTER_AUTH_SECRET="your-secret-key" \
  -e NEXT_PUBLIC_API_URL="http://todo-backend:4000" \
  todo-frontend:latest
```

## 📦 Image Management

### View Images
```bash
docker images | grep todo
```

### Remove Images
```bash
docker rmi todo-backend:latest
docker rmi todo-frontend:latest
```

### Save Images (for transfer)
```bash
docker save todo-backend:latest | gzip > todo-backend.tar.gz
docker save todo-frontend:latest | gzip > todo-frontend.tar.gz
```

### Load Images (on another machine)
```bash
docker load < todo-backend.tar.gz
docker load < todo-frontend.tar.gz
```

## 🏷️ Tagging for Registry

### Tag for Docker Hub
```bash
docker tag todo-backend:latest yourusername/todo-backend:latest
docker tag todo-frontend:latest yourusername/todo-frontend:latest
```

### Push to Docker Hub
```bash
docker push yourusername/todo-backend:latest
docker push yourusername/todo-frontend:latest
```

## 🔍 Health Checks

### Backend Health
```bash
curl http://localhost:4000/health
```

### Frontend Health
```bash
curl http://localhost:3000
```

## 📝 Environment Variables Required

### Backend (.env)
```env
BETTER_AUTH_SECRET=your-super-secret-jwt-key-min-32-chars
DATABASE_URL=postgresql+asyncpg://user:pass@host/db?ssl=require
CORS_ORIGINS=http://localhost:3000
OPENAI_API_KEY=sk-proj-your-key
OPENAI_DEFAULT_MODEL=gpt-4o-mini
OPENAI_MAX_RETRIES=3
OPENAI_TIMEOUT=60
```

### Frontend (.env.local)
```env
BETTER_AUTH_SECRET=your-super-secret-jwt-key-min-32-chars
NEXT_PUBLIC_API_URL=http://localhost:4000
```

## 🛠️ Troubleshooting

### View Logs
```bash
docker logs todo-backend
docker logs todo-frontend
```

### Interactive Shell
```bash
docker exec -it todo-backend sh
docker exec -it todo-frontend sh
```

### Stop Containers
```bash
docker stop todo-backend todo-frontend
```

### Remove Containers
```bash
docker rm todo-backend todo-frontend
```

## 📊 Image Sizes

Check the size of built images:
```bash
docker images todo-backend:latest
docker images todo-frontend:latest
```

## ✨ Production Deployment

For production deployment, consider:
1. Using a container orchestration platform (Kubernetes, Docker Swarm)
2. Setting up proper secrets management
3. Implementing monitoring and logging
4. Using a reverse proxy (Nginx, Traefik)
5. Setting up SSL/TLS certificates
6. Implementing backup strategies for the database

## 🔐 Security Notes

- Both images run as non-root users
- No secrets are baked into the images
- Health checks are configured
- Minimal base images used (alpine/slim)
- Production dependencies only in final stage
