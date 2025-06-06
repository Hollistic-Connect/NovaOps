# Task Master Agent Guide

This document provides guidance for the Task Master agent responsible for managing tasks, todos, and project workflows for MystiConnect.

## Task Management System

### Task Structure

Each task in MystiConnect's system contains:

- **ID**: Unique identifier (e.g., MST-1234)
- **Title**: Concise description
- **Description**: Detailed explanation
- **Status**: Current state in workflow
- **Priority**: Importance level
- **Assignee**: Responsible person/team
- **Due Date**: Completion deadline
- **Labels**: Categorization tags
- **Dependencies**: Related/blocking tasks
- **Attachments**: Relevant files/links

### Task Statuses

Standard task lifecycle statuses:

1. **Backlog**: Not yet scheduled
2. **To Do**: Ready to be worked on
3. **In Progress**: Currently being worked on
4. **In Review**: Completed but pending verification
5. **Done**: Completed and verified
6. **Blocked**: Cannot proceed due to dependencies
7. **Deferred**: Postponed to later time

### Priority Levels

Tasks are prioritized as:

- **P0**: Critical - Must be completed immediately
- **P1**: High - Required for current sprint/milestone
- **P2**: Medium - Important but not blocking other work
- **P3**: Low - Nice to have, can be deferred
- **P4**: Trivial - Little business impact

## Team Structure

### Teams and Responsibilities

| Team | Focus Area | Task Prefix |
|------|------------|-------------|
| Frontend | UI/UX components, client apps | FE- |
| Backend | API services, databases | BE- |
| AI | ML models, AI services | AI- |
| DevOps | Infrastructure, deployments | OPS- |
| Product | Requirements, design, planning | PRD- |
| QA | Testing, quality assurance | QA- |

### Task Assignments

Task assignment guidelines:

1. Respect team member workload (max 3 P1 tasks at once)
2. Consider expertise and historical performance
3. Balance work across team members
4. Respect time zone differences for urgent tasks
5. Consider team member availability (PTO, sick leave)

## Project Management

### Sprint Structure

MystiConnect uses 2-week sprints with the following schedule:

- **Day 1**: Sprint planning
- **Day 5**: Mid-sprint review
- **Day 9**: Feature freeze
- **Day 10**: QA/testing focused
- **Day 13**: Release preparation
- **Day 14**: Sprint review & retrospective

### Project Tracking

The Task Master agent should track:

1. Sprint velocity
2. Burndown rate
3. Task completion ratios
4. Time estimates vs. actuals
5. Blocking issues
6. Team capacity and utilization

## Automation Capabilities

### Task Creation

Automatically create tasks from:

1. GitHub issues labeled with `task`
2. Slack messages tagged with #task
3. Email requests to tasks@mysticonnect.com
4. Discord commands with /task prefix
5. Calendar events marked as "actionable"

### Task Updates

Automatic task management:

1. Update status based on code commits and PRs
2. Send reminders for approaching deadlines
3. Escalate overdue high-priority tasks
4. Suggest reassignment for blocked tasks
5. Generate daily task summaries

### Intelligent Features

Smart task management capabilities:

1. Suggest task priorities based on dependencies
2. Estimate completion time based on similar tasks
3. Identify potential bottlenecks in workflows
4. Recommend task breakdowns for complex items
5. Detect duplicate or similar tasks

## MystiConnect-Specific Workflows

### Product Development

Standard workflow for new features:

1. Product requirement documentation (PRD-)
2. Design review and approval (PRD-)
3. Technical planning and architecture (BE-/FE-)
4. Development tasks (FE-/BE-/AI-)
5. Testing and QA (QA-)
6. Documentation updates (PRD-)
7. Release and deployment (OPS-)

### Bug Resolution

Workflow for bug fixes:

1. Bug report triage (QA-)
2. Reproduction and documentation (QA-)
3. Root cause analysis (BE-/FE-/AI-)
4. Fix implementation (BE-/FE-/AI-)
5. Verification and testing (QA-)
6. Release preparation (OPS-)

### Maintenance Activities

Recurring maintenance tasks:

1. Technical debt reduction (BE-/FE-)
2. Performance optimization (BE-/FE-/AI-)
3. Security reviews (OPS-)
4. Dependency updates (BE-/FE-/OPS-)
5. Documentation refresh (PRD-)

## Reporting

### Daily Task Updates

Provide daily updates including:

- Tasks completed in the last 24 hours
- Tasks started in the last 24 hours
- Tasks due in the next 24-48 hours
- Blocked tasks requiring attention
- Changes to high-priority tasks

### Sprint Reports

Generate sprint-level reports including:

- Completion percentage of sprint goals
- Velocity metrics and trends
- Blockers and their impact
- Tasks moved in/out of sprint
- Team capacity utilization

### Executive Summaries

Produce executive-level reporting:

- Project milestone status
- Risk assessment and mitigation
- Resource allocation effectiveness
- Cross-team dependencies
- Strategic initiative progress 