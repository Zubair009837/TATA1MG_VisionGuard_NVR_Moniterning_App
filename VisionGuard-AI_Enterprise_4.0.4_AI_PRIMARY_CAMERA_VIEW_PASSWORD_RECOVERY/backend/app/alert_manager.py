from datetime import datetime
import time
import json
from pathlib import Path
from collections import defaultdict

from .config import (
    ALERT_DELAY_SECONDS,
    NVR_OFFLINE_ALERT_DELAY_SECONDS,
    ENABLE_DUPLICATE_PROTECTION
)

from .email_service import (
    send_offline_email,
    send_recovery_email,
    send_nvr_offline_email,
    send_nvr_recovery_email
)


# ==========================================================
# Runtime Camera State
# ==========================================================

camera_status = {}

offline_since = {}

alert_sent = {}


# ==========================================================
# Runtime NVR State
# ==========================================================

nvr_status = {}

nvr_offline_since = {}

nvr_alert_sent = {}

# Latest known camera inventory for every NVR.
#
# Structure:
# {
#     "NVR-1": {
#         "1": {...camera data...},
#         "2": {...camera data...}
#     }
# }
#
nvr_camera_cache = defaultdict(dict)


# ==========================================================
# NVR INCIDENT CAMERA SNAPSHOT
# ==========================================================
#
# When an NVR goes OFFLINE, we freeze the camera list
# belonging to that incident.
#
# The exact same list is then used for the NVR RECOVERY mail.
#
# This prevents:
#
#     Cameras Restored: 0
#
# when the NVR recovery event itself does not contain
# camera inventory.
#
nvr_incident_cameras = {}


# ==========================================================
# NVR GROUP RECOVERY SUPPRESSION
# ==========================================================
#
# When NVR recovery happens, individual cameras may also
# report ONLINE one by one.
#
# We suppress those individual recovery mails because the
# NVR recovery mail already contains the complete camera list.
#
NVR_GROUP_RECOVERY_SUPPRESS_SECONDS = 60

nvr_group_recovery_until = {}


# ==========================================================
# History
# ==========================================================

HISTORY_FILE = (
    Path(__file__).parent /
    "alert_history.json"
)


# ==========================================================
# Time
# ==========================================================

def current_time():

    return datetime.now().strftime(
        "%d-%m-%Y %I:%M:%S %p"
    )


# ==========================================================
# Camera History
# ==========================================================

def save_history(
    camera,
    status
):

    history = []

    if HISTORY_FILE.exists():

        try:

            with open(
                HISTORY_FILE,
                "r",
                encoding="utf-8"
            ) as f:

                history = json.load(f)

        except Exception:

            history = []

    history.append({

        "camera":
            camera.get(
                "name",
                ""
            ),

        "nvr":
            camera.get(
                "nvr",
                ""
            ),

        "ip":
            camera.get(
                "ip",
                ""
            ),

        "status":
            status,

        "time":
            current_time()

    })

    try:

        with open(
            HISTORY_FILE,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                history,
                f,
                indent=4
            )

    except Exception as e:

        print(
            f"History Save Error: {e}"
        )


# ==========================================================
# NVR History
# ==========================================================

def save_nvr_history(
    nvr,
    status,
    affected_count
):

    history = []

    if HISTORY_FILE.exists():

        try:

            with open(
                HISTORY_FILE,
                "r",
                encoding="utf-8"
            ) as f:

                history = json.load(f)

        except Exception:

            history = []

    history.append({

        "type":
            "NVR",

        "nvr":
            nvr,

        "status":
            status,

        "affected_cameras":
            affected_count,

        "time":
            current_time()

    })

    try:

        with open(
            HISTORY_FILE,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                history,
                f,
                indent=4
            )

    except Exception as e:

        print(
            f"NVR History Save Error: {e}"
        )


# ==========================================================
# Register Camera
# ==========================================================

def register_nvr_camera(
    camera
):

    if not isinstance(
        camera,
        dict
    ):

        return

    nvr = camera.get(
        "nvr",
        ""
    )

    camera_id = str(
        camera.get(
            "id",
            ""
        )
    )

    if not nvr or not camera_id:

        return

    # Store a copy so later mutations of the original
    # camera dictionary do not alter our incident data.
    nvr_camera_cache[nvr][
        camera_id
    ] = dict(camera)


# ==========================================================
# Get NVR Cameras
# ==========================================================

def get_nvr_cameras(
    nvr
):

    return list(
        nvr_camera_cache.get(
            nvr,
            {}
        ).values()
    )


# ==========================================================
# Build Camera Snapshot
# ==========================================================
#
# Select the best available inventory:
#
# 1. Camera list supplied by caller
# 2. Cached NVR camera inventory
#
# This function always returns a new list of dictionaries.
#
# ==========================================================

def build_nvr_camera_snapshot(
    nvr,
    cameras=None
):

    supplied_cameras = []

    if cameras:

        supplied_cameras = [
            dict(camera)
            for camera in cameras
            if isinstance(
                camera,
                dict
            )
        ]

    if supplied_cameras:

        return supplied_cameras

    cached_cameras = [
        dict(camera)
        for camera in get_nvr_cameras(nvr)
        if isinstance(
            camera,
            dict
        )
    ]

    return cached_cameras


# ==========================================================
# PROCESS NVR
# ==========================================================
#
# Main NVR alert function.
#
# crud.py / monitoring code should call:
#
#     process_nvr(
#         nvr,
#         "Offline",
#       ear
#     )
#
# or:
#
#     process_nvr(
#         nvr,
#         "Online",
#         cameras
#     )
#
# ==========================================================

def process_nvr(
    nvr,
    status,
    cameras=None
):

    if not nvr:
        return

    # ======================================================
    # NORMALIZE STATUS
    # ======================================================

    normalized_status = str(
        status or ""
    ).strip().lower()

    # ======================================================
    # REGISTER CURRENT CAMERA INVENTORY
    # ======================================================
    #
    # Even when NVR is healthy, we continuously cache its
    # camera inventory.
    #
    # Therefore, when the NVR later goes offline, we already
    # know which cameras belong to it.
    #
    if cameras:

        for camera in cameras:

            register_nvr_camera(
                camera
            )

    # ======================================================
    # BUILD CURRENT BEST INVENTORY
    # ======================================================

    current_cameras = (
        build_nvr_camera_snapshot(
            nvr,
            cameras
        )
    )

    # ======================================================
    # NVR OFFLINE
    # ======================================================

    if normalized_status == "offline":

        # --------------------------------------------------
        # FIRST OFFLINE DETECTION
        # --------------------------------------------------
        #
        # IMPORTANT:
        #
        # We capture the camera list IMMEDIATELY.
        #
        # We do NOT wait for ALERT_DELAY_SECONDS before
        # saving the camera snapshot.
        #
        # This is the key fix for the "0 cameras" problem.
        #
        if nvr_status.get(nvr) != "Offline":

            nvr_status[nvr] = "Offline"

            nvr_offline_since[nvr] = time.time()

            # Freeze the camera inventory for this incident.
            #
            # Priority:
            # 1. Current camera snapshot
            # 2. Last-known cached NVR camera inventory
            #
            # This ensures that when the NVR is offline and
            # the live camera list cannot be fetched, the
            # last-known cameras are still shown as affected.

            incident_cameras = (
                current_cameras
                or get_nvr_cameras(nvr)
                or []
            )

            nvr_incident_cameras[nvr] = [
                dict(camera)
                for camera in incident_cameras
                if isinstance(camera, dict)
            ]

            print(
                f"🔴 NVR OFFLINE DETECTED | "
                f"{nvr} | "
                f"Cameras Captured: "
                f"{len(nvr_incident_cameras[nvr])}"
            )

            return

        # --------------------------------------------------
        # NVR ALREADY OFFLINE
        # --------------------------------------------------

        elapsed = (
            time.time()
            -
            nvr_offline_since.get(
                nvr,
                time.time()
            )
        )

        # --------------------------------------------------
        # WAIT FOR ALERT DELAY
        # --------------------------------------------------

        if elapsed < NVR_OFFLINE_ALERT_DELAY_SECONDS:

            return

        # --------------------------------------------------
        # DUPLICATE PROTECTION
        # --------------------------------------------------

        if (
            ENABLE_DUPLICATE_PROTECTION
            and
            nvr_alert_sent.get(
                nvr,
                False
            )
        ):

            return

        # --------------------------------------------------
        # RECOVER ORIGINAL INCIDENT SNAPSHOT
        # --------------------------------------------------
        #
        # IMPORTANT:
        #
        # Do NOT replace the incident list with the latest
        # camera event.
        #
        # The NVR incident list captured at outage time is
        # authoritative.
        #

        incident_cameras = (
            nvr_incident_cameras.get(
                nvr
            )
            or current_cameras
            or get_nvr_cameras(nvr)
        )

        incident_cameras = [
            dict(camera)
            for camera in incident_cameras
            if isinstance(
                camera,
                dict
            )
        ]

        # Save final snapshot before sending email.
        nvr_incident_cameras[nvr] = [
            dict(camera)
            for camera in incident_cameras
        ]

        print(
            f"📦 NVR INCIDENT INVENTORY | "
            f"{nvr} | "
            f"{len(incident_cameras)} cameras"
        )

        # --------------------------------------------------
        # SINGLE NVR OFFLINE EMAIL
        # --------------------------------------------------

        success = send_nvr_offline_email(

            nvr=nvr,

            cameras=incident_cameras,

            event_time=current_time()

        )

        if success:

            save_nvr_history(

                nvr,

                "Offline",

                len(incident_cameras)

            )

            nvr_alert_sent[nvr] = True

            print(
                f"📧 NVR OFFLINE MAIL SENT | "
                f"{nvr} | "
                f"{len(incident_cameras)} cameras"
            )

        return

    # ======================================================
    # NVR ONLINE
    # ======================================================

    if normalized_status == "online":

        previous = nvr_status.get(
            nvr
        )

        # --------------------------------------------------
        # NVR RECOVERY
        # --------------------------------------------------

        if (
            previous == "Offline"
            and
            nvr_alert_sent.get(
                nvr,
                False
            )
        ):

            # ------------------------------------------------
            # USE THE SAME INCIDENT CAMERA LIST
            # ------------------------------------------------
            #
            # Recovery must NOT depend on the current Online
            # event containing camera inventory.
            #
            # This directly fixes:
            #
            #     Cameras Restored: 0
            #
            recovery_cameras = (
                nvr_incident_cameras.get(
                    nvr
                )
                or current_cameras
                or get_nvr_cameras(nvr)
            )

            recovery_cameras = [
                dict(camera)
                for camera in recovery_cameras
                if isinstance(
                    camera,
                    dict
                )
            ]

            print(
                f"📦 NVR RECOVERY INVENTORY | "
                f"{nvr} | "
                f"{len(recovery_cameras)} cameras"
            )

            # ------------------------------------------------
            # SINGLE NVR RECOVERY EMAIL
            # ------------------------------------------------

            success = send_nvr_recovery_email(

                nvr=nvr,

                cameras=recovery_cameras,

                event_time=current_time()

            )

            if success:

                save_nvr_history(

                    nvr,

                    "Recovered",

                    len(recovery_cameras)

                )

                print(
                    f"📧 NVR RECOVERY MAIL SENT | "
                    f"{nvr} | "
                    f"{len(recovery_cameras)} cameras"
                )

                # ------------------------------------------------
                # SUPPRESS INDIVIDUAL CAMERA RECOVERY EMAILS
                # ------------------------------------------------
                #
                # Cameras may come ONLINE individually after the
                # NVR recovers. The group recovery email already
                # contains their complete list.
                #

                nvr_group_recovery_until[nvr] = (
                    time.time()
                    +
                    NVR_GROUP_RECOVERY_SUPPRESS_SECONDS
                )

        # --------------------------------------------------
        # RESET NVR INCIDENT STATE
        # --------------------------------------------------

        nvr_status[nvr] = "Online"

        nvr_offline_since.pop(
            nvr,
            None
        )

        nvr_alert_sent.pop(
            nvr,
            None
        )

        # --------------------------------------------------
        # REMOVE INCIDENT SNAPSHOT
        # --------------------------------------------------
        #
        # The incident is now complete.
        #
        nvr_incident_cameras.pop(
            nvr,
            None
        )

        return


# ==========================================================
# PROCESS CAMERA
# ==========================================================
#
# Individual camera alert.
#
# If NVR is Offline:
#     NO individual camera mail.
#
# If NVR is Online:
#     normal camera alert.
#
# ==========================================================

def process_camera(
    camera
):

    if not isinstance(
        camera,
        dict
    ):

        return

    nvr = camera.get(
        "nvr",
        ""
    )

    camera_id = str(
        camera.get(
            "id",
            ""
        )
    )

    key = (
        f"{nvr}_{camera_id}"
    )

    current = camera.get(
        "status",
        ""
    )

    # ------------------------------------------------------
    # Register / refresh camera inventory
    # ------------------------------------------------------

    register_nvr_camera(
        camera
    )

    # ======================================================
    # WHOLE NVR IS OFFLINE
    # ======================================================
    #
    # Do NOT send individual camera offline mails.
    #
    # The NVR group email handles the complete camera list.
    #

    if (
        current == "Offline"
        and
        nvr_status.get(
            nvr
        ) == "Offline"
    ):

        camera_status[key] = current

        if key not in offline_since:

            offline_since[key] = time.time()

        return

    # ======================================================
    # FIRST OBSERVATION
    # ======================================================

    if key not in camera_status:

        camera_status[key] = current

        if current == "Offline":

            offline_since[key] = time.time()

        return

    previous = camera_status[key]

    # ======================================================
    # CAMERA OFFLINE
    # ======================================================

    if current == "Offline":

        if key not in offline_since:

            offline_since[key] = time.time()

        elapsed = (
            time.time()
            -
            offline_since[key]
        )

        # --------------------------------------------------
        # Alert delay
        # --------------------------------------------------

        if elapsed < ALERT_DELAY_SECONDS:

            camera_status[key] = current

            return

        # --------------------------------------------------
        # Duplicate protection
        # --------------------------------------------------

        if (
            ENABLE_DUPLICATE_PROTECTION
            and
            alert_sent.get(
                key,
                False
            )
        ):

            camera_status[key] = current

            return

        # --------------------------------------------------
        # INDIVIDUAL CAMERA OFFLINE EMAIL
        # --------------------------------------------------

        success = send_offline_email(

            camera=camera.get(
                "name",
                ""
            ),

            nvr=nvr,

            ip=camera.get(
                "ip",
                ""
            ),

            event_time=current_time()

        )

        if success:

            save_history(
                camera,
                "Offline"
            )

            alert_sent[key] = True

    # ======================================================
    # CAMERA ONLINE / RECOVERY
    # ======================================================

    elif current == "Online":

        if previous == "Offline":

            # ------------------------------------------------
            # NVR GROUP RECOVERY ACTIVE
            # ------------------------------------------------
            #
            # If NVR recovery email has just been sent,
            # suppress individual camera recovery emails.
            #

            group_recovery_active = (
                time.time()
                <
                nvr_group_recovery_until.get(
                    nvr,
                    0
                )
            )

            if group_recovery_active:

                print(
                    f"📦 CAMERA RECOVERY SUPPRESSED | "
                    f"{nvr} | "
                    f"{camera.get('name', '')} | "
                    f"NVR GROUP RECOVERY MAIL HANDLES THIS CAMERA"
                )

            # ------------------------------------------------
            # NORMAL INDIVIDUAL CAMERA RECOVERY
            # ------------------------------------------------

            elif (
    nvr_status.get(
        nvr
    ) != "Offline"
    and (
        alert_sent.get(key, False)
        or nvr_alert_sent.get(nvr, False)
    )
):

                success = send_recovery_email(

                    camera=camera.get(
                        "name",
                        ""
                    ),

                    nvr=nvr,

                    ip=camera.get(
                        "ip",
                        ""
                    ),

                    event_time=current_time()

                )

                if success:

                    save_history(
                        camera,
                        "Recovered"
                    )

        # --------------------------------------------------
        # Reset camera state
        # --------------------------------------------------

        offline_since.pop(
            key,
            None
        )

        alert_sent.pop(
            key,
            None
        )

    # ------------------------------------------------------
    # Update current camera status
    # ------------------------------------------------------

    camera_status[key] = current


# ==========================================================
# GENERIC ALERT
# ==========================================================

def add_alert(
    alert_type,
    severity,
    title,
    description
):

    history = []

    if HISTORY_FILE.exists():

        try:

            with open(
                HISTORY_FILE,
                "r",
                encoding="utf-8"
            ) as f:

                history = json.load(f)

        except Exception:

            history = []

    history.append({

        "type":
            alert_type,

        "severity":
            severity,

        "title":
            title,

        "description":
            description,

        "time":
            current_time()

    })

    try:

        with open(
            HISTORY_FILE,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                history,
                f,
                indent=4
            )

    except Exception as e:

        print(
            f"Generic Alert History Error: {e}"
        )

    print(
        f"[{severity}] {title}"
    )


# ==========================================================
# MODULE LOAD
# ==========================================================

print(
    "=" * 70
)

print(
    "✅ VisionGuard AI Alert Manager Loaded"
)

print(
    "📦 NVR Group Alert Protection Enabled"
)

print(
    "📸 NVR Incident Camera Snapshot Enabled"
)

print(
    "📧 NVR Offline = 1 Mail"
)

print(
    "📧 NVR Recovery = 1 Mail"
)

print(
    "📋 NVR Emails Include Affected Camera List"
)

print(
    "📧 Individual Camera = Individual Mail"
)

print(
    "=" * 70
)
