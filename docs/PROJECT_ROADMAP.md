# Project Roadmap
## Autonomous AI DBA Operations Platform
### Features, Milestones & Future Enhancements

**Last Updated:** June 2026  
**Version:** 2.0.0

---

## Project Overview

The Autonomous AI DBA Operations Platform is a 6-week enterprise delivery project targeting full agentic AI-powered database administration. This roadmap tracks milestones, completed features, sprint additions, and future enhancement plans.

---

## Milestone Timeline

```
Week 1  ████░░░░░░  Proposal + Architecture Design
Week 2  ████████░░  MCP Server + Core AI Integration  
Week 3  ██████████  v1.0: Monitoring + Governance + Security
Week 4  ██████████  v2.0: NLP + HITL + Auth + Excel Reports ← CURRENT
Week 5  ░░░░░░░░░░  Performance Tuning + Azure Integration
Week 6  ░░░░░░░░░░  Final Review + Demo + Documentation Polish
```

---

## Features by Version

### v1.0 — Core Platform (Week 1-3)

#### ✅ Monitoring & Health Checks
- [x] SQL Server CPU monitoring via `sys.dm_exec_sessions`
- [x] Blocking session detection with SPID identification
- [x] Long-running query alerts (configurable threshold)
- [x] Database size tracking and growth trending
- [x] Failed SQL Agent job detection
- [x] Wait statistics analysis
- [x] Automated 30-second monitoring scheduler
- [x] Incident formatter with severity classification

#### ✅ AI Analysis Engine
- [x] AI-powered incident analysis via OpenRouter/GPT-4o-mini
- [x] Root Cause Analysis (RCA) generation
- [x] Performance recommendations
- [x] Query optimization suggestions
- [x] Fallback analysis when AI unavailable
- [x] Risk classification (LOW/MEDIUM/HIGH/CRITICAL)

#### ✅ Governance & Approval Workflow
- [x] Approval request creation and tracking
- [x] Approve/Reject workflow with audit trail
- [x] Status tracking (PENDING/APPROVED/REJECTED)
- [x] JSON-based persistence for approval requests
- [x] Governance dashboard view

#### ✅ MCP Server Integration
- [x] FastAPI-based MCP server implementation
- [x] Tool registry with 4 core tools
- [x] Monitoring executor tool
- [x] AI analysis executor tool
- [x] Report generation tool
- [x] Notification executor tool
- [x] Workflow manager orchestration

#### ✅ Repository & Audit
- [x] Incident repository with JSON persistence
- [x] Action repository and history tracking
- [x] Daily audit log files
- [x] Comprehensive error handling and logging
- [x] Report generation and text archival

#### ✅ Notifications
- [x] Email alert system (SMTP)
- [x] Microsoft Teams webhook integration
- [x] Conditional notifications by severity
- [x] Alert routing by incident type

#### ✅ Web Dashboard (v1)
- [x] FastAPI + Jinja2 web interface
- [x] Bootstrap 5 responsive design
- [x] Dark sidebar navigation
- [x] 10 distinct pages (Dashboard, Monitoring, Incidents, etc.)
- [x] Incident detail view
- [x] Approval action buttons

---

### v2.0 — Agentic NLP + HITL + Auth (Week 4 — CURRENT SPRINT)

#### ✅ Authentication & Authorization (NEW)
- [x] JWT-based authentication (HS256, 8-hour expiry)
- [x] HTTP-only cookie session management
- [x] Role-Based Access Control (Admin/DBA/Viewer)
- [x] bcrypt password hashing
- [x] Login/logout pages
- [x] Auth middleware protecting all routes
- [x] Permission-based UI element visibility
- [x] User management (create/role-change/disable)
- [x] Default user accounts (admin/dba/viewer)
- [x] User sidebar widget with role badge

#### ✅ NLP AI Assistant with HITL (NEW)
- [x] Natural language to T-SQL conversion
- [x] Intent classification (6 categories)
- [x] Risk assessment with double-validation
- [x] Human-in-the-Loop approval flow
- [x] Session management with UUID tracking
- [x] JSON persistence for HITL sessions
- [x] Chat-style UI interface
- [x] Quick query suggestion buttons
- [x] Approve/Deny buttons in chat
- [x] SQL execution with result table display
- [x] Fallback NLP for common DBA queries
- [x] HITL session history view
- [x] HITL sessions logged to Excel

#### ✅ Monthly Excel Reports (NEW)
- [x] `openpyxl`-based Excel generation
- [x] Monthly file naming: `DBA_Report_YYYY_MM.xlsx`
- [x] Auto-rotation at month boundaries
- [x] 4-sheet workbook structure
- [x] Professional formatting with color-coding
- [x] Daily summary auto-append
- [x] Incident data append
- [x] Performance metrics sheet
- [x] NLP action log sheet
- [x] Download endpoint with file sanitization
- [x] Report list API

#### ✅ Enhanced UI with Charts (NEW)
- [x] Chart.js 4.x integration (CDN)
- [x] Incident trend bar chart (7-day)
- [x] Health distribution donut chart
- [x] Governance overview bar chart
- [x] Live metrics API (`/api/metrics/live`)
- [x] Stat cards with color-coded borders
- [x] Live pulse animation indicator
- [x] Auto-refresh dashboard

#### ✅ Search & Filter (NEW)
- [x] Full-text search on incidents
- [x] Status filter (Healthy/Attention Required)
- [x] Risk level filter (Critical/High/Medium/Low)
- [x] Pagination (25 records per page)
- [x] Approval list search and filter
- [x] Search carried through pagination

#### ✅ CSV Export (NEW)
- [x] Incident CSV export endpoint
- [x] Role-based permission check
- [x] Proper Content-Disposition headers

#### ✅ Azure Connectivity (NEW)
- [x] `azure-identity` SDK integration
- [x] `azure-keyvault-secrets` SDK integration
- [x] Environment variable configuration
- [x] `DefaultAzureCredential` support
- [x] Azure SQL connection string documentation

#### ✅ Documentation (NEW)
- [x] User Guide (step-by-step, 13 sections)
- [x] Product Specification (technical, 8 sections)
- [x] Project Roadmap (this document)
- [x] Updated README

---

## Version 3.0 — Future Enhancements (Week 5-6)

### 🔮 Performance Tuning Module
- [ ] Automated missing index analysis with creation scripts
- [ ] Query execution plan capture and comparison
- [ ] Statistics staleness detection and auto-update
- [ ] Index fragmentation scheduled maintenance
- [ ] Query store integration for regression detection
- [ ] Wait analysis correlation with application events
- [ ] Performance baseline establishment and alerting
- [ ] Automated query hint recommendations

### 🔮 Advanced AI Features
- [ ] Multi-turn NLP conversation (context-aware queries)
- [ ] Retrieval-Augmented Generation (RAG) with incident history
- [ ] Predictive capacity planning (ML-based forecasting)
- [ ] Anomaly detection for unusual query patterns
- [ ] AI-powered deadlock graph analysis
- [ ] Natural language performance report generation
- [ ] AI-suggested query rewrites with before/after comparison
- [ ] Agentic workflow: monitor → analyze → plan → approve → execute → verify

### 🔮 Backup & Recovery Module
- [ ] Automated backup verification and integrity checks
- [ ] Backup schedule visualization and gap detection
- [ ] Point-in-time recovery planning assistant
- [ ] Cross-database backup status dashboard
- [ ] Azure Blob Storage backup integration
- [ ] Backup encryption key rotation management
- [ ] Recovery time objective (RTO) calculation

### 🔮 Security Enhancements
- [ ] SQL injection attempt detection and alerting
- [ ] Privileged account activity monitoring
- [ ] Data classification (PII detection) integration
- [ ] Compliance reporting (SOC2, HIPAA, GDPR)
- [ ] Brute-force login detection
- [ ] Row-level security recommendation engine
- [ ] Security score dashboard (1-100)
- [ ] Azure Defender for SQL integration

### 🔮 Azure Native Integration
- [ ] Azure SQL Elastic Pool monitoring
- [ ] Azure SQL serverless pause/resume automation
- [ ] Azure Monitor alert rule creation via API
- [ ] Azure Log Analytics workspace integration
- [ ] Azure Automation runbook integration
- [ ] Azure Advisor recommendations ingestion
- [ ] ARM template for infrastructure deployment
- [ ] Terraform modules for platform provisioning

### 🔮 Advanced Reporting
- [ ] Power BI embedded dashboard integration
- [ ] Scheduled email report delivery (daily/weekly/monthly)
- [ ] Custom report builder (drag-and-drop)
- [ ] SLA compliance reporting
- [ ] Capacity planning report (6-month forecast)
- [ ] Executive summary PDF generation
- [ ] Multi-database comparison reports

### 🔮 Operational Enhancements
- [ ] Multi-instance SQL Server monitoring (N servers)
- [ ] Read-replica lag monitoring
- [ ] Always-On Availability Group health
- [ ] Log shipping status monitoring
- [ ] Database mirroring status
- [ ] Change data capture (CDC) monitoring
- [ ] Linked server health checks

### 🔮 Platform Features
- [ ] Dark/light theme toggle
- [ ] Customizable dashboard widget layout
- [ ] Mobile-responsive PWA version
- [ ] Real-time WebSocket monitoring (no page refresh)
- [ ] Multi-language UI support (i18n)
- [ ] SAML/SSO authentication integration
- [ ] Active Directory / Azure AD authentication
- [ ] Two-factor authentication (2FA)
- [ ] API rate limiting and throttling
- [ ] Platform usage analytics

---

## Deliverables Checklist

| Deliverable | Status | Version | Notes |
|-------------|--------|---------|-------|
| Proposal Document | ✅ Complete | v1.0 | In `docs/` |
| Architecture Diagram | ✅ Complete | v1.0 | In `docs/` |
| Working AI DB Agent | ✅ Complete | v1.0 | `app/ai_agent/` |
| MCP Server Built & Integrated | ✅ Complete | v1.0 | `app/mcp_server/` |
| Performance Tuning | 🔄 In Progress | v3.0 | Week 5 |
| Security Module | ✅ Complete | v2.0 | Auth + RBAC + Audit |
| Backup/Restore Monitoring | 🔄 In Progress | v3.0 | Week 5 |
| Automation of Jobs/Tasks | ✅ Complete | v1.0 | Scheduler + AI Actions |
| Monitoring Setup | ✅ Complete | v1.0 | Full monitoring stack |
| Demo (Live/Recording) | 🔄 Pending | v3.0 | Week 6 |
| Documentation HLD | ✅ Complete | v2.0 | Architecture diagrams |
| Documentation LLD | ✅ Complete | v2.0 | Product Spec, User Guide |
| Runbook | 🔄 In Progress | v3.0 | Week 6 |
| NLP Integration | ✅ Complete | v2.0 | NLP + HITL workflow |
| Authentication/Authorization | ✅ Complete | v2.0 | JWT + RBAC |
| Excel Monthly Reports | ✅ Complete | v2.0 | Auto-rotating Excel |
| Charts & Graphs | ✅ Complete | v2.0 | Chart.js dashboard |
| Search & Filters | ✅ Complete | v2.0 | All list views |
| Teams/Email Notifications | ✅ Complete | v1.0 | Full notification stack |
| CSV Export | ✅ Complete | v2.0 | Incident CSV |
| Azure Connectivity | ✅ Complete | v2.0 | SDK + Key Vault |
| User Guide | ✅ Complete | v2.0 | 13-section guide |
| Product Specification | ✅ Complete | v2.0 | Full spec doc |

---

## Grading Criteria Alignment

| Category | Weight | Target Score | Features Addressing |
|----------|--------|-------------|---------------------|
| Problem Identification & Thinking | 15% | 5/5 | Product Spec problem statement, business impact analysis |
| Solution Design & Architecture | 15% | 5/5 | Architecture diagrams, component design, MCP integration |
| Technical Implementation | 20% | 5/5 | Full working platform, modular code, all features operational |
| AI Integration Quality | 15% | 5/5 | NLP+HITL, GPT-4o-mini, RAG-ready, context-aware responses |
| Performance and Tuning | 15% | 4/5 | Analysis reports, monitoring, index/stats recommendations |
| Security | 10% | 5/5 | JWT+RBAC, bcrypt, audit trail, Key Vault, suspicious activity |
| Documentation & Communication | 10% | 5/5 | User Guide, Product Spec, Roadmap, Architecture Docs |

**Target Total**: 5/5 across all categories

---

## Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| Web Framework | FastAPI | 0.136.1 |
| ASGI Server | Uvicorn | 0.47.0 |
| Template Engine | Jinja2 | Built-in |
| Frontend CSS | Bootstrap | 5.3.3 |
| Charts | Chart.js | 4.4.2 |
| AI Model | GPT-4o-mini (OpenRouter) | Latest |
| AI SDK | OpenAI Python SDK | 2.37.0 |
| Database Driver | pyodbc | 5.3.0 |
| ORM | SQLAlchemy | 2.0.49 |
| Data Processing | Pandas + NumPy | 3.0.3 / 2.4.6 |
| Excel Generation | openpyxl | 3.1.5 |
| Authentication | python-jose (JWT) | 3.5.0 |
| Password Hashing | passlib (bcrypt) | 1.7.4 |
| Azure Auth | azure-identity | 1.25.3 |
| Azure Key Vault | azure-keyvault-secrets | 4.11.0 |
| HTTP Client | httpx | 0.28.1 |
| Validation | Pydantic | 2.13.4 |
| Configuration | python-dotenv | 1.2.2 |

---

*Autonomous AI DBA Operations Platform v2.0.0 | Project Roadmap Document*
