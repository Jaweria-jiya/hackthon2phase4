#!/bin/bash
# Local Minikube Deployment Script for Todo Application

set -e

echo "🚀 Starting Todo Application Deployment to Minikube..."

# Check if Minikube is running
if ! minikube status &>/dev/null; then
    echo "❌ Minikube is not running. Please start it first with: minikube start"
    exit 1
fi

echo "✅ Minikube is running"

# Load Docker images into Minikube
echo "📦 Loading Docker images into Minikube..."
minikube image load todo-backend:latest
minikube image load todo-frontend:latest

echo "✅ Images loaded successfully"

# Verify images are in Minikube
echo "🔍 Verifying images in Minikube..."
minikube image ls | grep todo

# Deploy with Helm
echo "📊 Deploying application with Helm..."
helm install todo-app . --namespace default

echo "⏳ Waiting for pods to be ready..."
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=todo-chatbot --timeout=300s

# Get deployment status
echo "📋 Deployment Status:"
kubectl get pods -l app.kubernetes.io/name=todo-chatbot
kubectl get services -l app.kubernetes.io/name=todo-chatbot

# Get access URLs
echo ""
echo "🌐 Access URLs:"
echo "Frontend: http://$(minikube ip):30080"
echo "Backend:  http://$(minikube ip):30400"
echo ""
echo "Or use port forwarding:"
echo "  kubectl port-forward svc/todo-app-todo-chatbot-frontend 3000:3000"
echo "  kubectl port-forward svc/todo-app-todo-chatbot-backend 4000:4000"
echo ""
echo "✅ Deployment complete!"
