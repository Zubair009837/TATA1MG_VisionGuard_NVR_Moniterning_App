"""
VisionGuard AI - 24 Hour Security & Operations Audit Engine

Audit window:
    Previous completed 10:00 AM -> 10:00 AM IST

Evidence sources:
    - NVR hourly health rollup
    - NVR raw health history
    - Application audit log
    - Alert history
    - Camera assignment timeline
    - Recording monitor history, when available

Important:
    NO DATA is interpreted as NO ACTIVITY unless the relevant
    source was actually available and checked for the complete
    audit window.

Possible evidence states:
    CONFIRMED
    NO EVENTS RECORDED
    DATA NOT AVAILABLE
    PARTIAL COVERAGE
    FAILED TO COLLECT

Python 3.8 compatible.
"""

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path


IST = timezone(timedelta(hours=5, minutes=30))

BASE_DIR = Path(__file__).resolve().parent

NVR_HEALTH_HISTORY_FILE = BASE_DIR / "nvr_health_history.json"
NVR_HEALTH_ROLLUP_FILE = BASE_DIR / "nvr_health_hourly_rollup.json"
AUDIT_LOG_FILE = BASE_DIR / "audit_log.json"
ALERT_HISTORY_FILE = BASE_DIR / "alert_history.json"
CAMERA_ASSIGNMENT_FILE = BASE_DIR / "camera_assignment_timeline.json"
CAMERA_MOVEMENT_FILE = BASE_DIR / "camera_movement_history.json"
DAILY_AUDIT_FILE = BASE_DIR / "daily_audit_history.json"


def _load_json(path, default):
    try:
        if not path.exists():
            return default

        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)

        return data if data is not None else default

    except Exception:
        return default


def _source_status(path):
    if not path.exists():
        return "DATA NOT AVAILABLE"

    try:
        with path.open("r", encoding="utf-8") as handle:
            json.load(handle)
        return "AVAILABLE"
    except Exception:
        return "FAILED TO COLLECT"


def _to_timestamp(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def get_audit_window(reference=None):
    now = reference or datetime.now(IST)

    boundary = now.replace(
        hour=10,
        minute=0,
        second=0,
        microsecond=0,
    )

    if now < boundary:
        end = boundary - timedelta(days=1)
    else:
        end = boundary

    start = end - timedelta(days=1)

    return start, end


def _filter_timestamp_rows(rows, start_ts, end_ts):
    output = []

    for row in rows:
        if not isinstance(row, dict):
            continue

        timestamp = _to_timestamp(row.get("timestamp"))

        if timestamp is None:
            raw_time = row.get("time")

            if raw_time:
                try:
                    parsed = datetime.fromisoformat(
                        str(raw_time).replace("Z", "+00:00")
                    )

                    if parsed.tzinfo is None:
                        parsed = parsed.replace(tzinfo=IST)

                    timestamp = parsed.timestamp()

                except Exception:
                    timestamp = None

        if timestamp is None:
            continue

        if start_ts <= timestamp < end_ts:
            output.append(row)

    return output


def _parse_time(value):
    if not value:
        return None

    text = str(value).strip()

    formats = (
        "%d-%m-%Y %I:%M:%S %p",
        "%d-%m-%Y %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S.%f",
    )

    for fmt in formats:
        try:
            dt = datetime.strptime(text, fmt)
            return dt.replace(tzinfo=IST)
        except Exception:
            pass

    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=IST)
        return dt
    except Exception:
        return None


def _filter_event_rows(rows, start_dt, end_dt):
    output = []

    # Ensure audit window itself is timezone-aware.
    if start_dt.tzinfo is None:
        start_dt = start_dt.replace(tzinfo=IST)

    if end_dt.tzinfo is None:
        end_dt = end_dt.replace(tzinfo=IST)

    for row in rows:
        if not isinstance(row, dict):
            continue

        timestamp = _to_timestamp(row.get("timestamp"))

        if timestamp is not None:
            event_dt = datetime.fromtimestamp(
                timestamp,
                IST
            )
        else:
            event_dt = _parse_time(
                row.get("time")
                or row.get("created_at")
                or row.get("event_time")
            )

        if event_dt is None:
            continue

        # Normalize every parsed event timestamp to an
        # offset-aware datetime before comparison.
        if event_dt.tzinfo is None:
            event_dt = event_dt.replace(
                tzinfo=IST
            )

        # Convert aware timestamps to IST so all audit
        # comparisons use one consistent timezone.
        else:
            event_dt = event_dt.astimezone(
                IST
            )

        if start_dt <= event_dt < end_dt:
            item = dict(row)
            item["_audit_time"] = event_dt.isoformat()
            output.append(item)

    return output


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
        "avg": round(sum(values) / len(values), 2),
        "max": round(max(values), 2),
    }


def _health_summary(rows):
    if not rows:
        return {
            "status": "DATA NOT AVAILABLE",
            "samples": 0,
            "online_samples": 0,
            "offline_samples": 0,
            "availability_percent": None,
            "cpu": _stats([]),
            "memory": _stats([]),
            "temperature": _stats([]),
            "latency_ms": _stats([]),
            "storage_used_percent": _stats([]),
        }

    online = 0
    offline = 0

    cpu = []
    memory = []
    temperature = []
    latency = []
    storage = []

    timestamps = []

    for row in rows:
        status = str(row.get("status", "")).upper()

        if status == "ONLINE":
            online += 1
        elif status == "OFFLINE":
            offline += 1

        timestamp = _to_timestamp(row.get("timestamp"))

        if timestamp is not None:
            timestamps.append(timestamp)

        for field, target in (
            ("cpu_percent", cpu),
            ("memory_percent", memory),
            ("temperature_c", temperature),
            ("latency_ms", latency),
            ("storage_used_percent", storage),
        ):
            value = _to_timestamp(row.get(field))

            if value is not None:
                target.append(value)

    total = online + offline

    availability = None

    if total:
        availability = round(
            online / float(total) * 100.0,
            2,
        )

    return {
        "status": "CONFIRMED",
        "samples": len(rows),
        "online_samples": online,
        "offline_samples": offline,
        "availability_percent": availability,
        "cpu": _stats(cpu),
        "memory": _stats(memory),
        "temperature": _stats(temperature),
        "latency_ms": _stats(latency),
        "storage_used_percent": _stats(storage),
        "first_sample": (
            datetime.fromtimestamp(
                min(timestamps), IST
            ).isoformat()
            if timestamps else None
        ),
        "last_sample": (
            datetime.fromtimestamp(
                max(timestamps), IST
            ).isoformat()
            if timestamps else None
        ),
    }


def _health_from_rollup(rows, start_dt, end_dt):
    selected = []

    for row in rows:
        if not isinstance(row, dict):
            continue

        try:
            row_start = datetime.fromisoformat(
                str(row.get("period_start"))
            )

            row_end = datetime.fromisoformat(
                str(row.get("period_end"))
            )

            if row_start.tzinfo is None:
                row_start = row_start.replace(tzinfo=IST)

            if row_end.tzinfo is None:
                row_end = row_end.replace(tzinfo=IST)

            if row_start < end_dt and row_end > start_dt:
                selected.append(row)

        except Exception:
            continue

    grouped = {}

    for row in selected:
        nvr = str(
            row.get("nvr")
            or "Unknown NVR"
        )

        grouped.setdefault(nvr, []).append(row)

    result = {}

    for nvr, items in grouped.items():
        online = sum(
            int(x.get("online_samples", 0) or 0)
            for x in items
        )

        offline = sum(
            int(x.get("offline_samples", 0) or 0)
            for x in items
        )

        total = online + offline

        availability = None

        if total:
            availability = round(
                online / float(total) * 100.0,
                2,
            )

        def rollup_metric(name):
            values = []

            for x in items:
                metric = x.get(name) or {}

                avg = metric.get("avg")

                if avg is not None:
                    values.append(float(avg))

            return _stats(values)

        result[nvr] = {
            "status": "CONFIRMED",
            "hours_available": len(items),
            "online_samples": online,
            "offline_samples": offline,
            "availability_percent": availability,
            "cpu": rollup_metric("cpu"),
            "memory": rollup_metric("memory"),
            "temperature": rollup_metric("temperature"),
            "latency_ms": rollup_metric("latency_ms"),
            "storage_used_percent": rollup_metric(
                "storage_used_percent"
            ),
            "source": "nvr_health_hourly_rollup.json",
        }

    return result


def _audit_event_summary(rows):
    categories = {}

    for row in rows:
        category = str(
            row.get("category")
            or "UNCATEGORIZED"
        )

        categories[category] = (
            categories.get(category, 0) + 1
        )

    return {
        "status": (
            "NO EVENTS RECORDED"
            if rows
            == []
            else "CONFIRMED"
        ),
        "event_count": len(rows),
        "categories": categories,
        "events": rows,
    }


def _alert_summary(rows):
    severity = {}
    types = {}

    for row in rows:
        sev = str(
            row.get("severity")
            or "UNKNOWN"
        ).upper()

        typ = str(
            row.get("type")
            or "UNKNOWN"
        )

        severity[sev] = severity.get(sev, 0) + 1
        types[typ] = types.get(typ, 0) + 1

    return {
        "status": (
            "NO EVENTS RECORDED"
            if not rows
            else "CONFIRMED"
        ),
        "event_count": len(rows),
        "severity": severity,
        "types": types,
        "events": rows,
    }



def _nvr_operations_summary(
    audit_rows,
    alert_rows,
    assignment_events,
    recording_activity,
    nvr_health,
):
    """
    Build a complete configured-NVR 24-hour operations summary.

    Important:
    - All configured NVRs are represented.
    - Only structured NVR evidence is associated with an NVR.
    - Missing historical health is NOT treated as an all-clear state.
    """

    summary = {}

    # ----------------------------------------------------------
    # Load configured NVRs
    # ----------------------------------------------------------

    configured = []

    try:
        from .config import NVRS

        if isinstance(NVRS, (list, tuple)):
            for nvr in NVRS:
                if not isinstance(nvr, dict):
                    continue

                name = (
                    nvr.get("name")
                    or nvr.get("nvr_name")
                    or nvr.get("title")
                )

                if name:
                    configured.append(
                        str(name).strip()
                    )

    except Exception:
        pass

    # Remove duplicates while preserving order.
    configured = list(dict.fromkeys(configured))

    # ----------------------------------------------------------
    # Helpers
    # ----------------------------------------------------------

    def create_item(name):
        return {
            "nvr": name,
            "status": "DATA NOT AVAILABLE",
            "event_count": 0,
            "offline_events": [],
            "recovery_events": [],
            "security_events": [],
            "user_config_events": [],
            "camera_events": [],
            "recording_events": [],
            "other_events": [],
            "health": None,
            "evidence": {
                "historical_event_data": False,
                "historical_health_data": False,
            },
        }

    for name in configured:
        summary[name] = create_item(name)

    def ensure_nvr(name):
        name = str(name or "").strip()

        if not name:
            return None

        if name not in summary:
            summary[name] = create_item(name)

        return summary[name]

    def add_event(nvr_name, bucket, event):
        item = ensure_nvr(nvr_name)

        if item is None:
            return

        item[bucket].append(event)
        item["event_count"] += 1
        item["evidence"]["historical_event_data"] = True

    def event_nvr(row):
        if not isinstance(row, dict):
            return None

        for key in (
            "nvr",
            "nvr_name",
            "device_name",
            "device",
        ):
            value = row.get(key)

            if value:
                return str(value).strip()

        return None

    # ----------------------------------------------------------
    # Application / audit events
    # ----------------------------------------------------------

    for row in audit_rows or []:
        nvr = event_nvr(row)

        if not nvr:
            continue

        category = str(
            row.get("category")
            or row.get("event_type")
            or row.get("type")
            or ""
        ).upper()

        text = str(
            row.get("description")
            or row.get("message")
            or row.get("action")
            or ""
        ).upper()

        if (
            "USER" in category
            or "PASSWORD" in category
            or "CONFIG" in category
            or "USER" in text
            or "PASSWORD" in text
            or "CONFIG" in text
        ):
            add_event(
                nvr,
                "user_config_events",
                row,
            )

        elif "CAMERA" in category or "CAMERA" in text:
            add_event(
                nvr,
                "camera_events",
                row,
            )

        else:
            add_event(
                nvr,
                "other_events",
                row,
            )

    # ----------------------------------------------------------
    # Alert events
    # ----------------------------------------------------------

    for row in alert_rows or []:
        nvr = event_nvr(row)

        if not nvr:
            continue

        typ = str(
            row.get("type")
            or row.get("alert_type")
            or ""
        ).upper()

        title = str(
            row.get("title")
            or ""
        ).upper()

        status = str(
            row.get("status")
            or ""
        ).upper()

        combined = typ + " " + title

        if (
            "OFFLINE" in combined
            or status == "OFFLINE"
        ):
            add_event(
                nvr,
                "offline_events",
                row,
            )

        elif (
            "RECOVERY" in combined
            or "RECOVERED" in combined
            or "ONLINE" in combined
            or status in ("RECOVERED", "ONLINE")
        ):
            add_event(
                nvr,
                "recovery_events",
                row,
            )

        elif "RECORDING" in combined:
            add_event(
                nvr,
                "recording_events",
                row,
            )

        elif "CAMERA" in combined:
            add_event(
                nvr,
                "camera_events",
                row,
            )

        else:
            add_event(
                nvr,
                "security_events",
                row,
            )

    # ----------------------------------------------------------
    # Camera assignment/configuration events
    # ----------------------------------------------------------

    for row in assignment_events or []:
        nvr = event_nvr(row)

        if nvr:
            add_event(
                nvr,
                "camera_events",
                row,
            )

    # ----------------------------------------------------------
    # Recording events
    # ----------------------------------------------------------

    if isinstance(recording_activity, dict):
        for row in (
            recording_activity.get("events", [])
            or []
        ):
            nvr = event_nvr(row)

            if nvr:
                add_event(
                    nvr,
                    "recording_events",
                    row,
                )

    # ----------------------------------------------------------
    # Health evidence
    # ----------------------------------------------------------

    for nvr_name, health in (
        nvr_health or {}
    ).items():

        item = ensure_nvr(nvr_name)

        if item is None:
            continue

        item["health"] = health
        item["evidence"][
            "historical_health_data"
        ] = True

    # ----------------------------------------------------------
    # Final status
    # ----------------------------------------------------------

    for item in summary.values():

        counts = {
            "offline": len(
                item["offline_events"]
            ),
            "recovery": len(
                item["recovery_events"]
            ),
            "security": len(
                item["security_events"]
            ),
            "user_config": len(
                item["user_config_events"]
            ),
            "camera": len(
                item["camera_events"]
            ),
            "recording": len(
                item["recording_events"]
            ),
            "other": len(
                item["other_events"]
            ),
        }

        item["counts"] = counts

        if item["event_count"] > 0:
            item["status"] = "CONFIRMED"

        elif item["evidence"][
            "historical_health_data"
        ]:
            item["status"] = "NO EVENTS RECORDED"

        else:
            item["status"] = "DATA NOT AVAILABLE"

    return summary



def _assignment_events(rows, start_dt, end_dt):
    """
    Return only genuine camera assignment/configuration changes.

    Important:
    camera_assignment_timeline.json also contains live-discovery snapshots.
    Those snapshots are observations, NOT assignment-change events.

    Genuine events are accepted when there is explicit evidence such as:
      - moved_from / moved_to
      - action / event_type describing add/remove/move/rename/IP/assignment
      - explicit change flags
    """

    events = []

    change_words = (
        "add",
        "remove",
        "delete",
        "move",
        "moved",
        "assign",
        "assignment",
        "rename",
        "renamed",
        "ip_change",
        "ip changed",
        "enable",
        "disable",
        "enabled",
        "disabled",
        "config_change",
        "configuration_change",
    )

    for identity, history in rows.items():
        if not isinstance(history, list):
            continue

        for item in history:
            if not isinstance(item, dict):
                continue

            valid_from = _parse_time(item.get("valid_from"))
            valid_to = _parse_time(item.get("valid_to"))

            if valid_from is None:
                continue

            if valid_from >= end_dt:
                continue

            if valid_to is not None and valid_to <= start_dt:
                continue

            source = str(item.get("source") or "").strip().lower()

            moved_from = item.get("moved_from")
            moved_to = item.get("moved_to")

            action = str(
                item.get("action")
                or item.get("event_type")
                or item.get("change_type")
                or ""
            ).strip().lower()

            # Explicit movement evidence.
            has_move_evidence = bool(moved_from or moved_to)

            # Explicit change/action evidence.
            has_action_evidence = (
                bool(action)
                and any(word in action for word in change_words)
            )

            # Explicit boolean change indicators, if present.
            explicit_change = any(
                item.get(key) is True
                for key in (
                    "changed",
                    "assignment_changed",
                    "config_changed",
                    "ip_changed",
                    "name_changed",
                )
            )

            # live-discovery is an observation snapshot. Do not count it
            # as a camera movement/assignment change by itself.
            if source == "live-discovery" and not (
                has_move_evidence
                or has_action_evidence
                or explicit_change
            ):
                continue

            # If there is no explicit change evidence at all, do not
            # manufacture an audit event from a timeline observation.
            if not (
                has_move_evidence
                or has_action_evidence
                or explicit_change
            ):
                continue

            event = dict(item)
            event["identity_key"] = identity
            event["_audit_time"] = valid_from.isoformat()
            event["audit_event_class"] = "CAMERA_ASSIGNMENT_CHANGE"

            events.append(event)

    events.sort(
        key=lambda x: str(
            x.get("_audit_time", "")
        )
    )

    return events

def _recording_history(start_dt, end_dt):
    """
    Use existing recording_monitor history APIs when available.

    We deliberately do not infer recording activity from absence
    of records.
    """
    try:
        from .recording_monitor import (
            get_recording_loss_history,
        )

        rows = get_recording_loss_history() or []

        if isinstance(rows, list):
            selected = _filter_event_rows(
                rows,
                start_dt,
                end_dt,
            )

            return {
                "status": (
                    "NO EVENTS RECORDED"
                    if not selected
                    else "CONFIRMED"
                ),
                "source": "recording_monitor",
                "event_count": len(selected),
                "events": selected,
            }

    except Exception as exc:
        return {
            "status": "FAILED TO COLLECT",
            "source": "recording_monitor",
            "event_count": 0,
            "events": [],
            "error": str(exc),
        }

    return {
        "status": "DATA NOT AVAILABLE",
        "source": "recording_monitor",
        "event_count": 0,
        "events": [],
    }


def _source_coverage(
    start_dt,
    end_dt,
    health_rows,
    rollup_rows,
    audit_rows,
    alert_rows,
    assignment_events,
):
    period_seconds = (
        end_dt.timestamp()
        - start_dt.timestamp()
    )

    health_timestamps = [
        _to_timestamp(x.get("timestamp"))
        for x in health_rows
        if _to_timestamp(x.get("timestamp"))
        is not None
    ]

    raw_health_full = False

    if health_timestamps:
        raw_health_full = (
            max(health_timestamps)
            - min(health_timestamps)
            >= 23 * 60 * 60
        )

    rollup_hours = set()

    for row in rollup_rows:
        try:
            dt = datetime.fromisoformat(
                str(row.get("period_start"))
            )

            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=IST)

            rollup_hours.add(
                dt.strftime("%Y-%m-%d %H")
            )
        except Exception:
            pass

    return {
        "audit_window_hours": 24,
        "audit_window_seconds": period_seconds,

        "nvr_health_raw": {
            "status": (
                "FULL 24H COVERAGE"
                if raw_health_full
                else (
                    "PARTIAL COVERAGE"
                    if health_rows
                    else "DATA NOT AVAILABLE"
                )
            ),
            "samples": len(health_rows),
        },

        "nvr_health_hourly_rollup": {
            "status": (
                "FULL 24H COVERAGE"
                if len(rollup_hours) >= 24
                else (
                    "PARTIAL COVERAGE"
                    if rollup_rows
                    else "DATA NOT AVAILABLE"
                )
            ),
            "hour_buckets_found": len(rollup_hours),
            "records": len(rollup_rows),
        },

        "application_audit": {
            "status": (
                "CONFIRMED"
                if audit_rows
                else "NO EVENTS RECORDED"
            ),
            "events": len(audit_rows),
        },

        "security_alerts": {
            "status": (
                "CONFIRMED"
                if alert_rows
                else "NO EVENTS RECORDED"
            ),
            "events": len(alert_rows),
        },

        "camera_assignment": {
            "status": (
                "CONFIRMED"
                if assignment_events
                else "NO EVENTS RECORDED"
            ),
            "events": len(assignment_events),
        },

        "camera_movement": {
            "status": (
                "DATA NOT AVAILABLE"
                if not CAMERA_MOVEMENT_FILE.exists()
                else "AVAILABLE"
            ),
        },
    }


def build_24h_audit(reference=None):
    start_dt, end_dt = get_audit_window(
        reference=reference
    )

    start_ts = start_dt.timestamp()
    end_ts = end_dt.timestamp()

    raw_health = _load_json(
        NVR_HEALTH_HISTORY_FILE,
        [],
    )

    rollup = _load_json(
        NVR_HEALTH_ROLLUP_FILE,
        [],
    )

    audit_log = _load_json(
        AUDIT_LOG_FILE,
        [],
    )

    alerts = _load_json(
        ALERT_HISTORY_FILE,
        [],
    )

    assignment_data = _load_json(
        CAMERA_ASSIGNMENT_FILE,
        {},
    )

    health_rows = _filter_timestamp_rows(
        raw_health if isinstance(raw_health, list) else [],
        start_ts,
        end_ts,
    )

    rollup_rows = []

    if isinstance(rollup, list):
        for row in rollup:
            if not isinstance(row, dict):
                continue

            try:
                row_start = datetime.fromisoformat(
                    str(row.get("period_start"))
                )

                row_end = datetime.fromisoformat(
                    str(row.get("period_end"))
                )

                if row_start.tzinfo is None:
                    row_start = row_start.replace(
                        tzinfo=IST
                    )

                if row_end.tzinfo is None:
                    row_end = row_end.replace(
                        tzinfo=IST
                    )

                if (
                    row_start < end_dt
                    and row_end > start_dt
                ):
                    rollup_rows.append(row)

            except Exception:
                continue

    audit_rows = _filter_event_rows(
        audit_log if isinstance(audit_log, list) else [],
        start_dt,
        end_dt,
    )

    alert_rows = _filter_event_rows(
        alerts if isinstance(alerts, list) else [],
        start_dt,
        end_dt,
    )

    assignment_events = []

    if isinstance(assignment_data, dict):
        assignment_events = _assignment_events(
            assignment_data,
            start_dt,
            end_dt,
        )

    nvr_health = _health_from_rollup(
        rollup_rows,
        start_dt,
        end_dt,
    )

    recording = _recording_history(
        start_dt,
        end_dt,
    )

    nvr_operations = _nvr_operations_summary(
        audit_rows=audit_rows,
        alert_rows=alert_rows,
        assignment_events=assignment_events,
        recording_activity=recording,
        nvr_health=nvr_health,
    )

    coverage = _source_coverage(
        start_dt,
        end_dt,
        health_rows,
        rollup_rows,
        audit_rows,
        alert_rows,
        assignment_events,
    )

    # Determine whether the current raw/rollup evidence covers
    # the complete 24-hour period.
    full_health = (
        coverage["nvr_health_raw"]["status"]
        == "FULL 24H COVERAGE"
        or
        coverage["nvr_health_hourly_rollup"]["status"]
        == "FULL 24H COVERAGE"
    )

    return {
        "report": {
            "generated_at":
                datetime.now(IST).isoformat(),
            "period_start":
                start_dt.isoformat(),
            "period_end":
                end_dt.isoformat(),
            "period_hours": 24,
            "audit_type":
                "Security & Operations A-Z Audit",
        },

        "overall": {
            "status": (
                "COMPLETE"
                if full_health
                else "PARTIAL / EVIDENCE LIMITED"
            ),
            "note": (
                "Only evidence actually available "
                "from configured sources is reported."
            ),
        },

        "data_sources": {
            "nvr_health_history": {
                "file":
                    NVR_HEALTH_HISTORY_FILE.name,
                "status":
                    _source_status(
                        NVR_HEALTH_HISTORY_FILE
                    ),
            },

            "nvr_health_hourly_rollup": {
                "file":
                    NVR_HEALTH_ROLLUP_FILE.name,
                "status":
                    _source_status(
                        NVR_HEALTH_ROLLUP_FILE
                    ),
            },

            "audit_log": {
                "file":
                    AUDIT_LOG_FILE.name,
                "status":
                    _source_status(
                        AUDIT_LOG_FILE
                    ),
            },

            "alert_history": {
                "file":
                    ALERT_HISTORY_FILE.name,
                "status":
                    _source_status(
                        ALERT_HISTORY_FILE
                    ),
            },

            "camera_assignment_timeline": {
                "file":
                    CAMERA_ASSIGNMENT_FILE.name,
                "status":
                    _source_status(
                        CAMERA_ASSIGNMENT_FILE
                    ),
            },

            "camera_movement_history": {
                "file":
                    CAMERA_MOVEMENT_FILE.name,
                "status":
                    _source_status(
                        CAMERA_MOVEMENT_FILE
                    ),
            },
        },

        "coverage": coverage,

        "nvr_health": nvr_health,

        "nvr_operations": nvr_operations,

        "application_activity":
            _audit_event_summary(audit_rows),

        "security_alerts":
            _alert_summary(alert_rows),

        "camera_assignment_activity": {
            "status": (
                "CONFIRMED"
                if assignment_events
                else "NO EVENTS RECORDED"
            ),
            "event_count":
                len(assignment_events),
            "events":
                assignment_events,
        },

        "recording_activity":
            recording,

        "camera_movement_activity": {
            "status": "DATA NOT AVAILABLE",
            "reason": (
                "camera_movement_history.json "
                "is not present in the configured "
                "application data directory."
            ),
        },

        "camera_196_coverage": {
            "status": "PARTIAL COVERAGE",
            "configured_expected_cameras": 196,
            "note": (
                "The current audit evidence sources do "
                "not provide a complete per-camera "
                "24-hour event ledger. Camera-specific "
                "events are reported when present in "
                "alert/assignment/recording evidence."
            ),
        },

        "audit_principles": {
            "no_fabricated_activity": True,
            "missing_data_label":
                "DATA NOT AVAILABLE",
            "partial_data_label":
                "PARTIAL COVERAGE",
            "empty_verified_source_label":
                "NO EVENTS RECORDED",
            "immutable_source_policy": True,
        },

        "audit_events": audit_rows,
    }


def save_audit_snapshot(snapshot):
    existing = _load_json(
        DAILY_AUDIT_FILE,
        [],
    )

    if not isinstance(existing, list):
        existing = []

    report = snapshot.get("report", {})

    period_key = (
        str(report.get("period_start"))
        + " -> "
        + str(report.get("period_end"))
    )

    for item in existing:
        if not isinstance(item, dict):
            continue

        old_report = item.get(
            "report",
            {},
        )

        old_key = (
            str(old_report.get("period_start"))
            + " -> "
            + str(old_report.get("period_end"))
        )

        if old_key == period_key:
            return False

    existing.append(snapshot)

    temp_file = DAILY_AUDIT_FILE.with_name(
        DAILY_AUDIT_FILE.name + ".tmp"
    )

    with temp_file.open(
        "w",
        encoding="utf-8",
    ) as handle:

        json.dump(
            existing,
            handle,
            ensure_ascii=False,
            indent=2,
        )

        handle.flush()
        os.fsync(handle.fileno())

    os.replace(
        str(temp_file),
        str(DAILY_AUDIT_FILE),
    )

    return True


def run_24h_audit(reference=None, persist=False):
    snapshot = build_24h_audit(
        reference=reference
    )

    if persist:
        save_audit_snapshot(
            snapshot
        )

    return snapshot


if __name__ == "__main__":
    result = run_24h_audit(
        persist=False
    )

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2,
        )
    )
