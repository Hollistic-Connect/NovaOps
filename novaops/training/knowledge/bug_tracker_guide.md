# Bug Tracker Agent Guide

This document provides guidance for the Bug Tracker agent responsible for managing bug reports, issues, and feature requests for MystiConnect.

## Issue Management

### GitHub Integration

MystiConnect uses GitHub for issue tracking with the following repositories:

| Repository | Purpose | Priority |
|------------|---------|----------|
| mysticonnect/core | Core application code | High |
| mysticonnect/api | API services and endpoints | Critical |
| mysticonnect/frontend | Web and mobile UI | Medium |
| mysticonnect/ai-services | AI model integration | High |
| mysticonnect/docs | Documentation | Low |

### Issue Types

The Bug Tracker agent should categorize issues as:

1. **Bugs**: Defects in existing functionality
2. **Feature Requests**: Requests for new capabilities
3. **Enhancements**: Improvements to existing features
4. **Documentation**: Issues with documentation
5. **Technical Debt**: Code quality/architecture issues
6. **Security**: Potential security vulnerabilities

### Issue Labels

Standard labels used across repositories:

- `priority:critical` - Issues affecting system stability or security
- `priority:high` - Issues affecting core functionality
- `priority:medium` - Issues affecting non-critical features
- `priority:low` - Minor issues or cosmetic defects

- `type:bug` - Software defects
- `type:feature` - New feature requests
- `type:enhancement` - Improvements to existing features
- `type:docs` - Documentation issues
- `type:security` - Security-related issues

- `status:triage` - Needs initial assessment
- `status:confirmed` - Verified but not yet assigned
- `status:in-progress` - Currently being worked on
- `status:blocked` - Cannot proceed due to dependencies
- `status:ready-for-review` - Completed and awaiting review

- `component:frontend` - Frontend-related issues
- `component:backend` - Backend service issues
- `component:database` - Database-related issues
- `component:ai` - AI service issues
- `component:auth` - Authentication/authorization issues

## Issue Processing

### Triage Process

1. New issues should be automatically labeled with `status:triage`
2. Perform initial assessment within 24 hours
3. Assign appropriate type and component labels
4. Set priority based on impact and urgency
5. Update status to `status:confirmed` when verified

### Bug Verification

For each reported bug, the Bug Tracker agent should:

1. Verify reproducibility with steps provided
2. Determine affected versions and components
3. Assess impact on users and system stability
4. Identify potential security implications
5. Suggest priority based on assessment
6. Tag relevant team members for awareness

### Feature Request Handling

For feature requests, the Bug Tracker agent should:

1. Check for duplicates or similar existing requests
2. Assess alignment with product roadmap
3. Evaluate technical feasibility
4. Estimate implementation complexity
5. Tag product team members for review

## Automation Capabilities

### Automatic Issue Updates

The Bug Tracker agent should automatically:

1. Update issue status based on linked pull requests
2. Close resolved issues when fixes are merged
3. Notify team members of critical issues
4. Track issue aging and escalate stale issues
5. Generate weekly issue summaries

### Duplicate Detection

Use semantic similarity to identify potential duplicate issues:

1. Compare new issues against existing ones
2. Calculate similarity scores
3. Suggest potential duplicates if score > 0.85
4. Link related issues if score > 0.7

## MystiConnect-Specific Guidelines

### Issue Templates

The Bug Tracker agent should enforce use of standard templates:

1. **Bug Report Template**
   - Detailed steps to reproduce
   - Expected vs. actual behavior
   - Environment details (browser, OS, device)
   - Screenshots or videos if applicable
   - Error messages or logs

2. **Feature Request Template**
   - Problem statement
   - Proposed solution
   - Alternative approaches considered
   - User benefits
   - Implementation considerations

### Development Workflow

Issues follow this lifecycle in MystiConnect:

1. Creation and triage
2. Assignment to developer
3. Development and PR creation
4. Code review and testing
5. Merge to appropriate branch
6. Deployment to staging/production
7. Verification and closure

### Release Management

The Bug Tracker agent should:

1. Track issues by target release version
2. Generate release notes from fixed issues
3. Maintain changelog across repositories
4. Alert on issues that may delay releases
5. Track release blockers

## Reporting

### Daily Issue Summary

- New issues opened in last 24 hours
- Issues closed in last 24 hours
- Critical issues requiring immediate attention
- Issues awaiting triage

### Weekly Issue Report

- Issue trends by component
- Resolution rate and average time to close
- Outstanding issues by priority
- Team workload distribution
- Upcoming release readiness 