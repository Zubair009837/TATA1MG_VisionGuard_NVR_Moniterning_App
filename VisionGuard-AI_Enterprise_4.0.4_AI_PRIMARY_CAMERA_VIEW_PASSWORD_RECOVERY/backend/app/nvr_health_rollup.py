"""
VisionGuard AI - Persistent NVR Health Rollup

Purpose:
    Maintain compact hourly NVR health summaries for the
    24-hour Security & Operations Audit.

Design:
    - Does NOT modify nvr_health_history.json.
    - Python 3.8 compatible.
    - Atomic writes.
    - One summary per NVR per hour.
    - Safe to run repeatedly.
"""

import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path


IST = timezone(timedelta(hours=5, minutes=30))

BASE_DIR = Path(__file__).resolve().parent

ROLLUP_FILE = BASE_DIR / "nvr_health_hourly_rollup.json"

MAX_DAYS = 90


def _load():
    if not ROLLUP_FILE.exists():
        return []

    try:
        with ROLLUP_FILE.open(
            "r",
            encoding="utf-8",
        ) as handle:
            data = json.load(handle)

        return data if isinstance(data, list) else []

    except Exception as exc:
        print(
            "[NVR ROLLUP] "
            f"Read error: {exc}"
        )
        return []


def _atomic_save(rows):
    temp_file = ROLLUP_FILE.with_name(
        ROLLUP_FILE.name + ".tmp"
    )

    with temp_file.open(
        "w",
        encoding="utf-8",
    ) as handle:

        json.dump(
            rows,
            handle,
            ensure_ascii=False,
            indent=2,
        )

        handle.flush()
        os.fsync(handle.fileno())

    os.replace(
        str(temp_file),
        str(ROLLUP_FILE),
    )


def _number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _stats(values):
    values = [
        float(value)
        for value in values
        if value is not None
    ]

    if not values:
        return {
            "min": None,
            "avg": None,
            "max": None,
        }

    return {
        "min": round(min(values), 2),
        "avg": round(
            sum(values) / len(values),
            2,
        ),
        "max": round(max(values), 2),
    }


def _hour_start(timestamp):
    dt = datetime.fromtimestamp(
        timestamp,
        IST,
    )

    return dt.replace(
        minute=0,
        second=0,
        microsecond=0,
    )


def _build_summary(nvr_name, rows, hour_dt):
    online = 0
    offline = 0

    cpu = []
    memory = []
    temperature = []
    latency = []
    storage = []

    for row in rows:

        status = str(
            row.get("status", "")
        ).upper()

        if status == "ONLINE":
            online += 1

        elif status == "OFFLINE":
            offline += 1

        for field, target in (
            ("cpu_percent", cpu),
            ("memory_percent", memory),
            ("temperature_c", temperature),
            ("latency_ms", latency),
            ("storage_used_percent", storage),
        ):
            value = _number(
                row.get(field)
            )

            if value is not None:
                target.append(value)

    total_status = online + offline

    availability = None

    if total_status:
        availability = round(
            online
            / float(total_status)
            * 100.0,
            2,
        )

    return {
        "period_start": hour_dt.isoformat(),
        "period_end": (
            hour_dt + timedelta(hours=1)
        ).isoformat(),

        "nvr": nvr_name,

        "samples": len(rows),

        "online_samples": online,
        "offline_samples": offline,

        "availability_percent": availability,

        "cpu": _stats(cpu),
        "memory": _stats(memory),
        "temperature": _stats(temperature),
        "latency_ms": _stats(latency),
        "storage_used_percent": _stats(storage),

        "source": "nvr_health_history.json",
        "generated_at": datetime.now(
            IST
        ).isoformat(),
    }


def build_rollup_from_history(
    history_rows,
    now=None,
):
    """
    Build hourly summaries from the currently
    available health telemetry.
    """

    if not isinstance(
        history_rows,
        list,
    ):
        history_rows = []

    grouped = {}

    for row in history_rows:

        if not isinstance(row, dict):
            continue

        timestamp = _number(
            row.get("timestamp")
        )

        if timestamp is None:
            continue

        hour_dt = _hour_start(
            timestamp
        )

        nvr_name = str(
            row.get("name")
            or row.get("id")
            or "Unknown NVR"
        )

        key = (
            nvr_name,
            hour_dt.isoformat(),
        )

        grouped.setdefault(
            key,
            [],
        ).append(row)

    output = []

    for (
        (nvr_name, hour_key),
        rows,
    ) in sorted(
        grouped.items(),
        key=lambda item: item[0][1],
    ):

        hour_dt = datetime.fromisoformat(
            hour_key
        )

        output.append(
            _build_summary(
                nvr_name,
                rows,
                hour_dt,
            )
        )

    return output


def update_from_history(history_rows):
    """
    Merge newly generated hourly summaries into
    the persistent rollup file.

    Existing hourly records are retained.
    """
    existing = _load()

    new_rows = build_rollup_from_history(
        history_rows
    )

    index = {}

    for row in existing:

        if not isinstance(row, dict):
            continue

        key = (
            str(row.get("nvr", "")),
            str(row.get("period_start", "")),
        )

        index[key] = row

    for row in new_rows:

        key = (
            str(row.get("nvr", "")),
            str(row.get("period_start", "")),
        )

        index[key] = row

    merged = list(index.values())

    merged.sort(
        key=lambda row: (
            str(row.get("period_start", "")),
            str(row.get("nvr", "")),
        )
    )

    cutoff = datetime.now(
        IST
    ) - timedelta(
        days=MAX_DAYS
    )

    filtered = []

    for row in merged:

        try:
            period_start = datetime.fromisoformat(
                str(row.get("period_start"))
            )

            if period_start.tzinfo is None:
                period_start = period_start.replace(
                    tzinfo=IST
                )

            if period_start >= cutoff:
                filtered.append(row)

        except Exception:
            filtered.append(row)

    _atomic_save(filtered)

    return filtered


def get_24h_rollup(reference=None):
    """
    Return hourly summaries covering the previous
    completed 10 AM -> 10 AM reporting window.
    """

    now = reference or datetime.now(
        IST
    )

    boundary = now.replace(
        hour=10,
        minute=0,
        second=0,
        microsecond=0,
    )

    if now < boundary:
        end = boundary - timedelta(
            days=1
        )
    else:
        end = boundary

    start = end - timedelta(
        days=1
    )

    rows = _load()

    output = []

    for row in rows:

        if not isinstance(row, dict):
            continue

        try:
            row_start = datetime.fromisoformat(
                str(row.get("period_start"))
            )

            if row_start.tzinfo is None:
                row_start = row_start.replace(
                    tzinfo=IST
                )

            if start <= row_start < end:
                output.append(row)

        except Exception:
            continue

    output.sort(
        key=lambda row: (
            str(row.get("period_start", "")),
            str(row.get("nvr", "")),
        )
    )

    return {
        "period_start": start.isoformat(),
        "period_end": end.isoformat(),
        "period_hours": 24,
        "records": output,
        "record_count": len(output),
    }


if __name__ == "__main__":

    print(
        "VisionGuard AI - NVR Health Rollup"
    )

    print(
        f"Rollup file: {ROLLUP_FILE}"
    )

    print(
        f"Exists: {ROLLUP_FILE.exists()}"
    )

    data = _load()

    print(
        f"Existing hourly records: {len(data)}"
    )

    audit = get_24h_rollup()

    print(
        "Current 24-hour window:"
    )

    print(
        f"  Start: {audit['period_start']}"
    )

    print(
        f"  End:   {audit['period_end']}"
    )

    print(
        f"  Records: {audit['record_count']}"
    )
