#!/bin/bash
# Quick Deploy - Run these commands in Ubuntu terminal

# 1. Navigate to project
cd /mnt/c/Users/ALI/Desktop/hack2phase4

# 2. Load images into Minikube
echo "Loading images into Minikube..."
minikube image load todo-backend:latest
minikube image load todo-frontend:latest

# 3. Verify images
echo "Verifying images..."
minikube image ls | grep todo

# 4. Deploy with Helm
echo "Deploying with Helm..."
cd todo-chatbot
helm install todo-app . --namespace default

# 5. Check status
echo "Checking deployment status..."
kubectl get pods -w
