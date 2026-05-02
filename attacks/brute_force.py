import itertools
import requests
import time

def run_brute_force(config, log_callback):
    target = config["target_base_url"] + config["login_endpoint"]
    username = config["test_username"]
    max_length = config["brute_force_max_length"]
    charset = 'abcdefghijklmnopqrstuvwxyz0123456789'
    attempts = 0

    log_callback(f"[ BRUTE FORCE ] Target: {target}", 0)
    log_callback(f"[ BRUTE FORCE ] Username: {username}", 0)
    log_callback("[ BRUTE FORCE ] VaultX locks after 5 failed attempts (HTTP 423)", 0)

    for length in range(1, max_length + 1):
        for combo in itertools.product(charset, repeat=length):
            password = ''.join(combo)
            attempts += 1

            try:
                resp = requests.post(
                    target,
                    json={"username": username, "password": password},
                    timeout=config["request_timeout_seconds"]
                )

                # Try to get countdown message from response
                try:
                    body = resp.json()
                    message = body.get("message", "")
                except Exception:
                    message = ""

                log_callback(
                    f"Attempt #{attempts} | Trying: '{password}' | "
                    f"HTTP {resp.status_code} | {message}",
                    attempts
                )

                # Account locked
                if resp.status_code == 423:
                    log_callback(
                        "[ BLOCKED ] HTTP 423 received — Account is now LOCKED!",
                        attempts
                    )
                    return {
                        "result": "BLOCKED",
                        "attempts": attempts,
                        "reason": "Account Locked (HTTP 423) after 5 failed attempts"
                    }

                # Rate limited
                if resp.status_code == 429:
                    return {
                        "result": "BLOCKED",
                        "attempts": attempts,
                        "reason": "Rate Limit Triggered (HTTP 429)"
                    }

                # Password found (should not happen)
                if resp.status_code == 200:
                    return {
                        "result": "BYPASSED",
                        "attempts": attempts,
                        "reason": f"Password found: {password}"
                    }

                time.sleep(0.3)

            except Exception as e:
                log_callback(f"[ ERROR ] {str(e)}", attempts)
                return {"result": "ERROR", "attempts": attempts, "reason": str(e)}

    return {
        "result": "BLOCKED",
        "attempts": attempts,
        "reason": "Max combinations tried — lockout triggered"
    }