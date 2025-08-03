#!/bin/bash

# Deploy Nexus to Kubernetes
set -e

echo "🚀 Deploying Nexus Repository Manager to Kubernetes..."

# Check if kubectl is available
if ! command -v kubectl &> /dev/null; then
    echo "❌ kubectl is not installed or not in PATH"
    exit 1
fi

# Check if cluster is accessible
if ! kubectl cluster-info &> /dev/null; then
    echo "❌ Cannot connect to Kubernetes cluster"
    exit 1
fi

echo "✅ Kubernetes cluster is accessible"

# Apply manifests in order
echo "📦 Creating namespace..."
kubectl apply -f namespace.yaml

# Wait for namespace to be ready
echo "⏳ Waiting for namespace to be ready..."
kubectl wait --for=condition=Ready namespace/nexus --timeout=30s

echo "🔐 Creating secret..."
kubectl apply -f secret.yaml

echo "⚙️  Creating configmap..."
kubectl apply -f configmap.yaml

echo "💾 Creating persistent volume claim..."
kubectl apply -f pvc.yaml

echo "🚀 Creating deployment..."
kubectl apply -f deployment.yaml

echo "🌐 Creating service..."
kubectl apply -f service.yaml

echo "🔗 Creating ingress..."
kubectl apply -f ingress.yaml

echo "⏳ Waiting for deployment to be ready..."
kubectl wait --for=condition=available --timeout=300s deployment/nexus -n nexus

echo "✅ Nexus deployment completed successfully!"
echo ""
echo "📋 Deployment Status:"
kubectl get pods,svc,pvc -n nexus

echo ""
echo "🌍 Access Nexus:"
echo "  - Web UI: http://nexus.local (or port-forward: kubectl port-forward svc/nexus-service 8081:8081 -n nexus)"
echo "  - Default credentials: admin / admin123"
echo "  - Docker registry: docker.nexus.local"
echo ""
echo "📊 To view logs:"
echo "  kubectl logs -f deployment/nexus -n nexus"
