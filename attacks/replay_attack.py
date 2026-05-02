import requests

def run_replay_attack(config, log_callback):
    base_url = config["target_base_url"]
    login_url = base_url + config["login_endpoint"]
    logout_url = base_url + config["logout_endpoint"]
    protected_urls = [
        base_url + "/vault",
        base_url + "/dashboard",
        base_url + "/alerts",
    ]

    log_callback("[ REPLAY ] Step 1: Logging in to capture session cookie...", 1)

    session = requests.Session()
    try:
        login_resp = session.post(
            login_url,
            json={
                "username": config["test_username"],
                "password": config["test_password"]
            },
            timeout=config["request_timeout_seconds"]
        )
        log_callback(f"[ REPLAY ] Login: HTTP {login_resp.status_code}", 1)

        if login_resp.status_code != 200:
            return {"result": "ERROR", "reason": "Login failed"}

        # Capture the session cookie
        captured_cookies = dict(session.cookies)
        log_callback(
            f"[ REPLAY ] Session cookie captured: "
            f"{list(captured_cookies.keys())}",
            1
        )

    except Exception as e:
        return {"result": "ERROR", "reason": str(e)}

    # Step 2: Logout
    log_callback("[ REPLAY ] Step 2: Logging out...", 1)
    try:
        logout_resp = session.post(
            logout_url,
            timeout=config["request_timeout_seconds"]
        )
        log_callback(f"[ REPLAY ] Logout: HTTP {logout_resp.status_code}", 1)
    except Exception as e:
        log_callback(f"[ REPLAY ] Logout error: {str(e)}", 1)

    # Step 3: Try reusing the old cookie after logout
    log_callback(
        "[ REPLAY ] Step 3: Replaying captured session cookie "
        "against protected endpoints...",
        1
    )

    bypassed = False
    for url in protected_urls:
        try:
            replay_resp = requests.get(
                url,
                cookies=captured_cookies,
                timeout=config["request_timeout_seconds"],
                allow_redirects=False
            )
            status = replay_resp.status_code
            outcome = "⚠ STILL VALID" if status == 200 else "✅ REJECTED"
            log_callback(
                f"[ REPLAY ] {url.replace(base_url,'')} → "
                f"HTTP {status} {outcome}",
                1
            )
            if status == 200:
                bypassed = True

        except Exception as e:
            log_callback(f"[ REPLAY ] Error on {url}: {str(e)}", 1)

    if bypassed:
        return {
            "result": "BYPASSED",
            "reason": "Old session cookie still works after logout!"
        }
    else:
        log_callback(
            "[ REPLAY ] All protected routes returned 401/302 — "
            "session correctly invalidated on logout.",
            1
        )
        return {
            "result": "BLOCKED",
            "reason": "Session cookie invalidated on logout — session management works"
        }