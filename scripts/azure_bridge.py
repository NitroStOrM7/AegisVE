#!/usr/bin/env python3
"""Proxmox -> Azure Hybrid Telemetry & Event Grid SOAR Bridge."""

import datetime
import json
import os
import time
import urllib.request
import uuid

DASHBOARD_URL = os.environ["DASHBOARD_URL"].rstrip("/")
INGEST_KEY = os.environ["AEGIS_INGEST_KEY"]
EG_ENDPOINT = os.environ["EVENTGRID_ENDPOINT"]
EG_KEY = os.environ["EVENTGRID_KEY"]

LOGS = {
    "ebpf": "/var/log/xai-ebpf-synth.jsonl",
    "soar": "/var/log/soar-responder.jsonl",
}


def post_json(url, payload, headers):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status
    except Exception as e:
        print(f"POST {url} failed: {e}", flush=True)
        return 0


def parse_line(source, line):
    try:
        raw = json.loads(line)
    except json.JSONDecodeError:
        raw = {"line": line}
    score = raw.get("score", raw.get("anomaly_score", raw.get("mse", 0)))
    try:
        score = round(float(score), 2) if score else 0
    except (ValueError, TypeError):
        score = 0
    xai = (
        (raw.get("xai_justification") or {}).get("features")
        or raw.get("attribution")
        or raw.get("xai")
        or raw.get("features")
        or raw.get("top_features")
    )
    return {
        "source": source,
        "event": raw.get("event", raw.get("action", "EVENT")),
        "score": score,
        "xai": xai if isinstance(xai, dict) else None,
        "time": str(raw.get("timestamp", raw.get("ts", "")))[-8:],
        "raw": raw,
    }


def forward_event(item):
    post_json(f"{DASHBOARD_URL}/api/ingest", item, {"X-Aegis-Key": INGEST_KEY})
    ev_name = str(item.get("event", "")).upper()
    if item["score"] >= 30.0 or any(k in ev_name for k in ("CONTAIN", "KILL", "SNAPSHOT")):
        eg_event = [{
            "id": str(uuid.uuid4()),
            "eventType": "AegisVE.ContainmentTriggered",
            "subject": f"proxmox/aegisve/{item['source']}",
            "eventTime": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "data": item,
            "dataVersion": "1.0",
        }]
        status = post_json(EG_ENDPOINT, eg_event, {"aeg-sas-key": EG_KEY})
        print(f"Published containment event to Event Grid (HTTP {status})", flush=True)


def main():
    offsets = {}
    for source, path in LOGS.items():
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                lines = [l.strip() for l in f if l.strip()][-10:]
                offsets[source] = f.tell()
            for line in lines:
                forward_event(parse_line(source, line))
        else:
            offsets[source] = 0

    while True:
        for source, path in LOGS.items():
            if not os.path.exists(path):
                continue
            size = os.path.getsize(path)
            if size < offsets[source]:
                offsets[source] = 0
            if size > offsets[source]:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    f.seek(offsets[source])
                    for line in f:
                        line = line.strip()
                        if line:
                            forward_event(parse_line(source, line))
                    offsets[source] = f.tell()
        time.sleep(1)


if __name__ == "__main__":
    main()
