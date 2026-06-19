# =========================================================
# Human-in-the-Loop (HITL) Manager
# Autonomous AI DBA Operations Platform
# =========================================================

import json
import os
from datetime import datetime
from typing import Optional

HITL_SESSIONS_FILE = "data/hitl_sessions.json"
_sessions: dict = {}  # in-memory store


# =========================================================
# PERSISTENCE
# =========================================================

def _load_sessions() -> dict:
    global _sessions
    if os.path.exists(HITL_SESSIONS_FILE):
        try:
            with open(HITL_SESSIONS_FILE, "r") as f:
                _sessions = json.load(f)
        except Exception:
            _sessions = {}
    return _sessions


def _save_sessions():
    os.makedirs("data", exist_ok=True)
    with open(HITL_SESSIONS_FILE, "w") as f:
        json.dump(_sessions, f, indent=2, default=str)


# =========================================================
# SESSION MANAGEMENT
# =========================================================

def store_session(session: dict) -> str:
    _load_sessions()
    session_id = session["session_id"]
    _sessions[session_id] = session
    _save_sessions()
    return session_id


def get_session(session_id: str) -> Optional[dict]:
    _load_sessions()
    return _sessions.get(session_id)


def update_session_status(session_id: str, status: str, approved_by: Optional[str] = None, result: Optional[dict] = None):
    _load_sessions()
    if session_id in _sessions:
        _sessions[session_id]["status"] = status
        _sessions[session_id]["updated_at"] = str(datetime.now())
        if approved_by:
            _sessions[session_id]["approved_by"] = approved_by
        if result:
            _sessions[session_id]["execution_result"] = result
        _save_sessions()


def get_pending_sessions() -> list:
    _load_sessions()
    return [s for s in _sessions.values() if s.get("status") == "PENDING_APPROVAL"]


def get_all_sessions(limit: int = 50) -> list:
    _load_sessions()
    sessions_list = list(_sessions.values())
    sessions_list.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return sessions_list[:limit]


def cancel_session(session_id: str, cancelled_by: str = "user"):
    update_session_status(session_id, "CANCELLED")
    _load_sessions()
    if session_id in _sessions:
        _sessions[session_id]["cancelled_by"] = cancelled_by
        _save_sessions()


# =========================================================
# HITL APPROVAL WORKFLOW
# =========================================================

def approve_session(session_id: str, approved_by: str) -> Optional[dict]:
    session = get_session(session_id)
    if not session:
        return None
    if session.get("status") not in ["PENDING_APPROVAL", "READY"]:
        return session
    update_session_status(session_id, "APPROVED", approved_by=approved_by)
    return get_session(session_id)


def reject_session(session_id: str, rejected_by: str, reason: str = "Rejected by DBA") -> Optional[dict]:
    _load_sessions()
    if session_id in _sessions:
        _sessions[session_id]["status"] = "REJECTED"
        _sessions[session_id]["rejected_by"] = rejected_by
        _sessions[session_id]["rejection_reason"] = reason
        _sessions[session_id]["updated_at"] = str(datetime.now())
        _save_sessions()
    return get_session(session_id)


def mark_executed(session_id: str, result: dict):
    update_session_status(session_id, "EXECUTED", result=result)


# =========================================================
# SAFE SQL EXECUTION SIMULATION
# =========================================================

def execute_approved_sql(session: dict) -> dict:
    """
    Execute the SQL from an approved HITL session.
    Attempts real DB connection; falls back to simulation.
    """
    sql = session.get("sql", "")
    session_id = session.get("session_id", "")

    try:
        from app.database.connection import get_sql_connection
        conn = get_sql_connection()
        cursor = conn.cursor()

        # Safety: only execute if session is APPROVED
        if session.get("status") != "APPROVED":
            return {
                "success": False,
                "error": "Session not in APPROVED state",
                "rows": [],
                "columns": [],
            }

        cursor.execute(sql)

        if cursor.description:
            columns = [desc[0] for desc in cursor.description]
            rows = [list(row) for row in cursor.fetchall()]
            result = {
                "success": True,
                "columns": columns,
                "rows": rows,
                "row_count": len(rows),
                "executed_at": str(datetime.now()),
                "session_id": session_id,
            }
        else:
            conn.commit()
            result = {
                "success": True,
                "columns": [],
                "rows": [],
                "row_count": cursor.rowcount,
                "executed_at": str(datetime.now()),
                "session_id": session_id,
                "message": "Statement executed successfully",
            }

        cursor.close()
        conn.close()
        return result

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "rows": [],
            "columns": [],
            "executed_at": str(datetime.now()),
            "session_id": session_id,
            "note": "Database connection unavailable - execution simulated",
            "simulated": True,
        }
