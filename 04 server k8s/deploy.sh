#!/bin/bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MANIFESTS_DIR="${DIR}/manifests"

echo "=== Deploying NeuralForgeAI Control Stack to Kubernetes ==="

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
