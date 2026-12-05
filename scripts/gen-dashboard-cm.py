#!/usr/bin/env python3
"""Wrap dashboards/slo-overview.json in a ConfigMap that the Grafana sidecar picks up."""
import json
import pathlib

import yaml

root = pathlib.Path(__file__).resolve().parent.parent
dash = json.loads((root / "dashboards/slo-overview.json").read_text())
cm = {
    "apiVersion": "v1",
    "kind": "ConfigMap",
    "metadata": {
        "name": "dashboard-slo-overview",
        "namespace": "monitoring",
        "labels": {"grafana_dashboard": "1"},
    },
    "data": {"slo-overview.json": json.dumps(dash, indent=2)},
}
out = root / "rules/dashboard-configmap.yaml"
out.write_text(
    "# Generated from dashboards/slo-overview.json by scripts/gen-dashboard-cm.py\n"
    + yaml.safe_dump(cm, sort_keys=False, width=1000)
)
print(f"wrote {out}")
