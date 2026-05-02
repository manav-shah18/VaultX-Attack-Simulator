import requests

# These are the MongoDB operator-based payloads an attacker would try
PAYLOADS = [
    {"username": {"$gt": ""}, "password": {"$gt": ""}},
    {"username": "admin", "password": {"$ne": None}},
    {"username": {"$regex": ".*"}, "password": {"$gt": ""}},
    {"username": "admin", "password": {"$exists": True}},
    {"username": {"$where": "1==1"}, "password": {"$where": "1==1"}},
    {"username": "' OR '1'='1", "password": "' OR '1'='1"},
]

PAYLOAD_NAMES = [
    "$gt operator bypass",
    "$ne (not equal) bypass",
    "$regex wildcard match",
    "$exists always-true",
    "$where JavaScript injection",
    "Classic SQL-style injection",
]

def run_nosql_injection(config, log_callback):
    target = config["target_base_url"] + config["login_endpoint"]
    attempts = 0
    bypassed = False

    log_callback("[ NOSQL ] Starting MongoDB injection attack...", 0)
    log_callback(f"[ NOSQL ] Target: {target}", 0)
    log_callback(f"[ NOSQL ] Trying {len(PAYLOADS)} injection payloads...", 0)

    for i, payload in enumerate(PAYLOADS):
        attempts += 1

        log_callback(
            f"Payload #{attempts} | Type: {PAYLOAD_NAMES[i]} | "
            f"Sending: {str(payload)[:60]}...",
            attempts
        )

        try:
            resp = requests.post(
                target,
                json=payload,
                timeout=config["request_timeout_seconds"]
            )

            log_callback(
                f"  → Response: {resp.status_code} "
                f"{'⚠ POSSIBLE BYPASS' if resp.status_code == 200 else '✅ BLOCKED'}",
                attempts
            )

            if resp.status_code == 200:
                bypassed = True
                log_callback(
                    f"[ WARNING ] Payload #{attempts} returned 200 — "
                    f"injection may have worked! Check your input sanitization.",
                    attempts
                )
                break

        except Exception as e:
            log_callback(f"[ ERROR ] {str(e)}", attempts)
            return {"result": "ERROR", "attempts": attempts, "reason": str(e)}

    if bypassed:
        return {
            "result": "BYPASSED",
            "attempts": attempts,
            "reason": "NoSQL injection succeeded — fix input sanitization!"
        }
    else:
        log_callback(
            "[ RESULT ] All injection payloads returned 400/401 — "
            "Input sanitization is working correctly.",
            attempts
        )
        return {
            "result": "BLOCKED",
            "attempts": attempts,
            "reason": "All NoSQL injection payloads blocked — sanitization works"
        }