# 🚀 DEPLOYMENT COMMANDS - Todo App on Minikube

## Prerequisites Check
✅ Minikube running
✅ Docker images built (todo-frontend:latest, todo-backend:latest)
✅ Helm installed

---

## Step-by-Step Deployment

### 1. Navigate to Project Directory
```bash
cd C:\Users\ALI\Desktop\hack2phase4
```

### 2. Load Docker Images into Minikube

**Option A: Use Minikube's Docker Environment (Recommended)**
```bash
# Point your shell to Minikube's Docker daemon
eval $(minikube docker-env)

# Verify images are available
docker images | grep todo
```

**Option B: Load Images Directly**
```bash
minikube image load todo-frontend:latest
minikube image load todo-backend:latest

# Verify
minikube ssh docker images | grep todo
```

### 3. Deploy with Helm
```bash
# Install the application
helm install todo-app ./todo-chatbot

# Expected output:
# NAME: todo-app
# LAST DEPLOYED: ...
# NAMESPACE: default
# STATUS: deployed
# REVISION: 1
```

### 4. Watch Deployment Progress
```bash
# Watch pods starting up
kubectl get pods -w

# Wait until both pods show "Running" status:
# NAME                                          READY   STATUS    RESTARTS   AGE
# todo-app-todo-chatbot-backend-xxx             1/1     Running   0          30s
# todo-app-todo-chatbot-frontend-xxx            1/1     Running   0          30s
```

### 5. Verify Services
```bash
# Check services are created
kubectl get services

# Expected output:
# NAME                              TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)          AGE
# todo-app-todo-chatbot-backend     NodePort    10.x.x.x        <none>        7860:30860/TCP   1m
# todo-app-todo-chatbot-frontend    NodePort    10.x.x.x        <none>        3000:30080/TCP   1m
```

### 6. Access the Application

**Frontend:**
```bash
# Direct URL
http://localhost:30080

# Or use Minikube service command
minikube service todo-app-todo-chatbot-frontend
```

**Backend API:**
```bash
# Direct URL
http://localhost:30860

# Or use Minikube service command
minikube service todo-app-todo-chatbot-backend

# Test health endpoint
curl http://localhost:30860/health
```

---

## Verification Commands

### Check Pod Status
```bash
kubectl get pods
kubectl describe pod <pod-name>
```

### View Logs
```bash
# Frontend logs
kubectl logs -l app.kubernetes.io/component=frontend -f

# Backend logs
kubectl logs -l app.kubernetes.io/component=backend -f

# All logs
kubectl logs -l app.kubernetes.io/instance=todo-app -f
```

### Check Secrets
```bash
kubectl get secrets
kubectl describe secret todo-app-todo-chatbot-secrets
```

### View Events
```bash
kubectl get events --sort-by=.metadata.creationTimestamp
```

---

## Troubleshooting

### Issue: ImagePullBackOff
**Solution:**
```bash
# Reload images into Minikube
eval $(minikube docker-env)
docker images | grep todo

# If images missing, rebuild them
cd frontend && docker build -t todo-frontend:latest .
cd ../backend && docker build -t todo-backend:latest .
```

### Issue: Pods CrashLoopBackOff
**Solution:**
```bash
# Check logs for errors
kubectl logs <pod-name>

# Check pod details
kubectl describe pod <pod-name>

# Common causes:
# - Database connection issues
# - Missing environment variables
# - Port conflicts
```

### Issue: Service Not Accessible
**Solution:**
```bash
# Check if pods are ready
kubectl get pods

# Check service endpoints
kubectl get endpoints

# Use port-forward as alternative
kubectl port-forward svc/todo-app-todo-chatbot-frontend 3000:3000
kubectl port-forward svc/todo-app-todo-chatbot-backend 7860:7860
```

### Issue: Database Connection Failed
**Solution:**
```bash
# Verify DATABASE_URL in secrets
kubectl get secret todo-app-todo-chatbot-secrets -o jsonpath='{.data.database-url}' | base64 -d

# Check backend logs for connection errors
kubectl logs -l app.kubernetes.io/component=backend
```

---

## Update Deployment

### After Code Changes
```bash
# Rebuild images
cd frontend && docker build -t todo-frontend:latest .
cd ../backend && docker build -t todo-backend:latest .

# Reload into Minikube
eval $(minikube docker-env)
docker images | grep todo

# Upgrade Helm release
helm upgrade todo-app ./todo-chatbot

# Or force pod restart
kubectl rollout restart deployment/todo-app-todo-chatbot-frontend
kubectl rollout restart deployment/todo-app-todo-chatbot-backend
```

### After Configuration Changes
```bash
# Edit values.yaml, then upgrade
helm upgrade todo-app ./todo-chatbot

# Watch rollout
kubectl rollout status deployment/todo-app-todo-chatbot-frontend
kubectl rollout status deployment/todo-app-todo-chatbot-backend
```

---

## Cleanup

### Uninstall Application
```bash
# Remove Helm release
helm uninstall todo-app

# Verify cleanup
kubectl get all
kubectl get secrets
```

### Complete Cleanup
```bash
# Uninstall and delete namespace
helm uninstall todo-app
kubectl delete namespace default --dry-run=client  # Don't actually delete default!

# Or delete specific resources
kubectl delete deployment,service,secret -l app.kubernetes.io/instance=todo-app
```

---

## Useful Commands Reference

```bash
# Helm commands
helm list                                    # List releases
helm status todo-app                         # Check release status
helm get values todo-app                     # View values
helm history todo-app                        # View release history
helm rollback todo-app                       # Rollback to previous version

# Kubectl commands
kubectl get all                              # List all resources
kubectl get pods -o wide                     # Detailed pod info
kubectl top pods                             # Resource usage
kubectl exec -it <pod-name> -- /bin/sh      # Shell into pod

# Minikube commands
minikube status                              # Check Minikube status
minikube service list                        # List all services
minikube dashboard                           # Open Kubernetes dashboard
minikube logs                                # View Minikube logs
```

---

## Next Steps

1. ✅ Deploy the application
2. ✅ Verify pods are running
3. ✅ Access frontend at http://localhost:30080
4. ✅ Test backend API at http://localhost:30860
5. ✅ Create a test user and todo items
6. ✅ Monitor logs for any errors

---

## Support

If you encounter issues:
1. Check pod logs: `kubectl logs <pod-name>`
2. Check events: `kubectl get events --sort-by=.metadata.creationTimestamp`
3. Verify images: `minikube ssh docker images | grep todo`
4. Check Minikube: `minikube status`

For detailed troubleshooting, see `DEPLOYMENT.md`
