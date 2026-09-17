# ==========================================================
# VisionGuard AI Enterprise Email Service
# ==========================================================

import os
import html
import smtplib

from pathlib import Path

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email.mime.application import MIMEApplication
from email import encoders

from .config import (
    EMAIL_BRAND,
    SMTP_USERNAME as CONFIG_SMTP_USERNAME,
    SMTP_PASSWORD as CONFIG_SMTP_PASSWORD,
    RECEIVER_EMAIL as CONFIG_RECEIVER_EMAIL,
)

from .whatsapp_service import send_whatsapp_event


# ==========================================================
# SMTP CONFIGURATION
# ==========================================================

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587


# ==========================================================
# ENVIRONMENT VARIABLES
# ==========================================================

SENDER_EMAIL = os.getenv(
    "VISIONGUARD_SENDER_EMAIL",
    CONFIG_SMTP_USERNAME
).strip()

APP_PASSWORD = os.getenv(
    "VISIONGUARD_APP_PASSWORD",
    CONFIG_SMTP_PASSWORD
).strip()

RECEIVER_EMAIL_RAW = os.getenv(
    "VISIONGUARD_RECEIVER_EMAIL",
    CONFIG_RECEIVER_EMAIL
).strip()

RECEIVER_EMAIL = [
    email.strip()
    for email in RECEIVER_EMAIL_RAW.split(",")
    if email.strip()
]


# ==========================================================
# TEMPLATE DIRECTORY
# ==========================================================

TEMPLATE_DIR = (
    Path(__file__).parent /
    "templates"
)


# ==========================================================
# TEMPLATE RENDERER
# ==========================================================

def render_template(
    template_name: str,
    data: dict
):

    template_path = (
        TEMPLATE_DIR /
        template_name
    )

    if not template_path.exists():

        raise FileNotFoundError(
            f"Email template not found: "
            f"{template_path}"
        )

    with open(
        template_path,
        "r",
        encoding="utf-8"
    ) as f:

        html_content = f.read()

    for key, value in data.items():

        html_content = html_content.replace(
            "{{" + key + "}}",
            str(value)
        )

    return html_content


# ==========================================================
# EMAIL LOGGER
# ==========================================================

def log_email_success(subject):

    print()
    print("=" * 70)
    print("✅ EMAIL SENT")
    print("=" * 70)
    print("Subject :", subject)
    print("=" * 70)
    print()


def log_email_failure(
    subject,
    error
):

    print()
    print("=" * 70)
    print("❌ EMAIL FAILED")
    print("=" * 70)
    print("Subject :", subject)
    print("Error   :", error)
    print("=" * 70)
    print()


# ==========================================================
# SMTP VALIDATION
# ==========================================================

def validate_smtp_config():

    valid = True

    if not SENDER_EMAIL:

        print(
            "❌ VISIONGUARD_SENDER_EMAIL "
            "is not configured"
        )

        valid = False

    if not APP_PASSWORD:

        print(
            "❌ VISIONGUARD_APP_PASSWORD "
            "is not configured"
        )

        valid = False

    if not RECEIVER_EMAIL:

        print(
            "❌ VISIONGUARD_RECEIVER_EMAIL "
            "is not configured"
        )

        valid = False

    return valid


# ==========================================================
# GENERIC HTML EMAIL SENDER
# ==========================================================

def send_html_email(
    *,
    subject: str,
    template_name: str,
    camera: str,
    nvr: str,
    ip: str,
    status: str,
    event_time: str,
    attachment_path: str = "",
    old_ip: str = "",
    new_ip: str = "",
):

    try:

        if not validate_smtp_config():

            return False

        html_content = render_template(

            template_name,

            {

                "brand":
                    html.escape(
                        str(EMAIL_BRAND)
                    ),

                "camera":
                    html.escape(
                        str(camera)
                    ),

                "nvr":
                    html.escape(
                        str(nvr)
                    ),

                "ip":
                    html.escape(
                        str(ip)
                    ),

                "status":
                    html.escape(
                        str(status)
                    ),

                "issues":
                    html.escape(
                        str(status)
                    ),

                "message":
                    html.escape(
                        str(status)
                    ),

                "time":
                    html.escape(
                        str(event_time)
                    ),

                "event_time":
                    html.escape(
                        str(event_time)
                    ),

                # IMPORTANT:
                # Required by identity.html
                "old_ip":
                    html.escape(
                        str(old_ip)
                    ),

                "new_ip":
                    html.escape(
                        str(new_ip)
                    ),

            }

        )

        msg = MIMEMultipart(
            "alternative"
        )

        msg["From"] = SENDER_EMAIL
        msg["To"] = ", ".join(RECEIVER_EMAIL)
        msg["Subject"] = subject

        msg.attach(

            MIMEText(
                html_content,
                "html",
                "utf-8"
            )

        )

        # --------------------------------------------------
        # OPTIONAL CAMERA ANGLE EVIDENCE
        # --------------------------------------------------

        if attachment_path:

            evidence = Path(
                str(attachment_path)
            )

            if (
                evidence.exists()
                and evidence.is_file()
            ):

                with open(
                    evidence,
                    "rb"
                ) as image_file:

                    part = MIMEBase(
                        "image",
                        "jpeg"
                    )

                    part.set_payload(
                        image_file.read()
                    )

                encoders.encode_base64(
                    part
                )

                part.add_header(
                    "Content-Disposition",
                    (
                        f'attachment; '
                        f'filename="{evidence.name}"'
                    ),
                )

                msg.attach(part)

                print(
                    "📷 Angle evidence attached:",
                    evidence
                )

        # --------------------------------------------------
        # DEBUG
        # --------------------------------------------------

        print()
        print(
            "========== EMAIL DEBUG =========="
        )

        print(
            "Subject :",
            subject
        )

        print(
            "Template:",
            template_name
        )

        print(
            "From    :",
            SENDER_EMAIL
        )

        print(
            "To      :",
            RECEIVER_EMAIL
        )

        print(
            "SMTP    :",
            f"{SMTP_SERVER}:{SMTP_PORT}"
        )

        print(
            "================================="
        )

        # --------------------------------------------------
        # SMTP
        # --------------------------------------------------

        with smtplib.SMTP(
            SMTP_SERVER,
            SMTP_PORT,
            timeout=20
        ) as server:

            server.ehlo()

            server.starttls()

            server.ehlo()

            print(
                "✅ TLS OK"
            )

            server.login(
                SENDER_EMAIL,
                APP_PASSWORD
            )

            print(
                "✅ LOGIN SUCCESS"
            )

            server.sendmail(

                SENDER_EMAIL,

                RECEIVER_EMAIL,

                msg.as_string()

            )

            print(
                "✅ MAIL SENT SUCCESSFULLY"
            )

        log_email_success(
            subject
        )

        return True

    except Exception as e:

        log_email_failure(
            subject,
            e
        )

        return False


# ==========================================================
# GENERIC WARNING EMAIL
# ==========================================================

def send_warning_email(
    *,
    subject,
    template_name,
    camera,
    nvr,
    ip,
    message,
    event_time,
    attachment_path="",
    old_ip="",
    new_ip="",
):

    send_whatsapp_event(
        subject,
        (
            f"Camera: {camera}\n"
            f"NVR: {nvr}\n"
            f"IP: {ip}\n"
            f"Status: {message}\n"
            f"Time: {event_time}"
        ),
        (
            "ALERT"
            if "recover" not in str(subject).lower()
            else "RECOVERY"
        ),
    )

    return send_html_email(

        subject=subject,

        template_name=template_name,

        camera=camera,

        nvr=nvr,

        ip=ip,

        status=message,

        event_time=event_time,

        attachment_path=attachment_path,

        old_ip=old_ip,

        new_ip=new_ip,

    )


# ==========================================================
# CAMERA OFFLINE
# ==========================================================

def send_offline_email(
    camera,
    nvr,
    ip,
    event_time
):

    return send_warning_email(

        subject=(
            f"🔴 [{nvr}] "
            f"Camera Offline - {camera}"
        ),

        template_name="offline.html",

        camera=camera,

        nvr=nvr,

        ip=ip,

        message="Camera is Offline",

        event_time=event_time

    )


# ==========================================================
# CAMERA RECOVERY
# ==========================================================

def send_recovery_email(
    camera,
    nvr,
    ip,
    event_time
):

    return send_warning_email(

        subject=(
            f"🟢 [{nvr}] "
            f"Camera Recovered - {camera}"
        ),

        template_name="recovery.html",

        camera=camera,

        nvr=nvr,

        ip=ip,

        message="Camera Restored Successfully",

        event_time=event_time

    )


# ==========================================================
# NVR CAMERA TABLE
# ==========================================================

def build_nvr_camera_table(
    cameras,
    recovered=False
):
    """
    Professional SOC-style camera section
    used ONLY by NVR outage/recovery emails.
    """

    cameras = cameras or []

    if recovered:

        title = "Recovered Cameras"

        subtitle = (
            "All cameras restored after NVR recovery."
        )

        main_bg = "#052e16"

        accent = "#22c55e"

        badge_bg = "#dcfce7"

        badge_text = "#15803d"

        badge_border = "#86efac"

        status = "ONLINE"

        status_bg = "#dcfce7"

        status_text = "#15803d"

        status_border = "#86efac"

        footer_bg = "#f0fdf4"

        footer_text = "#166534"

        footer_text_value = (
            "All cameras listed above are currently "
            "online after NVR recovery."
        )

    else:

        title = "Affected Cameras"

        subtitle = (
            "Cameras associated with this NVR "
            "connectivity incident."
        )

        main_bg = "#172554"

        accent = "#ef4444"

        badge_bg = "#fee2e2"

        badge_text = "#dc2626"

        badge_border = "#fecaca"

        status = "OFFLINE"

        status_bg = "#fee2e2"

        status_text = "#dc2626"

        status_border = "#fecaca"

        footer_bg = "#fff7ed"

        footer_text = "#9a3412"

        footer_text_value = (
            "All cameras listed above are currently "
            "offline due to NVR connectivity."
        )

    rows = ""

    for index, camera in enumerate(
        cameras,
        1
    ):

        name = html.escape(
            str(
                camera.get(
                    "name",
                    "-"
                )
            )
        )

        ip = html.escape(
            str(
                camera.get(
                    "ip",
                    "-"
                )
            )
        )

        camera_id = html.escape(
            str(
                camera.get(
                    "id",
                    "-"
                )
            )
        )

        rows += f"""
        <tr>

            <td style="
                padding:12px 14px;
                color:#475569;
                font-size:12px;
                font-weight:700;
                border-bottom:1px solid #e8edf3;
                width:52px;
            ">
                <span style="
                    display:inline-block;
                    min-width:28px;
                    padding:6px 7px;
                    background:#f1f5f9;
                    border-radius:8px;
                    text-align:center;
                    color:#334155;
                    font-weight:800;
                ">
                    {index}
                </span>
            </td>

            <td style="
                padding:12px 14px;
                color:#172554;
                font-size:13px;
                font-weight:700;
                border-bottom:1px solid #e8edf3;
            ">
                {name}
            </td>

            <td style="
                padding:12px 14px;
                color:#334155;
                font-size:12px;
                font-weight:700;
                border-bottom:1px solid #e8edf3;
                white-space:nowrap;
            ">
                <span style="
                    display:inline-block;
                    padding:5px 8px;
                    background:#eef2ff;
                    color:#3730a3;
                    border-radius:6px;
                    font-size:11px;
                    font-weight:800;
                ">
                    CH-{camera_id}
                </span>
            </td>

            <td style="
                padding:12px 14px;
                color:#334155;
                font-family:Consolas,Monaco,monospace;
                font-size:12px;
                border-bottom:1px solid #e8edf3;
                white-space:nowrap;
            ">
                {ip}
            </td>

            <td style="
                padding:12px 14px;
                border-bottom:1px solid #e8edf3;
                white-space:nowrap;
            ">
                <span style="
                    display:inline-block;
                    padding:6px 10px;
                    background:{status_bg};
                    color:{status_text};
                    border:1px solid {status_border};
                    border-radius:999px;
                    font-size:10px;
                    font-weight:800;
                    letter-spacing:.4px;
                ">
                    <span style="font-size:9px;">●</span>
                    &nbsp; {status}
                </span>
            </td>

        </tr>
        """

    if not rows:

        rows = """
        <tr>
            <td colspan="5" style="
                padding:28px 16px;
                text-align:center;
                color:#64748b;
                font-size:13px;
                border-bottom:0;
            ">
                No camera inventory available
                for this incident.
            </td>
        </tr>
        """

    return f"""

    <table width="100%"
           cellpadding="0"
           cellspacing="0"
           border="0"
           style="
                margin-top:24px;
                border:1px solid #dbe4ee;
                border-radius:14px;
                overflow:hidden;
                background:#ffffff;
           ">

        <tr>

            <td colspan="5"
                style="
                    padding:0;
                    background:{main_bg};
                ">

                <table width="100%"
                       cellpadding="0"
                       cellspacing="0"
                       border="0">

                    <tr>

                        <td width="72"
                            style="
                                padding:20px 8px 20px 20px;
                                vertical-align:middle;
                            ">

                            <div style="
                                width:48px;
                                height:48px;
                                background:#ffffff;
                                border-radius:12px;
                                text-align:center;
                                line-height:48px;
                                font-size:24px;
                            ">
                                📹
                            </div>

                        </td>

                        <td style="
                            padding:18px 10px;
                            vertical-align:middle;
                        ">

                            <div style="
                                color:#ffffff;
                                font-size:18px;
                                font-weight:800;
                                line-height:24px;
                            ">
                                {title} ({len(cameras)})
                            </div>

                            <div style="
                                margin-top:4px;
                                color:#bfdbfe;
                                font-size:11px;
                                line-height:17px;
                            ">
                                {subtitle}
                            </div>

                        </td>

                        <td width="145"
                            align="right"
                            style="
                                padding:18px 20px 18px 8px;
                                vertical-align:middle;
                            ">

                            <span style="
                                display:inline-block;
                                padding:8px 12px;
                                background:{badge_bg};
                                color:{badge_text};
                                border:1px solid {badge_border};
                                border-radius:999px;
                                font-size:10px;
                                font-weight:800;
                                letter-spacing:.5px;
                            ">
                                ● NVR
                                {"RECOVERED" if recovered else "OFFLINE"}
                            </span>

                        </td>

                    </tr>

                </table>

            </td>

        </tr>

        <tr>

            <td colspan="5"
                style="
                    padding:14px;
                    background:#ffffff;
                ">

                <table width="100%"
                       cellpadding="0"
                       cellspacing="0"
                       border="0"
                       style="
                            border-collapse:separate;
                            border-spacing:0;
                            border:1px solid #dbe4ee;
                            border-radius:10px;
                            overflow:hidden;
                       ">

                    <thead>

                        <tr style="
                            background:#eff4fa;
                        ">

                            <th align="left"
                                style="
                                    padding:12px 14px;
                                    color:#334155;
                                    font-size:10px;
                                    font-weight:800;
                                    letter-spacing:.5px;
                                ">
                                #
                            </th>

                            <th align="left"
                                style="
                                    padding:12px 14px;
                                    color:#334155;
                                    font-size:10px;
                                    font-weight:800;
                                    letter-spacing:.5px;
                                ">
                                📹 CAMERA
                            </th>

                            <th align="left"
                                style="
                                    padding:12px 14px;
                                    color:#334155;
                                    font-size:10px;
                                    font-weight:800;
                                    letter-spacing:.5px;
                                ">
                                CHANNEL
                            </th>

                            <th align="left"
                                style="
                                    padding:12px 14px;
                                    color:#334155;
                                    font-size:10px;
                                    font-weight:800;
                                    letter-spacing:.5px;
                                ">
                                IP ADDRESS
                            </th>

                            <th align="left"
                                style="
                                    padding:12px 14px;
                                    color:#334155;
                                    font-size:10px;
                                    font-weight:800;
                                    letter-spacing:.5px;
                                ">
                                STATUS
                            </th>

                        </tr>

                    </thead>

                    <tbody>
                        {rows}
                    </tbody>

                </table>

            </td>

        </tr>

        <tr>

            <td colspan="5"
                style="
                    padding:0 14px 14px 14px;
                ">

                <table width="100%"
                       cellpadding="0"
                       cellspacing="0"
                       border="0"
                       style="
                            background:{footer_bg};
                            border:1px solid #fed7aa;
                            border-radius:9px;
                       ">

                    <tr>

                        <td width="38"
                            style="
                                padding:12px 6px 12px 14px;
                                vertical-align:middle;
                                font-size:17px;
                            ">
                            ℹ️
                        </td>

                        <td style="
                            padding:12px 8px;
                            color:{footer_text};
                            font-size:11px;
                            font-weight:600;
                            line-height:17px;
                        ">
                            {footer_text_value}
                        </td>

                    </tr>

                </table>

            </td>

        </tr>

    </table>
    """


# ==========================================================
# NVR OFFLINE EMAIL
# ==========================================================

def send_nvr_offline_email(
    *,
    nvr,
    cameras,
    event_time
):

    subject = (
        f"🚨 [{nvr}] NVR OFFLINE "
        f"- {len(cameras or [])} Cameras Affected"
    )

    try:

        if not validate_smtp_config():

            return False

        cameras = cameras or []

        safe_nvr = html.escape(
            str(nvr)
        )

        safe_time = html.escape(
            str(event_time)
        )

        camera_table = build_nvr_camera_table(
            cameras,
            recovered=False
        )

        send_whatsapp_event(
            f"{nvr} NVR OFFLINE",
            (
                f"Cameras affected: {len(cameras)}\n"
                f"Event time: {event_time}"
            ),
            "CRITICAL",
        )

        body = f"""
        <!DOCTYPE html>

        <html>

        <head>

            <meta charset="UTF-8">

        </head>

        <body style="
            margin:0;
            padding:20px;
            background:#f4f6f8;
            font-family:Arial,Helvetica,sans-serif;
        ">

            <div style="
                max-width:900px;
                margin:auto;
                background:#ffffff;
                border-radius:14px;
                overflow:hidden;
                box-shadow:0 4px 18px rgba(0,0,0,.10);
            ">

                <div style="
                    padding:24px;
                    background:#b91c1c;
                    color:#ffffff;
                ">

                    <h1 style="
                        margin:0;
                        font-size:24px;
                    ">
                        🚨 NVR OFFLINE
                    </h1>

                    <p style="
                        margin:7px 0 0;
                        font-size:13px;
                    ">
                        {html.escape(str(EMAIL_BRAND))}
                    </p>

                </div>

                <div style="
                    padding:24px;
                ">

                    <table width="100%"
                           cellpadding="0"
                           cellspacing="0"
                           border="0">

                        <tr>

                            <td style="
                                padding:14px;
                                background:#f8fafc;
                                border:1px solid #e2e8f0;
                            ">

                                <strong>NVR:</strong>
                                {safe_nvr}

                            </td>

                        </tr>

                        <tr>
                            <td style="
                                padding:14px;
                                background:#fff7f7;
                                border:1px solid #fee2e2;
                            ">
                                <strong>Status:</strong>
                                <span style="
                                    color:#b91c1c;
                                    font-weight:800;
                                ">
                                    OFFLINE
                                </span>
                            </td>
                        </tr>

                        <tr>
                            <td style="
                                padding:14px;
                                background:#f8fafc;
                                border:1px solid #e2e8f0;
                            ">
                                <strong>Affected Cameras:</strong>
                                {len(cameras)}
                            </td>
                        </tr>

                        <tr>
                            <td style="
                                padding:14px;
                                background:#f8fafc;
                                border:1px solid #e2e8f0;
                            ">
                                <strong>Detected At:</strong>
                                {safe_time}
                            </td>
                        </tr>

                    </table>

                    {camera_table}

                </div>

                <div style="
                    padding:18px 24px;
                    background:#f8fafc;
                    color:#64748b;
                    font-size:12px;
                ">

                    VisionGuard AI -
                    Automated NVR Monitoring Alert

                </div>

            </div>

        </body>

        </html>
        """

        msg = MIMEMultipart(
            "alternative"
        )

        msg["From"] = SENDER_EMAIL
        msg["To"] = ", ".join(RECEIVER_EMAIL)
        msg["Subject"] = subject

        msg.attach(
            MIMEText(
                body,
                "html",
                "utf-8"
            )
        )

        with smtplib.SMTP(
            SMTP_SERVER,
            SMTP_PORT,
            timeout=20
        ) as server:

            server.ehlo()

            server.starttls()

            server.ehlo()

            print(
                "✅ NVR OFFLINE TLS OK"
            )

            server.login(
                SENDER_EMAIL,
                APP_PASSWORD
            )

            print(
                "✅ NVR OFFLINE LOGIN SUCCESS"
            )

            server.sendmail(
                SENDER_EMAIL,
                RECEIVER_EMAIL,
                msg.as_string()
            )

            print(
                "✅ NVR OFFLINE MAIL SENT"
            )

        log_email_success(
            subject
        )

        return True

    except Exception as e:

        log_email_failure(
            subject,
            e
        )

        return False


# ==========================================================
# NVR RECOVERY EMAIL
# ==========================================================

def send_nvr_recovery_email(
    *,
    nvr,
    cameras,
    event_time
):

    subject = (
        f"✅ [{nvr}] NVR RECOVERED "
        f"- {len(cameras or [])} Cameras Restored"
    )

    try:

        if not validate_smtp_config():

            return False

        cameras = cameras or []

        safe_nvr = html.escape(
            str(nvr)
        )

        safe_time = html.escape(
            str(event_time)
        )

        camera_table = build_nvr_camera_table(
            cameras,
            recovered=True
        )

        send_whatsapp_event(
            f"{nvr} NVR RECOVERED",
            (
                f"Cameras restored: {len(cameras)}\n"
                f"Event time: {event_time}"
            ),
            "RECOVERY",
        )

        body = f"""
        <!DOCTYPE html>

        <html>

        <head>

            <meta charset="UTF-8">

        </head>

        <body style="
            margin:0;
            padding:20px;
            background:#f4f6f8;
            font-family:Arial,Helvetica,sans-serif;
        ">

            <div style="
                max-width:900px;
                margin:auto;
                background:#ffffff;
                border-radius:14px;
                overflow:hidden;
                box-shadow:0 4px 18px rgba(0,0,0,.10);
            ">

                <div style="
                    padding:24px;
                    background:#15803d;
                    color:#ffffff;
                ">

                    <h1 style="
                        margin:0;
                        font-size:24px;
                    ">
                        ✅ NVR RECOVERED
                    </h1>

                    <p style="
                        margin:7px 0 0;
                        font-size:13px;
                    ">
                        {html.escape(str(EMAIL_BRAND))}
                    </p>

                </div>

                <div style="
                    padding:24px;
                ">

                    <table width="100%"
                           cellpadding="0"
                           cellspacing="0"
                           border="0">

                        <tr>

                            <td style="
                                padding:14px;
                                background:#f8fafc;
                                border:1px solid #e2e8f0;
                            ">

                                <strong>NVR:</strong>
                                {safe_nvr}

                            </td>

                        </tr>

                        <tr>

                            <td style="
                                padding:14px;
                                background:#f0fdf4;
                                border:1px solid #bbf7d0;
                            ">

                                <strong>Status:</strong>

                                <span style="
                                    color:#15803d;
                                    font-weight:800;
                                ">
                                    ONLINE
                                </span>

                            </td>

                        </tr>

                        <tr>

                            <td style="
                                padding:14px;
                                background:#f8fafc;
                                border:1px solid #e2e8f0;
                            ">

                                <strong>
                                    Cameras Restored:
                                </strong>

                                {len(cameras)}

                            </td>

                        </tr>

                        <tr>

                            <td style="
                                padding:14px;
                                background:#f8fafc;
                                border:1px solid #e2e8f0;
                            ">

                                <strong>
                                    Recovery Time:
                                </strong>

                                {safe_time}

                            </td>

                        </tr>

                    </table>

                    {camera_table}

                </div>

                <div style="
                    padding:18px 24px;
                    background:#f8fafc;
                    color:#64748b;
                    font-size:12px;
                ">

                    VisionGuard AI -
                    Automated NVR Monitoring Recovery

                </div>

            </div>

        </body>

        </html>
        """

        msg = MIMEMultipart(
            "alternative"
        )

        msg["From"] = SENDER_EMAIL
        msg["To"] = ", ".join(RECEIVER_EMAIL)
        msg["Subject"] = subject

        msg.attach(
            MIMEText(
                body,
                "html",
                "utf-8"
            )
        )

        with smtplib.SMTP(
            SMTP_SERVER,
            SMTP_PORT,
            timeout=20
        ) as server:

            server.ehlo()

            server.starttls()

            server.ehlo()

            server.login(
                SENDER_EMAIL,
                APP_PASSWORD
            )

            server.sendmail(
                SENDER_EMAIL,
                RECEIVER_EMAIL,
                msg.as_string()
            )

        log_email_success(
            subject
        )

        return True

    except Exception as e:

        log_email_failure(
            subject,
            e
        )

        return False


# ==========================================================
# DEVICE IDENTITY EMAIL
# ==========================================================

def send_identity_email(
    camera,
    nvr,
    ip,
    old_ip,
    new_ip,
    issues,
    event_time
):

    return send_warning_email(

        subject=(
            f"🚨 [{nvr}] "
            f"Device Identity Changed - {camera}"
        ),

        template_name="identity.html",

        camera=camera,

        nvr=nvr,

        ip=ip,

        old_ip=old_ip,

        new_ip=new_ip,

        message=issues,

        event_time=event_time

    )


# ==========================================================
# IP CONFLICT
# ==========================================================

def send_ip_conflict_email(
    camera,
    nvr,
    ip,
    event_time
):

    return send_warning_email(

        subject=(
            f"⚠️ [{nvr}] "
            f"Duplicate IP Detected"
        ),

        template_name="ip_conflict.html",

        camera=camera,

        nvr=nvr,

        ip=ip,

        message="Duplicate IP Detected",

        event_time=event_time

    )


# ==========================================================
# IP CONFLICT RESOLVED
# ==========================================================

def send_ip_conflict_resolved_email(
    event_time
):

    return send_warning_email(

        subject=(
            "✅ IP Conflict Resolved"
        ),

        template_name=(
            "ip_conflict_resolved.html"
        ),

        camera=(
            "All Monitored Cameras"
        ),

        nvr=(
            "All Connected NVRs"
        ),

        ip="-",

        message=(
            "No Duplicate IP Detected"
        ),

        event_time=event_time

    )


# ==========================================================
# VIDEO LOSS
# ==========================================================

def send_video_loss_email(
    camera,
    nvr,
    ip,
    event_time
):

    return send_warning_email(

        subject=(
            f"🎥 [{nvr}] "
            f"Video Loss - {camera}"
        ),

        template_name="video_loss.html",

        camera=camera,

        nvr=nvr,

        ip=ip,

        message="Video Stream Lost",

        event_time=event_time

    )


# ==========================================================
# VIDEO RESTORED
# ==========================================================

def send_video_restored_email(
    camera,
    nvr,
    ip,
    event_time
):

    return send_warning_email(

        subject=(
            f"🟢 [{nvr}] "
            f"Video Restored - {camera}"
        ),

        template_name="video_restored.html",

        camera=camera,

        nvr=nvr,

        ip=ip,

        message="Video Stream Restored",

        event_time=event_time

    )


# ==========================================================
# RECORDING LOSS
# ==========================================================

def send_recording_loss_email(
    camera,
    nvr,
    ip,
    loss_from,
    loss_to,
    duration,
    reason=(
        "Recording gap verified by Hikvision search."
    )
):

    print(
        "######## "
        "send_recording_loss_email "
        "CALLED ########"
    )

    return send_warning_email(

        subject=(
            f"⛔ [{nvr}] "
            f"Recording Loss - {camera}"
        ),

        template_name="video_loss.html",

        camera=camera,

        nvr=nvr,

        ip=ip,

        message=(

            f"Recording Interrupted\n\n"

            f"Missing From : {loss_from}\n"

            f"Missing To   : {loss_to}\n"

            f"Duration     : {duration}\n\n"

            f"Reason       : {reason}"

        ),

        event_time=loss_from

    )


# ==========================================================
# RECORDING RECOVERY
# ==========================================================

def send_recording_recovery_email(
    camera,
    nvr,
    ip,
    loss_from,
    loss_to,
    restored_at,
    duration
):

    return send_warning_email(

        subject=(
            f"✅ [{nvr}] "
            f"Recording Restored - {camera}"
        ),

        template_name="video_restored.html",

        camera=camera,

        nvr=nvr,

        ip=ip,

        message=(

            f"Recording Restored\n\n"

            f"Loss From : {loss_from}\n"

            f"Loss To   : {loss_to}\n"

            f"Recovered : {restored_at}\n"

            f"Duration  : {duration}"

        ),

        event_time=restored_at

    )


# ==========================================================
# PTZ POSITION CHANGE
# ==========================================================

def send_ptz_position_changed_email(
    camera,
    nvr,
    ip,
    channel,
    change,
    event_time,
):

    return send_warning_email(

        subject=(
            f"🚨 [{nvr}] "
            f"PTZ Camera Position Changed - {camera}"
        ),

        template_name=(
            "ptz_position_changed.html"
        ),

        camera=camera,

        nvr=nvr,

        ip=ip,

        message=(
            f"Channel {channel}: {change}"
        ),

        event_time=event_time,

    )


# ==========================================================
# CAMERA ANGLE CHANGE
# ==========================================================

def send_camera_angle_changed_email(
    camera,
    nvr,
    ip,
    channel,
    score,
    details,
    event_time,
):

    print()
    print("=" * 70)
    print(
        "🚨 CAMERA ANGLE CHANGE EMAIL TRIGGERED"
    )
    print("=" * 70)

    print(
        "Camera  :",
        camera
    )

    print(
        "NVR     :",
        nvr
    )

    print(
        "IP      :",
        ip
    )

    print(
        "Channel :",
        channel
    )

    print(
        "Score   :",
        score
    )

    print(
        "Details :",
        details
    )

    print(
        "Time    :",
        event_time
    )

    print("=" * 70)

    evidence_path = ""

    marker = "EVIDENCE_FILE="

    if marker in str(details):

        evidence_path = (
            str(details)
            .split(marker, 1)[1]
            .split(" | ", 1)[0]
            .strip()
        )

    return send_warning_email(

        subject=(
            f"🚨 [{nvr}] "
            f"Camera Angle Changed - {camera}"
        ),

        template_name=(
            "camera_angle_changed.html"
        ),

        camera=camera,

        nvr=nvr,

        ip=ip,

        message=(
            f"Channel {channel}: "
            f"Visual viewpoint changed | "
            f"Score {score} | "
            f"{details}"
        ),

        event_time=event_time,

        attachment_path=evidence_path,

    )


# ==========================================================
# CAMERA ANGLE RESTORED
# ==========================================================

def send_camera_angle_restored_email(
    camera,
    nvr,
    ip,
    channel,
    event_time,
):

    print()
    print("=" * 70)
    print(
        "🟢 CAMERA ANGLE RESTORED EMAIL TRIGGERED"
    )
    print("=" * 70)

    print(
        "Camera  :",
        camera
    )

    print(
        "NVR     :",
        nvr
    )

    print(
        "IP      :",
        ip
    )

    print(
        "Channel :",
        channel
    )

    print(
        "Time    :",
        event_time
    )

    print("=" * 70)

    return send_warning_email(

        subject=(
            f"🟢 [{nvr}] "
            f"Camera Angle Restored - {camera}"
        ),

        template_name=(
            "camera_angle_restored.html"
        ),

        camera=camera,

        nvr=nvr,

        ip=ip,

        message=(
            f"Channel {channel}: "
            f"Camera viewpoint returned "
            f"to the stored baseline."
        ),

        event_time=event_time,

    )


# ==========================================================
# MODULE LOAD
# ==========================================================

print(
    "✅ VisionGuard AI Enterprise Email Service Loaded"
)

print(
    "📧 SMTP Server :",
    f"{SMTP_SERVER}:{SMTP_PORT}"
)

print(
    "📧 Sender      :",
    SENDER_EMAIL
    if SENDER_EMAIL
    else
    "NOT CONFIGURED"
)

print(
    "📧 Receiver    :",
    RECEIVER_EMAIL
    if RECEIVER_EMAIL
    else
    "NOT CONFIGURED"
)

print(
    "📧 App Password:",
    "CONFIGURED"
    if APP_PASSWORD
    else
    "NOT CONFIGURED"
)


# ==========================================================
# CAMERA NVR MIGRATION
# ==========================================================

def send_camera_migration_email(
    camera,
    ip,
    old_nvr,
    old_nvr_serial,
    old_channel,
    new_nvr,
    new_nvr_serial,
    new_channel,
    event_time,
):

    return send_warning_email(

        subject=(
            f"🚨 Camera NVR Movement - {camera}"
        ),

        template_name=(
            "camera_migration.html"
        ),

        camera=camera,

        nvr=(
            f"{old_nvr} → {new_nvr}"
        ),

        ip=ip,

        message=(

            f"Previous NVR: {old_nvr}\n"

            f"Previous NVR Serial: "
            f"{old_nvr_serial}\n"

            f"Previous Channel: "
            f"CH-{old_channel}\n\n"

            f"Current NVR: {new_nvr}\n"

            f"Current NVR Serial: "
            f"{new_nvr_serial}\n"

            f"Current Channel: "
            f"CH-{new_channel}"

        ),

        event_time=event_time,

    )


# ==========================================================
# NVR HEALTH / SYSTEM HEALTH EMAIL
# ==========================================================

def send_nvr_health_email(
    *,
    nvr,
    ip,
    severity,
    title,
    description,
    metric="",
    threshold="",
    event_time="",
    cameras=None,
):
    """
    Send professional NVR health email.

    IMPORTANT:
    Camera inventory is shown ONLY for actual
    NVR connectivity/offline/recovery events.

    Memory / CPU / HDD / Temperature warnings
    do NOT show cameras as OFFLINE.
    """

    subject = ""

    try:

        if not validate_smtp_config():

            return False

        severity_upper = str(
            severity
        ).upper().strip()

        title_text = str(
            title or ""
        ).strip()

        metric_text = str(
            metric or ""
        ).strip()

        severity_safe = html.escape(
            str(severity)
        )

        title_safe = html.escape(
            title_text
        )

        nvr_safe = html.escape(
            str(nvr)
        )

        ip_safe = html.escape(
            str(ip)
        )

        desc_safe = (
            html.escape(
                str(description)
            )
            .replace(
                "\n",
                "<br>"
            )
        )

        metric_safe = html.escape(
            metric_text
        )

        threshold_safe = html.escape(
            str(threshold)
        )

        time_safe = html.escape(
            str(event_time)
        )

        brand_safe = html.escape(
            str(EMAIL_BRAND)
        )

        subject_prefix = (
            "🚨"
            if severity_upper in {
                "CRITICAL",
                "WARNING"
            }
            else
            "✅"
        )

        subject = (
            f"{subject_prefix} "
            f"[{nvr}] {title_text}"
        )

        # --------------------------------------------------
        # CAMERA TABLE GATE
        # --------------------------------------------------
        #
        # Only connectivity events can have affected
        # camera inventory.
        #
        # Memory / CPU / HDD / Temperature etc:
        # NO CAMERA TABLE.
        # --------------------------------------------------

        title_lower = title_text.lower()
        metric_lower = metric_text.lower()

        is_connectivity_event = (
            "offline" in title_lower
            or
            "recovered" in title_lower
            or
            "connectivity" in title_lower
            or
            "unreachable" in title_lower
            or
            "connectivity" in metric_lower
            or
            "offline" in metric_lower
        )

        camera_section = ""

        if is_connectivity_event:

            cameras = cameras or []

            is_recovery = (
                severity_upper == "INFO"
                or
                "recover" in title_lower
                or
                "online" in title_lower
            )

            camera_status = (
                "ONLINE"
                if is_recovery
                else
                "OFFLINE"
            )

            camera_status_class = (
                "camera-online"
                if is_recovery
                else
                "camera-offline"
            )

            camera_rows = ""

            for index, camera in enumerate(
                cameras,
                start=1
            ):

                camera_name = html.escape(
                    str(
                        camera.get(
                            "name",
                            camera.get(
                                "camera_name",
                                "Unknown Camera"
                            ),
                        )
                    )
                )

                camera_id = html.escape(
                    str(
                        camera.get(
                            "id",
                            camera.get(
                                "channel",
                                camera.get(
                                    "channel_id",
                                    "—"
                                ),
                            ),
                        )
                    )
                )

                camera_ip = html.escape(
                    str(
                        camera.get(
                            "ip",
                            camera.get(
                                "address",
                                "—"
                            ),
                        )
                    )
                )

                camera_rows += f"""
                <tr>
                    <td>{index}</td>
                    <td>{camera_name}</td>
                    <td>CH-{camera_id}</td>
                    <td>{camera_ip}</td>
                    <td class="{camera_status_class}">
                        {camera_status}
                    </td>
                </tr>
                """

            if camera_rows:

                camera_section = f"""
                <div class="camera-section">

                    <h2>
                        {
                            "Recovered Cameras"
                            if is_recovery
                            else
                            "Affected Cameras"
                        }
                        ({len(cameras)})
                    </h2>

                    <table class="camera-table">

                        <thead>

                            <tr>

                                <th>#</th>

                                <th>
                                    Camera
                                </th>

                                <th>
                                    ID / Channel
                                </th>

                                <th>
                                    IP Address
                                </th>

                                <th>
                                    Status
                                </th>

                            </tr>

                        </thead>

                        <tbody>

                            {camera_rows}

                        </tbody>

                    </table>

                </div>
                """

            else:

                camera_section = """
                <div class="camera-section">

                    <h2>
                        Affected Cameras (0)
                    </h2>

                    <div class="camera-empty">
                        No camera inventory was available
                        for this NVR connectivity incident.
                    </div>

                </div>
                """

        # --------------------------------------------------
        # HTML
        # --------------------------------------------------

        body = f"""
<!doctype html>

<html>

<head>

<meta charset="UTF-8">

<style>

body {{
    margin:0;
    padding:24px;
    background:#f1f5f9;
    font-family:Arial,Helvetica,sans-serif;
    color:#0f172a;
}}

.card {{
    max-width:760px;
    margin:auto;
    background:#ffffff;
    border-radius:14px;
    overflow:hidden;
    box-shadow:
        0 4px 18px
        rgba(15,23,42,.10);
}}

.head {{
    padding:24px;
    background:#b91c1c;
    color:#fff;
}}

.head.info {{
    background:#15803d;
}}

.head h1 {{
    margin:0 0 7px;
    font-size:23px;
}}

.head p {{
    margin:0;
    opacity:.92;
}}

.content {{
    padding:24px;
}}

.badge {{
    display:inline-block;
    padding:7px 12px;
    border-radius:999px;
    background:#fee2e2;
    color:#991b1b;
    font-weight:700;
    font-size:12px;
}}

.info .badge {{
    background:#dcfce7;
    color:#166534;
}}

table {{
    width:100%;
    border-collapse:collapse;
    margin-top:18px;
}}

th,
td {{
    padding:12px;
    border-bottom:1px solid #e5e7eb;
    text-align:left;
    font-size:14px;
    vertical-align:top;
}}

th {{
    width:28%;
    background:#f8fafc;
}}

.reason {{
    margin-top:20px;
    padding:16px;
    background:#fff7ed;
    border-left:4px solid #f97316;
    border-radius:8px;
}}

.camera-section {{
    margin-top:24px;
}}

.camera-section h2 {{
    margin:0 0 10px;
    font-size:18px;
    color:#0f172a;
}}

.camera-table {{
    width:100%;
    border-collapse:collapse;
    margin-top:10px;
}}

.camera-table th,
.camera-table td {{
    padding:10px;
    border-bottom:1px solid #e5e7eb;
    text-align:left;
    font-size:13px;
}}

.camera-table th {{
    background:#f8fafc;
}}

.camera-offline {{
    color:#b91c1c;
    font-weight:700;
}}

.camera-online {{
    color:#15803d;
    font-weight:700;
}}

.camera-empty {{
    padding:14px;
    background:#f8fafc;
    color:#64748b;
    border-radius:8px;
    font-size:13px;
}}

.footer {{
    padding:18px 24px;
    background:#f8fafc;
    color:#64748b;
    font-size:12px;
}}

</style>

</head>

<body>

<div class="card">

    <div class="head {
        'info'
        if severity_upper == 'INFO'
        else ''
    }">

        <h1>
            {subject_prefix}
            {title_safe}
        </h1>

        <p>
            {brand_safe}
        </p>

    </div>

    <div class="content">

        <span class="badge">
            {severity_safe}
        </span>

        <table>

            <tr>
                <th>NVR</th>
                <td>{nvr_safe}</td>
            </tr>

            <tr>
                <th>IP Address</th>
                <td>{ip_safe}</td>
            </tr>

            <tr>
                <th>Detection Time</th>
                <td>{time_safe}</td>
            </tr>

            <tr>
                <th>Metric</th>
                <td>
                    {metric_safe or '—'}
                </td>
            </tr>

            <tr>
                <th>Threshold</th>
                <td>
                    {threshold_safe or '—'}
                </td>
            </tr>

        </table>

        {camera_section}

        <div class="reason">

            <strong>
                Reason / Details
            </strong>

            <br><br>

            {desc_safe}

        </div>

    </div>

    <div class="footer">

        This is an automated alert generated by
        VisionGuard AI Enterprise Monitoring Platform.

    </div>

</div>

</body>

</html>
"""

        msg = MIMEMultipart(
            "alternative"
        )

        msg["From"] = SENDER_EMAIL

        msg["To"] = ", ".join(
            RECEIVER_EMAIL
        )

        msg["Subject"] = subject

        msg.attach(
            MIMEText(
                body,
                "html",
                "utf-8"
            )
        )

        with smtplib.SMTP(
            SMTP_SERVER,
            SMTP_PORT,
            timeout=20
        ) as server:

            server.ehlo()

            server.starttls()

            server.ehlo()

            server.login(
                SENDER_EMAIL,
                APP_PASSWORD
            )

            server.sendmail(
                SENDER_EMAIL,
                RECEIVER_EMAIL,
                msg.as_string()
            )

        log_email_success(
            subject
        )

        return True

    except Exception as exc:

        log_email_failure(
            subject
            if subject
            else
            "NVR HEALTH EMAIL",
            exc
        )

        return False


# ==========================================================
# DAILY 10:00 AM CCTV HEALTH REPORT
# ==========================================================

def send_daily_health_report_email(
    *,
    all_normal: bool,
    cameras_online: int,
    cameras_total: int,
    nvrs_online: int,
    nvrs_total: int,
    recording_ok: bool,
    storage_ok: bool,
    ip_conflict_count: int = 0,
    ip_conflict_ips=None,
    recording_loss_count: int = 0,
    recording_losses=None,
    time_results=None,
    time_drift_count: int = 0,
    time_check_failed_count: int = 0,
    angle_enabled: bool = False,
    angle_changed: int = 0,
    issues=None,
    report_time: str = "",
):
    """Professional daily 10:00 AM CCTV verification email."""

    try:

        if not validate_smtp_config():

            return False

        ip_conflict_ips = (
            ip_conflict_ips or []
        )

        recording_losses = (
            recording_losses or []
        )

        time_results = (
            time_results or []
        )

        issues = [
            str(x).strip()
            for x in (issues or [])
            if str(x).strip()
        ]

        cameras_offline = max(
            0,
            int(cameras_total)
            -
            int(cameras_online),
        )

        nvrs_offline = max(
            0,
            int(nvrs_total)
            -
            int(nvrs_online),
        )

        def esc(value):

            return html.escape(
                str(value or "")
            )

        overall_title = (
            "🟢 ALL SYSTEMS NORMAL"
            if all_normal
            else
            "🟠 ATTENTION REQUIRED"
        )

        overall_bg = (
            "#ecfdf5"
            if all_normal
            else
            "#fff7ed"
        )

        overall_border = (
            "#bbf7d0"
            if all_normal
            else
            "#fed7aa"
        )

        overall_color = (
            "#166534"
            if all_normal
            else
            "#b45309"
        )

        # --------------------------------------------------
        # NVR TIME TABLE
        # --------------------------------------------------

        time_rows = ""

        for item in time_results:

            nvr_name = esc(
                item.get(
                    "nvr",
                    "Unknown NVR"
                )
            )

            ip = esc(
                item.get(
                    "ip",
                    ""
                )
            )

            port = esc(
                item.get(
                    "port",
                    item.get(
                        "http_port",
                        "",
                    ),
                )
            )

            error = str(
                item.get(
                    "error",
                    ""
                ) or ""
            ).strip()

            drift = item.get(
                "time_drift"
            )

            difference = item.get(
                "difference_seconds"
            )

            nvr_time = str(
                item.get(
                    "nvr_time",
                    ""
                ) or ""
            ).strip()

            if error or drift is None:

                status = "CHECK FAILED"

                status_color = "#b45309"

                diff_text = "—"

                if error:

                    detail = error

                elif nvr_time:

                    detail = (
                        "NVR time was returned but "
                        "could not be validated."
                    )

                else:

                    detail = (
                        "NVR clock could not be read "
                        "from the configured HTTP port."
                    )

            elif drift:

                status = "TIME DRIFT"

                status_color = "#b91c1c"

                diff_text = (
                    f"{float(difference):+.1f} sec"
                    if difference is not None
                    else
                    "—"
                )

                detail = (
                    f"NVR time: {nvr_time}"
                    if nvr_time
                    else
                    "Clock difference exceeds "
                    "the configured tolerance."
                )

            else:

                status = "NORMAL"

                status_color = "#166534"

                diff_text = (
                    f"{float(difference):.1f} sec"
                    if difference is not None
                    else
                    "0 sec"
                )

                detail = (
                    f"NVR time: {nvr_time}"
                    if nvr_time
                    else
                    "Clock is within the "
                    "configured tolerance."
                )

            time_rows += f"""
            <tr>

                <td style="
                    padding:10px 8px;
                    border-bottom:1px solid #eef2f7;
                ">
                    {nvr_name}
                </td>

                <td style="
                    padding:10px 8px;
                    border-bottom:1px solid #eef2f7;
                ">
                    {ip}
                </td>

                <td style="
                    padding:10px 8px;
                    border-bottom:1px solid #eef2f7;
                    text-align:center;
                ">
                    {port}
                </td>

                <td style="
                    padding:10px 8px;
                    border-bottom:1px solid #eef2f7;
                    font-weight:800;
                    color:{status_color};
                ">
                    {status}
                </td>

                <td style="
                    padding:10px 8px;
                    border-bottom:1px solid #eef2f7;
                    text-align:center;
                ">
                    {esc(diff_text)}
                </td>

                <td style="
                    padding:10px 8px;
                    border-bottom:1px solid #eef2f7;
                    color:#475569;
                ">
                    {esc(detail)}
                </td>

            </tr>
            """

        # --------------------------------------------------
        # RECORDING DETAILS
        # --------------------------------------------------

        recording_details = ""

        if recording_losses:

            names = []

            for item in recording_losses[:50]:

                if isinstance(
                    item,
                    dict
                ):

                    names.append(
                        str(
                            item.get(
                                "camera"
                            )
                            or
                            item.get(
                                "camera_name"
                            )
                            or
                            item.get(
                                "name"
                            )
                            or
                            "Unknown Camera"
                        )
                    )

                else:

                    names.append(
                        str(item)
                    )

            recording_details = f"""
            <div style="
                margin-top:10px;
                color:#991b1b;
                font-size:12px;
            ">

                <strong>
                    Affected camera(s):
                </strong>

                {esc(", ".join(names))}

            </div>
            """

        # --------------------------------------------------
        # IP DETAILS
        # --------------------------------------------------

        ip_details = ""

        if ip_conflict_ips:

            ip_details = f"""
            <div style="
                margin-top:10px;
                color:#991b1b;
                font-size:12px;
            ">

                <strong>
                    Affected IP(s):
                </strong>

                {esc(
                    ", ".join(
                        map(
                            str,
                            ip_conflict_ips
                        )
                    )
                )}

            </div>
            """

        # --------------------------------------------------
        # ISSUE BLOCK
        # --------------------------------------------------

        issue_block = ""

        if issues:

            issue_items = "".join(

                f"""
                <li style="
                    margin:6px 0;
                    color:#7f1d1d;
                ">
                    {esc(item)}
                </li>
                """

                for item in issues

            )

            issue_block = f"""
            <div style="
                background:#fff7ed;
                border:1px solid #fed7aa;
                border-radius:12px;
                padding:16px 18px;
                margin-bottom:20px;
            ">

                <div style="
                    font-size:14px;
                    font-weight:800;
                    color:#9a3412;
                    margin-bottom:7px;
                ">
                    Issues Detected
                </div>

                <ul style="
                    margin:0;
                    padding-left:20px;
                ">
                    {issue_items}
                </ul>

            </div>
            """

        camera_status = (
            "NORMAL"
            if cameras_offline == 0
            else
            f"{cameras_offline} Offline"
        )

        nvr_status = (
            "NORMAL"
            if nvrs_offline == 0
            else
            f"{nvrs_offline} Offline"
        )

        ip_status = (
            "NORMAL - 0 Conflicts"
            if ip_conflict_count == 0
            else
            (
                f"ATTENTION - "
                f"{ip_conflict_count} Conflict(s)"
            )
        )

        recording_status = (
            "NORMAL - No Recording Loss"
            if recording_ok
            else
            (
                f"ATTENTION - "
                f"{recording_loss_count} Loss(es)"
            )
        )

        storage_status = (
            "NORMAL"
            if storage_ok
            else
            "ATTENTION REQUIRED"
        )

        if (
            time_drift_count == 0
            and
            time_check_failed_count == 0
        ):

            time_status = (
                "NORMAL - All NVR clocks verified"
            )

        else:

            time_status = (
                f"{time_drift_count} Time Drift + "
                f"{time_check_failed_count} Check Failed"
            )

        if not angle_enabled:

            angle_status = (
                "Monitor Disabled"
            )

        elif angle_changed == 0:

            angle_status = (
                "NORMAL - No Angle Change"
            )

        else:

            angle_status = (
                f"ATTENTION - "
                f"{angle_changed} angle change(s)"
            )

        html_content = f"""
        <!doctype html>

        <html>

        <body style="
            margin:0;
            padding:28px;
            background:#f4f7fb;
            font-family:Segoe UI,Arial,sans-serif;
            color:#0f172a;
        ">

        <div style="
            max-width:900px;
            margin:auto;
            background:#ffffff;
            border:1px solid #e2e8f0;
            border-radius:16px;
            overflow:hidden;
        ">

            <div style="
                background:linear-gradient(
                    135deg,
                    #0f3b92,
                    #2563eb
                );
                color:#ffffff;
                padding:24px 26px;
            ">

                <div style="
                    font-size:23px;
                    font-weight:800;
                ">
                    VisionGuard AI
                </div>

                <div style="
                    margin-top:5px;
                    color:#dbeafe;
                    font-size:13px;
                ">
                    TATA 1MG Security Operations Center
                </div>

                <div style="
                    margin-top:4px;
                    color:#dbeafe;
                    font-size:12px;
                ">
                    Daily CCTV Health Verification Report
                </div>

            </div>

            <div style="padding:25px 26px;">

                <div style="
                    background:{overall_bg};
                    border:1px solid {overall_border};
                    border-radius:12px;
                    padding:17px 19px;
                    margin-bottom:20px;
                ">

                    <div style="
                        font-size:19px;
                        font-weight:800;
                        color:{overall_color};
                    ">
                        {overall_title}
                    </div>

                    <div style="
                        margin-top:6px;
                        color:#475569;
                        font-size:13px;
                    ">

                        {
                            "All configured CCTV health checks "
                            "were successfully verified."
                            if all_normal
                            else
                            "One or more CCTV health checks "
                            "require attention."
                        }

                    </div>

                </div>

                {issue_block}

                <div style="
                    font-size:16px;
                    font-weight:800;
                    margin-bottom:10px;
                ">
                    Complete System Summary
                </div>

                <table style="
                    width:100%;
                    border-collapse:collapse;
                    font-size:13px;
                    margin-bottom:22px;
                ">

                    <tr>
                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            color:#64748b;
                        ">
                            Total Cameras
                        </td>

                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            text-align:right;
                            font-weight:800;
                        ">
                            {cameras_total}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            color:#64748b;
                        ">
                            Cameras Online
                        </td>

                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            text-align:right;
                            font-weight:800;
                            color:#166534;
                        ">
                            {cameras_online}/{cameras_total}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            color:#64748b;
                        ">
                            Cameras Offline
                        </td>

                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            text-align:right;
                            font-weight:800;
                        ">
                            {cameras_offline}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            color:#64748b;
                        ">
                            NVRs Online
                        </td>

                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            text-align:right;
                            font-weight:800;
                            color:{
                                '#166534'
                                if nvrs_online == nvrs_total
                                else
                                '#b45309'
                            };
                        ">
                            {nvrs_online}/{nvrs_total}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            color:#64748b;
                        ">
                            NVRs Offline
                        </td>

                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            text-align:right;
                            font-weight:800;
                        ">
                            {nvrs_offline}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            color:#64748b;
                        ">
                            IP Conflict Check
                        </td>

                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            text-align:right;
                            font-weight:800;
                        ">
                            {esc(ip_status)}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            color:#64748b;
                        ">
                            Recording Check
                        </td>

                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            text-align:right;
                            font-weight:800;
                        ">
                            {esc(recording_status)}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            color:#64748b;
                        ">
                            Storage / HDD
                        </td>

                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            text-align:right;
                            font-weight:800;
                        ">
                            {esc(storage_status)}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            color:#64748b;
                        ">
                            NVR Clock / Time
                        </td>

                        <td style="
                            padding:9px 8px;
                            border-bottom:1px solid #eef2f7;
                            text-align:right;
                            font-weight:800;
                        ">
                            {esc(time_status)}
                        </td>
                    </tr>

                    <tr>
                        <td style="
                            padding:9px 8px;
                            color:#64748b;
                        ">
                            Camera Angle
                        </td>

                        <td style="
                            padding:9px 8px;
                            text-align:right;
                            font-weight:800;
                        ">
                            {esc(angle_status)}
                        </td>
                    </tr>

                </table>

                {ip_details}

                {recording_details}

                <div style="
                    font-size:16px;
                    font-weight:800;
                    margin:24px 0 10px;
                ">
                    NVR Clock / Time Verification
                </div>

                <div style="
                    overflow-x:auto;
                    border:1px solid #e2e8f0;
                    border-radius:10px;
                ">

                    <table style="
                        width:100%;
                        border-collapse:collapse;
                        font-size:12px;
                    ">

                        <thead>

                            <tr style="
                                background:#f8fafc;
                            ">

                                <th style="
                                    padding:10px 8px;
                                    text-align:left;
                                ">
                                    NVR
                                </th>

                                <th style="
                                    padding:10px 8px;
                                    text-align:left;
                                ">
                                    IP
                                </th>

                                <th style="
                                    padding:10px 8px;
                                    text-align:center;
                                ">
                                    HTTP Port
                                </th>

                                <th style="
                                    padding:10px 8px;
                                    text-align:left;
                                ">
                                    Status
                                </th>

                                <th style="
                                    padding:10px 8px;
                                    text-align:center;
                                ">
                                    Difference
                                </th>

                                <th style="
                                    padding:10px 8px;
                                    text-align:left;
                                ">
                                    Details
                                </th>

                            </tr>

                        </thead>

                        <tbody>

                            {time_rows}

                        </tbody>

                    </table>

                </div>

                <div style="
                    margin-top:22px;
                    padding-top:14px;
                    border-top:1px solid #eef2f7;
                    font-size:11px;
                    color:#94a3b8;
                    line-height:1.6;
                ">

                    Automated VisionGuard AI report generated at
                    {esc(report_time)}.

                    <br>

                    NVR clock verification is independent of NVR
                    connectivity status. A clock-check failure does not
                    automatically classify the NVR as offline.

                </div>

            </div>

        </div>

        </body>

        </html>
        """

        subject = (
            "VisionGuard – Daily CCTV Health Report – "
            "All Systems Normal"
            if all_normal
            else
            "VisionGuard – Daily CCTV Health Report – "
            "Attention Required"
        )

        msg = MIMEMultipart(
            "alternative"
        )

        msg["From"] = SENDER_EMAIL

        msg["To"] = ", ".join(
            RECEIVER_EMAIL
        )

        msg["Subject"] = subject

        msg.attach(
            MIMEText(
                html_content,
                "html",
                "utf-8",
            )
        )

        with smtplib.SMTP(
            SMTP_SERVER,
            SMTP_PORT,
            timeout=20,
        ) as server:

            server.ehlo()

            server.starttls()

            server.ehlo()

            server.login(
                SENDER_EMAIL,
                APP_PASSWORD,
            )

            server.sendmail(
                SENDER_EMAIL,
                RECEIVER_EMAIL,
                msg.as_string(),
            )

        log_email_success(
            subject
        )

        return True

    except Exception as exc:

        log_email_failure(
            "VisionGuard – Daily CCTV Health Report",
            exc,
        )

        print(
            f"[DAILY REPORT EMAIL ERROR] {exc}"
        )

        return False


# ==========================================================
# APPLICATION PASSWORD RESET EMAIL
# ==========================================================

def send_app_password_reset_email(
    *,
    recipient: str,
    username: str,
    reset_url: str,
    expires_minutes: int = 15,
):
    """Send a one-time application password reset link."""

    if not SENDER_EMAIL or not APP_PASSWORD:

        raise RuntimeError(
            "VisionGuard SMTP is not configured. Set "
            "VISIONGUARD_SENDER_EMAIL and "
            "VISIONGUARD_APP_PASSWORD."
        )

    safe_user = html.escape(
        str(username)
    )

    safe_url = html.escape(
        str(reset_url),
        quote=True
    )

    message = MIMEMultipart(
        "alternative"
    )

    message["Subject"] = (
        "VisionGuard AI - "
        "Administrator Password Reset"
    )

    message["From"] = SENDER_EMAIL

    message["To"] = recipient

    html_content = f"""
    <html>

      <body style="
        margin:0;
        background:#071426;
        font-family:Arial,sans-serif;
        color:#dbeafe;
        padding:28px;
      ">

        <div style="
          max-width:620px;
          margin:auto;
          background:#0b1d34;
          border:1px solid #1e4770;
          border-radius:12px;
          padding:28px;
        ">

          <div style="
            color:#45e6a6;
            font-size:12px;
            font-weight:700;
            letter-spacing:2px;
          ">
            VISIONGUARD AI
          </div>

          <h2 style="
            color:#ffffff;
            margin:10px 0 8px;
          ">
            Administrator Password Reset
          </h2>

          <p style="
            color:#9fb6d1;
            line-height:1.6;
          ">

            A password reset was requested for
            the VisionGuard application account

            <b style="color:#ffffff;">
              {safe_user}
            </b>.

          </p>

          <p style="
            margin:24px 0;
          ">

            <a href="{safe_url}"
               style="
                 display:inline-block;
                 padding:12px 18px;
                 background:#1769e0;
                 color:#ffffff;
                 text-decoration:none;
                 border-radius:7px;
                 font-weight:700;
               ">

              RESET PASSWORD

            </a>

          </p>

          <p style="
            color:#7f96b0;
            font-size:12px;
            line-height:1.6;
          ">

            This link is valid for
            {expires_minutes} minutes and can
            be used only once.

            If you did not request this reset,
            no action is required.

          </p>

          <div style="
            margin-top:24px;
            padding-top:16px;
            border-top:1px solid #1c3653;
            color:#647d9a;
            font-size:11px;
          ">

            VisionGuard AI Enterprise
            Monitoring Platform

          </div>

        </div>

      </body>

    </html>
    """

    message.attach(
        MIMEText(
            html_content,
            "html",
            "utf-8"
        )
    )

    with smtplib.SMTP(
        SMTP_SERVER,
        SMTP_PORT,
        timeout=15
    ) as server:

        server.ehlo()

        server.starttls()

        server.ehlo()

        server.login(
            SENDER_EMAIL,
            APP_PASSWORD
        )

        server.sendmail(
            SENDER_EMAIL,
            [recipient],
            message.as_string()
        )


# ==========================================================
# PASSWORD RECOVERY OTP
# ==========================================================

def send_password_recovery_otp(
    *,
    recipient: str,
    nvr_name: str,
    otp: str,
    expires_minutes: int = 10,
):
    """Send a VisionGuard recovery authorization code."""

    if not SENDER_EMAIL or not APP_PASSWORD:

        raise RuntimeError(
            "VisionGuard SMTP is not configured. Set "
            "VISIONGUARD_SENDER_EMAIL and "
            "VISIONGUARD_APP_PASSWORD."
        )

    message = MIMEMultipart(
        "alternative"
    )

    message["Subject"] = (
        "VisionGuard NVR Password Recovery OTP "
        f"- {nvr_name}"
    )

    message["From"] = SENDER_EMAIL

    message["To"] = recipient

    html_content = f"""
    <html>

      <body style="
        font-family:Arial,sans-serif;
      ">

        <h2>
          VisionGuard AI -
          NVR Password Recovery
        </h2>

        <p>
          <b>NVR:</b>
          {html.escape(nvr_name)}
        </p>

        <p>
          Your VisionGuard recovery
          verification code is:
        </p>

        <h1 style="
          letter-spacing:6px;
        ">
          {html.escape(otp)}
        </h1>

        <p>
          This code expires in
          {expires_minutes} minutes.
        </p>

        <p>
          This is an application authorization
          code. It does not bypass Hikvision
          authentication or replace an official
          Hikvision recovery code.
        </p>

      </body>

    </html>
    """

    message.attach(
        MIMEText(
            html_content,
            "html",
            "utf-8"
        )
    )

    with smtplib.SMTP(
        SMTP_SERVER,
        SMTP_PORT,
        timeout=15
    ) as server:

        server.ehlo()

        server.starttls()

        server.ehlo()

        server.login(
            SENDER_EMAIL,
            APP_PASSWORD
        )

        server.sendmail(
            SENDER_EMAIL,
            [recipient],
            message.as_string()
        )


# ==========================================================
# HIKVISION OFFICIAL RECOVERY QR RELAY
# ==========================================================

def send_hikvision_recovery_qr(
    *,
    attachment_path: str,
    nvr_name: str,
    nvr_ip: str
):
    """
    Relay the exact user-exported Hikvision recovery QR
    without modifying it.
    """

    recipient = (
        "pw_recovery@hikvision.com"
    )

    if not SENDER_EMAIL or not APP_PASSWORD:

        raise RuntimeError(
            "VisionGuard SMTP is not configured."
        )

    path = Path(
        attachment_path
    )

    if (
        not path.exists()
        or
        path.stat().st_size == 0
    ):

        raise RuntimeError(
            "Recovery QR attachment is empty "
            "or missing."
        )

    if (
        path.stat().st_size
        >
        10 * 1024 * 1024
    ):

        raise RuntimeError(
            "Recovery QR attachment exceeds "
            "the 10 MB limit."
        )

    suffix = path.suffix.lower()

    allowed = {
        ".png",
        ".jpg",
        ".jpeg",
        ".bmp",
        ".zip"
    }

    if suffix not in allowed:

        raise RuntimeError(
            "Unsupported recovery file. Use "
            "the original Hikvision PNG/JPG/BMP "
            "or device export ZIP."
        )

    raw = path.read_bytes()

    msg = MIMEMultipart(
        "mixed"
    )

    msg["Subject"] = (
        f"Password Recovery QR - "
        f"{nvr_name} - {nvr_ip}"
    )

    msg["From"] = SENDER_EMAIL

    msg["To"] = recipient

    msg.attach(
        MIMEText(

            f"Authorized password recovery request "
            f"for {nvr_name} ({nvr_ip}).\n"

            "The attachment is the original recovery "
            "export from the NVR's official "
            "Forgot Password -> Verify by Reserved "
            "Email workflow.\n"

            "Do not use a screenshot of the QR; use "
            "the NVR-exported recovery file.",

            "plain",

            "utf-8"

        )
    )

    if suffix == ".png":

        part = MIMEImage(
            raw,
            _subtype="png"
        )

    elif suffix in {
        ".jpg",
        ".jpeg"
    }:

        part = MIMEImage(
            raw,
            _subtype="jpeg"
        )

    elif suffix == ".bmp":

        part = MIMEImage(
            raw,
            _subtype="bmp"
        )

    else:

        part = MIMEApplication(
            raw,
            _subtype="zip"
        )

    part.add_header(
        "Content-Disposition",
        "attachment",
        filename=path.name
    )

    msg.attach(
        part
    )

    with smtplib.SMTP(
        SMTP_SERVER,
        SMTP_PORT,
        timeout=15
    ) as server:

        server.ehlo()

        server.starttls()

        server.ehlo()

        server.login(
            SENDER_EMAIL,
            APP_PASSWORD
        )

        server.sendmail(
            SENDER_EMAIL,
            [recipient],
            msg.as_string()
        )

    print(
        "[HIKVISION RECOVERY] "
        f"Sent original attachment: "
        f"{path.name} "
        f"({len(raw)} bytes, "
        f"{part.get_content_type()})"
    )

    return True

# ==========================================================
# 24-HOUR A-Z SECURITY & OPERATIONS AUDIT EMAIL
# ==========================================================


def send_24h_audit_email(
    *,
    audit_report,
    attachment_path=None,
):
    """
    Professional compact 24-hour Security & Operations Audit email.

    Email body:
      - Management-friendly summary
      - KPI cards
      - NVR operations
      - security/user activity
      - recording/camera activity
      - evidence coverage

    Complete raw evidence remains in the JSON attachment.
    """

    import json
    from email.mime.application import MIMEApplication

    try:

        if (
            not SENDER_EMAIL
            or not APP_PASSWORD
            or not RECEIVER_EMAIL
        ):
            print(
                "[24H AUDIT] SMTP configuration incomplete."
            )
            return False

        audit = audit_report or {}

        report = audit.get("report", {})
        overall = audit.get("overall", {})
        coverage = audit.get("coverage", {})
        nvr_operations = audit.get(
            "nvr_operations",
            {}
        )
        security_alerts = audit.get(
            "security_alerts",
            {}
        )
        recording_activity = audit.get(
            "recording_activity",
            {}
        )
        camera_activity = audit.get(
            "camera_assignment_activity",
            {}
        )
        application_activity = audit.get(
            "application_activity",
            {}
        )
        audit_events = audit.get(
            "audit_events",
            {}
        )

        period_start = str(
            report.get(
                "period_start",
                "N/A"
            )
        )

        period_end = str(
            report.get(
                "period_end",
                "N/A"
            )
        )

        status = str(
            overall.get(
                "status",
                audit.get(
                    "status",
                    "UNKNOWN"
                )
            )
        )

        # --------------------------------------------------
        # Helpers
        # --------------------------------------------------

        def esc(value):
            return html.escape(
                str(value)
                if value is not None
                else ""
            )

        def clean_label(value):
            return str(value).replace(
                "_",
                " "
            ).strip().title()

        def badge(value):
            value = str(value or "N/A").upper()

            if value in (
                "CONFIRMED",
                "NORMAL",
                "OK",
                "NO EVENTS RECORDED",
            ):
                cls = "green"

            elif value in (
                "PARTIAL",
                "PARTIAL COVERAGE",
                "EVIDENCE LIMITED",
                "DATA NOT AVAILABLE",
                "FAILED TO COLLECT",
            ):
                cls = "amber"

            else:
                cls = "red"

            return (
                '<span class="badge '
                + cls
                + '">'
                + esc(value)
                + "</span>"
            )

        def get_count(obj):
            if not isinstance(obj, dict):
                return 0

            for key in (
                "event_count",
                "count",
                "total",
            ):
                value = obj.get(key)

                if isinstance(value, int):
                    return value

            return 0

        def get_status(obj):
            if isinstance(obj, dict):
                return obj.get(
                    "status",
                    "DATA NOT AVAILABLE"
                )

            return "DATA NOT AVAILABLE"

        def short_events(obj):
            """
            Extract a small readable event list.
            Full evidence stays in JSON.
            """

            if not isinstance(obj, dict):
                return []

            events = obj.get(
                "events",
                []
            )

            if not isinstance(events, list):
                return []

            return [
                item
                for item in events
                if isinstance(item, dict)
            ]

        def event_table(events, limit=8):
            if not events:
                return (
                    '<div class="empty">'
                    "No events recorded."
                    "</div>"
                )

            rows = []

            for item in events[:limit]:

                time_value = (
                    item.get("time")
                    or item.get("timestamp")
                    or item.get("created")
                    or item.get("event_time")
                    or ""
                )

                event_value = (
                    item.get("action")
                    or item.get("event")
                    or item.get("type")
                    or item.get("status")
                    or ""
                )

                target_value = (
                    item.get("target")
                    or item.get("camera")
                    or item.get("nvr")
                    or item.get("device")
                    or ""
                )

                details_value = (
                    item.get("details")
                    or item.get("reason")
                    or item.get("message")
                    or ""
                )

                if isinstance(
                    details_value,
                    (dict, list)
                ):
                    details_value = json.dumps(
                        details_value,
                        ensure_ascii=False
                    )

                rows.append(
                    "<tr>"
                    "<td>"
                    + esc(time_value)
                    + "</td>"
                    "<td>"
                    + esc(event_value)
                    + "</td>"
                    "<td>"
                    + esc(target_value)
                    + "</td>"
                    "<td>"
                    + esc(details_value)
                    + "</td>"
                    "</tr>"
                )

            more = ""

            if len(events) > limit:
                more = (
                    '<div class="more">'
                    + str(len(events) - limit)
                    + " additional events are available "
                    "in the attached JSON evidence."
                    "</div>"
                )

            return (
                '<div class="table-wrap">'
                '<table class="event-table">'
                "<thead>"
                "<tr>"
                "<th>Time</th>"
                "<th>Event</th>"
                "<th>Target</th>"
                "<th>Details</th>"
                "</tr>"
                "</thead>"
                "<tbody>"
                + "".join(rows)
                + "</tbody>"
                "</table>"
                "</div>"
                + more
            )

        def section(title, status_value, body):

            return (
                '<div class="section">'
                '<div class="section-head">'
                '<span class="section-title">'
                + esc(title)
                + "</span>"
                + badge(status_value)
                + "</div>"
                + body
                + "</div>"
            )

        # --------------------------------------------------
        # NVR KPI calculation
        # --------------------------------------------------

        nvr_total = 12
        camera_total = 196

        nvr_offline = 0
        nvr_recovery = 0
        nvr_security = 0
        nvr_user_config = 0
        nvr_camera = 0
        nvr_recording = 0

        nvr_rows = []

        if isinstance(
            nvr_operations,
            dict
        ):

            for nvr_name, item in (
                nvr_operations.items()
            ):

                if not isinstance(
                    item,
                    dict
                ):
                    continue

                counts = item.get(
                    "counts",
                    {}
                )

                if not isinstance(
                    counts,
                    dict
                ):
                    counts = {}

                offline = int(
                    counts.get(
                        "offline",
                        0
                    ) or 0
                )

                recovery = int(
                    counts.get(
                        "recovery",
                        0
                    ) or 0
                )

                security = int(
                    counts.get(
                        "security",
                        0
                    ) or 0
                )

                user_config = int(
                    counts.get(
                        "user_config",
                        0
                    ) or 0
                )

                camera = int(
                    counts.get(
                        "camera",
                        0
                    ) or 0
                )

                recording = int(
                    counts.get(
                        "recording",
                        0
                    ) or 0
                )

                nvr_offline += offline
                nvr_recovery += recovery
                nvr_security += security
                nvr_user_config += user_config
                nvr_camera += camera
                nvr_recording += recording

                nvr_rows.append(
                    "<tr>"
                    "<td><b>"
                    + esc(nvr_name)
                    + "</b></td>"
                    "<td>"
                    + esc(
                        item.get(
                            "status",
                            "DATA NOT AVAILABLE"
                        )
                    )
                    + "</td>"
                    "<td>"
                    + str(offline)
                    + "</td>"
                    "<td>"
                    + str(recovery)
                    + "</td>"
                    "<td>"
                    + str(security)
                    + "</td>"
                    "<td>"
                    + str(user_config)
                    + "</td>"
                    "<td>"
                    + str(camera)
                    + "</td>"
                    "<td>"
                    + str(recording)
                    + "</td>"
                    "</tr>"
                )

        # --------------------------------------------------
        # KPI values
        # --------------------------------------------------

        security_count = (
            get_count(security_alerts)
            + nvr_security
        )

        recording_count = get_count(
            recording_activity
        )

        camera_count = get_count(
            camera_activity
        )

        application_count = get_count(
            application_activity
        )

        audit_event_count = get_count(
            audit_events
        )

        # --------------------------------------------------
        # NVR table
        # --------------------------------------------------

        if nvr_rows:

            nvr_table = (
                '<div class="table-wrap">'
                '<table class="nvr-table">'
                "<thead>"
                "<tr>"
                "<th>NVR</th>"
                "<th>Status</th>"
                "<th>Offline</th>"
                "<th>Recovery</th>"
                "<th>Security</th>"
                "<th>User / Config</th>"
                "<th>Camera</th>"
                "<th>Recording</th>"
                "</tr>"
                "</thead>"
                "<tbody>"
                + "".join(nvr_rows)
                + "</tbody>"
                "</table>"
                "</div>"
            )

        else:

            nvr_table = (
                '<div class="empty">'
                "NVR operation evidence not available."
                "</div>"
            )

        # --------------------------------------------------
        # Security / authentication events
        # --------------------------------------------------

        security_events = short_events(
            security_alerts
        )

        application_events = short_events(
            application_activity
        )

        recording_events = short_events(
            recording_activity
        )

        camera_events = short_events(
            camera_activity
        )

        # --------------------------------------------------
        # Coverage
        # --------------------------------------------------

        coverage_rows = []

        if isinstance(
            coverage,
            dict
        ):

            for key, value in coverage.items():

                coverage_rows.append(
                    "<tr>"
                    "<td>"
                    + esc(clean_label(key))
                    + "</td>"
                    "<td>"
                    + badge(value)
                    + "</td>"
                    "</tr>"
                )

        coverage_table = (
            '<table class="coverage-table">'
            "<tbody>"
            + "".join(coverage_rows)
            + "</tbody>"
            "</table>"
        )

        # --------------------------------------------------
        # Executive summary text
        # --------------------------------------------------

        if "PARTIAL" in status.upper():
            summary_text = (
                "The audit was generated successfully. "
                "Some historical evidence sources do not "
                "provide complete 24-hour coverage, so the "
                "report explicitly identifies those limitations."
            )

        elif "DATA NOT AVAILABLE" in status.upper():
            summary_text = (
                "The audit was generated, but one or more "
                "required evidence sources were unavailable."
            )

        else:
            summary_text = (
                "The 24-hour security and operations audit "
                "was generated from the available evidence sources."
            )

        # --------------------------------------------------
        # Subject
        # --------------------------------------------------

        subject = (
            "VisionGuard | 24-Hour Security & Operations Audit | "
            + status
        )

        msg = MIMEMultipart("mixed")

        msg["Subject"] = subject
        msg["From"] = SENDER_EMAIL
        msg["To"] = ", ".join(
            RECEIVER_EMAIL
        )

        # --------------------------------------------------
        # Professional HTML
        # --------------------------------------------------

        body = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">

<style>

body {
    margin: 0;
    padding: 0;
    background: #eef2f7;
    font-family: Arial, Helvetica, sans-serif;
    color: #1f2937;
}

.wrapper {
    width: 100%;
    padding: 22px 0;
}

.container {
    width: 920px;
    max-width: 94%;
    margin: 0 auto;
    background: #ffffff;
    border: 1px solid #d9e1eb;
    border-radius: 10px;
    overflow: hidden;
}

.header {
    background: #123b70;
    padding: 24px 28px;
    color: #ffffff;
}

.brand {
    font-size: 22px;
    font-weight: 700;
    margin-bottom: 5px;
}

.title {
    font-size: 17px;
    font-weight: 600;
    margin-bottom: 7px;
}

.header-meta {
    font-size: 12px;
    opacity: 0.9;
    line-height: 1.6;
}

.scope {
    padding: 14px 28px;
    background: #f7f9fc;
    border-bottom: 1px solid #e0e6ee;
    font-size: 12px;
    color: #526071;
}

.kpis {
    display: table;
    width: calc(100% - 40px);
    margin: 20px;
    border-spacing: 8px;
    table-layout: fixed;
}

.kpi {
    display: table-cell;
    width: 20%;
    background: #ffffff;
    border: 1px solid #dce3ec;
    border-radius: 7px;
    padding: 13px 10px;
    text-align: center;
    vertical-align: middle;
}

.kpi-value {
    font-size: 22px;
    font-weight: 700;
    color: #123b70;
}

.kpi-label {
    margin-top: 5px;
    font-size: 10px;
    color: #6b7280;
    text-transform: uppercase;
    letter-spacing: .3px;
}

.summary {
    margin: 0 28px 18px 28px;
    padding: 15px 17px;
    background: #f8fafc;
    border-left: 4px solid #2d6cdf;
    border-radius: 4px;
    font-size: 12px;
    line-height: 1.65;
}

.section {
    margin: 0 28px 15px 28px;
    border: 1px solid #dce3ec;
    border-radius: 7px;
    overflow: hidden;
}

.section-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #f5f7fa;
    padding: 11px 14px;
    border-bottom: 1px solid #dce3ec;
}

.section-title {
    font-size: 14px;
    font-weight: 700;
    color: #20334d;
}

.badge {
    display: inline-block;
    padding: 4px 8px;
    border-radius: 10px;
    font-size: 9px;
    font-weight: 700;
    letter-spacing: .2px;
}

.green {
    background: #e6f6ec;
    color: #18713d;
}

.amber {
    background: #fff2d6;
    color: #946200;
}

.red {
    background: #fde8e8;
    color: #a12626;
}

.section-body {
    padding: 13px 14px;
}

.nvr-table,
.event-table,
.coverage-table {
    width: 100%;
    border-collapse: collapse;
}

.nvr-table th,
.nvr-table td,
.event-table th,
.event-table td,
.coverage-table td {
    border-bottom: 1px solid #e6ebf1;
    padding: 8px 7px;
    font-size: 10px;
    text-align: left;
    vertical-align: top;
}

.nvr-table th,
.event-table th {
    background: #edf2f7;
    color: #44546a;
    font-weight: 700;
}

.nvr-table td {
    color: #374151;
}

.coverage-table td:first-child {
    width: 55%;
    color: #566477;
}

.table-wrap {
    overflow-x: auto;
}

.empty {
    padding: 13px;
    color: #6b7280;
    font-size: 11px;
}

.more {
    padding: 9px 12px;
    background: #f8fafc;
    color: #64748b;
    font-size: 10px;
}

.footer {
    margin-top: 22px;
    padding: 18px 28px;
    background: #f5f7fa;
    border-top: 1px solid #dce3ec;
    color: #687386;
    font-size: 10px;
    line-height: 1.65;
}

@media only screen and (max-width: 700px) {
    .kpis {
        display: block;
    }

    .kpi {
        display: block;
        width: auto;
        margin-bottom: 8px;
    }
}

</style>
</head>

<body>

<div class="wrapper">

<div class="container">

<div class="header">
    <div class="brand">VisionGuard AI</div>
    <div class="title">
        24-Hour Security &amp; Operations Audit
    </div>
    <div class="header-meta">
        Tata 1mg NVR Security Operations Center
    </div>
</div>

<div class="scope">
    <b>Audit Period:</b>
    """ + esc(period_start) + """
    &nbsp;&nbsp;→&nbsp;&nbsp;
    """ + esc(period_end) + """
    <br>
    <b>Scope:</b> 12 NVRs &nbsp;|&nbsp; 196 Cameras
    <br>
    <b>Overall Evidence:</b>
    """ + badge(status) + """
</div>

<div class="kpis">

<div class="kpi">
    <div class="kpi-value">""" + str(nvr_total) + """</div>
    <div class="kpi-label">NVRs Audited</div>
</div>

<div class="kpi">
    <div class="kpi-value">""" + str(camera_total) + """</div>
    <div class="kpi-label">Cameras in Scope</div>
</div>

<div class="kpi">
    <div class="kpi-value">""" + str(nvr_offline) + """</div>
    <div class="kpi-label">NVR Offline Events</div>
</div>

<div class="kpi">
    <div class="kpi-value">""" + str(nvr_recovery) + """</div>
    <div class="kpi-label">NVR Recoveries</div>
</div>

<div class="kpi">
    <div class="kpi-value">""" + str(security_count) + """</div>
    <div class="kpi-label">Security Events</div>
</div>

</div>

<div class="summary">
    <b>Executive Summary</b><br>
    """ + esc(summary_text) + """
</div>

""" + section(
    "01 · NVR Availability & Operations",
    (
        "CONFIRMED"
        if nvr_offline or nvr_recovery
        else "DATA NOT AVAILABLE"
    ),
    '<div class="section-body">'
    + nvr_table
    + "</div>"
) + """

""" + section(
    "02 · Security & Authentication",
    get_status(security_alerts),
    '<div class="section-body">'
    + event_table(security_events)
    + "</div>"
) + """

""" + section(
    "03 · Recording Activity",
    get_status(recording_activity),
    '<div class="section-body">'
    + event_table(recording_events)
    + "</div>"
) + """

""" + section(
    "04 · Camera Assignment & Configuration",
    get_status(camera_activity),
    '<div class="section-body">'
    + event_table(camera_events)
    + "</div>"
) + """

""" + section(
    "05 · Application & Backend Activity",
    get_status(application_activity),
    '<div class="section-body">'
    + event_table(application_events)
    + "</div>"
) + """

""" + section(
    "06 · Evidence Coverage",
    status,
    '<div class="section-body">'
    + coverage_table
    + "</div>"
) + """

<div class="section">

<div class="section-head">
    <span class="section-title">
        07 · Audit Information
    </span>
    <span class="badge green">
        JSON EVIDENCE ATTACHED
    </span>
</div>

<div class="section-body">

<table class="coverage-table">

<tr>
<td>Detailed Audit Events</td>
<td><b>""" + str(audit_event_count) + """</b></td>
</tr>

<tr>
<td>Application Activity Records</td>
<td><b>""" + str(application_count) + """</b></td>
</tr>

<tr>
<td>Recording Activity Records</td>
<td><b>""" + str(recording_count) + """</b></td>
</tr>

<tr>
<td>Camera Activity Records</td>
<td><b>""" + str(camera_count) + """</b></td>
</tr>

<tr>
<td>NVR Security / Configuration Events</td>
<td><b>""" + str(
    nvr_security
    + nvr_user_config
    + nvr_camera
) + """</b></td>
</tr>

</table>

</div>

</div>

<div class="footer">

<b>Evidence policy</b><br>

CONFIRMED = evidence verifies the event.<br>
NO EVENTS RECORDED = the available source covered the requested
window and no matching event was recorded.<br>
DATA NOT AVAILABLE = the required source was unavailable or
insufficient to establish a conclusion.<br>
PARTIAL COVERAGE = only part of the requested audit period was
available.<br>
FAILED TO COLLECT = collection was attempted but failed.

<br><br>

The attached JSON file contains the detailed machine-readable
audit evidence. The email body intentionally presents a compact
management view.

<br><br>

<b>VisionGuard AI · Security &amp; Operations Audit</b>

</div>

</div>

</div>

</body>
</html>
"""

        msg.attach(
            MIMEText(
                body,
                "html",
                "utf-8"
            )
        )

        # --------------------------------------------------
        # Attach complete JSON evidence
        # --------------------------------------------------

        if attachment_path:

            attachment = Path(
                attachment_path
            )

            if attachment.exists():

                with attachment.open(
                    "rb"
                ) as handle:

                    part = MIMEApplication(
                        handle.read(),
                        _subtype="json"
                    )

                part.add_header(
                    "Content-Disposition",
                    "attachment",
                    filename=attachment.name
                )

                msg.attach(part)

        # --------------------------------------------------
        # Send
        # --------------------------------------------------

        with smtplib.SMTP(
            SMTP_SERVER,
            SMTP_PORT,
            timeout=30
        ) as server:

            server.ehlo()
            server.starttls()
            server.ehlo()

            server.login(
                SENDER_EMAIL,
                APP_PASSWORD
            )

            server.sendmail(
                SENDER_EMAIL,
                RECEIVER_EMAIL,
                msg.as_string()
            )

        print(
            "[24H AUDIT] "
            "✓ Professional audit email sent successfully."
        )

        return True

    except Exception as exc:

        print(
            "[24H AUDIT] "
            "✗ Professional audit email error:",
            exc
        )

        return False

