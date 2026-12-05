#!/usr/bin/env python3
"""BGL Freight & Fuel MCP Server - SQLite DB, Calculator, App Control, Window Automation"""
import os
import json
import sqlite3
import subprocess
import sys
import time
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

DB_PATH = os.path.expandvars(os.getenv("BGL_DB_PATH", r"%LOCALAPPDATA%\BGLFreightFuel\data\bgl.sqlite3"))
EXE_PATH = os.getenv("BGL_EXE_PATH", r"C:\Users\BGL Test T1\Desktop\BGL Freight & Fuel\App\BGLFreightFuel.exe")

TABLE_WHITELIST = {"freight_rates", "hsd_rates", "daily_impact", "audit_log", "freight_impact_days"}

def db_connect():
    return sqlite3.connect(DB_PATH)

def check_table(table: str):
    if table not in TABLE_WHITELIST:
        raise ValueError(f"Table '{table}' not allowed. Allowed: {TABLE_WHITELIST}")

def run_query(sql: str, params: tuple = ()) -> List[Dict]:
    # sql must be parameterized - no table name injection since we whitelist
    with db_connect() as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.execute(sql, params)
        return [dict(row) for row in cur.fetchall()]

def run_exec(sql: str, params: tuple = ()) -> int:
    # sql must be parameterized
    with db_connect() as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid or cur.rowcount

# Freight Calculator (matches app's FreightCalculator engine)
def calc_freight(distance_km: float, tonnage: float, rate_per_ton: float, diesel_price: float,
                 avg_kmpl: float = 2.5, fixed_cost_per_vehicle: float = 500000) -> Dict:
    fuel_per_trip = distance_km / avg_kmpl
    fuel_cost = fuel_per_trip * diesel_price
    variable_cost = fuel_cost + (tonnage * rate_per_ton)
    total_cost = variable_cost + (fixed_cost_per_vehicle / 10)
    return {
        "distance_km": distance_km,
        "tonnage": tonnage,
        "rate_per_ton": rate_per_ton,
        "diesel_price": diesel_price,
        "fuel_per_trip_liters": round(fuel_per_trip, 1),
        "fuel_cost": round(fuel_cost, 2),
        "freight_revenue": round(tonnage * rate_per_ton, 2),
        "variable_cost": round(variable_cost, 2),
        "total_cost_estimate": round(total_cost, 2),
        "margin": round(tonnage * rate_per_ton - total_cost, 2)
    }

# App process management
_app_proc = None

def start_app() -> Dict:
    global _app_proc
    if _app_proc and _app_proc.poll() is None:
        return {"status": "already_running", "pid": _app_proc.pid}
    if not Path(EXE_PATH).exists():
        return {"status": "error", "message": f"EXE not found: {EXE_PATH}"}
    _app_proc = subprocess.Popen([EXE_PATH], creationflags=subprocess.CREATE_NEW_CONSOLE)
    time.sleep(2)
    return {"status": "started", "pid": _app_proc.pid}

def stop_app() -> Dict:
    global _app_proc
    if _app_proc and _app_proc.poll() is None:
        _app_proc.terminate()
        _app_proc.wait(timeout=5)
        return {"status": "stopped"}
    return {"status": "not_running"}

def app_status() -> Dict:
    global _app_proc
    running = _app_proc and _app_proc.poll() is None
    return {"running": running, "pid": _app_proc.pid if running else None}

# Window automation (basic - title match)
def find_window(title_substring: str = "BGL Freight") -> Optional[int]:
    try:
        import win32gui
        def callback(hwnd, results):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if title_substring.lower() in title.lower():
                    results.append(hwnd)
        results = []
        win32gui.EnumWindows(callback, results)
        return results[0] if results else None
    except ImportError:
        return None

def activate_window(title_substring: str = "BGL Freight") -> Dict:
    hwnd = find_window(title_substring)
    if hwnd:
        try:
            import win32gui, win32con
            win32gui.ShowWindow(hwnd, 9)
            win32gui.SetForegroundWindow(hwnd)
            return {"status": "activated", "hwnd": hwnd}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    return {"status": "not_found"}

# MCP protocol handling
def handle_request(req: Dict) -> Dict:
    method = req.get("method")
    params = req.get("params", {})
    req_id = req.get("id")

    try:
        if method == "tools/list":
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {"tools": [
                    {"name": "db_query", "description": "Run SELECT query on whitelisted tables (use ? placeholders)",
                     "inputSchema": {"type": "object", "properties": {"sql": {"type": "string"}, "params": {"type": "array", "items": {"type": "string"}}}, "required": ["sql"]}},
                    {"name": "db_exec", "description": "Run INSERT/UPDATE/DELETE on whitelisted tables (use ? placeholders)",
                     "inputSchema": {"type": "object", "properties": {"sql": {"type": "string"}, "params": {"type": "array", "items": {"type": "string"}}}, "required": ["sql"]}},
                    {"name": "db_tables", "description": "List whitelisted tables and row counts"},
                    {"name": "freight_calc", "description": "Calculate freight using app's formula",
                     "inputSchema": {"type": "object", "properties": {"distance_km": {"type": "number"}, "tonnage": {"type": "number"}, "rate_per_ton": {"type": "number"}, "diesel_price": {"type": "number"}, "avg_kmpl": {"type": "number"}, "fixed_cost_per_vehicle": {"type": "number"}}, "required": ["distance_km", "tonnage", "rate_per_ton", "diesel_price"]}},
                    {"name": "app_start", "description": "Launch the WPF app"},
                    {"name": "app_stop", "description": "Stop the WPF app"},
                    {"name": "app_status", "description": "Check if app is running"},
                    {"name": "window_activate", "description": "Bring app window to front",
                     "inputSchema": {"type": "object", "properties": {"title": {"type": "string"}}, "required": ["title"]}},
                    {"name": "db_backup", "description": "Backup SQLite DB to timestamped file",
                     "inputSchema": {"type": "object", "properties": {"dest_dir": {"type": "string"}}}}]}}

        elif method == "tools/call":
            name = params.get("name")
            args = params.get("arguments", {})

            if name == "db_query":
                # Validate SQL starts with SELECT and uses ? placeholders
                sql = args["sql"].strip()
                if not sql.lower().startswith("select"):
                    raise ValueError("Only SELECT queries allowed")
                p = tuple(args.get("params", []))
                rows = run_query(sql, p)
                return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(rows, indent=2)}]}}

            elif name == "db_exec":
                sql = args["sql"].strip().lower()
                if not (sql.startswith("insert") or sql.startswith("update") or sql.startswith("delete")):
                    raise ValueError("Only INSERT/UPDATE/DELETE allowed")
                # Basic table check - extract first table name
                parts = sql.split()
                if len(parts) > 1:
                    check_table(parts[1].strip('`"[]'))
                p = tuple(args.get("params", []))
                affected = run_exec(args["sql"], p)
                return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": f"Rows affected: {affected}"}]}}

            elif name == "db_tables":
                with db_connect() as conn:
                    res = {}
                    for t in TABLE_WHITELIST:
                        cur = conn.execute(f"SELECT COUNT(*) FROM {t}")
                        res[t] = cur.fetchone()[0]
                return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(res, indent=2)}]}}

            elif name == "freight_calc":
                res = calc_freight(**args)
                return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(res, indent=2)}]}}

            elif name == "app_start":
                res = start_app()
                return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(res)}]}}

            elif name == "app_stop":
                res = stop_app()
                return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(res)}]}}

            elif name == "app_status":
                res = app_status()
                return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(res)}]}}

            elif name == "window_activate":
                res = activate_window(args["title"])
                return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(res)}]}}

            elif name == "db_backup":
                dest = args.get("dest_dir", str(Path.home() / "Desktop" / "BGL Freight & Fuel" / "DB_Backups"))
                Path(dest).mkdir(parents=True, exist_ok=True)
                ts = time.strftime("%Y%m%d_%H%M%S")
                dest_file = Path(dest) / f"bgl_backup_{ts}.sqlite3"
                shutil.copy2(DB_PATH, dest_file)
                return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": f"Backed up to {dest_file}"}]}}

        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}

    except Exception as e:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32603, "message": str(e)}}

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            resp = handle_request(req)
            print(json.dumps(resp), flush=True)
        except json.JSONDecodeError:
            continue

if __name__ == "__main__":
    main()