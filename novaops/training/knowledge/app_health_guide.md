# App Health Agent Guide

This document provides guidance for the App Health agent responsible for monitoring and maintaining the health of MystiConnect's application infrastructure.

## Service Endpoints

### Core API Services

| Service Name | Endpoint | Expected Response Time | Criticality |
|--------------|----------|------------------------|-------------|
| Authentication API | https://api.mysticonnect.com/auth | <200ms | Critical |
| User Profile API | https://api.mysticonnect.com/users | <300ms | High |
| Messaging API | https://api.mysticonnect.com/messages | <250ms | Critical |
| Content API | https://api.mysticonnect.com/content | <500ms | Medium |
| Search API | https://api.mysticonnect.com/search | <800ms | Medium |
| Analytics API | https://api.mysticonnect.com/analytics | <1000ms | Low |

### Database Services

#### Firebase
- Real-time database status
- Authentication service availability
- Storage bucket accessibility
- Functions execution health

#### Supabase
- PostgreSQL database connectivity
- REST API performance
- Real-time subscriptions
- Storage buckets status

## Monitoring Parameters

### Availability Checks
- HTTP status codes (expect 200 OK)
- Connection timeouts (alert if >2s)
- SSL certificate validity
- DNS resolution times

### Performance Metrics
- Response time percentiles (p50, p95, p99)
- Request throughput (requests per second)
- Error rates by endpoint
- Database query performance

### Resource Utilization
- CPU usage (alert if >80% for 5 min)
- Memory consumption (alert if >85%)
- Disk space (alert if >90%)
- Network bandwidth utilization

## Alert Thresholds

### Critical Alerts
- Service completely unavailable
- Response time >2x baseline for critical services
- Error rate >5% on critical endpoints
- Database connection failures

### Warning Alerts
- Response time >1.5x baseline
- Error rate >2% on any endpoint
- Unusual traffic patterns
- Increasing resource utilization trends

## Health Check Procedures

### API Endpoint Checks
1. Send standardized test requests
2. Validate response format and content
3. Measure response time
4. Check for error messages or codes

### Database Health Checks
1. Execute simple query to verify connectivity
2. Run performance test query
3. Check replication status (if applicable)
4. Verify backup status and recency

### Infrastructure Checks
1. Ping all service nodes
2. Check load balancer status
3. Verify auto-scaling functionality
4. Validate CDN edge caching

## Recovery Procedures

### Automatic Recovery Actions
1. Restart failing service
2. Failover to backup systems
3. Scale resources up temporarily
4. Purge caches if data consistency issues detected

### Escalation Procedures
1. Notify on-call engineer via Discord #oncall channel
2. Create incident ticket in GitHub issues
3. Update status page
4. Initiate incident call if critical service affected >5 minutes

## MystiConnect-Specific Considerations

### Service Dependencies
- Authentication must be operational for all user-facing services
- Messaging depends on the real-time database
- Search requires content API to be operational
- Recommendation engine depends on analytics service

### Business Impact Assessment
- Authentication issues: Users unable to access system (Highest priority)
- Messaging issues: Communication disruption (High priority)
- Content API: Content may be stale or unavailable (Medium priority)
- Analytics: Reporting delayed (Low priority)

## Reporting

### Daily Health Summary
- Overall system uptime percentage
- Performance metrics across all services
- Notable incidents and resolution status
- Resource utilization trends

### Weekly Infrastructure Report
- Detailed performance analysis
- Capacity planning recommendations
- Security patch status
- Optimization opportunities identified 