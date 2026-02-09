#!/bin/bash
# Complete Minikube Deployment Script
# Run this script in your Ubuntu terminal where Minikube is running

set -e

echo "=========================================="
echo "Todo App - Minikube Deployment"
echo "=========================================="
echo ""

# Change to project directory
PROJECT_DIR="/mnt/c/Users/ALI/Desktop/hack2phase4"
cd "$PROJECT_DIR"

echo "✓ Current directory: $(pwd)"
echo ""

# Step 1: Check if tar files exist, if not create them
echo "Step 1: Preparing Docker images..."
if [ ! -f "todo-backend.tar" ]; then
    echo "  Creating todo-backend.tar..."
    docker save todo-backend:latest -o todo-backend.tar
fi

if [ ! -f "todo-frontend.tar" ]; then
    echo "  Creating todo-frontend.tar..."
    docker save todo-frontend:latest -o todo-frontend.tar
fi
echo "✓ Docker image tar files ready"
echo ""

# Step 2: Load images into Minikube
echo "Step 2: Loading images into Minikube..."
minikube image load todo-backend.tar
minikube image load todo-frontend.tar
echo "✓ Images loaded into Minikube"
echo ""

# Step 3: Verify images
echo "Step 3: Verifying images in Minikube..."
minikube image ls | grep todo
echo ""

# Step 4: Deploy with Helm
echo "Step 4: Deploying application with Helm..."
cd todo-chatbot
helm install todo-app . --namespace default
echo "✓ Helm deployment initiated"
echo ""

# Step 5: Wait for pods to be ready
echo "Step 5: Waiting for pods to be ready (this may take a few minutes)..."
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=todo-chatbot --timeout=300s || true
echo ""

# Step 6: Show deployment status
echo "=========================================="
echo "Deployment Status"
echo "=========================================="
echo ""

echo "Pods:"
kubectl get pods -l app.kubernetes.io/name=todo-chatbot
echo ""

echo "Services:"
kubectl get svc -l app.kubernetes.io/name=todo-chatbot
echo ""

# Step 7: Get access information
MINIKUBE_IP=$(minikube ip)
echo "=========================================="
echo "Access Information"
echo "=========================================="
echo ""
echo "Frontend URL: http://$MINIKUBE_IP:30080"
echo "Backend URL:  http://$MINIKUBE_IP:30400"
echo "Backend Health: http://$MINIKUBE_IP:30400/health"
echo "Backend API Docs: http://$MINIKUBE_IP:30400/docs"
echo ""

# Step 8: Test backend health
echo "Testing backend health endpoint..."
sleep 5
curl -s "http://$MINIKUBE_IP:30400/health" && echo "" || echo "Backend not ready yet, please wait..."
echo ""

echo "=========================================="
echo "Deployment Complete!"
echo "=========================================="
echo ""
echo "Useful commands:"
echo "  View logs (backend):  kubectl logs -l app.kubernetes.io/component=backend -f"
echo "  View logs (frontend): kubectl logs -l app.kubernetes.io/component=frontend -f"
echo "  Check pods:           kubectl get pods"
echo "  Check services:       kubectl get svc"
echo "  Uninstall:            helm uninstall todo-app"
echo ""
