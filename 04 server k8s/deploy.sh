#!/bin/bash
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MANIFESTS_DIR="${DIR}/manifests"

echo "=== Deploying NeuralForgeAI Control Stack to Kubernetes ==="

echo "[1/3] Ensuring namespace 'train-service' exists..."
kubectl create namespace train-service --dry-run=client -o yaml | kubectl apply -f -

echo "[2/3] Verifying secret 'train-service-secrets' exists in 'train-service'..."
if ! kubectl -n train-service get secret/train-service-secrets >/dev/null 2>&1; then
    echo "[ERROR] Required secret 'secret/train-service-secrets' not found in namespace 'train-service'."
    echo "        Create or apply '03-secrets.template.yaml' (populated with real cluster credentials) before deploying."
    exit 1
fi

echo "[3/3] Applying ConfigMap and Control Stack Deployments..."
kubectl apply -f "${MANIFESTS_DIR}/01-configmap.yaml"
kubectl apply -f "${MANIFESTS_DIR}/02-api-deployment.yaml"
kubectl apply -f "${MANIFESTS_DIR}/03-manager-deployment.yaml"
kubectl apply -f "${MANIFESTS_DIR}/04-ui-deployment.yaml"

echo "Waiting for deployments to roll out..."
kubectl -n train-service rollout status deployment/neuralforge-api --timeout=120s
kubectl -n train-service rollout status deployment/neuralforge-manager --timeout=120s
kubectl -n train-service rollout status deployment/neuralforge-ui --timeout=120s

echo "=== Control Stack Successfully Deployed ==="
kubectl -n train-service get pods,svc -l 'app.kubernetes.io/part-of=train-service2'
