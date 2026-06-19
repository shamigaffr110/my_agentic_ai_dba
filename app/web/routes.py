# =========================================================
# Web Routes - v2.0.0
# Autonomous AI DBA Operations Platform
# =========================================================

import os
import json
from datetime import datetime
from typing import Optional

from fastapi import (
    APIRouter, Request, Form, Cookie, HTTPException, Query
)
from fastapi.templating import Jinja2Templates
from fastapi.responses import (
    RedirectResponse, JSONResponse, FileResponse
)

from app.dashboard.dashboard_data import get_dashboard_metrics
from app.monitoring.monitoring_dashboard import get_monitoring_dashboard_data
from app.analytics.analytics_manager import get_analytics_status
from app.analytics.daily_summary import get_daily_summary
from app.repository.incident_repository import load_incidents
from app.repository.incident_search import get_incident_by_index
from app.repository.action_dashboard import get_action_dashboard_data
from app.governance.approval_search import get_all_approvals
from app.governance.approval_actions import approve_request, reject_request
from app.audit.audit_dashboard import get_audit_dashboard_data
from app.reporting.report_dashboard import get_report_dashboard_data
from app.auth.auth_manager import (
    authenticate_user, create_access_token, decode_token,
    get_current_user_from_cookie, check_permission, get_all_users,
    create_user, update_user_role, disable_user
)
from app.nlp.nlp_processor import process_nlp_query, classify_intent
from app.nlp.hitl_manager import (
    store_session, get_session, approve_session, reject_session,
    mark_executed, execute_approved_sql, get_all_sessions, get_pending_sessions
)
from app.reporting.excel_reporter import (
    list_excel_reports, generate_monthly_report, get_monthly_excel_path
)

# =========================================================
# ROUTER & TEMPLATES
# =========================================================

router = APIRouter()
templates = Jinja2Templates(directory="templates")


# =========================================================
# HELPERS
# =========================================================

def _get_user(request: Request) -> Optional[dict]:
    token = request.cookies.get("access_token")
    if not token:
        return None
    return get_current_user_from_cookie(token)


def _user_context(request: Request) -> dict:
    user = _get_user(request)
    perms = {}
    if user:
        from app.auth.auth_manager import ROLE_PERMISSIONS
        perms = ROLE_PERMISSIONS.get(user.get("role", "viewer"), {})
    return {"current_user": user, "permissions": perms}


# =========================================================
# HEALTH CHECK
# =========================================================

@router.get("/api/health")
def health():
    return {"status": "ok", "platform": "Autonomous AI DBA Operations Platform", "version": "2.0.0"}


# =========================================================
# HOME
# =========================================================

@router.get("/")
def home(request: Request):
    return RedirectResponse(url="/dashboard", status_code=302)


# =========================================================
# AUTH - LOGIN
# =========================================================

@router.get("/auth/login")
def login_page(request: Request, error: Optional[str] = None, next: Optional[str] = None):
    token = request.cookies.get("access_token")
    if token:
        td = decode_token(token)
        if td:
            return RedirectResponse(url="/dashboard", status_code=302)
    return templates.TemplateResponse(
        request=request, name="login.html",
        context={"error": error, "next": next}
    )


@router.post("/auth/login")
async def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    next_url: str = Form(default="/dashboard")
):
    user = authenticate_user(username, password)
    if not user:
        return templates.TemplateResponse(
            request=request, name="login.html",
            context={"error": "Invalid username or password"}
        )
    token = create_access_token({"sub": user["username"], "role": user["role"]})
    response = RedirectResponse(url=next_url, status_code=303)
    response.set_cookie(
        key="access_token", value=token,
        httponly=True, samesite="lax", max_age=28800
    )
    return response


@router.get("/auth/logout")
def logout():
    response = RedirectResponse(url="/auth/login", status_code=302)
    response.delete_cookie("access_token")
    return response


# =========================================================
# DASHBOARD
# =========================================================

@router.get("/dashboard")
def dashboard(request: Request):
    metrics = get_dashboard_metrics()
    ctx = _user_context(request)
    ctx["metrics"] = metrics
    return templates.TemplateResponse(request=request, name="dashboard.html", context=ctx)


# =========================================================
# LIVE METRICS API (for Chart.js)
# =========================================================

@router.get("/api/metrics/live")
def live_metrics(request: Request):
    try:
        metrics = get_dashboard_metrics()
        incidents = load_incidents()
        # Build last-7-days chart data
        from collections import defaultdict
        daily = defaultdict(lambda: {"healthy": 0, "attention": 0})
        for inc in incidents[-200:]:
            ts = inc.get("timestamp", "")
            date_key = ts[:10] if len(ts) >= 10 else ""
            if date_key:
                if inc.get("status", "") == "HEALTHY":
                    daily[date_key]["healthy"] += 1
                else:
                    daily[date_key]["attention"] += 1
        sorted_days = sorted(daily.keys())[-7:]
        chart_labels = sorted_days
        healthy_data = [daily[d]["healthy"] for d in sorted_days]
        attention_data = [daily[d]["attention"] for d in sorted_days]
        return {
            "metrics": metrics,
            "chart": {
                "labels": chart_labels,
                "healthy": healthy_data,
                "attention": attention_data,
            }
        }
    except Exception as e:
        return {"error": str(e), "metrics": {}, "chart": {}}


# =========================================================
# MONITORING
# =========================================================

@router.get("/monitoring")
def monitoring(request: Request):
    monitoring_data = get_monitoring_dashboard_data()
    ctx = _user_context(request)
    ctx["monitoring"] = monitoring_data
    return templates.TemplateResponse(request=request, name="monitoring.html", context=ctx)


@router.post("/api/monitoring/run")
async def run_monitoring(request: Request):
    user = _get_user(request)
    if not user or not check_permission(user, "can_run_monitoring"):
        raise HTTPException(status_code=403, detail="Permission denied")
    try:
        from app.monitoring.sql_monitor import run_sql_monitor
        result = run_sql_monitor()
        return {"success": True, "result": str(result)}
    except Exception as e:
        return {"success": False, "error": str(e)}


# =========================================================
# ANALYTICS
# =========================================================

@router.get("/analytics")
def analytics(request: Request):
    analytics_data = get_analytics_status()
    daily_summary = get_daily_summary()
    ctx = _user_context(request)
    ctx["analytics"] = analytics_data
    ctx["summary"] = daily_summary
    return templates.TemplateResponse(request=request, name="analytics.html", context=ctx)


# =========================================================
# INCIDENTS
# =========================================================

@router.get("/incidents")
def incidents(
    request: Request,
    search: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None),
    risk_filter: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1)
):
    all_incidents = load_incidents()

    # Apply filters
    filtered = all_incidents
    if search:
        s = search.lower()
        filtered = [i for i in filtered if s in json.dumps(i).lower()]
    if status_filter and status_filter != "all":
        filtered = [i for i in filtered if i.get("status", "").upper() == status_filter.upper()]
    if risk_filter and risk_filter != "all":
        filtered = [i for i in filtered if i.get("risk_level", "").upper() == risk_filter.upper()]

    # Pagination
    per_page = 25
    total = len(filtered)
    start = (page - 1) * per_page
    paginated = filtered[start: start + per_page]
    total_pages = max(1, (total + per_page - 1) // per_page)

    ctx = _user_context(request)
    ctx.update({
        "incidents": paginated,
        "total": total,
        "page": page,
        "total_pages": total_pages,
        "search": search or "",
        "status_filter": status_filter or "all",
        "risk_filter": risk_filter or "all",
    })
    return templates.TemplateResponse(request=request, name="incidents.html", context=ctx)


@router.get("/incidents/{incident_index}")
def incident_details(request: Request, incident_index: int):
    incident = get_incident_by_index(incident_index)
    ctx = _user_context(request)
    ctx["incident"] = incident
    return templates.TemplateResponse(request=request, name="incident_details.html", context=ctx)


# =========================================================
# GOVERNANCE APPROVALS
# =========================================================

@router.get("/approvals")
def approvals(
    request: Request,
    status_filter: Optional[str] = Query(default="all"),
    search: Optional[str] = Query(default=None)
):
    approvals_data = get_all_approvals()

    if status_filter and status_filter != "all":
        approvals_data = [a for a in approvals_data if a.get("status", "").upper() == status_filter.upper()]
    if search:
        s = search.lower()
        approvals_data = [a for a in approvals_data if s in json.dumps(a).lower()]

    ctx = _user_context(request)
    ctx.update({
        "approvals": approvals_data,
        "status_filter": status_filter,
        "search": search or "",
    })
    return templates.TemplateResponse(request=request, name="approvals.html", context=ctx)


@router.get("/approve/{request_id}")
def approve(request: Request, request_id: str):
    user = _get_user(request)
    if not user or not check_permission(user, "can_approve"):
        raise HTTPException(status_code=403, detail="Permission denied")
    approve_request(request_id)
    return RedirectResponse(url="/approvals", status_code=303)


@router.get("/reject/{request_id}")
def reject(request: Request, request_id: str):
    user = _get_user(request)
    if not user or not check_permission(user, "can_approve"):
        raise HTTPException(status_code=403, detail="Permission denied")
    reject_request(request_id)
    return RedirectResponse(url="/approvals", status_code=303)


# =========================================================
# NLP AI ASSISTANT
# =========================================================

@router.get("/nlp")
def nlp_assistant(request: Request):
    pending = get_pending_sessions()
    recent = get_all_sessions(20)
    ctx = _user_context(request)
    ctx.update({"pending_sessions": pending, "recent_sessions": recent})
    return templates.TemplateResponse(request=request, name="nlp_assistant.html", context=ctx)


@router.post("/api/nlp/query")
async def nlp_query(request: Request):
    user = _get_user(request)
    if not user or not check_permission(user, "can_nlp_query"):
        raise HTTPException(status_code=403, detail="Permission denied")
    try:
        body = await request.json()
        user_query = body.get("query", "").strip()
        if not user_query:
            raise HTTPException(status_code=400, detail="Query cannot be empty")

        result = process_nlp_query(user_query)
        result["requested_by"] = user["username"]
        session_id = store_session(result)

        # Log to Excel
        try:
            from app.reporting.excel_reporter import append_nlp_action
            append_nlp_action({
                "timestamp": result["timestamp"],
                "user": user["username"],
                "user_query": user_query,
                "sql": result.get("sql", ""),
                "risk_level": result.get("risk_level", "LOW"),
                "status": result.get("status", ""),
                "approved_by": "",
                "result_summary": "",
            })
        except Exception:
            pass

        return JSONResponse(content=result)
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@router.post("/api/nlp/approve/{session_id}")
async def nlp_approve(request: Request, session_id: str):
    user = _get_user(request)
    if not user or not check_permission(user, "can_approve"):
        raise HTTPException(status_code=403, detail="Permission denied: DBA or Admin role required")
    session = approve_session(session_id, approved_by=user["username"])
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return JSONResponse(content={"success": True, "session": session})


@router.post("/api/nlp/execute/{session_id}")
async def nlp_execute(request: Request, session_id: str):
    user = _get_user(request)
    if not user or not check_permission(user, "can_execute"):
        raise HTTPException(status_code=403, detail="Permission denied")
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.get("status") not in ["APPROVED", "READY"]:
        raise HTTPException(status_code=400, detail=f"Session status is {session.get('status')} - must be APPROVED")

    result = execute_approved_sql(session)
    mark_executed(session_id, result)

    # Update Excel log
    try:
        from app.reporting.excel_reporter import append_nlp_action
        append_nlp_action({
            "timestamp": str(datetime.now()),
            "user": user["username"],
            "user_query": session.get("user_query", ""),
            "sql": session.get("sql", ""),
            "risk_level": session.get("risk_level", "LOW"),
            "status": "EXECUTED",
            "approved_by": session.get("approved_by", user["username"]),
            "result_summary": f"Rows: {result.get('row_count', 0)}, Success: {result.get('success', False)}",
        })
    except Exception:
        pass

    return JSONResponse(content={"success": True, "result": result})


@router.post("/api/nlp/reject/{session_id}")
async def nlp_reject(request: Request, session_id: str):
    user = _get_user(request)
    if not user or not check_permission(user, "can_approve"):
        raise HTTPException(status_code=403, detail="Permission denied")
    try:
        body = await request.json()
        reason = body.get("reason", "Rejected by DBA")
    except Exception:
        reason = "Rejected by DBA"
    session = reject_session(session_id, rejected_by=user["username"], reason=reason)
    return JSONResponse(content={"success": True, "session": session})


@router.get("/api/nlp/session/{session_id}")
def get_nlp_session(request: Request, session_id: str):
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return JSONResponse(content=session)


# =========================================================
# ACTIONS
# =========================================================

@router.get("/actions")
def actions(request: Request):
    actions_data = get_action_dashboard_data()
    ctx = _user_context(request)
    ctx["actions"] = actions_data
    return templates.TemplateResponse(request=request, name="actions.html", context=ctx)


# =========================================================
# AUDIT
# =========================================================

@router.get("/audit")
def audit(request: Request, search: Optional[str] = Query(default=None)):
    audit_data = get_audit_dashboard_data()
    ctx = _user_context(request)
    ctx["audit"] = audit_data
    ctx["search"] = search or ""
    return templates.TemplateResponse(request=request, name="audits.html", context=ctx)


# =========================================================
# REPORTS
# =========================================================

@router.get("/reports")
def reports(request: Request):
    reports_data = get_report_dashboard_data()
    excel_files = list_excel_reports()
    ctx = _user_context(request)
    ctx["reports"] = reports_data
    ctx["excel_files"] = excel_files
    return templates.TemplateResponse(request=request, name="reports.html", context=ctx)


@router.post("/api/reports/excel/generate")
async def generate_excel(request: Request):
    user = _get_user(request)
    if not user or not check_permission(user, "can_export"):
        raise HTTPException(status_code=403, detail="Permission denied")
    try:
        path = generate_monthly_report()
        filename = os.path.basename(path)
        return JSONResponse(content={"success": True, "filename": filename})
    except Exception as e:
        return JSONResponse(content={"success": False, "error": str(e)})


@router.get("/api/reports/excel/download/{filename}")
def download_excel(request: Request, filename: str):
    user = _get_user(request)
    if not user or not check_permission(user, "can_export"):
        raise HTTPException(status_code=403, detail="Permission denied")
    # Sanitize filename
    safe_name = os.path.basename(filename)
    if not safe_name.endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="Invalid filename")
    path = os.path.join("reports/excel", safe_name)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(
        path=path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=safe_name
    )


@router.get("/api/reports/excel/list")
def excel_list(request: Request):
    return JSONResponse(content=list_excel_reports())


# =========================================================
# USER MANAGEMENT (ADMIN ONLY)
# =========================================================

@router.get("/users")
def users_page(request: Request):
    user = _get_user(request)
    if not user or not check_permission(user, "can_manage_users"):
        raise HTTPException(status_code=403, detail="Admin access required")
    all_users = get_all_users()
    safe_users = [{k: v for k, v in u.items() if k != "hashed_password"} for u in all_users]
    ctx = _user_context(request)
    ctx["users"] = safe_users
    return templates.TemplateResponse(request=request, name="users.html", context=ctx)


@router.post("/api/users/create")
async def create_user_api(request: Request):
    user = _get_user(request)
    if not user or not check_permission(user, "can_manage_users"):
        raise HTTPException(status_code=403, detail="Admin access required")
    body = await request.json()
    new_user = create_user(
        username=body.get("username"),
        password=body.get("password"),
        email=body.get("email", ""),
        full_name=body.get("full_name", ""),
        role=body.get("role", "viewer"),
    )
    return JSONResponse(content={"success": True, "user": new_user})


@router.post("/api/users/{username}/role")
async def update_role_api(request: Request, username: str):
    user = _get_user(request)
    if not user or not check_permission(user, "can_manage_users"):
        raise HTTPException(status_code=403, detail="Admin access required")
    body = await request.json()
    new_role = body.get("role")
    if new_role not in ["admin", "dba", "viewer"]:
        raise HTTPException(status_code=400, detail="Invalid role")
    success = update_user_role(username, new_role)
    return JSONResponse(content={"success": success})


@router.post("/api/users/{username}/disable")
async def disable_user_api(request: Request, username: str):
    user = _get_user(request)
    if not user or not check_permission(user, "can_manage_users"):
        raise HTTPException(status_code=403, detail="Admin access required")
    if username == user["username"]:
        raise HTTPException(status_code=400, detail="Cannot disable yourself")
    success = disable_user(username)
    return JSONResponse(content={"success": success})


# =========================================================
# CSV EXPORT
# =========================================================

@router.get("/api/reports/incidents/csv")
def export_incidents_csv(request: Request):
    user = _get_user(request)
    if not user or not check_permission(user, "can_export"):
        raise HTTPException(status_code=403, detail="Permission denied")
    import csv, io
    incidents = load_incidents()
    output = io.StringIO()
    if incidents:
        writer = csv.DictWriter(output, fieldnames=incidents[0].keys())
        writer.writeheader()
        for row in incidents:
            flat = {k: str(v) for k, v in row.items()}
            writer.writerow(flat)
    content = output.getvalue()
    from fastapi.responses import Response
    return Response(
        content=content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=incidents.csv"}
    )
