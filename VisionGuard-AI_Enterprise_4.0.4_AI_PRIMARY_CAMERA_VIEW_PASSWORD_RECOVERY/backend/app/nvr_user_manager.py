# ============================================================
# Centralized NVR User Management
# Python 3.8 compatible
# ============================================================

from typing import Any, Dict, List, Optional


PROTECTED_USERS = {
    "admin",
}


def normalize_username(username: str) -> str:
    return str(username or "").strip()


def is_protected_user(username: str) -> bool:
    return normalize_username(username).lower() in {
        x.lower() for x in PROTECTED_USERS
    }


def normalize_nvr_ids(
    nvr_ids: Optional[List[int]],
    total_nvr_count: int,
) -> List[int]:
    if not nvr_ids:
        return list(range(1, total_nvr_count + 1))

    result = []

    for value in nvr_ids:
        try:
            nvr_id = int(value)
        except (TypeError, ValueError):
            continue

        if nvr_id not in result:
            result.append(nvr_id)

    return result


def nvr_display_name(nvr: Dict[str, Any], nvr_id: int) -> str:
    return str(
        nvr.get("name")
        or nvr.get("title")
        or nvr.get("label")
        or "NVR-{}".format(nvr_id)
    )


def safe_user_summary(user: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not user:
        return None

    return {
        "id": user.get("id"),
        "username": user.get("username"),
        "role": user.get("role"),
        "userLevel": user.get("userLevel"),
        "inherent": user.get("inherent"),
    }


def build_result(
    nvr_id: int,
    nvr: Dict[str, Any],
    status: str,
    message: str,
    **extra: Any
) -> Dict[str, Any]:

    result = {
        "nvr_id": nvr_id,
        "nvr_name": nvr_display_name(nvr, nvr_id),
        "ip": nvr.get("ip"),
        "port": nvr.get("port"),
        "status": status,
        "message": message,
    }

    result.update(extra)
    return result


def count_results(results: List[Dict[str, Any]]) -> Dict[str, int]:
    return {
        "total": len(results),
        "success": sum(
            1 for x in results if x.get("status") == "success"
        ),
        "already_exists": sum(
            1 for x in results if x.get("status") == "already_exists"
        ),
        "not_found": sum(
            1 for x in results if x.get("status") == "not_found"
        ),
        "failed": sum(
            1 for x in results if x.get("status") == "failed"
        ),
    }


def create_user_all_nvr(
    username: str,
    password: str,
    role: str,
    nvr_ids: Optional[List[int]],
    nvrs: List[Dict[str, Any]],
    find_user_func,
    create_user_func,
) -> Dict[str, Any]:

    username = normalize_username(username)

    if not username:
        raise ValueError("Username is required")

    if not password:
        raise ValueError("Password is required")

    selected_ids = normalize_nvr_ids(nvr_ids, len(nvrs))
    results = []

    for nvr_id in selected_ids:

        index = nvr_id - 1

        if index < 0 or index >= len(nvrs):
            results.append({
                "nvr_id": nvr_id,
                "status": "failed",
                "message": "NVR ID does not exist",
            })
            continue

        nvr = nvrs[index]

        try:
            existing = find_user_func(nvr, username)

            if existing:
                results.append(
                    build_result(
                        nvr_id,
                        nvr,
                        "already_exists",
                        "User already exists on NVR",
                        user=safe_user_summary(existing),
                    )
                )
                continue

            created = create_user_func(
                nvr,
                username,
                password,
                role,
            )

            results.append(
                build_result(
                    nvr_id,
                    nvr,
                    "success",
                    "User created successfully",
                    user=safe_user_summary(created),
                )
            )

        except Exception as exc:
            results.append(
                build_result(
                    nvr_id,
                    nvr,
                    "failed",
                    str(exc)[:500],
                )
            )

    counts = count_results(results)

    return {
        "success": counts["failed"] == 0,
        "username": username,
        "role": role,
        "scope": "all" if not nvr_ids else "selected",
        "summary": counts,
        "results": results,
    }


def delete_user_all_nvr(
    username: str,
    nvr_ids: Optional[List[int]],
    nvrs: List[Dict[str, Any]],
    find_user_func,
    delete_user_func,
) -> Dict[str, Any]:

    username = normalize_username(username)

    if not username:
        raise ValueError("Username is required")

    if is_protected_user(username):
        raise ValueError(
            "Protected account cannot be deleted: {}".format(username)
        )

    selected_ids = normalize_nvr_ids(nvr_ids, len(nvrs))
    results = []

    for nvr_id in selected_ids:

        index = nvr_id - 1

        if index < 0 or index >= len(nvrs):
            results.append({
                "nvr_id": nvr_id,
                "status": "failed",
                "message": "NVR ID does not exist",
            })
            continue

        nvr = nvrs[index]

        try:
            existing = find_user_func(nvr, username)

            if not existing:
                results.append(
                    build_result(
                        nvr_id,
                        nvr,
                        "not_found",
                        "User not found on NVR",
                    )
                )
                continue

            deleted = delete_user_func(nvr, username)

            results.append(
                build_result(
                    nvr_id,
                    nvr,
                    "success",
                    "User deleted successfully",
                    user=safe_user_summary(existing),
                    delete_result=deleted,
                )
            )

        except Exception as exc:
            results.append(
                build_result(
                    nvr_id,
                    nvr,
                    "failed",
                    str(exc)[:500],
                )
            )

    counts = count_results(results)

    return {
        "success": counts["failed"] == 0,
        "username": username,
        "scope": "all" if not nvr_ids else "selected",
        "summary": counts,
        "results": results,
    }


def user_sync_status(
    username: str,
    nvrs: List[Dict[str, Any]],
    find_user_func,
) -> Dict[str, Any]:

    username = normalize_username(username)

    if not username:
        raise ValueError("Username is required")

    results = []

    for index, nvr in enumerate(nvrs):
        nvr_id = index + 1

        try:
            user = find_user_func(nvr, username)

            if user:
                results.append(
                    build_result(
                        nvr_id,
                        nvr,
                        "present",
                        "User exists on NVR",
                        user=safe_user_summary(user),
                    )
                )
            else:
                results.append(
                    build_result(
                        nvr_id,
                        nvr,
                        "missing",
                        "User not found on NVR",
                    )
                )

        except Exception as exc:
            results.append(
                build_result(
                    nvr_id,
                    nvr,
                    "failed",
                    str(exc)[:500],
                )
            )

    present = sum(
        1 for x in results if x.get("status") == "present"
    )

    missing = sum(
        1 for x in results if x.get("status") == "missing"
    )

    failed = sum(
        1 for x in results if x.get("status") == "failed"
    )

    return {
        "success": failed == 0,
        "username": username,
        "summary": {
            "total": len(results),
            "present": present,
            "missing": missing,
            "failed": failed,
        },
        "synchronized": (
            present == len(results) and len(results) > 0
        ),
        "results": results,
    }
