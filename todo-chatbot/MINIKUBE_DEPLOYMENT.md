# Local Minikube Deployment Guide

## Prerequisites
- ✅ Minikube running in Ubuntu
- ✅ Docker images built: `todo-backend:latest` and `todo-frontend:latest`
- ✅ Helm installed
- ✅ kubectl configured

## Quick Deployment

### Step 1: Navigate to the project directory
```bash
cd /mnt/c/Users/ALI/Desktop/hack2phase4/todo-chatbot
```

### Step 2: Make the deployment script executable
```bash
chmod +x deploy-local.sh
```

### Step 3: Run the deployment script
```bash
./deploy-local.sh
```

## Manual Deployment Steps

If you prefer to deploy manually:

### 1. Load Docker images into Minikube
```bash
minikube image load todo-backend:latest
minikube image load todo-frontend:latest
```

### 2. Verify images are loaded
```bash
minikube image ls | grep todo
```

### 3. Deploy with Helm
```bash
helm install todo-app . --namespace default
```

### 4. Check deployment status
```bash
kubectl get pods
kubectl get services
```

### 5. Wait for pods to be ready
```bash
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=todo-chatbot --timeout=300s
```

## Access the Application

### Option 1: NodePort (Recommended for Minikube)
```bash
# Get Minikube IP
minikube ip

# Access URLs:
# Frontend: http://<minikube-ip>:30080
# Backend:  http://<minikube-ip>:30400
```

### Option 2: Port Forwarding
```bash
# Frontend
kubectl port-forward svc/todo-app-todo-chatbot-frontend 3000:3000

# Backend (in another terminal)
kubectl port-forward svc/todo-app-todo-chatbot-backend 4000:4000

# Access URLs:
# Frontend: http://localhost:3000
# Backend:  http://localhost:4000
```

### Option 3: Minikube Service
```bash
# Open frontend in browser
minikube service todo-app-todo-chatbot-frontend

# Open backend in browser
minikube service todo-app-todo-chatbot-backend
```

## Verify Deployment

### Check Pods
```bash
kubectl get pods -l app.kubernetes.io/name=todo-chatbot
```

Expected output:
```
NAME                                          READY   STATUS    RESTARTS   AGE
todo-app-todo-chatbot-backend-xxxxxxxxx       1/1     Running   0          2m
todo-app-todo-chatbot-frontend-xxxxxxxxx      1/1     Running   0          2m
```

### Check Services
```bash
kubectl get services -l app.kubernetes.io/name=todo-chatbot
```

Expected output:
```
NAME                             TYPE       CLUSTER-IP      EXTERNAL-IP   PORT(S)          AGE
todo-app-todo-chatbot-backend    NodePort   10.x.x.x        <none>        4000:30400/TCP   2m
todo-app-todo-chatbot-frontend   NodePort   10.x.x.x        <none>        3000:30080/TCP   2m
```

### View Logs
```bash
# Backend logs
kubectl logs -l app.kubernetes.io/component=backend -f

# Frontend logs
kubectl logs -l app.kubernetes.io/component=frontend -f
```

## Troubleshooting

### Pods not starting
```bash
# Describe pod to see events
kubectl describe pod <pod-name>

# Check pod logs
kubectl logs <pod-name>
```

### Image pull errors
If you see `ImagePullBackOff` or `ErrImagePull`:
```bash
# Verify images are in Minikube
minikube image ls | grep todo

# If missing, reload images
minikube image load todo-backend:latest
minikube image load todo-frontend:latest
```

### Connection issues
```bash
# Check if services are running
kubectl get svc

# Test backend health endpoint
curl http://$(minikube ip):30400/health

# Test frontend
curl http://$(minikube ip):30080
```

## Update Deployment

### Update image and redeploy
```bash
# Delete existing deployment
helm uninstall todo-app

# Reload updated images
minikube image load todo-backend:latest
minikube image load todo-frontend:latest

# Redeploy
helm install todo-app . --namespace default
```

### Upgrade existing deployment
```bash
helm upgrade todo-app . --namespace default
```

## Cleanup

### Uninstall the application
```bash
helm uninstall todo-app
```

### Delete Minikube cluster
```bash
minikube delete
```

## Configuration

The deployment uses the following configuration from `values.yaml`:

- **Frontend**: NodePort 30080, 1 replica
- **Backend**: NodePort 30400, 1 replica
- **Image Pull Policy**: Never (uses local images)
- **Resources**:
  - Frontend: 256Mi-512Mi RAM, 250m-500m CPU
  - Backend: 512Mi-1Gi RAM, 500m-1000m CPU

## Environment Variables

Secrets are managed via Kubernetes Secrets and include:
- `BETTER_AUTH_SECRET`: JWT authentication secret
- `DATABASE_URL`: Neon PostgreSQL connection string
- `OPENAI_API_KEY`: OpenAI API key for chatbot functionality

## Next Steps

1. Access the frontend at `http://<minikube-ip>:30080`
2. Test user registration and login
3. Create and manage todos
4. Test the chatbot functionality
5. Monitor logs for any issues

## Support

For issues or questions:
- Check pod logs: `kubectl logs <pod-name>`
- Check events: `kubectl get events --sort-by='.lastTimestamp'`
- Verify configuration: `helm get values todo-app`
