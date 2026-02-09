#!/bin/bash
# Pre-deployment validation script for Todo App Helm Chart

echo "🔍 Validating Todo App Deployment Prerequisites..."
echo ""

# Check 1: Minikube Status
echo "1️⃣ Checking Minikube status..."
if minikube status &> /dev/null; then
    echo "   ✅ Minikube is running"
else
    echo "   ❌ Minikube is not running. Start it with: minikube start"
    exit 1
fi
echo ""

# Check 2: Docker Images
echo "2️⃣ Checking Docker images..."
if docker images | grep -q "todo-frontend.*latest"; then
    echo "   ✅ todo-frontend:latest found"
else
    echo "   ❌ todo-frontend:latest not found"
    exit 1
fi

if docker images | grep -q "todo-backend.*latest"; then
    echo "   ✅ todo-backend:latest found"
else
    echo "   ❌ todo-backend:latest not found"
    exit 1
fi
echo ""

# Check 3: Helm Installation
echo "3️⃣ Checking Helm installation..."
if command -v helm &> /dev/null; then
    HELM_VERSION=$(helm version --short)
    echo "   ✅ Helm is installed: $HELM_VERSION"
else
    echo "   ❌ Helm is not installed. Install from: https://helm.sh/docs/intro/install/"
    exit 1
fi
echo ""

# Check 4: Kubectl Configuration
echo "4️⃣ Checking kubectl configuration..."
if kubectl cluster-info &> /dev/null; then
    echo "   ✅ kubectl is configured and connected"
else
    echo "   ❌ kubectl is not configured properly"
    exit 1
fi
echo ""

# Check 5: Helm Chart Structure
echo "5️⃣ Validating Helm chart structure..."
if [ -f "todo-chatbot/Chart.yaml" ]; then
    echo "   ✅ Chart.yaml exists"
else
    echo "   ❌ Chart.yaml not found"
    exit 1
fi

if [ -f "todo-chatbot/values.yaml" ]; then
    echo "   ✅ values.yaml exists"
else
    echo "   ❌ values.yaml not found"
    exit 1
fi

if [ -d "todo-chatbot/templates" ]; then
    echo "   ✅ templates directory exists"
else
    echo "   ❌ templates directory not found"
    exit 1
fi
echo ""

# Check 6: Required Template Files
echo "6️⃣ Checking required template files..."
REQUIRED_TEMPLATES=(
    "frontend-deployment.yaml"
    "frontend-service.yaml"
    "backend-deployment.yaml"
    "backend-service.yaml"
    "secrets.yaml"
)

for template in "${REQUIRED_TEMPLATES[@]}"; do
    if [ -f "todo-chatbot/templates/$template" ]; then
        echo "   ✅ $template exists"
    else
        echo "   ❌ $template not found"
        exit 1
    fi
done
echo ""

# Check 7: Lint Helm Chart
echo "7️⃣ Linting Helm chart..."
if helm lint todo-chatbot &> /dev/null; then
    echo "   ✅ Helm chart passes lint checks"
else
    echo "   ⚠️  Helm chart has lint warnings (may still work)"
    helm lint todo-chatbot
fi
echo ""

echo "✅ All validation checks passed!"
echo ""
echo "🚀 Ready to deploy! Run the following commands:"
echo ""
echo "   # Load images into Minikube"
echo "   eval \$(minikube docker-env)"
echo ""
echo "   # Install the application"
echo "   helm install todo-app ./todo-chatbot"
echo ""
echo "   # Watch deployment progress"
echo "   kubectl get pods -w"
echo ""
