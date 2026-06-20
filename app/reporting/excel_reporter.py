# =========================================================
# Monthly Excel Reporter
# Autonomous AI DBA Operations Platform
# =========================================================

import os
from datetime import datetime
from typing import Optional

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

EXCEL_FOLDER = "reports/excel"

# =========================================================
# STYLE DEFINITIONS
# =========================================================

HEADER_FILL = PatternFill(start_color="0D1B2A", end_color="0D1B2A", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
SUBHEADER_FILL = PatternFill(start_color="1B3A5C", end_color="1B3A5C", fill_type="solid")
SUBHEADER_FONT = Font(color="FFFFFF", bold=True, size=10)
HEALTHY_FILL = PatternFill(start_color="D4EDDA", end_color="D4EDDA", fill_type="solid")
ATTENTION_FILL = PatternFill(start_color="F8D7DA", end_color="F8D7DA", fill_type="solid")
WARNING_FILL = PatternFill(start_color="FFF3CD", end_color="FFF3CD", fill_type="solid")
THIN_BORDER = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)
CENTER_ALIGN = Alignment(horizontal="center", vertical="center")
LEFT_ALIGN = Alignment(horizontal="left", vertical="center", wrap_text=True)


def _apply_header(ws, row: int, cols: list):
    for col_idx, value in enumerate(cols, start=1):
        cell = ws.cell(row=row, column=col_idx, value=value)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = CENTER_ALIGN
        cell.border = THIN_BORDER


def _apply_data_row(ws, row: int, values: list, fill=None):
    for col_idx, value in enumerate(values, start=1):
        cell = ws.cell(row=row, column=col_idx, value=value)
        cell.border = THIN_BORDER
        cell.alignment = LEFT_ALIGN
        if fill:
            cell.fill = fill


def _auto_width(ws, min_width=12, max_width=50):
    for col in ws.columns:
        max_length = min_width
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                cell_len = len(str(cell.value)) if cell.value else 0
                if cell_len > max_length:
                    max_length = min(cell_len, max_width)
            except Exception:
                pass
        ws.column_dimensions[col_letter].width = max_length + 2


# =========================================================
# FILE MANAGEMENT
# =========================================================

def get_monthly_excel_path(year: Optional[int] = None, month: Optional[int] = None) -> str:
    os.makedirs(EXCEL_FOLDER, exist_ok=True)
    now = datetime.now()
    y = year or now.year
    m = month or now.month
    return os.path.join(EXCEL_FOLDER, f"DBA_Report_{y}_{m:02d}.xlsx")


def list_excel_reports() -> list:
    os.makedirs(EXCEL_FOLDER, exist_ok=True)
    files = []
    for f in sorted(os.listdir(EXCEL_FOLDER), reverse=True):
        if f.endswith(".xlsx"):
            path = os.path.join(EXCEL_FOLDER, f)
            stat = os.stat(path)
            files.append({
                "filename": f,
                "path": path,
                "size_kb": round(stat.st_size / 1024, 1),
                "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
            })
    return files


# =========================================================
# WORKBOOK SETUP
# =========================================================

def _get_or_create_workbook(path: str, year: int, month: int) -> openpyxl.Workbook:
    if os.path.exists(path):
        return openpyxl.load_workbook(path)

    wb = openpyxl.Workbook()
    ws_summary = wb.active
    ws_summary.title = "Summary"

    # Title row
    month_name = datetime(year, month, 1).strftime("%B %Y")
    ws_summary.merge_cells("A1:H1")
    title_cell = ws_summary["A1"]
    title_cell.value = f"AI DBA Operations Platform - Monthly Report | {month_name}"
    title_cell.font = Font(bold=True, size=14, color="FFFFFF")
    title_cell.fill = HEADER_FILL
    title_cell.alignment = CENTER_ALIGN
    ws_summary.row_dimensions[1].height = 30

    # Summary headers
    _apply_header(ws_summary, 2, [
        "Date", "Total Incidents", "Healthy", "Attention Required",
        "Actions Taken", "Approvals", "Reports Generated", "Platform Health"
    ])

    # Daily Incidents sheet
    wb.create_sheet("Daily Incidents")
    ws_incidents = wb["Daily Incidents"]
    ws_incidents.merge_cells("A1:I1")
    t = ws_incidents["A1"]
    t.value = f"Daily Incident Log | {month_name}"
    t.font = Font(bold=True, size=14, color="FFFFFF")
    t.fill = HEADER_FILL
    t.alignment = CENTER_ALIGN
    ws_incidents.row_dimensions[1].height = 30
    _apply_header(ws_incidents, 2, [
        "Timestamp", "Incident Type", "Status", "Risk Level",
        "Database", "Details", "AI Recommendation", "Action Taken", "Resolved"
    ])

    # Performance Sheet
    wb.create_sheet("Performance Metrics")
    ws_perf = wb["Performance Metrics"]
    ws_perf.merge_cells("A1:G1")
    t2 = ws_perf["A1"]
    t2.value = f"Performance Metrics | {month_name}"
    t2.font = Font(bold=True, size=14, color="FFFFFF")
    t2.fill = HEADER_FILL
    t2.alignment = CENTER_ALIGN
    ws_perf.row_dimensions[1].height = 30
    _apply_header(ws_perf, 2, [
        "Timestamp", "CPU Usage %", "Blocking Sessions",
        "Long Running Queries", "DB Size GB", "Wait Type", "Wait Time (ms)"
    ])

    # NLP Actions Sheet
    wb.create_sheet("NLP Actions")
    ws_nlp = wb["NLP Actions"]
    ws_nlp.merge_cells("A1:H1")
    t3 = ws_nlp["A1"]
    t3.value = f"NLP Agent Actions | {month_name}"
    t3.font = Font(bold=True, size=14, color="FFFFFF")
    t3.fill = HEADER_FILL
    t3.alignment = CENTER_ALIGN
    ws_nlp.row_dimensions[1].height = 30
    _apply_header(ws_nlp, 2, [
        "Timestamp", "User", "NL Query", "Generated SQL",
        "Risk Level", "Approval Status", "Approved By", "Result"
    ])

    return wb


# =========================================================
# DATA APPENDERS
# =========================================================

def append_daily_summary(summary: dict):
    now = datetime.now()
    path = get_monthly_excel_path(now.year, now.month)
    wb = _get_or_create_workbook(path, now.year, now.month)
    ws = wb["Summary"]

    next_row = ws.max_row + 1
    status = summary.get("platform_health", "UNKNOWN")
    fill = HEALTHY_FILL if status == "STABLE" else ATTENTION_FILL

    _apply_data_row(ws, next_row, [
        summary.get("date", str(now.date())),
        summary.get("total_incidents", 0),
        summary.get("healthy_incidents", 0),
        summary.get("attention_required", 0),
        summary.get("total_actions", 0),
        summary.get("total_approvals", 0),
        summary.get("total_reports", 0),
        status,
    ], fill=fill)

    _auto_width(ws)
    wb.save(path)


def append_incident(incident: dict):
    now = datetime.now()
    path = get_monthly_excel_path(now.year, now.month)
    wb = _get_or_create_workbook(path, now.year, now.month)
    ws = wb["Daily Incidents"]

    status = incident.get("status", "UNKNOWN")
    fill = ATTENTION_FILL if status != "HEALTHY" else HEALTHY_FILL

    next_row = ws.max_row + 1
    _apply_data_row(ws, next_row, [
        incident.get("timestamp", str(now)),
        incident.get("type", "monitoring"),
        status,
        incident.get("risk_level", "LOW"),
        incident.get("database", "N/A"),
        str(incident.get("details", ""))[:500],
        str(incident.get("ai_recommendation", ""))[:500],
        incident.get("action_taken", ""),
        incident.get("resolved", "No"),
    ], fill=fill)

    _auto_width(ws)
    wb.save(path)


def append_performance_metric(metric: dict):
    now = datetime.now()
    path = get_monthly_excel_path(now.year, now.month)
    wb = _get_or_create_workbook(path, now.year, now.month)
    ws = wb["Performance Metrics"]

    next_row = ws.max_row + 1
    _apply_data_row(ws, next_row, [
        metric.get("timestamp", str(now)),
        metric.get("cpu_usage", 0),
        metric.get("blocking_sessions", 0),
        metric.get("long_running_queries", 0),
        metric.get("db_size_gb", 0),
        metric.get("wait_type", ""),
        metric.get("wait_time_ms", 0),
    ])

    _auto_width(ws)
    wb.save(path)


def append_nlp_action(action: dict):
    now = datetime.now()
    path = get_monthly_excel_path(now.year, now.month)
    wb = _get_or_create_workbook(path, now.year, now.month)
    ws = wb["NLP Actions"]

    next_row = ws.max_row + 1
    risk = action.get("risk_level", "LOW")
    fill = ATTENTION_FILL if risk in ["HIGH", "CRITICAL"] else (WARNING_FILL if risk == "MEDIUM" else None)

    _apply_data_row(ws, next_row, [
        action.get("timestamp", str(now)),
        action.get("user", "unknown"),
        str(action.get("user_query", ""))[:300],
        str(action.get("sql", ""))[:300],
        risk,
        action.get("status", ""),
        action.get("approved_by", ""),
        str(action.get("result_summary", ""))[:200],
    ], fill=fill)

    _auto_width(ws)
    wb.save(path)


# =========================================================
# GENERATE COMPLETE MONTHLY REPORT
# =========================================================

def generate_monthly_report(year: Optional[int] = None, month: Optional[int] = None) -> str:
    """Force-generate or refresh the monthly Excel report with current data."""
    from app.repository.incident_repository import load_incidents
    from app.dashboard.dashboard_data import get_dashboard_metrics

    now = datetime.now()
    y = year or now.year
    m = month or now.month
    path = get_monthly_excel_path(y, m)

    # Remove existing to regenerate fresh
    if os.path.exists(path):
        os.remove(path)

    wb = _get_or_create_workbook(path, y, m)

    # Populate from incident repository
    try:
        incidents = load_incidents()
        ws_inc = wb["Daily Incidents"]
        month_str = f"{y}-{m:02d}"
        row = ws_inc.max_row + 1
        for inc in incidents:
            ts = inc.get("timestamp", "")
            if month_str in ts:
                status = inc.get("status", "UNKNOWN")
                fill = ATTENTION_FILL if status != "HEALTHY" else HEALTHY_FILL
                _apply_data_row(ws_inc, row, [
                    ts,
                    inc.get("type", "monitoring"),
                    status,
                    inc.get("risk_level", "LOW"),
                    inc.get("database", "N/A"),
                    str(inc.get("details", ""))[:500],
                    str(inc.get("analysis", ""))[:500],
                    "", "No"
                ], fill=fill)
                row += 1
        _auto_width(ws_inc)
    except Exception:
        pass

    # Add summary from metrics
    try:
        metrics = get_dashboard_metrics()
        ws_sum = wb["Summary"]
        next_row = ws_sum.max_row + 1
        _apply_data_row(ws_sum, next_row, [
            str(now.date()),
            metrics.get("total_incidents", 0),
            metrics.get("healthy_incidents", 0),
            metrics.get("attention_required", 0),
            metrics.get("total_actions", 0),
            metrics.get("total_requests", 0),
            metrics.get("total_reports", 0),
            metrics.get("platform_health", "UNKNOWN"),
        ])
        _auto_width(ws_sum)
    except Exception:
        pass

    wb.save(path)
    return path
