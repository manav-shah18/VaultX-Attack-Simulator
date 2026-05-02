# VaultX Attack Simulator

An independent attack simulator that targets the VaultX password manager
to demonstrate all security defenses working in real time.

> **Ethical Use:** This simulator is built strictly for controlled, ethical
> testing of your own application on a local network. Never use against
> systems you do not own.

---

## What It Does

Runs 6 real attacks against VaultX over HTTP — no source code access
needed — and shows each attack being blocked or detected live on a
Blood Red and Black dashboard.

| Attack | Type | What It Proves |
|---|---|---|
| Brute Force | PRIMARY | Account lockout triggers after 5 attempts (HTTP 423) |
| Honey Trap | PRIMARY | Intrusion alert fires when decoy entry is accessed |
| Dictionary Attack | Secondary | Argon2id makes cracking infeasible (80+ day estimate) |
| NoSQL Injection | Secondary | MongoDB operator payloads are rejected |
| Vault Theft | Secondary | Raw database shows only unreadable ciphertext |
| Replay Attack | Secondary | Expired session tokens are rejected (HTTP 401) |

---

## Tech Stack

| Component | Technology |
|---|---|
| Simulator backend | Python 3 + Flask |
| Dashboard UI | HTML + CSS + JavaScript |
| UI theme | Blood Red and Black |
| Attack transport | HTTP via Python requests library |
| Live log streaming | Server-Sent Events (SSE) |
| Report generation | Jinja2 HTML templates |

---

## Project Structure

```
attack_simulator/
│
├── config.json              ← Your config (create from config.example.json)
├── config.example.json      ← Template — copy and fill in your values
├── main.py                  ← Flask app — starts dashboard on port 8080
├── requirements.txt         ← Python dependencies
│
├── attacks/
│   ├── brute_force.py       ← PRIMARY: systematic password combinations
│   ├── honey_trigger.py     ← PRIMARY: honey password trap trigger
│   ├── dictionary.py        ← Dictionary attack with crack time estimate
│   ├── nosql_injection.py   ← MongoDB operator injection payloads
│   ├── vault_theft.py       ← Raw MongoDB vault data reader
│   └── replay_attack.py     ← Session token replay attempt
│
├── wordlists/
│   ├── README.md            ← Instructions to download rockyou.txt
│   └── rockyou.txt          ← NOT included — see wordlists/README.md
│
├── logs/
│   └── results.json         ← Generated at runtime (gitignored)
│
├── templates/
│   ├── dashboard.html       ← Main attack dashboard UI
│   └── report.html          ← Downloadable attack report template
│
└── static/
    ├── style.css            ← Blood Red and Black theme
    └── app.js               ← SSE streaming, live stats, result badges
```

---

## Setup Instructions

### Prerequisites
- Python 3.10+
- VaultX running on port 5000
- A registered test account in VaultX
- The honey entry ID from your VaultX MongoDB database

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/manav-shah18/VaultX-Attack-Simulator.git
cd VaultX-Attack-Simulator
```

**2. Create virtual environment and activate**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Download rockyou.txt**

See `wordlists/README.md` for download instructions.
Place the file at `wordlists/rockyou.txt`.

**5. Create your config.json**
```bash
# Windows
copy config.example.json config.json

# Mac/Linux
cp config.example.json config.json
```

Open `config.json` and fill in:
- `test_username` — a registered VaultX account username
- `test_password` — that account's master password
- `honey_entry_id` — the MongoDB `_id` of the honey entry (see below)

**6. How to find your honey_entry_id**

1. Open MongoDB Compass
2. Connect to `mongodb://localhost:27017`
3. Open database: `password_manager`
4. Open collection: `vault`
5. Find the document where `is_honey: true` for your test user
6. Copy the `_id` value — looks like `69b58157e3831cfb4e0971a5`
7. Paste it into `config.json` as `honey_entry_id`

**7. Start VaultX first**
```bash
cd ../VaultX-Zero-Knowledge-Password-Manager
python run.py
```

**8. Start the Attack Simulator**
```bash
python main.py
```

Open your browser at `http://127.0.0.1:8080`

---

## Demo Order for Maximum Impact

1. **Brute Force** — watch attempt counter climb, BLOCKED badge at attempt 6
2. **Dictionary Attack** — crack time estimate shows 80+ days
3. **Vault Theft** — raw MongoDB data shown as unreadable ciphertext
4. **Honey Trap** — most dramatic — INTRUSION DETECTED banner flashes red

---

## VaultX Target Application

**Repository:** [VaultX Zero-Knowledge Password Manager](https://github.com/manav-shah18/VaultX-Zero-Knowledge-Password-Manager)

---

## About

Built as an academic side project to explore offensive and defensive
security concepts — specifically how modern password managers can be
hardened against real-world attack vectors.
```