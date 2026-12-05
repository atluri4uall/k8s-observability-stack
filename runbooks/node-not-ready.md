# NodeNotReady

```bash
kubectl describe node <node>                # Conditions: MemoryPressure, DiskPressure, PIDPressure
kubectl get pods -A -o wide --field-selector spec.nodeName=<node>
```
- On EKS with Karpenter: a Spot interruption or consolidation can take a node away. Check the Karpenter logs. If it's replacing the node, the pods will reschedule.
- Kubelet down or disk full: cordon and drain, then replace the node: `kubectl cordon <node> && kubectl drain <node> --ignore-daemonsets --delete-emptydir-data`.
