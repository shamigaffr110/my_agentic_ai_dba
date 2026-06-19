# Product Specification
## Autonomous AI DBA Operations Platform v2.0
### AI-Powered Database Administration with Agentic NLP & HITL Governance

**Version:** 2.0.0  
**Date:** June 2026  
**Author:** Platform Engineering Team  
**Classification:** Technical Specification

---

## 1. Executive Summary

The Autonomous AI DBA Operations Platform is an enterprise-grade, AI-powered database administration solution that combines real-time SQL Server monitoring, agentic AI analysis, natural language processing (NLP), and Human-in-the-Loop (HITL) governance to transform traditional reactive database administration into a proactive, intelligent, and secure operation center.

The platform integrates with **Azure SQL Database**, **Azure Automation**, and **Azure Monitor**, providing a unified interface for monitoring, diagnosis, remediation, and reporting of SQL Server health across enterprise environments.

---

## 2. Problem Statement

### Current Pain Points
| Problem | Business Impact |
|---------|-----------------|
| Reactive DBA operations (find-fix-repeat) | High MTTR (Mean Time To Recovery) |
| Manual monitoring of multiple SQL Server instances | DBAs overwhelmed, human error risk |
| SQL knowledge required for every query | Limited self-service for non-DBA teams |
| No centralized audit trail for DB actions | Compliance and security risks |
| Scattered reports in multiple files | Poor management visibility |
| Manual backup verification | Data loss risk from missed failures |
| No proactive index/statistics management | Degraded query performance over time |
| Blocking session detection lag | Application downtime and SLA breaches |

### Business Value
- **70% reduction** in time-to-detect database incidents
- **50% reduction** in manual DBA intervention for routine tasks
- **100% audit trail** of all database operations
- **Zero manual report generation** - automated daily and monthly reports
- **Self-service database insights** for developers and managers via NLP

---

## 3. System Architecture

### High-Level Architecture
```
┌─────────────────────────────────────────────────────────────┐
│                   Web Browser (Dashboard UI)                 │
│  Bootstrap 5 │ Chart.js │ Jinja2 Templates │ Vanilla JS     │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTPS
┌──────────────────────────▼──────────────────────────────────┐
│              FastAPI Application Server (Python)             │
│  Auth Middleware │ JWT/RBAC │ API Routes │ Static Files      │
│                                                              │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────────┐  │
│  │ NLP Engine  │  │ AI DBA Agent │  │ Monitoring Engine  │  │
│  │ Intent Class│  │ OpenAI/GPT-4 │  │ SQL Health Checks  │  │
│  │ HITL Manager│  │ Risk Analyzer│  │ Incident Formatter │  │
│  └─────────────┘  └──────────────┘  └────────────────────┘  │
│                                                              │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────────┐  │
│  │ Excel Report│  │ Governance   │  │ MCP Server         │  │
│  │ Monthly Auto│  │ Approval Mgr │  │ Tool Registry      │  │
│  └─────────────┘  └──────────────┘  └────────────────────┘  │
└──────────────────────────┬──────────────────────────────────┘
                           │ ODBC / pyodbc
┌──────────────────────────▼──────────────────────────────────┐
│              Azure SQL Database / SQL Server                 │
│  Monitoring Queries │ DMVs │ sys.dm_exec_* │ msdb           │
└─────────────────────────────────────────────────────────────┘
           │                          │
┌──────────▼──────┐        ┌──────────▼──────────────────────┐
│  Azure Key Vault│        │  Azure Monitor / Teams           │
│  Credential Mgmt│        │  Alert Webhooks / Notifications  │
└─────────────────┘        └──────────────────────────────────┘
```

### Component Diagram
```
app/
├── auth/          - JWT auth, RBAC, user management
├── ai_agent/      - AI analysis, risk classification, recommendations
├── nlp/           - NLP processor, intent classifier, HITL manager
├── monitoring/    - SQL health monitoring, incident formatting
├── mcp_server/    - Model Context Protocol server and tools
├── governance/    - Approval workflow, request management
├── reporting/     - Excel reporter, text reports, CSV export
├── analytics/     - Trend analysis, daily summaries
├── notifications/ - Email, Teams alerts
├── audit/         - Audit logging, compliance trails
├── repository/    - Incident, action, approval persistence
├── scheduler/     - Automated workflow scheduling
└── web/           - FastAPI app, routes, middleware
```

---

## 4. Feature Specifications

### 4.1 Authentication & Authorization (v2.0 NEW)

**JWT-Based Authentication**
- Algorithm: HS256
- Token expiry: 8 hours
- Storage: HTTP-only cookie (XSS-resistant)
- Secret: Configurable via environment variable

**Role-Based Access Control (RBAC)**
```
Roles: admin > dba > viewer

Permissions:
  can_monitor         - View monitoring data
  can_view_reports    - Access reports and analytics
  can_nlp_query       - Use NLP assistant
  can_export          - Download CSV/Excel files
  can_approve         - Approve/reject HITL operations
  can_execute         - Execute approved SQL
  can_run_monitoring  - Trigger manual monitoring runs
  can_manage_users    - Create/modify/disable users (admin only)
  can_configure       - System configuration (admin only)
```

**User Store**: JSON file (`data/users.json`) with bcrypt-hashed passwords

---

### 4.2 NLP AI Assistant with HITL (v2.0 NEW)

**NLP Processing Pipeline**
1. User inputs natural language query
2. Intent classification (monitoring/reporting/action/backup/security/performance)
3. AI model (GPT-4o-mini via OpenRouter) generates T-SQL
4. Risk assessment (LOW/MEDIUM/HIGH/CRITICAL)
5. HITL check: HIGH/CRITICAL → approval required
6. Session stored with UUID in `data/hitl_sessions.json`
7. DBA reviews and approves/rejects
8. If approved, SQL executes on Azure SQL Database
9. Results displayed in UI table
10. Action logged in monthly Excel report

**Risk Classification**
```python
LOW:      SELECT, system views (DMVs), read-only operations
MEDIUM:   DBCC checks, UPDATE STATISTICS, ALTER INDEX REORGANIZE
HIGH:     KILL SPID, UPDATE data, DELETE rows, ALTER INDEX REBUILD
CRITICAL: DROP objects, TRUNCATE TABLE, ALTER DATABASE, bulk operations
```

**HITL Session States**
```
PENDING_APPROVAL → APPROVED → EXECUTED
                 → REJECTED
                 → CANCELLED
READY           → EXECUTED (low-risk direct execution)
```

**Example HITL Flow**
```
User: "Kill blocking session SPID 54"

AI Response:
  Intent: action
  SQL: KILL 54
  Risk: HIGH
  Explanation: Terminates SPID 54 which is blocking other sessions
  Approval Message: "High Risk: Generated script to KILL SPID 54. 
                     Do you approve execution on Azure SQL? (Approve/Deny)"

DBA Sees: Approve ✅ / Deny ❌

If Approved: SQL executes → Result logged → Excel updated
If Denied: Session marked REJECTED → Audit logged
```

---

### 4.3 Monthly Excel Reporting (v2.0 NEW)

**File Naming**: `reports/excel/DBA_Report_YYYY_MM.xlsx`

**Auto-Rotation**: New file created on first append of each new month

**Excel Workbook Structure**:
| Sheet | Columns | Auto-Populated |
|-------|---------|----------------|
| Summary | Date, Total Incidents, Healthy, Attention, Actions, Approvals, Reports, Health | Daily |
| Daily Incidents | Timestamp, Type, Status, Risk, Database, Details, AI Recommendation, Action, Resolved | Per incident |
| Performance Metrics | Timestamp, CPU %, Blocking, Long Queries, DB Size GB, Wait Type, Wait Time | Per monitoring cycle |
| NLP Actions | Timestamp, User, NL Query, SQL, Risk, Approval Status, Approved By, Result | Per NLP session |

**Color Coding**:
- Healthy rows: Light green background
- Attention Required: Light red background
- HIGH/CRITICAL NLP actions: Orange/red background

---

### 4.4 Real-Time Monitoring

**Monitored Metrics**:
| Metric | SQL Source | Alert Threshold |
|--------|-----------|----------------|
| CPU Usage | sys.dm_exec_sessions | Configurable |
| Blocking Sessions | sys.dm_exec_requests | Any blocking |
| Long Running Queries | sys.dm_exec_requests | >30s (configurable) |
| Database Size | sys.dm_database_space_usage | >50GB (configurable) |
| Failed SQL Jobs | msdb.dbo.sysjobhistory | Any failure |
| Wait Statistics | sys.dm_os_wait_stats | Top wait types |
| Deadlocks | sys.dm_os_ring_buffers | Any deadlock |

**Monitoring Interval**: 30 seconds (configurable via `SCHEDULER_INTERVAL_SECONDS`)

---

### 4.5 AI Analysis Engine

**AI Model**: GPT-4o-mini via OpenRouter  
**Fallback**: Rule-based analysis if AI unavailable

**Analysis Outputs**:
- Incident severity classification
- Root cause analysis narrative
- Specific remediation recommendations
- Prevention recommendations
- Risk score (LOW/MEDIUM/HIGH/CRITICAL)

**Performance Analysis**:
- Query execution plan recommendations
- Missing index identification
- Statistics update recommendations
- Fragmentation analysis and rebuild advice

---

### 4.6 Governance & Approval Workflow

**Request Lifecycle**:
```
Create Request → Notify DBA → DBA Reviews → Approve/Reject → Execute/Cancel → Audit Log
```

**Approval Request Schema**:
```json
{
  "request_id": "uuid",
  "action_type": "KILL_SESSION | REBUILD_INDEX | UPDATE_DATA | ...",
  "risk_level": "HIGH | CRITICAL",
  "status": "PENDING | APPROVED | REJECTED",
  "requested_by": "username",
  "timestamp": "ISO datetime",
  "approved_by": "username",
  "approved_timestamp": "ISO datetime",
  "rejection_reason": "string"
}
```

---

### 4.7 Security Features

**Authentication Security**:
- JWT tokens in HTTP-only cookies (XSS protected)
- bcrypt password hashing with work factor 12
- Session expiry after 8 hours
- CSRF protection via SameSite=lax cookie policy

**SQL Injection Prevention**:
- All monitoring queries are parameterized (no user input in SQL)
- NLP-generated SQL is validated before execution
- SQL validator prevents dangerous patterns

**Audit Trail**:
- Every operation logged with timestamp, user, action
- Daily audit log files in `audit_logs/YYYYMMDD.log`
- NLP actions logged in monthly Excel report
- Approval decisions permanently recorded

**Azure Key Vault Integration**:
- Production credentials stored in Azure Key Vault
- `DefaultAzureCredential` for keyless authentication
- Managed Identity support for Azure-hosted deployments

**Security Monitoring**:
- Failed login attempts tracked
- Suspicious SQL patterns flagged
- SQL login and permission changes audited

---

### 4.8 Notifications

**Email Alerts** (SMTP/Office365):
- Triggered on ATTENTION REQUIRED status
- Blocked on HIGH/CRITICAL severity incidents
- Failed backup detection
- Failed SQL agent jobs

**Microsoft Teams Alerts**:
- Webhook-based integration
- Rich card format with incident details
- Direct link to platform dashboard
- Severity color coding

---

### 4.9 MCP Server Integration

The platform includes a Model Context Protocol (MCP) server that exposes DBA tools as structured API endpoints:

**Registered MCP Tools**:
1. `monitoring_tool` - Execute database health checks
2. `ai_analysis_tool` - Invoke AI incident analysis
3. `reporting_tool` - Generate and save reports
4. `notification_tool` - Send alerts via email/Teams

**MCP Endpoint**: `/mcp/` (FastAPI sub-application)

---

## 5. Data Flow & Storage

### Data Persistence
| Data Type | Storage Location | Format |
|-----------|-----------------|--------|
| Incidents | `repository/incidents.json` | JSON |
| Actions | `repository/actions.json` | JSON |
| Approvals | `repository/approvals.json` | JSON |
| HITL Sessions | `data/hitl_sessions.json` | JSON |
| Users | `data/users.json` | JSON (bcrypt passwords) |
| Audit Logs | `audit_logs/audit_YYYYMMDD.log` | Text |
| Text Reports | `reports/*.txt` | Text |
| Excel Reports | `reports/excel/DBA_Report_YYYY_MM.xlsx` | Excel |

---

## 6. API Reference

### Authentication Endpoints
| Method | Path | Description |
|--------|------|-------------|
| GET | /auth/login | Login page |
| POST | /auth/login | Submit credentials |
| GET | /auth/logout | Clear session |

### NLP Endpoints
| Method | Path | Auth Required | Description |
|--------|------|--------------|-------------|
| POST | /api/nlp/query | DBA/Admin | Process NL query |
| POST | /api/nlp/approve/{id} | DBA/Admin | Approve HITL session |
| POST | /api/nlp/execute/{id} | DBA/Admin | Execute approved SQL |
| POST | /api/nlp/reject/{id} | DBA/Admin | Reject HITL session |
| GET | /api/nlp/session/{id} | Any | Get session status |

### Report Endpoints
| Method | Path | Auth Required | Description |
|--------|------|--------------|-------------|
| POST | /api/reports/excel/generate | DBA/Admin | Generate monthly Excel |
| GET | /api/reports/excel/download/{f} | Any | Download Excel file |
| GET | /api/reports/excel/list | Any | List Excel reports |
| GET | /api/reports/incidents/csv | Any | Export incidents CSV |

### Metrics Endpoints
| Method | Path | Description |
|--------|------|-------------|
| GET | /api/metrics/live | Live KPIs for Chart.js |
| GET | /api/health | Platform health check |

---

## 7. Performance Specifications

| Metric | Target |
|--------|--------|
| Dashboard load time | < 2 seconds |
| Monitoring cycle time | < 10 seconds |
| NLP query processing | < 15 seconds |
| Excel generation | < 30 seconds |
| API response time (p99) | < 500ms |
| Concurrent users | 50+ |
| Incident history | 100,000+ records |

---

## 8. Security Compliance

- **OWASP Top 10**: Addressed (SQL Injection, XSS, Auth, CSRF)
- **Principle of Least Privilege**: Role-based access per user
- **Defense in Depth**: Multiple validation layers
- **Audit Completeness**: 100% operation logging
- **Credential Security**: No plaintext passwords, Key Vault for production

---

*Document Version 2.0.0 | Autonomous AI DBA Operations Platform*
