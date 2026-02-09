# Quick Start - Deploy Todo App to Minikube

## Step 1: Load Images into Minikube

```bash
# Option A: Use Minikube's Docker daemon
eval $(minikube docker-env)
docker images | grep todo

# Option B: Load images directly
minikube image load todo-frontend:latest
minikube image load todo-backend:latest

# Verify images are loaded
minikube ssh docker images | grep todo
```

## Step 2: Deploy with Helm

```bash
# From project root directory
cd C:\Users\ALI\Desktop\hack2phase4

# Install the application
helm install todo-app ./todo-chatbot

# Watch the deployment
kubectl get pods -w
```

## Step 3: Access the Application

### Frontend
```bash
# Access via NodePort
http://localhost:30080

# Or use Minikube service
minikube service todo-app-todo-chatbot-frontend
```

### Backend API
```bash
# Access via NodePort
http://localhost:30860

# Or use Minikube service
minikube service todo-app-todo-chatbot-backend
```

## Step 4: Verify Everything is Running

```bash
# Check pods
kubectl get pods

# Check services
kubectl get services

# View logs
kubectl logs -l app.kubernetes.io/component=frontend -f
kubectl logs -l app.kubernetes.io/component=backend -f
```

## Common Commands

```bash
# Upgrade deployment after changes
helm upgrade todo-app ./todo-chatbot

# Uninstall
helm uninstall todo-app

# Debug
kubectl describe pods
kubectl get events --sort-by=.metadata.creationTimestamp
```

## Troubleshooting

### ImagePullBackOff Error
```bash
# Reload images
eval $(minikube docker-env)
docker images | grep todo
```

### Pods Not Starting
```bash
kubectl describe pod <pod-name>
kubectl logs <pod-name>
```

### Service Not Accessible
```bash
# Check if Minikube tunnel is needed (for LoadBalancer)
minikube tunnel

# Or use port-forward
kubectl port-forward svc/todo-app-todo-chatbot-frontend 3000:3000
kubectl port-forward svc/todo-app-todo-chatbot-backend 7860:7860
```
