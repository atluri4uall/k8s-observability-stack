# k8s-observability-stack

A GitOps-managed observability stack for Kubernetes: metrics, logs and traces in one place, with SLO-based alerting instead of threshold noise.

I built this as a reference for how I set up observability on a cluster. It mirrors the approach I take at work (one collection layer, SLOs that page on user impact, a runbook link on every alert), using only open-source components.

## Components

| Signal | Tool | Installed by |
|---|---|---|
| Metrics | Prometheus (kube-prometheus-stack) | ArgoCD + Helm |
| Dashboards | Grafana, with Prometheus, Loki and Tempo data sources wired up | kube-prometheus-stack |
| Alert routing | Alertmanager (severity-based routing, inhibition rules) | kube-prometheus-stack |
| Logs | Loki (single-binary mode for small clusters) | ArgoCD + Helm |
| Traces | Tempo | ArgoCD + Helm |
| Collection | OpenTelemetry Collector (DaemonSet for logs and node data, Deployment as an OTLP gateway for app traces) | ArgoCD + Helm |

## Layout

```
argocd/
  root-app.yaml          # app-of-apps: point ArgoCD at argocd/apps and it installs everything
  apps/                  # one ArgoCD Application per component
values/                  # Helm values per component
rules/
  slo-recording.yaml     # SLI recording rules (availability, latency)
  slo-alerts.yaml        # multi-window, multi-burn-rate SLO alerts
  platform-alerts.yaml   # node, pod and PVC alerts that matter
dashboards/
  slo-overview.json      # error budget remaining, burn rate, latency p95/p99
runbooks/                # one runbook per alert, linked from the alert annotation
demo-app/                # small instrumented app to generate real metrics and traces
scripts/kind-up.sh       # local cluster + ArgoCD in one command
```

## SLO alerting

`rules/slo-alerts.yaml` follows the multi-window, multi-burn-rate method from the Google SRE Workbook for a 99.9% availability SLO:

| Severity | Burn rate | Windows | Budget used if it continues |
|---|---|---|---|
| page | 14.4x | 1h and 5m | 2% in 1 hour |
| page | 6x | 6h and 30m | 5% in 6 hours |
| ticket | 1x | 3d and 6h | 10% in 3 days |

The short window stops an alert from firing long after the problem is fixed; the long window stops a brief blip from paging anyone. Every alert carries `runbook_url`, `dashboard_url` and a `service` label so Alertmanager can route it to the owning team.

## Quick start (local)

Requires Docker, kind, kubectl and Helm.

```bash
./scripts/kind-up.sh
kubectl -n argocd get applications          # wait until all are Synced/Healthy
kubectl -n monitoring port-forward svc/kube-prometheus-stack-grafana 3000:80
```

Open http://localhost:3000 (admin / the password printed by the script) and load the **SLO Overview** dashboard. Run `kubectl apply -f demo-app/k8s.yaml` to generate traffic, then `kubectl -n demo set env deploy/demo ERROR_RATE=0.05` to burn error budget and watch the alerts fire.

## Using it on a real cluster

Fork the repo, change `repoURL` in `argocd/root-app.yaml` to your fork, and apply that one file. Move the Grafana admin password to a Secret managed by External Secrets or Sealed Secrets, and give Loki and Tempo object storage (S3/GCS) instead of the local filesystem.
