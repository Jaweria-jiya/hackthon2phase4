#!/bin/bash
# Complete deployment script for Todo App on Minikube

set -e  # Exit on error

echo "╔════════════════════════════════════════════════════════════╗"
echo "║     Todo App - Minikube Deployment Script                 ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_info() {
    echo -e "ℹ️  $1"
}

# Step 1: Check Minikube
echo "Step 1: Checking Minikube status..."
if minikube status &> /dev/null; then
    print_success "Minikube is running"
else
    print_error "Minikube is not running"
    echo "Start Minikube with: minikube start"
    exit 1
fi
echo ""

# Step 2: Check Docker images
echo "Step 2: Checking Docker images..."
if docker images | grep -q "todo-frontend.*latest"; then
    print_success "todo-frontend:latest found"
else
    print_error "todo-frontend:latest not found"
    exit 1
fi

if docker images | grep -q "todo-backend.*latest"; then
    print_success "todo-backend:latest found"
else
    print_error "todo-backend:latest not found"
    exit 1
fi
echo ""

# Step 3: Load images into Minikube
echo "Step 3: Loading images into Minikube..."
print_info "Setting Minikube Docker environment..."
eval $(minikube docker-env)

print_info "Verifying images in Minikube..."
if minikube ssh docker images | grep -q "todo-frontend"; then
    print_success "Images available in Minikube"
else
    print_warning "Images not found in Minikube, loading..."
    minikube image load todo-frontend:latest
    minikube image load todo-backend:latest
    print_success "Images loaded into Minikube"
fi
echo ""

# Step 4: Check if release already exists
echo "Step 4: Checking existing Helm releases..."
if helm list | grep -q "todo-app"; then
    print_warning "Release 'todo-app' already exists"
    read -p "Do you want to upgrade? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Upgrading existing release..."
        helm upgrade todo-app ./todo-chatbot
        print_success "Release upgraded"
    else
        print_info "Skipping deployment"
        exit 0
    fi
else
    # Step 5: Install with Helm
    echo "Step 5: Installing with Helm..."
    helm install todo-app ./todo-chatbot
    print_success "Helm chart installed"
fi
echo ""

# Step 6: Wait for pods to be ready
echo "Step 6: Waiting for pods to be ready..."
print_info "This may take a minute..."
kubectl wait --for=condition=ready pod -l app.kubernetes.io/instance=todo-app --timeout=300s

print_success "All pods are ready"
echo ""

# Step 7: Display deployment status
echo "Step 7: Deployment Status"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

echo "📦 Pods:"
kubectl get pods -l app.kubernetes.io/instance=todo-app
echo ""

echo "🌐 Services:"
kubectl get services -l app.kubernetes.io/instance=todo-app
echo ""

# Step 8: Display access information
echo "╔════════════════════════════════════════════════════════════╗"
echo "║              🎉 Deployment Successful! 🎉                  ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

print_success "Frontend URL: http://localhost:30080"
print_success "Backend URL:  http://localhost:30860"
echo ""

print_info "To view logs:"
echo "  Frontend: kubectl logs -l app.kubernetes.io/component=frontend -f"
echo "  Backend:  kubectl logs -l app.kubernetes.io/component=backend -f"
echo ""

print_info "To access via Minikube service:"
echo "  minikube service todo-app-todo-chatbot-frontend"
echo "  minikube service todo-app-todo-chatbot-backend"
echo ""

print_info "To uninstall:"
echo "  helm uninstall todo-app"
echo ""

echo "Happy coding! 🚀"
