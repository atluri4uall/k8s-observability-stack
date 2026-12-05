# LatencySLOBreach

**What it means:** fewer than 95% of requests completed within 300ms over the last 10 minutes.

1. Dashboard: compare p95 and p99. If only p99 moved, look for one slow dependency or a noisy neighbour; if both moved, look at saturation.
2. Saturation: CPU throttling (`container_cpu_cfs_throttled_periods_total`), memory near the limit, HPA at max replicas.
3. Traces: in Tempo, search `{ resource.service.name = "<service>" && duration > 300ms }` and find the slowest span.
4. Fix: scale out (raise HPA max or let Karpenter add nodes), raise CPU limits if throttled, or roll back a slow release.
