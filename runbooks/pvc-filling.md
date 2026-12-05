# PersistentVolumeFillingUp

1. Find what is growing: `kubectl -n <ns> exec <pod> -- du -sh /data/* | sort -h`
2. For Prometheus, Loki or Kafka: lower retention or add storage.
3. Expand the volume if the StorageClass allows it (`allowVolumeExpansion: true`): edit the PVC's `spec.resources.requests.storage`.
