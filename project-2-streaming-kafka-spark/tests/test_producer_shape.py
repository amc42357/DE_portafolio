from __future__ import annotations

import json


def test_event_json_roundtrip():
    event = {
        "event_ts": "2024-01-01T00:00:00+00:00",
        "city": "Berlin",
        "lat": 52.52,
        "lon": 13.405,
        "temperature_c": 5.0,
        "humidity_pct": 80.0,
    }
    raw = json.dumps(event, ensure_ascii=False).encode("utf-8")
    back = json.loads(raw.decode())
    assert back["city"] == "Berlin"
