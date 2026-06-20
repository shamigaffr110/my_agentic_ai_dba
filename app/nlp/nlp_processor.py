# =========================================================
# NLP Processor - Natural Language to SQL
# Autonomous AI DBA Operations Platform
# =========================================================

import os
import json
import uuid
from datetime import datetime
from typing import Optional

import httpx
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# =========================================================
# OPENAI CLIENT
# =========================================================

def _get_ai_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    http_client = httpx.Client(verify=False, timeout=60.0)
    return OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        http_client=http_client,
        default_headers={
            "HTTP-Referer": "http://localhost",
            "X-Title": "Autonomous AI DBA Operations Platform"
        }
    )


# =========================================================
# INTENT CLASSIFICATION
# =========================================================

INTENT_KEYWORDS = {
    "monitoring": ["monitor", "check", "status", "health", "cpu", "memory", "blocking", "deadlock", "session", "connection", "wait", "performance"],
    "reporting": ["report", "summary", "daily", "weekly", "export", "generate", "show", "list", "history", "trend"],
    "action": ["kill", "restart", "rebuild", "update", "fix", "resolve", "clear", "stop", "cancel", "terminate", "enable", "disable"],
    "backup": ["backup", "restore", "recovery", "snapshot", "archive"],
    "security": ["user", "permission", "role", "login", "audit", "access", "grant", "revoke", "password"],
    "performance": ["slow", "query", "index", "statistics", "fragmentation", "optimize", "tune", "execution plan"],
}

RISK_LEVELS = {
    "LOW": ["SELECT", "SHOW", "EXEC sp_who", "EXEC xp_", "sys.dm_"],
    "MEDIUM": ["UPDATE STATISTICS", "ALTER INDEX REORGANIZE", "DBCC"],
    "HIGH": ["ALTER INDEX REBUILD", "UPDATE", "DELETE", "INSERT", "TRUNCATE", "KILL"],
    "CRITICAL": ["DROP", "TRUNCATE TABLE", "DELETE FROM", "KILL ALL", "ALTER DATABASE", "RESTORE"],
}


def classify_intent(query: str) -> str:
    query_lower = query.lower()
    scores = {intent: 0 for intent in INTENT_KEYWORDS}
    for intent, keywords in INTENT_KEYWORDS.items():
        for kw in keywords:
            if kw in query_lower:
                scores[intent] += 1
    return max(scores, key=scores.get) if any(scores.values()) else "monitoring"


def assess_sql_risk(sql: str) -> str:
    sql_upper = sql.upper()
    for level in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
        for pattern in RISK_LEVELS[level]:
            if pattern in sql_upper:
                return level
    return "LOW"


# =========================================================
# NLP TO SQL CONVERSION
# =========================================================

NLP_SYSTEM_PROMPT = """You are an expert SQL Server DBA AI assistant integrated into an autonomous DBA operations platform.

Your job is to:
1. Understand the user's natural language database query
2. Generate the appropriate T-SQL query or DBA action
3. Explain what the SQL does and why
4. Identify the risk level: LOW, MEDIUM, HIGH, or CRITICAL
5. Recommend whether human approval is required

Risk Level Guidelines:
- LOW: Read-only queries (SELECT, system views, DMVs)
- MEDIUM: Statistics updates, index reorganize, DBCC checks
- HIGH: Index rebuild, UPDATE/DELETE data, KILL specific SPID
- CRITICAL: DROP objects, TRUNCATE, ALTER DATABASE, bulk data changes

Database Context:
- SQL Server / Azure SQL Database
- System views: sys.dm_exec_sessions, sys.dm_exec_requests, sys.dm_os_wait_stats
- SQL Agent jobs: msdb.dbo.sysjobs, msdb.dbo.sysjobhistory
- Blocking: sys.dm_exec_requests with blocking_session_id

ALWAYS respond with valid JSON in this exact format:
{
  "intent": "<monitoring|reporting|action|backup|security|performance>",
  "sql": "<the T-SQL query or stored procedure call>",
  "explanation": "<what this SQL does in plain English>",
  "risk_level": "<LOW|MEDIUM|HIGH|CRITICAL>",
  "requires_approval": <true|false>,
  "approval_message": "<human-readable message for the approval prompt if required>",
  "expected_output": "<description of what the output will look like>"
}

IMPORTANT RULES:
- requires_approval must be TRUE for any HIGH or CRITICAL risk operations
- For LOW risk read queries, requires_approval = false
- Always use parameterized-safe SQL (no string concatenation)
- Include WITH (NOLOCK) for read queries where appropriate
- For blocking sessions: show KILL SPID X in the SQL but mark as HIGH risk
"""


def process_nlp_query(user_query: str, database_context: Optional[str] = None) -> dict:
    client = _get_ai_client()

    context_note = f"\nDatabase: {database_context}" if database_context else ""
    prompt = f"User Query: {user_query}{context_note}"

    if client:
        try:
            response = client.chat.completions.create(
                model="openai/gpt-4o-mini",
                messages=[
                    {"role": "system", "content": NLP_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            result_text = response.choices[0].message.content
            result = json.loads(result_text)
        except Exception as e:
            result = _fallback_nlp_response(user_query, str(e))
    else:
        result = _fallback_nlp_response(user_query, "AI client not configured")

    # Validate and enrich result
    result["session_id"] = str(uuid.uuid4())
    result["user_query"] = user_query
    result["timestamp"] = str(datetime.now())
    result["status"] = "PENDING_APPROVAL" if result.get("requires_approval") else "READY"

    # Double-check risk assessment
    if "sql" in result:
        assessed_risk = assess_sql_risk(result["sql"])
        if assessed_risk in ["HIGH", "CRITICAL"] and not result.get("requires_approval"):
            result["requires_approval"] = True
            result["risk_level"] = assessed_risk
            result["approval_message"] = (
                f"Risk Level {assessed_risk}: This operation requires DBA approval before execution."
            )
            result["status"] = "PENDING_APPROVAL"

    return result


def _fallback_nlp_response(user_query: str, error: str) -> dict:
    query_lower = user_query.lower()

    if "blocking" in query_lower or "block" in query_lower:
        return {
            "intent": "monitoring",
            "sql": "SELECT r.session_id, r.blocking_session_id, r.wait_type, r.wait_time, r.status, t.text AS query_text FROM sys.dm_exec_requests r CROSS APPLY sys.dm_exec_sql_text(r.sql_handle) t WHERE r.blocking_session_id > 0",
            "explanation": "Shows all currently blocked sessions and what is blocking them.",
            "risk_level": "LOW",
            "requires_approval": False,
            "approval_message": "",
            "expected_output": "List of blocked sessions with blocking SPIDs and query text"
        }
    elif "cpu" in query_lower:
        return {
            "intent": "monitoring",
            "sql": "SELECT TOP 20 s.session_id, s.cpu_time, s.total_elapsed_time, s.reads, s.writes, t.text AS query_text FROM sys.dm_exec_sessions s CROSS APPLY sys.dm_exec_sql_text(s.sql_handle) t WHERE s.is_user_process = 1 ORDER BY s.cpu_time DESC",
            "explanation": "Shows top 20 sessions by CPU usage.",
            "risk_level": "LOW",
            "requires_approval": False,
            "approval_message": "",
            "expected_output": "Ranked list of sessions by CPU consumption"
        }
    elif "backup" in query_lower:
        return {
            "intent": "backup",
            "sql": "SELECT database_name, backup_type, backup_start_date, backup_finish_date, backup_size/1024/1024 AS size_mb, physical_device_name FROM msdb.dbo.backupset bs JOIN msdb.dbo.backupmediafamily bmf ON bs.media_set_id = bmf.media_set_id ORDER BY backup_finish_date DESC",
            "explanation": "Shows recent backup history for all databases.",
            "risk_level": "LOW",
            "requires_approval": False,
            "approval_message": "",
            "expected_output": "Backup history with dates and file sizes"
        }
    else:
        return {
            "intent": "monitoring",
            "sql": "SELECT DB_NAME() AS current_database, GETDATE() AS server_time, @@VERSION AS sql_version",
            "explanation": "Returns basic server information. AI model was unavailable for advanced query generation.",
            "risk_level": "LOW",
            "requires_approval": False,
            "approval_message": f"AI Error: {error}",
            "expected_output": "Server info"
        }
