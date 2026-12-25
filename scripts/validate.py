#!/usr/bin/env python3
"""Check that every dashboard is a valid Git Sync resource."""
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent / "dashboards"
required = {"server-overview", "containers-overview", "external-uptime"}
datasources = {"prometheus", "lewo-loki", "lewo-tempo", "-- Grafana --"}
forbidden = re.compile(r"monitoring_public_|vault_|bottoken|\{%|last\.international|lewo\.app")
errors = []
seen = set()


def datasource_uids(node):
    if isinstance(node, dict):
        source = node.get("datasource")
        if isinstance(source, dict):
            yield source.get("uid")
        for value in node.values():
            yield from datasource_uids(value)
    elif isinstance(node, list):
        for value in node:
            yield from datasource_uids(value)


for path in sorted(root.rglob("*")):
    if path.parent != root or path.suffix != ".json":
        errors.append(f"{path.name}: only flat .json files are allowed")
        continue
    text = path.read_text(encoding="utf-8")
    try:
        data = json.loads(text)
    except ValueError as error:
        errors.append(f"{path.name}: {error}")
        continue
    spec = data.get("spec", {})
    name = data.get("metadata", {}).get("name")
    seen.add(name)
    ids = [panel.get("id") for panel in spec.get("panels", [])]
    checks = {
        "apiVersion": data.get("apiVersion") == "dashboard.grafana.app/v1",
        "kind": data.get("kind") == "Dashboard",
        "name, uid and file name must match": bool(name) and name == spec.get("uid") == path.stem,
        "name is longer than 40": len(name or "") <= 40,
        "metadata may hold only the name": set(data.get("metadata", {})) == {"name"},
        "status must be absent": "status" not in data,
        "spec.id must be null": spec.get("id") is None,
        "editable must be false": spec.get("editable") is False,
        "panel ids must be unique": bool(ids) and len(ids) == len(set(ids)),
        "unknown datasource": set(datasource_uids(spec)) <= datasources,
        "forbidden text": not forbidden.search(text),
    }
    errors += [f"{path.name}: {label}" for label, passed in checks.items() if not passed]

errors += [f"missing dashboard {name}" for name in sorted(required - seen)]
uptime = root / "external-uptime.json"
if uptime.exists():
    text = uptime.read_text(encoding="utf-8")
    errors += [f"external-uptime.json: no {probe} selector" for probe in ("homepage", "healthz")
               if f'probe=\\"{probe}\\"' not in text]

print("\n".join(errors) or f"OK: {len(seen)} dashboards")
sys.exit(bool(errors))
