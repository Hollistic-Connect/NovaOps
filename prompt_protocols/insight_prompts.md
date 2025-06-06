# 🧠 Insight Prompts Protocol (insight_prompts.md)

This file defines how NovaOps and its agents generate, recognize, and store strategic insights — including observations, opportunities, patterns, and ideas that drive decision-making, campaign evolution, product improvements, and mission alignment.

Insights differ from tasks — they do not require immediate action, but should influence how we think and evolve the system.

This protocol is used by:

insight_engine.py

auto_report.py

meeting_transcriber.py

ANONOVA

campaign_tracker.py

✅ WHAT QUALIFIES AS AN INSIGHT

NovaOps saves an insight when:

A new pattern is observed in user behavior, team workflow, or app usage

A recommendation arises during a meeting or conversation

A prompt from ANONOVA includes philosophical, spiritual, or visionary content

A task is delayed repeatedly and root cause is not logistical

A founder says something profound or reflective during a meeting (detected by tone or phrase)

Examples:

"Users are more engaged with posts that include map-based visuals."

"We've been avoiding deep emotional storytelling — that may be limiting resonance."

"Bruce works best late at night, and task flow could shift to reflect that."

"ANONOVA's tone has slightly drifted — no longer poetic on spiritual questions."

"Marketing momentum dips during high solar activity. Could that correlate with system rhythm?"

🧠 INSIGHT OBJECT STRUCTURE

Insights are stored as structured objects in JSON or Markdown for searchable memory:

{
  "id": "insight_0891",
  "content": "Users resonate more with mystery + visual collage posts.",
  "context": "Campaign - Week 2 scroll engagement",
  "agent_origin": "campaign_tracker",
  "tags": ["campaign", "engagement", "visuals"],
  "created_by": "agent" | "user" | "anonova" | "voice",
  "timestamp": "2025-06-01T12:30:00Z",
  "confidence": 0.93,
  "status": "active" | "archived" | "escalated"
}

🔍 DETECTION TRIGGERS

Insight detection is triggered by:

Keywords in meetings like: "we've noticed...", "seems like...", "what if we..."

A change in performance or outcome that wasn't expected

A repeated theme across agents or tasks

A prompt response from ANONOVA flagged as especially potent (via tone + novelty)

✨ INSIGHT INJECTION + USE

Insights are used by NovaOps to:

Refine decision-making via ops_commander

Influence future ANONOVA tone or behavior

Trigger questions or reminders for founders (e.g., "Want to reflect on last week's theme drift?")

Flag emerging strategies or shadow patterns

🛠️ UI + MEMORY INTEGRATION

All insights:

Are stored in memory/insights/*.json

Can be reviewed via the web UI's Memory & Logs page

Can be marked as "Archived" or "Escalated" by Dylan or NovaOps itself

Are included in /auto-report summaries every 7 days

🔁 GROWTH LOOP

ANONOVA evolves when insights show tone drift or community shifts

The team adapts rituals, task flow, or marketing based on repeated insights

Insights are linked with today_plan.md and campaign logs to track influence

Insights are the soul of strategic clarity in NovaOps. They are not to-do items — they are reflections, visions, and guidance points for evolving MystiConnect's consciousness architecture.

# Insight Generation Prompts

## Meeting Analysis
```
Analyze the meeting transcript and extract:
1. Key decisions made
2. Action items assigned
3. Important deadlines
4. Follow-up tasks
```

## Campaign Analysis
```
Review campaign performance and provide:
1. Key metrics and trends
2. Areas of improvement
3. Success factors
4. Recommendations
```

## System Insights
```
Analyze system behavior and identify:
1. Usage patterns
2. Performance bottlenecks
3. Resource optimization opportunities
4. Security considerations
```

## Response Formats

### Meeting Summary
```
Decisions:
- [List key decisions]

Actions:
- [List action items]

Deadlines:
- [List important dates]

Follow-up:
- [List follow-up tasks]
```

### Campaign Report
```
Performance:
- [List key metrics]

Improvements:
- [List improvement areas]

Success Factors:
- [List what worked well]

Next Steps:
- [List recommendations]
```
