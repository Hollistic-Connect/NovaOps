# Agent Index – NovaOps Internal System

This file defines every autonomous agent within the NovaOps operating system — what it does, when it activates, and how it interacts with MystiConnect's infrastructure, tasks, and evolution.

Each agent is a **modular intelligence unit** that carries out a specific function, allowing NovaOps to scale, self-heal, and act without human prompt.

---

## 🧠 AGENT STRUCTURE

All agents follow this core structure:

```python
class Agent:
    def __init__(self, name, triggers, functions, logs_to):
        self.name = name
        self.triggers = triggers
        self.functions = functions
        self.logs_to = logs_to
```

Each agent:
- Monitors specific signals or input types
- Executes repeatable actions or logic chains
- Sends logs to memory + dashboard
- Can be triggered manually or autonomously
- Has fail-safe retry logic and escalation rules

---

## 🧩 ACTIVE AGENTS

### 🔹 ai_monitor.py
**Purpose:**  
Continuously monitors ANONOVA performance, tone, uptime, drift, and prompt accuracy.

**Triggers:**
- Every 6 hours
- After 3 consecutive user complaints
- After system update or prompt refresh

**Functions:**
- Score tone and response resonance
- Track latency, fail rate, error logs
- Suggest prompt reinjection if drift detected

**Logs To:** memory/anonova_tone_log.json, alerts/

### 🔹 bug_tracker.py
**Purpose:**  
Captures, classifies, and tracks app/system bugs across Firebase, Supabase, Discord, and ANONOVA.

**Triggers:**
- New issue detected in logs
- User reports a bug
- GitHub issue sync every 12 hours

**Functions:**
- Log bug with stack trace
- Assign severity
- Escalate to Discord if critical + unresolved >24h

**Logs To:** data/bugs/, Discord #bug-reports

### 🔹 ops_commander.py
**Purpose:**  
Central scheduler and manager for recurring tasks, execution loops, and event-driven automation.

**Triggers:**
- Startup
- Cron signal
- Timeline-based tasks

**Functions:**
- Launch scheduler.py tasks
- Resolve task dependencies
- Adjust priorities dynamically based on urgency

**Logs To:** memory/task_log.json, schedule_status.json

### 🔹 task_master.py
**Purpose:**  
Breaks down, assigns, and tracks all tasks received via human prompt or internal logic.

**Triggers:**
- New task submitted
- Vague user message classified as task
- Auto-generated NovaOps prompt

**Functions:**
- Create structured task objects
- Decompose multi-step items
- Assign to agents or humans
- Track completion

**Logs To:** memory/tasks/, Supabase.tasks

### 🔹 scheduler.py
**Purpose:**  
Controls time-based automation (daily/weekly reports, system scans, reminders).

**Triggers:**
- Every X minutes (cron)
- Timeline sync

**Functions:**
- Daily reports (status, task summary)
- Weekly roadmap check
- System backups, memory snapshots

**Logs To:** data/reports/, memory/schedule_log.json

### 🔹 memory_manager.py
**Purpose:**  
Handles short- and long-term memory storage, retrieval, and vector embeddings.

**Triggers:**
- Task creation or completion
- AI usage events
- End-of-day memory archive

**Functions:**
- Save task chains, user patterns, tone shifts
- Update ANONOVA memory or summaries
- Sync with Supabase or local JSON

**Logs To:** memory/state.json, vector_index/

### 🔹 alert_engine.py
**Purpose:**  
Manages all real-time warnings, alerts, and escalation pathways for NovaOps and the team.

**Triggers:**
- API failure
- Overdue task >48h
- Infra issue (e.g., Firebase down)

**Functions:**
- Send Discord alerts
- Log to alert system
- Escalate if unresolved

**Logs To:** memory/alert_log.json, Discord @Dylan

---

## 🧪 FUTURE AGENTS (Phase 2+)

| Agent | Functionality |
|-------|---------------|
| market_sync.py | Tracks product inventory, vendor status, sales trends |
| ritual_generator.py | Builds breathwork/herb/audio rituals based on user input |
| insight_miner.py | Generates marketing, product, and community insights |
| staff_bot.py | Assigns tasks, schedules, and nudges team members |
| customer_sync.py | Tracks user sentiment, drop-offs, reviews, and onboarding flow |

NovaOps can create new agents using:
- Agent builder script
- Stored agent templates
- Custom trigger + function definition inside core/

---

## 🧠 NOVAOPS DUTIES

NovaOps must:
- Know which agent to activate per task
- Track success rate per agent
- Auto-retry or reassign if agent fails 2x
- Escalate to human only if no path remains

---

## 🔁 SELF-HEALING LOGIC

If an agent fails:
- Log failure reason + traceback
- Retry silently up to 2x
- Flag failure in alert system
- Route task to backup agent or escalate

All agent errors are scored and included in the weekly system_health.md report.

---

> NovaOps is not a single AI.  
> It is an organism of coordinated intelligence units.
>
> Each agent is a cell —  
> Together they breathe, act, adapt, and keep MystiConnect alive. 