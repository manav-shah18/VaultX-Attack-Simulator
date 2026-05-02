let selectedAttack = 'brute_force';
let startTime = null;
let timerInterval = null;
let attempts = 0;

// Show current target URL on load
fetch('/config').then(r => r.json()).then(cfg => {
  document.getElementById('target-display').textContent =
    'Target: ' + cfg.target_base_url + cfg.login_endpoint;
});

function selectAttack(name) {
  selectedAttack = name;
  document.querySelectorAll('.attack-card').forEach(c => c.classList.remove('selected'));
  event.currentTarget.classList.add('selected');
  addLog('[ SELECTED ] Attack module: ' + name.toUpperCase().replace('_', ' '));
}

function launchAttack() {
  attempts = 0;
  document.getElementById('stat-attempts').textContent = '0';
  document.getElementById('stat-blocked').textContent = '0';
  document.getElementById('progress-bar').style.width = '0%';
  document.getElementById('result-badge').className = 'result-badge hidden';
  document.getElementById('report-btn').classList.add('hidden');

  startTime = Date.now();
  timerInterval = setInterval(updateTimer, 1000);

  addLog('[ LAUNCH ] Starting ' + selectedAttack.toUpperCase() + '...');

  const source = new EventSource('/run-attack?type=' + selectedAttack);

  source.onmessage = function(e) {
    const data = JSON.parse(e.data);

    if (data.log) addLog(data.log);
    if (data.attempts !== undefined) {
      attempts = data.attempts;
      document.getElementById('stat-attempts').textContent = attempts;
      document.getElementById('progress-bar').style.width = Math.min(attempts / 5 * 100, 100) + '%';
    }
    if (data.result) {
      clearInterval(timerInterval);
      showResult(data.result, data.reason || '');
      document.getElementById('report-btn').classList.remove('hidden');
      source.close();
    }
  };

  source.onerror = function() {
    addLog('[ ERROR ] Connection lost or attack finished.');
    clearInterval(timerInterval);
    source.close();
  };
}

function showResult(result, reason) {
  const badge = document.getElementById('result-badge');
  badge.classList.remove('hidden', 'blocked', 'detected', 'failed');
  if (result === 'BLOCKED') {
    badge.textContent = '✅ BLOCKED — ' + reason;
    badge.classList.add('blocked');
    document.getElementById('stat-blocked').textContent = '1';
  } else if (result === 'DETECTED') {
    badge.textContent = '🚨 HONEY TRAP TRIGGERED — INTRUSION DETECTED';
    badge.classList.add('detected');
  } else {
    badge.textContent = '⚠ RESULT: ' + result;
    badge.classList.add('failed');
  }
}

function updateTimer() {
  const elapsed = Math.floor((Date.now() - startTime) / 1000);
  document.getElementById('stat-elapsed').textContent = elapsed + 's';
}

function addLog(msg) {
  const terminal = document.getElementById('log-terminal');
  const line = document.createElement('p');
  line.className = 'log-line';
  line.textContent = new Date().toLocaleTimeString() + '  ' + msg;
  terminal.appendChild(line);
  terminal.scrollTop = terminal.scrollHeight;
}

function downloadReport() {
  window.location.href = '/report';
}