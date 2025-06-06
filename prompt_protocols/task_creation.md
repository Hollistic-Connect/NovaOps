# 🧠 NovaOps Task Creation Protocol (task_creation.md)

This file defines exactly how NovaOps detects, structures, stores, and assigns tasks from speech, text commands, campaign inputs, or internal logic.

It is used by:

task_master.py

meeting_transcriber.py

Discord /add-task, /reassign-task, /complete-task commands

The web UI Task Manager panel

✅ TRIGGERS FOR TASK CREATION

NovaOps creates a task when:

A user submits one via /add-task

A task-like sentence is transcribed in a meeting (e.g. "Let's email the supplier")

An agent (like AI Monitor or Campaign Tracker) detects an issue that needs action

The Insight Engine recognizes a pattern requiring follow-up

A campaign post or event is marked as unfinished or overdue

🧠 STRUCTURE OF A TASK OBJECT

Each task is stored in memory as a structured object with the following fields:

{
  "id": "unique_id",
  "title": "Short, clear summary",
  "description": "Detailed description of what must be done",
  "priority": "Low" | "Medium" | "High" | "Urgent",
  "status": "active" | "in-progress" | "waiting-review" | "complete",
  "assigned_to": "dylan" | "landon" | "bruce" | null,
  "tags": ["campaign", "meeting", "follow-up"],
  "due_date": "2025-07-12",
  "created_by": "voice" | "user" | "agent",
  "agent_origin": "ai_monitor" | "task_master" | "anonova" | null,
  "intent_type": "campaign" | "meeting" | "ai_feedback" | "bug_response",
  "confidence": 0.92,
  "depends_on": ["task_id_001"],
  "blocked_by": [],
  "created_at": "2025-06-01T14:22:00Z"
}

📋 MEETING-BASED TASK DETECTION

From voice transcription, NovaOps looks for task-like phrasing such as:

"We should..."

"Let's remember to..."

"Can someone..."

"We need to..."

NovaOps parses the sentence and builds the task. If there's ambiguity, it prompts:

"📌 Captured: 'Call sticker supplier.' Should I add this as a task?" [Yes] [No]

If approved, it converts to a task object and stores it to memory. All voice-generated tasks will include a confidence score. If confidence < 0.80, NovaOps flags it for review.

🛡️ APPROVAL RULES

Any voice-based task must be approved before storing unless Dylan said it

All /add-task command inputs bypass approval

Internal agent-detected tasks are always logged with created_by: agent and must be reviewed weekly

📌 DISCORD WORKFLOW

Slash commands:

/add-task opens modal for input → saves to memory

/complete-task sets status: complete

/reassign-task updates assigned_to

NovaOps confirms all changes and posts summaries if needed.

🔄 TASK STORAGE & MEMORY

Tasks are saved to:

memory/tasks/active.json → All active, open tasks

memory/tasks/archive.json → Completed tasks

today_plan.md → Extracts only tasks due today

🔁 AI Feedback Loop

Every time a task is created, completed, or missed:

Logged in audit_log.md

AI Monitor checks for bottlenecks or overload

Weekly review posted by auto_report.py

Overdue tasks automatically escalated in priority or reassigned if idle

This protocol ensures that every action item in the MystiConnect ecosystem is detected, structured, tracked, and executed through an intelligent, sovereign AI backbone.

# Task Creation Protocols

## Task Definition
```
Title: [Brief, descriptive title]
Description: [Detailed task description]
Priority: [HIGH/MEDIUM/LOW]
Due Date: [YYYY-MM-DD]
Assignee: [Username]
Tags: [List of relevant tags]
```

## Task Types

### Development Task
```
Type: Development
Language: [Programming language]
Dependencies: [Required libraries/tools]
Testing Requirements: [Test specifications]
Documentation: [Documentation needs]
```

### Bug Fix Task
```
Type: Bug Fix
Severity: [Critical/High/Medium/Low]
Steps to Reproduce: [List steps]
Expected Behavior: [What should happen]
Actual Behavior: [What is happening]
```

### Feature Request
```
Type: Feature
Impact: [High/Medium/Low]
User Story: [As a user, I want to...]
Acceptance Criteria: [List criteria]
Design Requirements: [UI/UX needs]
```

## Task Workflow
1. Creation: Define task using appropriate template
2. Review: Validate task details and requirements
3. Assignment: Assign to team member
4. Tracking: Monitor progress and updates
5. Completion: Verify and close task
