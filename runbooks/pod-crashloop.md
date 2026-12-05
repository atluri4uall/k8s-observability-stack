# PodCrashLooping

```bash
kubectl -n <ns> describe pod <pod>          # Last State, Reason (OOMKilled? Error?), Events
kubectl -n <ns> logs <pod> --previous       # logs from the crashed container
```
- **OOMKilled:** raise the memory limit or find the leak (container_memory_working_set_bytes over time).
- **Error / exit code 1:** read the previous logs. Usually bad config, a missing Secret, or a dependency that's down.
- **Failing liveness probe:** check whether the probe is too strict (timeout, initialDelaySeconds) rather than the app being broken.
