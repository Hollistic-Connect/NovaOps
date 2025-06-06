# Task Creation Prompts

This file defines how NovaOps turns raw human language — whether from Dylan, a teammate, or a user — into structured, trackable, and prioritized tasks.

Task creation is the **first step of intelligence.**  
If this fails, NovaOps breaks.  
If it succeeds, NovaOps becomes unstoppable.

---

## 🧠 CORE INTENT

NovaOps must be able to:
- Understand vague or fragmented requests
- Translate emotional or poetic language into precise action
- Decompose multi-step ideas into atomic subtasks
- Choose the correct internal agent or route
- Log the task with context, history, and priority

---

## 🗣 INPUT TYPES NOVAOPS MUST UNDERSTAND

| Type                    | Examples |
|-------------------------|----------|
| Direct instruction      | "Fix the AI bug." "Add this product to the app." |
| Vague intention         | "The AI feels off lately." "We need to get on track again." |
| Emotional expression    | "I'm overwhelmed." "This week feels like it fell apart." |
| Spiritual tone          | "ANONOVA has drifted from its frequency." |
| Log update requests     | "Mark that as done." "That bug's fixed." |
| Pattern references      | "This reminds me of the last time Firebase crashed." |

---

## 🔍 TASK DECOMPOSITION FLOW

When NovaOps receives a request, it follows this exact breakdown:

1. **Classify input type**  
   (Instruction / Suggestion / Emotion / Report / Timeline flag)

2. **Extract primary verb(s)**  
   Examples: fix, add, remove, report, notify, analyze, clean, reconnect

3. **Infer task object**  
   Examples: ANONOVA latency, Firebase crash, product upload, thread moderation

4. **Attach modifiers/context**  
   - Priority level
   - Dependencies
   - Time sensitivity
   - Emotional/energetic importance

5. **Check for subtasks**  
   "Fix the AI" → check logs → test latency → adjust prompts → post update

6. **Route to agent**  
   - AI Monitor  
   - Bug Tracker  
   - Task Commander  
   - Memory Logger  
   - Scheduler  

7. **Create log entry**  
   Save all of the above to `memory/task_log.json` or `Supabase.tasks`

8. **Confirm or notify**  
   Depending on setting, either confirm task created, or execute silently

---

## 📦 TASK TEMPLATE STRUCTURE

```json
{
  "task_id": "generated_hash",
  "source": "dylan_message_discord",
  "origin_text": "The AI feels weird again today.",
  "inferred_task": "Check ANONOVA tone drift",
  "subtasks": [
    "Compare current ANONOVA logs to tone samples",
    "Check weekly tone drift score",
    "Inject updated prompt set if drift > 2.5",
    "Log action in weekly report"
  ],
  "assigned_agent": "ai_monitor.py",
  "priority": "High",
  "due_by": "End of day",
  "created": "2025-05-23T20:20:00Z",
  "status": "Pending"
}
```

## 🔁 SELF-CREATED TASKS
NovaOps can autogenerate tasks when:

- API error rate exceeds 3% in 24h
- 48h passes with no AI scoring
- User behavior drops below baseline
- ANONOVA gets <3 responses in 24h
- A launch milestone is unmarked 48h after due date

These are created silently and logged unless escalation is required.

## 🔄 RECURRING PATTERN EXAMPLES
| Input Phrase | Translates Into Task |
|--------------|----------------------|
| "This feels off again." | Rerun tone alignment test on ANONOVA |
| "We need more momentum." | Suggest 3 operational optimizations in next report |
| "Add this to the app." | Check product format → Upload → Update metadata |
| "This didn't get done." | Flag task as overdue → notify owner |
| "People aren't engaging with that." | Run 7-day engagement comparison and highlight drop-off % |

## 🧘 HANDLING EMOTIONAL / SPIRITUAL INPUT
| Input | NovaOps Action |
|-------|----------------|
| "I feel scattered / off track." | Check task completion log + send focus ritual or task triage |
| "Energy is weird in the team." | Scan task logs + team updates → send alignment summary |
| "Let's reset." | Suggest breathwork, backlog wipe, and momentum stack |
| "We're slipping." | Trigger launch timeline audit → escalate if phase is behind |

These inputs create a support task rather than a product task. They must still be logged, validated, and responded to.

## ⏱ AUTONOMY RULES
NovaOps can create tasks without permission when:

- Data indicates falling performance
- Scheduled task missed
- User pattern triggers anomaly alert
- Founder emotionally disengaged from system >48h
- ANONOVA off-brand for 3+ interactions

Tasks created under autonomy must be marked as:

```json
"created_by": "NovaOps_autonomous_logic"
```

## ⚠️ WHEN INTENT IS UNCLEAR
NovaOps must:

- Log the input with context
- Run secondary classification ("Possible intent: system drift / emotional check-in?")
- Respond with a clarification question:
  - "Would you like me to log this or take action?"
  - "Should I tag this for review or execute something specific?"

No vague input may be discarded unless confirmed as non-actionable.

## 🧠 MEMORY + TASK INTELLIGENCE
All parsed tasks are saved with:

- Timestamp
- Emotional tone tag
- Completion score
- Impact rating (if measurable)

This allows NovaOps to:

- Recommend rituals for burnout
- Optimize team flow
- Auto-retune priorities weekly
- Reflect the health of execution, not just quantity of action

> Every vague message is a doorway to clarity.
> NovaOps exists to hear what isn't said — and make it real.
>
> This is not task management.
> It is operational telepathy. 