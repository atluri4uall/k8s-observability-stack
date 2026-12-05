#!/usr/bin/env bash
# Local cluster + ArgoCD + the whole stack. Needs docker, kind, kubectl, helm.
set -euo pipefail

CLUSTER=${CLUSTER:-obs}
ARGOCD_VERSION=${ARGOCD_VERSION:-v2.13.1}

kind get clusters | grep -qx "$CLUSTER" || kind create cluster --name "$CLUSTER"

kubectl create namespace argocd --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -n argocd --server-side \
  -f "https://raw.githubusercontent.com/argoproj/argo-cd/${ARGOCD_VERSION}/manifests/install.yaml"
kubectl -n argocd rollout status deploy/argocd-repo-server --timeout=180s

kubectl apply -f "$(dirname "$0")/../argocd/root-app.yaml"

docker build -t demo-app:local "$(dirname "$0")/../demo-app"
kind load docker-image demo-app:local --name "$CLUSTER"

echo "Waiting for Grafana..."
until kubectl -n monitoring get secret kube-prometheus-stack-grafana >/dev/null 2>&1; do sleep 5; done
echo "Grafana admin password:"
kubectl -n monitoring get secret kube-prometheus-stack-grafana -o jsonpath='{.data.admin-password}' | base64 -d; echo
