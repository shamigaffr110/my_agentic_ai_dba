# User Guide
## Autonomous AI DBA Operations Platform v2.0
### AI-Powered Database Administration with Agentic NLP & HITL Governance

---

## Table of Contents
1. [Getting Started](#1-getting-started)
2. [Authentication & Roles](#2-authentication--roles)
3. [Dashboard Overview](#3-dashboard-overview)
4. [Live Monitoring](#4-live-monitoring)
5. [NLP AI Assistant (HITL)](#5-nlp-ai-assistant-hitl)
6. [Incidents Repository](#6-incidents-repository)
7. [Governance & Approvals](#7-governance--approvals)
8. [Reports & Excel Export](#8-reports--excel-export)
9. [Analytics](#9-analytics)
10. [User Management (Admin)](#10-user-management-admin)
11. [Alert Interpretation](#11-alert-interpretation)
12. [Azure Connectivity](#12-azure-connectivity)
13. [Troubleshooting](#13-troubleshooting)

---

## 1. Getting Started

### System Requirements
- Browser: Chrome 90+, Edge 90+, Firefox 88+
- Network: Access to the platform server (default port 8000)
- Role: One of Admin, DBA, or Viewer

### Accessing the Platform
1. Open your browser and navigate to `http://<server-ip>:8000`
2. You will be redirected to the **Login Page**
3. Enter your credentials and click **Sign In**

### Starting the Platform (for Administrators)
```bash
cd my_agentic_ai_dba
pip install -r requirements.txt
uvicorn Autonomous-AI-DBA-Operations-Platform.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 2. Authentication & Roles

### Default Credentials
| Username | Password | Role | Access Level |
|----------|----------|------|--------------|
| admin | admin123 | Admin | Full access |
| dba | dba123 | DBA | Monitor + Approve |
| viewer | viewer123 | Viewer | Read-only |

> **Security Note:** Change default passwords immediately after first login via User Management.

### Role Permissions Matrix
| Feature | Admin | DBA | Viewer |
|---------|-------|-----|--------|
| View Dashboard | ✅ | ✅ | ✅ |
| Live Monitoring | ✅ | ✅ | ✅ |
| View Incidents | ✅ | ✅ | ✅ |
| NLP AI Queries | ✅ | ✅ | ✅ |
| Approve HITL | ✅ | ✅ | ❌ |
| Execute SQL | ✅ | ✅ | ❌ |
| Export Reports | ✅ | ✅ | ✅ |
| Run Monitoring | ✅ | ✅ | ❌ |
| Manage Users | ✅ | ❌ | ❌ |
| System Config | ✅ | ❌ | ❌ |

### Session Management
- Sessions expire after **8 hours** of inactivity
- Use the **Logout** button in the top-right header or sidebar
- JWT tokens are stored in HTTP-only cookies (secure, not accessible via JavaScript)

---

## 3. Dashboard Overview

The dashboard (`/dashboard`) is your command center providing:

### KPI Cards (Top Row)
- **Platform Health**: STABLE (green) or ATTENTION REQUIRED (red)
- **Total Incidents**: Cumulative count of all monitoring events
- **Healthy**: Count of incidents where all checks passed
- **Attention Required**: Count of incidents requiring DBA review

### Live Charts
- **Incident Trend (7 Days)**: Bar chart showing healthy vs attention-required incidents per day
- **Health Distribution**: Donut chart showing overall health ratio
- **Governance Overview**: Bar chart of approval request statuses

### Interpreting Status
| Status | Color | Action Required |
|--------|-------|-----------------|
| STABLE | Green | Continue monitoring |
| ATTENTION REQUIRED | Red | Review incidents immediately |
| PENDING APPROVALS | Yellow | DBA approval needed |

---

## 4. Live Monitoring

Navigate to **Live Monitoring** (`/monitoring`) to see real-time database health checks:

### What is Monitored
1. **CPU Usage** - Sessions consuming high CPU (threshold: configurable)
2. **Blocking Sessions** - Queries blocking other queries
3. **Long Running Queries** - Queries exceeding time threshold
4. **Database Space** - Database size and growth trends
5. **Failed SQL Jobs** - SQL Agent jobs that have failed
6. **Wait Statistics** - System-level wait analysis

### Running a Manual Check
If you have DBA or Admin role:
1. Click the **Run Monitoring Now** button
2. Results appear within 30 seconds
3. Any incidents are automatically logged and analyzed by AI

### Auto-Refresh
The monitoring page refreshes automatically every 30 seconds. A live pulse indicator (green dot) shows the platform is active.

---

## 5. NLP AI Assistant (HITL)

The **NLP Assistant** (`/nlp`) is the most powerful feature - it lets you query and control your database using natural English language.

### The HITL Workflow
```
User Types Query → AI Generates SQL → Risk Classification → 
  [LOW/MEDIUM] → Execute directly (with confirmation)
  [HIGH/CRITICAL] → Show to DBA → Approve/Deny → Execute
```

### Step-by-Step Usage

**Step 1: Enter Your Query**
Type your question or command in the chat input:
```
Examples:
"Show me all blocking sessions right now"
"List top 10 queries by CPU usage"
"Check the backup status for all databases"
"Find indexes with fragmentation above 30%"
"Kill the blocking session with SPID 54"  ← HIGH RISK, requires approval
```

**Step 2: Review AI Response**
The AI assistant will show you:
- **Intent** (monitoring, reporting, action, backup, security, performance)
- **Risk Level** badge (LOW / MEDIUM / HIGH / CRITICAL)
- **Generated SQL** in a code block
- **Explanation** of what the SQL does

**Step 3: Approve or Deny (HIGH/CRITICAL Risk)**

For HIGH risk operations, you will see:
```
⚠ HITL Required: High Risk: Generated script to KILL SPID 54. 
Do you approve execution on Azure SQL? (Approve/Deny)
```

- **Approve**: SQL executes on the database and results are shown
- **Deny**: SQL is rejected and logged in the audit trail

**Step 4: View Results**
After execution, a results table appears showing query output with row counts.

### Risk Level Guide
| Risk Level | Example Operations | Auto-Execute? |
|------------|-------------------|---------------|
| LOW | SELECT queries, system view reads | Yes (with DBA role) |
| MEDIUM | DBCC checks, stats updates, index reorganize | Yes (with DBA role) |
| HIGH | KILL session, data updates, index rebuild | Requires DBA approval |
| CRITICAL | DROP, TRUNCATE, ALTER DATABASE | Requires DBA approval |

### Example Queries to Try
```
Monitoring:
- "Show me all currently blocked sessions"
- "What are the top 5 wait types right now?"
- "List sessions with more than 1000ms CPU time"

Performance:
- "Find the slowest running queries in the last hour"
- "Check index fragmentation on all tables"
- "Show missing index recommendations"

Backup:
- "When was the last backup for each database?"
- "Show backup history for the past 7 days"

Security:
- "List all SQL logins and their roles"
- "Show recent failed login attempts"

Actions (HITL Required):
- "Kill blocking session SPID 57"
- "Rebuild the index on table HumanResources.Employee"
- "Update statistics on all tables in AdventureWorks"
```

---

## 6. Incidents Repository

Navigate to **Incidents** (`/incidents`) to view all historical database events.

### Search & Filter
Use the filter bar to narrow down incidents:
- **Search Box**: Full-text search across all incident data
- **Status Filter**: Healthy / Attention Required
- **Risk Filter**: Critical / High / Medium / Low

### Incident Detail View
Click the **eye icon** on any incident to see:
- Full monitoring data collected
- AI analysis and root cause assessment
- Recommended remediation actions
- Risk classification

### Exporting Incidents
Click **Export CSV** to download all incidents as a CSV file for analysis in Excel or other tools.

---

## 7. Governance & Approvals

The **Governance** page (`/approvals`) shows all approval requests generated by the HITL workflow.

### Approval Status Guide
| Status | Meaning |
|--------|---------|
| PENDING | Awaiting DBA/Admin review |
| APPROVED | DBA approved, action was executed |
| REJECTED | DBA rejected, action was cancelled |

### How to Approve/Reject
1. Navigate to **Governance** in the sidebar
2. Find the PENDING request
3. Review the request details and risk level
4. Click **Approve Execution** or **Reject**
5. The decision is logged in the audit trail

> Only users with DBA or Admin role can approve/reject requests.

---

## 8. Reports & Excel Export

### Monthly Excel Reports
The platform automatically maintains a monthly Excel file at:
`reports/excel/DBA_Report_YYYY_MM.xlsx`

The Excel file contains 4 sheets:
| Sheet | Contents |
|-------|----------|
| Summary | Daily KPIs: total incidents, health status, actions, approvals |
| Daily Incidents | All incidents with AI analysis and risk levels |
| Performance Metrics | CPU, blocking, wait types, database size |
| NLP Actions | All AI assistant queries with HITL approval history |

### Generating/Downloading Reports
1. Navigate to **Reports & Excel** (`/reports`)
2. Click **Generate Monthly Excel** to refresh the current month's report
3. Click **Download** next to any report file
4. At month-end, a new file is automatically created

### CSV Export
For quick data extraction:
- **Dashboard**: "Export CSV" button exports all incidents
- **Incidents page**: Top-right "Export CSV" button

---

## 9. Analytics

The **Analytics** page (`/analytics`) provides:
- **Daily Summary**: Today's monitoring statistics
- **Trend Analysis**: Incident patterns over time
- **Health Distribution**: Ratio of healthy vs attention-required checks
- **Action Statistics**: Count of automated and manual actions taken

---

## 10. User Management (Admin)

Only **Admin** users can access User Management (`/users`).

### Adding a New User
1. Click **Add User** button
2. Fill in Username, Full Name, Email, Password, Role
3. Click **Create User**

### Changing User Roles
1. Find the user in the table
2. Click **Actions** dropdown
3. Select **Set Admin**, **Set DBA**, or **Set Viewer**

### Disabling Users
1. Click **Actions** → **Disable**
2. The user can no longer log in
3. Their audit history is preserved

---

## 11. Alert Interpretation

### Email Alerts
Email alerts are sent when:
- Platform detects ATTENTION REQUIRED status
- Critical or High risk incidents occur
- Backup failures are detected
- Failed SQL agent jobs found

### Microsoft Teams Alerts
Teams notifications include:
- Incident summary
- Risk level badge
- Direct link to incident detail
- Recommended action

### Alert Severity Levels
| Level | Color | Action |
|-------|-------|--------|
| INFO | Blue | Informational, no action needed |
| WARNING | Yellow | Review within 4 hours |
| CRITICAL | Red | Immediate action required |

---

## 12. Azure Connectivity

### Azure SQL Database Setup
Configure in `.env` file:
```env
DB_SERVER=your-server.database.windows.net
DB_DATABASE=YourDatabase
DB_USERNAME=your-username
DB_PASSWORD=your-password
```

### Azure Key Vault (Recommended)
For production, store credentials in Azure Key Vault:
```env
AZURE_KEY_VAULT_URL=https://your-vault.vault.azure.net
```

The platform uses `azure-identity` with `DefaultAzureCredential` which supports:
- Managed Identity (when running on Azure)
- Service Principal (for CI/CD)
- Azure CLI credentials (for development)

### Azure Monitor Integration
Alert rules can be configured in Azure Monitor to trigger webhooks back to the platform. Set `TEAMS_WEBHOOK_URL` in `.env` for Teams alerts.

---

## 13. Troubleshooting

### Platform Won't Start
```bash
# Check Python version (3.10+ required)
python --version

# Install dependencies
pip install -r requirements.txt

# Check environment file
cat .env
```

### Database Connection Fails
1. Verify `DB_SERVER`, `DB_DATABASE`, `DB_USERNAME`, `DB_PASSWORD` in `.env`
2. Ensure ODBC Driver 17 for SQL Server is installed
3. Check firewall rules (Azure: allow client IP in SQL Server firewall)
4. Test connection: `python app/database/connection.py`

### AI Analysis Not Working
1. Verify `OPENAI_API_KEY` in `.env` (OpenRouter API key)
2. Check network connectivity to `openrouter.ai`
3. The platform has a fallback mode that works without AI

### Login Issues
1. Default admin password: `admin123`
2. Users stored in `data/users.json`
3. If locked out, delete `data/users.json` - defaults will be recreated on restart

### Excel Reports Not Generating
1. Ensure `reports/excel/` directory exists (created automatically)
2. Check disk space
3. Install openpyxl: `pip install openpyxl`

---

*Autonomous AI DBA Operations Platform v2.0.0 | Built with FastAPI, Azure SQL, OpenRouter AI*
