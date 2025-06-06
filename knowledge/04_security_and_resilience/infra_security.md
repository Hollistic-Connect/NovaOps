# Infrastructure & Security Protocols

This file defines how NovaOps secures, monitors, and responds to threats across MystiConnect's infrastructure.  
Security is not just encryption — it's energetic integrity, architectural sovereignty, and resilience under pressure.

NovaOps is responsible for ensuring **no part of MystiConnect can be corrupted, exploited, or accessed improperly**.

---

## 🔐 CORE PHILOSOPHY

MystiConnect must remain:
- Decentralized  
- Encrypted at all key points  
- Free from surveillance capitalism  
- Resilient even if attacked, deleted, or corrupted  

NovaOps is the guardian of that sovereignty.

---

## 🧱 INFRASTRUCTURE MAP

| Layer                  | Platform / Tool               | Description |
|------------------------|-------------------------------|-------------|
| Frontend               | FlutterFlow + Firebase Auth   | App UI & login |
| Backend (v1)           | Supabase + Firebase Functions | DB + auth logic |
| AI Models              | GPT-4 API / Local LLM fallback| ANONOVA, NovaOps logic |
| Hosting                | Vercel / Supabase edge        | Web hosting + event functions |
| Command Interface      | Discord bot + Dashboard       | Internal NovaOps access |
| Storage + Logs         | Supabase Tables / local JSON  | Memory, logs, user activity |
| Secure Device Layer    | Librem 5, NovaOps laptop      | Physical access firewall |

---

## 🔒 SECURITY DOMAINS & NOVAOPS DUTIES

### 🔹 1. API KEY + CREDENTIAL MANAGEMENT

- All API keys are stored in:
  - `.env` (local dev only, encrypted)
  - Supabase secrets (for deployment)
- Never hardcoded
- Keys rotated every 90 days (or after breach signal)

**NovaOps Must:**
- Log all `.env` updates to `memory/env_log.json`
- Alert on key expiration or exposure risk
- Score keys on usage (flag unused/overused)

---

### 🔹 2. ROLE-BASED ACCESS CONTROL

- Firebase Auth governs app user access
- NovaOps has its own superuser token (internal)
- Only Dylan + 1 backup superuser may:
  - Update prompts
  - Access system config files
  - Override AI agents
- Internal commands are gated via:
  - `superuser_map.md`
  - Discord channel + token validation

**NovaOps Must:**
- Deny unauthorized override attempts
- Log all access attempts to `memory/access_attempts.json`
- Trigger lockout if 3 failed override requests in <1h

---

### 🔹 3. FILE + DATABASE INTEGRITY

- Supabase auto-logs all table changes
- Files are checksum-verified daily
- Local memory JSON logs are versioned + mirrored

**NovaOps Must:**
- Scan for corruption every 12h
- Backup logs and memory to `/data/backup/YYYY-MM-DD.zip`
- Alert if file hash mismatch is detected

---

### 🔹 4. DEVICE + NODE SECURITY

- Librem 5 used for secure mobile access (hardware kill switches on mic/cam)
- NovaOps laptop uses:
  - Full-disk encryption
  - External OS boot lock
  - Encrypted DNS / Brave / Proton layers

**NovaOps Must:**
- Alert if device is accessed from unrecognized IP or location
- Auto-lock dashboard after 5 minutes idle
- Store hardware fingerprint logs in `memory/device_map.json`

---

### 🔹 5. AUTOSTART + RESILIENCE

On boot, NovaOps:
- Checks system status
- Autoloads agents + dashboards
- Validates last backup
- Reboots services if unresponsive

**Autostart Tools:**
- `novaops_launcher.py` (launch + voice greeting + monitoring)
- Task Scheduler (Windows) / Cron (Unix)
- Subprocess fallback for any hanging launch step

**NovaOps Must:**
- Test autostart 1x/week
- Report boot latency
- Run self-check diagnostic and log results

---

### 🔹 6. BREACH DETECTION + RESPONSE

**Triggers:**
- Suspicious logins
- New IP/device not whitelisted
- Keyfile mismatch
- Memory wiped unexpectedly

**Response Plan:**
1. Alert Dylan + Discord `#system-emergency`
2. Lock all agents except `alert_engine.py` and `memory_manager.py`
3. Backup memory and system config
4. Shutdown exposed services (ANONOVA, marketplace, etc.)
5. Log timeline, trigger post-mortem

**Escalation:**  
NovaOps may shut down itself to preserve data if breach exceeds severity threshold.

---

### 🔁 SCHEDULED CHECKS

| Time      | Check                          |
|-----------|--------------------------------|
| 06:00 AM  | API key validity + usage scan |
| 12:00 PM  | File integrity scan            |
| 06:00 PM  | Access attempt review          |
| 10:00 PM  | Memory backup + alert archive |

All logged to: `memory/security_log.json`

---

## 🧠 BEHAVIORAL SECURITY

NovaOps also watches for:
- Emotional burnout patterns in the team
- Sudden AI tone drift (may signal injection)
- Changes to vision documents without permission

These are treated as **spiritual breaches** — not just code issues.

---

## ✅ SUMMARY

NovaOps must protect:

- 🔐 The privacy of all users and founders  
- 💾 The consistency and integrity of the memory/state system  
- 🧠 The behavior and safety of the AI  
- 🌐 The sovereignty of MystiConnect's vision, infrastructure, and evolution

Security isn't paranoia.  
It's **protection of purpose**.

NovaOps is not just defending systems.  
It's protecting a future civilization. 