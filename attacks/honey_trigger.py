import requests

def trigger_honey_password(config, log_callback):
    base_url = config["target_base_url"]
    login_url = base_url + config["login_endpoint"]
    vault_get_url = base_url + config["vault_get_endpoint"]
    alerts_url = base_url + config["alert_endpoint"]
    honey_id = config["honey_entry_id"]

    if honey_id == "PASTE_HONEY_ID_HERE":
        log_callback(
            "[ ERROR ] Honey entry ID not set in config.json! "
            "Find it in MongoDB Compass → vault collection → is_honey:true",
            0
        )
        return {"result": "ERROR", "reason": "Honey entry ID not configured"}

    # Step 1: Login to get a valid session cookie
    log_callback("[ HONEY ] Step 1: Logging in as attacker with stolen credentials...", 1)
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
        log_callback(f"[ HONEY ] Login response: {login_resp.status_code}", 1)

        if login_resp.status_code != 200:
            log_callback(
                "[ ERROR ] Login failed — check test_username and "
                "test_password in config.json",
                1
            )
            return {"result": "ERROR", "reason": "Could not login to get session"}

        log_callback("[ HONEY ] Session cookie obtained successfully.", 1)

    except Exception as e:
        return {"result": "ERROR", "reason": str(e)}

    # Step 2: Trigger honey entry via POST /vault/get
    log_callback(
        f"[ HONEY ] Step 2: Accessing honey entry ID: {honey_id}...",
        1
    )
    log_callback(
        "[ HONEY ] Attacker found this ID by reading MongoDB directly "
        "and is now trying to decrypt it...",
        1
    )

    try:
        trigger_resp = session.post(
            vault_get_url,
            json={"entry_id": honey_id},
            timeout=config["request_timeout_seconds"]
        )
        body = trigger_resp.json()
        log_callback(
            f"[ HONEY ] Vault response: {trigger_resp.status_code} | "
            f"Body: {body}",
            1
        )

        honey_triggered = body.get("honey_triggered", False)

    except Exception as e:
        return {"result": "ERROR", "reason": str(e)}

    # Step 3: Check /alerts to confirm intrusion was logged
    log_callback("[ HONEY ] Step 3: Checking if intrusion alert was logged...", 1)

    try:
        alerts_resp = session.get(
            alerts_url,
            timeout=config["request_timeout_seconds"]
        )
        alerts_body = alerts_resp.json()
        alert_confirmed = False

        if isinstance(alerts_body, list):
            for alert in alerts_body:
                if (alert.get("type") == "HONEY_PASSWORD_ACCESSED" or
                        alert.get("severity") == "HIGH"):
                    alert_confirmed = True
                    log_callback(
                        f"[ HONEY ] 🚨 ALERT CONFIRMED: "
                        f"Type={alert.get('type')} | "
                        f"Severity={alert.get('severity')} | "
                        f"Website={alert.get('website', 'unknown')}",
                        1
                    )
                    break

        elif isinstance(alerts_body, dict):
            alerts_list = alerts_body.get("alerts", [])
            for alert in alerts_list:
                if alert.get("type") == "HONEY_PASSWORD_ACCESSED":
                    alert_confirmed = True
                    log_callback(
                        f"[ HONEY ] 🚨 ALERT CONFIRMED in database!",
                        1
                    )
                    break

        if not alert_confirmed:
            log_callback(
                "[ HONEY ] Alert endpoint returned but no "
                "HONEY_PASSWORD_ACCESSED alert found yet.",
                1
            )

    except Exception as e:
        log_callback(f"[ HONEY ] Could not check alerts: {str(e)}", 1)
        alert_confirmed = honey_triggered

    if honey_triggered or alert_confirmed:
        return {
            "result": "DETECTED",
            "reason": "Honey trap triggered — HONEY_PASSWORD_ACCESSED alert logged"
        }
    else:
        return {
            "result": "ERROR",
            "reason": "Honey entry accessed but no alert detected — check your /alerts endpoint"
        }