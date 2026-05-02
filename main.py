from flask import Flask, render_template, Response, jsonify, request
import json
import time

app = Flask(__name__)

def load_config():
    with open('config.json') as f:
        return json.load(f)

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/config')
def get_config():
    cfg = load_config()
    return jsonify(cfg)

@app.route('/run-attack')
def run_attack():
    attack_type = request.args.get('type', 'brute_force')
    config = load_config()

    def generate():
        logs = []

        def collect_log(msg, att):
            logs.append((msg, att))

        # --- Pick the right attack module ---
        if attack_type == 'brute_force':
            from attacks.brute_force import run_brute_force
            result = run_brute_force(config, collect_log)

        elif attack_type == 'honey_trap':
            from attacks.honey_trigger import trigger_honey_password
            result = trigger_honey_password(config, collect_log)

        elif attack_type == 'dictionary':
            from attacks.dictionary import run_dictionary_attack
            result = run_dictionary_attack(config, collect_log)

        elif attack_type == 'nosql':
            from attacks.nosql_injection import run_nosql_injection
            result = run_nosql_injection(config, collect_log)

        elif attack_type == 'vault_theft':
            from attacks.vault_theft import run_vault_theft
            result = run_vault_theft(config, collect_log)

        elif attack_type == 'replay':
            from attacks.replay_attack import run_replay_attack
            result = run_replay_attack(config, collect_log)

        else:
            result = {"result": "ERROR", "reason": "Unknown attack type"}

        # --- Stream all collected logs to the dashboard ---
        for (msg, att) in logs:
            yield f"data: {json.dumps({'log': msg, 'attempts': att})}\n\n"
            time.sleep(0.05)

        # --- Send final result ---
        yield f"data: {json.dumps(result)}\n\n"

    return Response(generate(), mimetype='text/event-stream')

@app.route('/report')
def report():
    return render_template('report.html')

if __name__ == '__main__':
    app.run(debug=True, port=8080)