import json
import os
import secrets
import threading
from datetime import datetime, timezone
from pathlib import Path


AUDIT_FILE = Path(__file__).with_name("audit_log.json")
AUDIT_LIMIT = 10000

_LOCK = threading.RLock()


def _timestamp():
    now = datetime.now(timezone.utc).astimezone()
    return (
        now.strftime("%Y-%m-%dT%H:%M:%S%z"),
        now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    )


def write_event(
    action,
    category="SYSTEM",
    actor="VisionGuard",
    target="",
    details="",
    severity="INFO",
    source="MONITOR",
    result="SUCCESS",
    source_ip="",
):
    """
    Persistent real-time audit event writer.

    This function records only explicit events/state changes.
    It does NOT record every monitoring poll.
    """

    with _LOCK:
        try:
            AUDIT_FILE.parent.mkdir(parents=True, exist_ok=True)

            rows = []

            if AUDIT_FILE.exists():
                try:
                    with AUDIT_FILE.open("r", encoding="utf-8") as handle:
                        data = json.load(handle)
                    if isinstance(data, list):
                        rows = data
                except Exception as exc:
                    print("[REALTIME AUDIT] Existing file read error:", exc)

            local_time, utc_time = _timestamp()

            event_id = (
                "AUD-"
                + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
                + "-"
                + secrets.token_hex(8).upper()
            )

            event = {
                "event_id": event_id,
                "time": local_time,
                "timestamp_utc": utc_time,
                "action": str(action),
                "category": str(category or "SYSTEM").upper(),
                "actor": str(actor or "VisionGuard"),
                "target": str(target or ""),
                "details": str(details or ""),
                "severity": str(severity or "INFO").upper(),
                "source": str(source or "MONITOR").upper(),
                "result": str(result or "SUCCESS").upper(),
                "source_ip": str(source_ip or ""),
            }

            rows.append(event)
            rows = rows[-AUDIT_LIMIT:]

            tmp = AUDIT_FILE.with_suffix(".json.tmp")

            with tmp.open("w", encoding="utf-8") as handle:
                json.dump(
                    rows,
                    handle,
                    ensure_ascii=False,
                    indent=2,
                )
                handle.flush()
                os.fsync(handle.fileno())

            os.replace(str(tmp), str(AUDIT_FILE))

            print(
                "[REALTIME AUDIT]",
                event_id,
                "|",
                event["category"],
                "|",
                event["action"],
                "|",
                event["target"],
            )

            return event_id

        except Exception as exc:
            print("[REALTIME AUDIT] WRITE ERROR:", exc)
            return None
