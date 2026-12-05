# ErrorBudgetBurnFast / Medium / Slow

**What it means:** the service is returning 5xx errors faster than its 99.9% SLO allows. Fast and Medium page, because the monthly budget will run out in days. Slow opens a ticket.

## First 5 minutes
1. Open the SLO Overview dashboard for the service (link in the alert). Is the error ratio still climbing, flat, or recovering?
2. Check what changed:
   ```bash
   kubectl -n <ns> rollout history deploy/<service>
   argocd app history <service>
   ```
   A deploy in the last hour is the most likely cause. Roll back first, investigate after:
   ```bash
   kubectl -n <ns> rollout undo deploy/<service>
   ```
3. In Grafana Explore → Loki, filter the service's error logs:
   `{namespace="<ns>", app="<service>"} |= "error" | json | level="error"`
   Click a `trace_id` to open the failing request in Tempo and see which downstream call failed.

## If it isn't a deploy
- Downstream dependency failing? Check the Tempo service map for red edges.
- Pods restarting or OOMKilled? `kubectl -n <ns> get pods` and `kubectl describe pod`.
- Node problems? Check NodeNotReady alerts. Inhibition rules may have hidden pod alerts.

## After
Write up the timeline, the error budget used and the fix. If the budget is spent for the month, pause feature releases for the service until it recovers.
