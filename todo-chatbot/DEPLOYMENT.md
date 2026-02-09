# Todo Application - Helm Chart Deployment Guide

## Prerequisites

1. **Minikube** running:
   ```bash
   minikube status
   ```

2. **Docker images** built:
   ```bash
   docker images | grep todo
   ```
   You should see:
   - `todo-frontend:latest`
   - `todo-backend:latest`

3. **Helm** installed:
   ```bash
   helm version
   ```

## Deployment Steps

### 1. Load Docker Images into Minikube

Since we're using local images, you need to make them available to Minikube:

```bash
# Point your shell to Minikube's Docker daemon
eval $(minikube docker-env)

# Rebuild or tag your images (if needed)
docker images | grep todo

# Verify images are available in Minikube
minikube ssh docker images | grep todo
```

**Alternative method** (if above doesn't work):
```bash
minikube image load todo-frontend:latest
minikube image load todo-backend:latest
```

### 2. Install the Helm Chart

From the project root directory:

```bash
# Install the chart
helm install todo-app ./todo-chatbot

# Or upgrade if already installed
helm upgrade --install todo-app ./todo-chatbot
```

### 3. Verify Deployment

```bash
# Check pods status
kubectl get pods

# Check services
kubectl get services

# View detailed pod information
kubectl describe pods
```

### 4. Access the Application

#### Option A: Using NodePort (Recommended for Minikube)

The services are exposed via NodePort:
- **Frontend**: http://localhost:30080
- **Backend**: http://localhost:30860

If you're on Windows/Mac with Minikube, you may need to use:
```bash
minikube service todo-app-todo-chatbot-frontend
minikube service todo-app-todo-chatbot-backend
```

#### Option B: Using Port Forwarding

```bash
# Forward frontend
kubectl port-forward svc/todo-app-todo-chatbot-frontend 3000:3000

# Forward backend (in another terminal)
kubectl port-forward svc/todo-app-todo-chatbot-backend 7860:7860
```

Then access:
- Frontend: http://localhost:3000
- Backend: http://localhost:7860

### 5. View Logs

```bash
# Frontend logs
kubectl logs -l app.kubernetes.io/component=frontend -f

# Backend logs
kubectl logs -l app.kubernetes.io/component=backend -f

# All pods
kubectl logs -l app.kubernetes.io/instance=todo-app -f
```

## Configuration

### Environment Variables

All sensitive data is stored in Kubernetes Secrets. To update:

```bash
# Edit values.yaml with your configuration
# Then upgrade the release
helm upgrade todo-app ./todo-chatbot
```

### Resource Limits

Current resource allocation:
- **Frontend**: 250m CPU / 256Mi RAM (requests), 500m CPU / 512Mi RAM (limits)
- **Backend**: 500m CPU / 512Mi RAM (requests), 1000m CPU / 1Gi RAM (limits)

Adjust in `values.yaml` if needed.

## Troubleshooting

### Pods Not Starting

```bash
# Check pod status
kubectl get pods

# Describe pod for events
kubectl describe pod <pod-name>

# Check if images are available
minikube ssh docker images | grep todo
```

### ImagePullBackOff Error

This means Kubernetes can't find the local images. Solutions:

1. **Reload images into Minikube**:
   ```bash
   eval $(minikube docker-env)
   docker images | grep todo
   ```

2. **Verify imagePullPolicy**:
   Should be `Never` in `values.yaml` for local images

3. **Rebuild images in Minikube context**:
   ```bash
   eval $(minikube docker-env)
   cd frontend && docker build -t todo-frontend:latest .
   cd ../backend && docker build -t todo-backend:latest .
   ```

### Service Not Accessible

```bash
# Check service endpoints
kubectl get endpoints

# Check if pods are ready
kubectl get pods

# Test service internally
kubectl run -it --rm debug --image=busybox --restart=Never -- wget -O- http://todo-app-todo-chatbot-backend:7860/health
```

### Database Connection Issues

Check backend logs:
```bash
kubectl logs -l app.kubernetes.io/component=backend
```

Verify DATABASE_URL in secrets:
```bash
kubectl get secret todo-app-todo-chatbot-secrets -o jsonpath='{.data.database-url}' | base64 -d
```

## Uninstall

```bash
# Remove the Helm release
helm uninstall todo-app

# Verify cleanup
kubectl get all
```

## Useful Commands

```bash
# List Helm releases
helm list

# Get Helm values
helm get values todo-app

# Dry run to see what would be deployed
helm install todo-app ./todo-chatbot --dry-run --debug

# Template rendering (see generated YAML)
helm template todo-app ./todo-chatbot

# Rollback to previous version
helm rollback todo-app

# View release history
helm history todo-app
```

## Production Considerations

For production deployment, update `values.yaml`:

1. Change `imagePullPolicy` from `Never` to `IfNotPresent` or `Always`
2. Use proper image registry (e.g., Docker Hub, ECR, GCR)
3. Enable Ingress instead of NodePort
4. Add proper resource limits based on load testing
5. Enable HPA (Horizontal Pod Autoscaler)
6. Use external secrets management (e.g., Sealed Secrets, External Secrets Operator)
7. Add network policies for security
8. Configure persistent volumes if needed

## Support

For issues or questions:
1. Check pod logs: `kubectl logs <pod-name>`
2. Check events: `kubectl get events --sort-by=.metadata.creationTimestamp`
3. Verify Minikube status: `minikube status`
