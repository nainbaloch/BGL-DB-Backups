"""
BGL Freight & Fuel Management - Single File Desktop App v1.2
Install: py -m pip install PySide6 openpyxl pywin32 requests beautifulsoup4 reportlab
Run:     py bgl_app.py
"""
from __future__ import annotations
import json, os, re, shutil, sqlite3, sys, tempfile, time, traceback, math
from dataclasses import replace
from decimal import Decimal, ROUND_HALF_UP
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path

try:
    from PySide6.QtCore import Qt, QDate, Signal, QTimer, QThread
    from PySide6.QtGui import QIcon, QFontDatabase, QPixmap, QPainter, QPen, QColor, QPolygonF, QDesktopServices
    from PySide6.QtCore import QTimer, QUrl, QPointF, QRectF
    from PySide6.QtWidgets import QTextBrowser
    from PySide6.QtWidgets import (
        QApplication, QComboBox, QDateEdit, QDialog, QDoubleSpinBox, QFileDialog, QFormLayout,
        QFrame, QGridLayout, QGroupBox, QHBoxLayout, QHeaderView, QLabel,
        QLineEdit, QMainWindow, QMessageBox, QPushButton, QSizePolicy,
        QSpacerItem, QSpinBox, QStackedWidget, QTableWidget, QTableWidgetItem,
        QTextEdit, QVBoxLayout, QWidget, QButtonGroup,
    )
except ImportError:
    sys.stderr.write("\nERROR: PySide6 not installed.\n"
        "Run: py -m pip install PySide6 openpyxl pywin32 requests beautifulsoup4 reportlab\n\n")
    raise

try: import openpyxl
except ImportError: openpyxl = None

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    requests = None
    BeautifulSoup = None


APP_NAME = "BGL Freight & Fuel Management"
APP_VERSION = "1.3.3"
if getattr(sys, "frozen", False):
    ROOT_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
else:
    ROOT_DIR = Path(__file__).resolve().parent
RES_DIR = ROOT_DIR / "resources"
if not RES_DIR.exists() and (Path(sys.executable).parent / "resources").exists():
    RES_DIR = Path(sys.executable).parent / "resources"


DATA_DIR = Path(os.environ.get("BGL_DATA_DIR", str(Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "BGL_Freight_Fuel")))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "bgl.sqlite3"
DEFAULT_REPORTS_DIR = DATA_DIR / "Reports"
DEFAULT_REPORTS_DIR.mkdir(exist_ok=True)
BACKUPS_DIR = DATA_DIR / "backups"
BACKUPS_DIR.mkdir(exist_ok=True)

REQUIRED_SHEETS = ["Freight", "HSD Fuel", "Freight Recommendation",
                    "Daily Impact", "Corporate Summary"]
REMOVED_SHEETS = ["Power BI Data", "Power BI Dashboard",
                   "Automation Settings", "AI Audit"]
PSO_URL = "https://psopk.com/fuel-prices/pol/archives"
PSO_HEADERS = {"User-Agent": "Mozilla/5.0 BGL-Freight-Monitor/1.2"}

D_BASE_MK = 403.32
D_BASE_MK_RATE = 3128.0
D_RETAIL_RATE = 575.0
D_TOTAL = 3703.0
D_RETAIL_BASE = 500.0
D_PASS = 0.5
D_RETAIL_DIESEL = 255.14

NAVY = "#0B4F8A"; NAVY_DARK = "#073A66"; NAVY_LIGHT = "#1E6BB0"
ACCENT = "#1F6F43"; ACCENT_DANGER = "#B00020"
BG_MAIN = "#F4F7FB"; BG_CARD = "#FFFFFF"; BORDER = "#E2E8F0"
TEXT_PRIMARY = "#0F172A"; TEXT_MUTED = "#64748B"
EXCEL_EPOCH = date(1899, 12, 30)
XL_UP = -4162

DB_SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, category TEXT, level TEXT, message TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS run_history (id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, kind TEXT, status TEXT, duration_ms INTEGER, summary TEXT);
CREATE TABLE IF NOT EXISTS report_history (id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, kind TEXT, local_path TEXT, gdrive_path TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS email_history (id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, to_addrs TEXT, cc_addrs TEXT, subject TEXT, status TEXT, error TEXT);
"""

DEFAULT_SETTINGS = {
    "workbook_path": "", "reports_dir": str(DEFAULT_REPORTS_DIR),
    "gdrive_dir": "", "sender_email": "", "to_emails": "", "cc_emails": "",
    "history_window": 21,
}


class Database:
    def __init__(self, path=DB_PATH):
        self.path = path
        self._conn = sqlite3.connect(str(path))
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL;")
    def bootstrap(self):
        with self._conn:
            self._conn.executescript(DB_SCHEMA)
            for k, v in DEFAULT_SETTINGS.items():
                self._conn.execute("INSERT OR IGNORE INTO settings(key, value) VALUES(?, ?)",
                                    (k, json.dumps(v)))
    def get(self, key, default=None):
        row = self._conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        if row is None: return default
        try: return json.loads(row["value"])
        except Exception: return row["value"]
    def set(self, key, value):
        with self._conn:
            self._conn.execute("INSERT INTO settings(key, value) VALUES(?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, json.dumps(value)))
    def log(self, category, level, message, detail=""):
        with self._conn:
            self._conn.execute("INSERT INTO audit_log(ts, category, level, message, detail) "
                "VALUES(?,?,?,?,?)",
                (datetime.now().isoformat(timespec="seconds"), category, level, message, detail))
    def recent_logs(self, limit=200):
        return self._conn.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?",
                                   (limit,)).fetchall()
    def record_run(self, kind, status, ms, summary=""):
        with self._conn:
            self._conn.execute("INSERT INTO run_history(ts, kind, status, duration_ms, summary) "
                "VALUES(?,?,?,?,?)",
                (datetime.now().isoformat(timespec="seconds"), kind, status, ms, summary))
    def recent_runs(self, limit=200):
        return self._conn.execute("SELECT * FROM run_history ORDER BY id DESC LIMIT ?",
                                   (limit,)).fetchall()
    def record_report(self, kind, local, gdrive, status):
        with self._conn:
            self._conn.execute("INSERT INTO report_history(ts, kind, local_path, gdrive_path, status) "
                "VALUES(?,?,?,?,?)",
                (datetime.now().isoformat(timespec="seconds"), kind, local, gdrive, status))
    def record_email(self, to, cc, subject, status, error=""):
        with self._conn:
            self._conn.execute("INSERT INTO email_history(ts, to_addrs, cc_addrs, subject, status, error) "
                "VALUES(?,?,?,?,?,?)",
                (datetime.now().isoformat(timespec="seconds"), to, cc, subject, status, error))


@dataclass(frozen=True)
class FreightRow:
    sr: str = ""; start: date | None = None; end: date | None = None
    old_market: float | None = None; inc: float | None = None
    percent: float | None = None; new_market: float | None = None
    old_retail: float | None = None; inc_retail: float | None = None
    new_retail: float | None = None; retail_percent: float | None = None
    total_freight: float | None = None; diesel_rate: float | None = None; remarks: str = ""
    row_num: int = 0


@dataclass(frozen=True)
class HsdRow:
    sr: str = ""; start: date | None = None; end: date | None = None
    old_rate: float | None = None; new_rate: float | None = None
    inc: float | None = None; percent: float | None = None; remarks: str = ""
    row_num: int = 0


@dataclass(frozen=True)
class DailyImpactRow:
    d: date; diesel: float; current_rate: float
    market_change_pct: float; market_impact_pct: float
    calculated_market: float; cumulative_change_pct: float
    retail_impact_pct: float; calculated_retail: float
    recommended: float; impact: float; status: str = ""


@dataclass
class Settings:
    market_diesel_base: float = D_BASE_MK
    market_rate: float = D_BASE_MK_RATE
    retail_rate: float = D_RETAIL_RATE
    current_total: float = D_TOTAL
    retail_base: float = D_RETAIL_BASE
    pass_through: float = D_PASS
    retail_diesel_base: float = D_RETAIL_DIESEL
    last_diesel_rate: float = 0.0
    last_diesel_date: date | None = None


@dataclass(frozen=True)
class CalcResult:
    market_change_pct: float; market_impact_pct: float; calculated_market: float
    cumulative_change_pct: float; retail_impact_pct: float
    calculated_retail: float; recommended: float; impact: float


def calculate(rate, s):
    values = [rate, s.market_diesel_base, s.market_rate, s.retail_base, s.retail_diesel_base, s.pass_through, s.current_total]
    if not all(math.isfinite(v) for v in values) or min(rate, s.market_diesel_base, s.retail_diesel_base) <= 0 or not 0 <= s.pass_through <= 1:
        raise ValueError("Invalid diesel rate or calculation settings")
    mchg = (rate - s.market_diesel_base) / s.market_diesel_base
    mimp = mchg * s.pass_through
    market = int(Decimal(str(s.market_rate * (1 + mimp))).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    cchg = (rate - s.retail_diesel_base) / s.retail_diesel_base
    rimp = cchg * s.pass_through
    retail = int(Decimal(str(s.retail_base * (1 + rimp))).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    recommended = market + retail
    impact = s.current_total - recommended
    return CalcResult(mchg, mimp, market, cchg, rimp, retail, recommended, impact)


def money_gap(v):
    return f"-Rs {abs(v):,.0f}/T" if v < 0 else f"Rs {v:,.0f}/T"


def _to_serial(d): return (d - EXCEL_EPOCH).days


def _from_serial(v):
    if v is None or v == "": return None
    if isinstance(v, datetime): return v.date()
    if isinstance(v, date): return v
    if isinstance(v, (int, float)):
        return EXCEL_EPOCH + timedelta(days=int(round(float(v))))
    try: return datetime.fromisoformat(str(v)).date()
    except Exception: return None


def _num(v):
    if v is None or v == "": return None
    try: return float(v)
    except (TypeError, ValueError): return None


def _get(r, idx, default=None):
    if r is not None and 0 <= idx < len(r):
        return r[idx]
    return default


def read_freight(path):
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    try:
        ws = wb["Freight"]; out = []
        for idx, r in enumerate(ws.iter_rows(min_row=3, values_only=True), start=3):
            if not any(r): continue
            out.append(FreightRow(
                sr=str(_get(r, 1) or ""), start=_from_serial(_get(r, 2)), end=_from_serial(_get(r, 3)),
                old_market=_num(_get(r, 4)), inc=_num(_get(r, 5)), percent=_num(_get(r, 6)),
                new_market=_num(_get(r, 7)), old_retail=_num(_get(r, 8)),
                inc_retail=_num(_get(r, 9)), new_retail=_num(_get(r, 10)),
                retail_percent=_num(_get(r, 11)), total_freight=_num(_get(r, 12)),
                diesel_rate=_num(_get(r, 13)), remarks=str(_get(r, 14) or ""), row_num=idx))
        return out
    finally: wb.close()


def read_hsd(path):
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    try:
        ws = wb["HSD Fuel"]; out = []
        for idx, r in enumerate(ws.iter_rows(min_row=3, values_only=True), start=3):
            if not any(r): continue
            out.append(HsdRow(
                sr=str(_get(r, 1) or ""), start=_from_serial(_get(r, 2)), end=_from_serial(_get(r, 3)),
                old_rate=_num(_get(r, 4)), new_rate=_num(_get(r, 5)), inc=_num(_get(r, 6)),
                percent=_num(_get(r, 7)), remarks=str(_get(r, 8) or ""), row_num=idx))
        return out
    finally: wb.close()


def read_daily_impact(path):
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    try:
        ws = wb["Daily Impact"]; out = []
        for r in ws.iter_rows(min_row=2, values_only=True):
            d = _from_serial(_get(r, 0))
            if d is None: continue
            out.append(DailyImpactRow(
                d=d, diesel=_num(_get(r, 1)) or 0.0, current_rate=_num(_get(r, 2)) or 0.0,
                market_change_pct=_num(_get(r, 3)) or 0.0,
                market_impact_pct=_num(_get(r, 4)) or 0.0,
                calculated_market=_num(_get(r, 5)) or 0.0,
                cumulative_change_pct=_num(_get(r, 6)) or 0.0,
                retail_impact_pct=_num(_get(r, 7)) or 0.0,
                calculated_retail=_num(_get(r, 8)) or 0.0,
                recommended=_num(_get(r, 9)) or 0.0, impact=_num(_get(r, 10)) or 0.0,
                status=str(_get(r, 12) or "")))
        return out
    finally: wb.close()


def _legacy_read_settings(path):
    s = Settings()
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    try:
        if "Automation Settings" in wb.sheetnames:
            ws = wb["Automation Settings"]
            def c(a): return ws[a].value
            s.market_diesel_base = _num(c("B2")) or s.market_diesel_base
            s.market_rate = _num(c("B3")) or s.market_rate
            s.retail_rate = _num(c("B4")) or s.retail_rate
            s.current_total = _num(c("B5")) or s.current_total
            s.retail_base = _num(c("B6")) or s.retail_base
            s.pass_through = _num(c("B7")) or s.pass_through
            s.retail_diesel_base = _num(c("B8")) or s.retail_diesel_base
            s.last_diesel_rate = _num(c("B12")) or s.last_diesel_rate
            s.last_diesel_date = _from_serial(c("B11"))
        if "Freight" in wb.sheetnames:
            ws = wb["Freight"]
            for r in range(ws.max_row, 2, -1):
                tf = _num(ws.cell(r, 14).value)  # total_freight moved to column 14
                if tf is not None:
                    s.current_total = tf
                    s.market_rate = _num(ws.cell(r, 8).value) or s.market_rate
                    s.retail_rate = _num(ws.cell(r, 11).value) or s.retail_rate
                    break
        if "HSD Fuel" in wb.sheetnames:
            ws = wb["HSD Fuel"]
            for r in range(ws.max_row, 2, -1):
                nr = _num(ws.cell(r, 6).value)
                dt = _from_serial(ws.cell(r, 3).value)
                if nr is not None and dt is not None:
                    s.last_diesel_rate = nr
                    s.last_diesel_date = dt
                    break
        return s
    finally: wb.close()


def create_backup(wb):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    target = BACKUPS_DIR / f"{wb.stem}_backup_{ts}_{time.time_ns()}{wb.suffix}"
    shutil.copy2(wb, target)
    return target


def save_freight_row_to_workbook(wb_path, row_data, edit_row_idx=None, adjust_prev=True):
    wb_path = Path(wb_path)
    create_backup(wb_path)
    wb = openpyxl.load_workbook(wb_path)
    try:
        ws = wb["Freight"]
        if edit_row_idx is not None and 3 <= edit_row_idx <= ws.max_row:
            target_row = edit_row_idx
        else:
            target_row = 3
            for r in range(3, ws.max_row + 2):
                if ws.cell(r, 3).value is None and ws.cell(r, 15).value is None:
                    target_row = r
                    break
                target_row = r + 1

        ws.cell(target_row, 2).value = str(target_row - 2)
        ws.cell(target_row, 3).value = _to_serial(row_data["start"]) if row_data.get("start") else None
        ws.cell(target_row, 4).value = _to_serial(row_data["end"]) if row_data.get("end") else None
        ws.cell(target_row, 5).value = row_data.get("old_market")
        ws.cell(target_row, 6).value = row_data.get("inc_mkt")
        ws.cell(target_row, 7).value = row_data.get("pct_mkt")
        ws.cell(target_row, 8).value = row_data.get("new_market")
        ws.cell(target_row, 9).value = row_data.get("old_retail")
        ws.cell(target_row, 10).value = row_data.get("inc_ret")
        ws.cell(target_row, 11).value = row_data.get("new_retail")
        ws.cell(target_row, 12).value = row_data.get("pct_ret")
        ws.cell(target_row, 13).value = row_data.get("total_freight")
        ws.cell(target_row, 14).value = row_data.get("diesel_rate")
        ws.cell(target_row, 15).value = row_data.get("remarks") or ""

        if adjust_prev and edit_row_idx is None and target_row > 3 and row_data.get("start"):
            prev_end = ws.cell(target_row - 1, 4).value
            if prev_end is None or (_from_serial(prev_end) and _from_serial(prev_end) >= row_data["start"]):
                ws.cell(target_row - 1, 4).value = _to_serial(row_data["start"] - timedelta(days=1))

        wb.save(wb_path)
        return True
    finally:
        wb.close()


def delete_freight_row_from_workbook(wb_path, row_idx):
    wb_path = Path(wb_path)
    create_backup(wb_path)
    wb = openpyxl.load_workbook(wb_path)
    try:
        ws = wb["Freight"]
        if 3 <= row_idx <= ws.max_row:
            ws.delete_rows(row_idx)
            wb.save(wb_path)
            return True
        return False
    finally:
        wb.close()


def save_hsd_row_to_workbook(wb_path, row_data, edit_row_idx=None, adjust_prev=True):
    wb_path = Path(wb_path)
    create_backup(wb_path)
    wb = openpyxl.load_workbook(wb_path)
    try:
        ws = wb["HSD Fuel"]
        if edit_row_idx is not None and 3 <= edit_row_idx <= ws.max_row:
            target_row = edit_row_idx
        else:
            target_row = 3
            for r in range(3, ws.max_row + 2):
                if ws.cell(r, 3).value is None and ws.cell(r, 6).value is None:
                    target_row = r
                    break
                target_row = r + 1

        old_rate = float(row_data.get("old_rate") or 0)
        new_rate = float(row_data.get("new_rate") or 0)
        inc = round(new_rate - old_rate, 2)
        pct = round((inc / old_rate), 6) if old_rate else 0.0

        ws.cell(target_row, 2).value = "HSD"
        ws.cell(target_row, 3).value = _to_serial(row_data["start"]) if row_data.get("start") else None
        ws.cell(target_row, 4).value = _to_serial(row_data["end"]) if row_data.get("end") else _to_serial(row_data["start"])
        ws.cell(target_row, 5).value = old_rate
        ws.cell(target_row, 6).value = new_rate
        ws.cell(target_row, 7).value = inc
        ws.cell(target_row, 8).value = pct
        ws.cell(target_row, 9).value = row_data.get("remarks") or ""

        if adjust_prev and edit_row_idx is None and target_row > 3 and row_data.get("start"):
            prev_end = ws.cell(target_row - 1, 4).value
            if prev_end is None or (_from_serial(prev_end) and _from_serial(prev_end) >= row_data["start"]):
                ws.cell(target_row - 1, 4).value = _to_serial(row_data["start"] - timedelta(days=1))

        wb.save(wb_path)
        return True
    finally:
        wb.close()


def delete_hsd_row_from_workbook(wb_path, row_idx):
    wb_path = Path(wb_path)
    create_backup(wb_path)
    wb = openpyxl.load_workbook(wb_path)
    try:
        ws = wb["HSD Fuel"]
        if 3 <= row_idx <= ws.max_row:
            ws.delete_rows(row_idx)
            wb.save(wb_path)
            return True
        return False
    finally:
        wb.close()


def _parse_pso_date(s):
    s = re.sub(r"\s+", " ", s.strip())
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%d-%b-%Y", "%d-%b-%y"):
        try: return datetime.strptime(s, fmt).date()
        except ValueError: continue
    raise ValueError(f"Unrecognized date: {s}")


def fetch_pso_hsd_rates():
    if requests is None or BeautifulSoup is None:
        raise RuntimeError("requests + beautifulsoup4 required.")
    r = requests.get(PSO_URL, headers=PSO_HEADERS, timeout=30)
    r.raise_for_status()
    text = BeautifulSoup(r.text, "html.parser").get_text("\n", strip=True)
    text = re.sub(r"[ \t]+", " ", text)
    date_pat = re.compile(r"Effective From:\s*([A-Za-z]{3,9}\s+\d{1,2},\s+\d{4})", re.I)
    diesel_pat = re.compile(r"HI-CETANE DIESEL EURO 5\s*Rs\.?\s*([0-9]+(?:\.[0-9]+)?)\s*/?Ltr", re.I | re.S)
    starts = list(date_pat.finditer(text))
    found = {}
    for i, m in enumerate(starts):
        end = (starts[i + 1].start() if i + 1 < len(starts)
               else min(len(text), m.end() + 4000))
        block = text[m.end():end]
        dm = diesel_pat.search(block)
        if not dm: continue
        d = _parse_pso_date(m.group(1)); rate = float(dm.group(1))
        if 100 <= rate <= 1000: found[d] = rate
    if not found:
        raise RuntimeError("PSO page reachable but no verified rate parsed. Workbook NOT modified.")
    return sorted(found.items())


URDU_FONT = "JameelNooriNastaleeq"
_URDU_OK = False


def _register_urdu():
    global _URDU_OK
    if _URDU_OK: return True
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    ttf = RES_DIR / "fonts" / "JameelNooriNastaleeq.ttf"
    if not ttf.exists(): return False
    pdfmetrics.registerFont(TTFont(URDU_FONT, str(ttf)))
    _URDU_OK = True
    return True


def _check_lang(lang):
    if lang == "ur" and not _register_urdu():
        raise RuntimeError(
            "Urdu requested but 'Jameel Noori Nastaleeq' font is not installed.\n"
            f"Place 'JameelNooriNastaleeq.ttf' in:\n  {RES_DIR / 'fonts'}")
    return lang == "ur"


def _shape(s, urdu):
    if not urdu or not _URDU_OK: return s
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(s))
    except Exception: return s


def _logo_path():
    for ext in (".png", ".jpg", ".jpeg"):
        p = RES_DIR / f"logo{ext}"
        if p.exists(): return p
    return None


def _build_styles(urdu):
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    base = getSampleStyleSheet()
    font = URDU_FONT if (urdu and _URDU_OK) else "Helvetica"
    bold = URDU_FONT if (urdu and _URDU_OK) else "Helvetica-Bold"
    return {
        "title": ParagraphStyle("t", parent=base["Title"], fontName=bold,
                                 fontSize=20, textColor=colors.HexColor(NAVY_DARK)),
        "sub": ParagraphStyle("s", parent=base["Normal"], fontName=font,
                               fontSize=11, textColor=colors.HexColor(TEXT_MUTED)),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName=bold,
                              fontSize=12, textColor=colors.white),
        "body": ParagraphStyle("b", parent=base["Normal"], fontName=font,
                                fontSize=10, leading=14),
        "small": ParagraphStyle("sm", parent=base["Normal"], fontName=font,
                                 fontSize=9, textColor=colors.HexColor(TEXT_MUTED)),
        "cell": ParagraphStyle("c", parent=base["Normal"], fontName=font, fontSize=9),
        "cellb": ParagraphStyle("cb", parent=base["Normal"], fontName=bold, fontSize=9),
    }


def _band(text, st):
    from reportlab.lib import colors
    from reportlab.platypus import Paragraph, Table, TableStyle
    t = Table([[Paragraph(f"<b>{text}</b>", st["h2"])]], colWidths=["100%"])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(NAVY)),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t


def _kv(rows, st):
    from reportlab.lib import colors
    from reportlab.platypus import Table, TableStyle
    t = Table(rows, colWidths=["55%", "45%"])
    t.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor(BORDER)),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return t


def _panel(title, rows, st):
    from reportlab.lib import colors
    from reportlab.platypus import Paragraph, Table, TableStyle
    body = [[Paragraph(f"<b>{title}</b>", st["cellb"]), ""]]
    for k, v in rows:
        body.append([Paragraph(k, st["cell"]), Paragraph(v, st["cell"])])
    t = Table(body, colWidths=["55%", "45%"])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY_DARK)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("SPAN", (0, 0), (-1, 0)),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor(BORDER)),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return t


def _header_flowables(doc_width, title_text, subtitle_text, st, urdu):
    from reportlab.lib.units import mm
    from reportlab.platypus import Image, Paragraph, Table, TableStyle
    logo = _logo_path()
    if logo:
        try:
            left = Image(str(logo), width=22 * mm, height=22 * mm, kind="proportional")
        except Exception:
            left = Paragraph("<b>BGL</b>", st["title"])
    else:
        left = Paragraph("<b>BGL</b>", st["title"])
    right = Paragraph(
        f"<b>Bridgeline Global Logistics Pvt Ltd</b><br/>"
        f"<font color='{TEXT_MUTED}'>{_shape(subtitle_text, urdu)}</font>", st["body"])
    t = Table([[left, right]], colWidths=[30 * mm, doc_width - 30 * mm], rowHeights=[22 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    return [t, Paragraph(_shape(title_text, urdu), st["title"])]


def build_current_pdf(path, s, calc, daily, report_date, lang="en"):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate,
        Paragraph, Spacer, Table, TableStyle)
    urdu = _check_lang(lang)
    st = _build_styles(urdu)
    doc = BaseDocTemplate(str(path), pagesize=A4,
        leftMargin=14 * mm, rightMargin=14 * mm,
        topMargin=14 * mm, bottomMargin=14 * mm,
        title="BGL Freight Rate Calculation Summary")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="m")
    doc.addPageTemplates([PageTemplate(id="m", frames=[frame])])
    story = _header_flowables(doc.width, "FREIGHT RATE CALCULATION SUMMARY",
        f"Management Report | {report_date:%d-%b-%Y}", st, urdu)
    story.append(Paragraph(_shape("Faisalabad", urdu), st["sub"]))
    story.append(Spacer(1, 6 * mm))
    story.append(_band(_shape("COMBINED DETAIL", urdu), st))
    rows = [
        [_shape("Current Diesel", urdu),
         f"{(s.last_diesel_date or report_date):%d-%b-%Y} - Rs {s.last_diesel_rate:.2f}/L"],
        [_shape("Current Market Base Rate", urdu), f"Rs {s.market_rate:,.0f}/T"],
        [_shape("Current Retail Rate", urdu), f"Rs {s.retail_rate:,.0f}/T"],
        [_shape("Current Combined Freight", urdu), f"Rs {s.current_total:,.0f}/T"],
        [_shape("Calculated Market Rate", urdu), f"Rs {calc.calculated_market:,.0f}/T"],
        [_shape("Calculated Retail Rate", urdu), f"Rs {calc.calculated_retail:,.0f}/T"],
        [_shape("Calculated Combined Freight", urdu), f"Rs {calc.recommended:,.0f}/T"],
        [_shape("Net Difference", urdu), money_gap(calc.impact)],
    ]
    story.append(_kv(rows, st))
    story.append(Spacer(1, 6 * mm))
    mk = [
        [_shape("Confirmed Rate", urdu), f"Rs {s.market_rate:,.0f}/T"],
        [_shape("Diesel Change", urdu), f"{calc.market_change_pct:.2%}"],
        [_shape("50% Impact", urdu), f"{calc.market_impact_pct:.2%}"],
        [_shape("Calculated Rate", urdu), f"Rs {calc.calculated_market:,.0f}/T"],
        [_shape("Change", urdu), money_gap(calc.calculated_market - s.market_rate)],
    ]
    rt = [
        [_shape("Confirmed Rate", urdu), f"Rs {s.retail_rate:,.0f}/T"],
        [_shape("Original Retail Base", urdu), f"Rs {s.retail_base:,.0f}/T"],
        [_shape("Original Diesel Base", urdu), f"Rs {s.retail_diesel_base:.2f}/L"],
        [_shape("Cumulative 50% Impact", urdu), f"{calc.retail_impact_pct:.2%}"],
        [_shape("Calculated Rate", urdu), f"Rs {calc.calculated_retail:,.0f}/T"],
        [_shape("GAP vs CONFIRMED", urdu), money_gap(s.retail_rate - calc.calculated_retail)],
    ]
    two = Table([[_panel(_shape("MARKET BASE RATE", urdu), mk, st),
                  _panel(_shape("RETAIL RATE", urdu), rt, st)]],
                 colWidths=[doc.width / 2 - 2 * mm, doc.width / 2 - 2 * mm])
    two.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0),
                              ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(two)
    story.append(Spacer(1, 6 * mm))
    title_txt = "COMBINED FREIGHT - DATE-WISE IMPACT"
    if daily:
        title_txt += f" ({daily[0].d:%d %b} TO {daily[-1].d:%d %b %Y})"
    story.append(_band(_shape(title_txt, urdu), st))
    data = [[_shape(h, urdu) for h in
             ["Date", "Diesel Rs/L", "Old Impl.", "Recommended", "Impact"]]]
    for r in daily:
        data.append([r.d.strftime("%d-%b"), f"{r.diesel:.2f}",
                     f"Rs {r.current_rate:,.0f}/T",
                     f"Rs {r.recommended:,.0f}/T", money_gap(r.impact)])
    t = Table(data, colWidths=[doc.width * w for w in (0.16, 0.20, 0.20, 0.24, 0.20)],
              repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), URDU_FONT if urdu else "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CBD5E1")),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFD")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    story.append(t)
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(_shape("System Generated | BGL Freight Rate Monitoring System", urdu), st["small"]))
    doc.build(story)
    return path


def build_monthly_pdf(path, year, month, daily, lang="en"):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate,
        Paragraph, Spacer, Table, TableStyle, PageBreak)
    urdu = _check_lang(lang)
    st = _build_styles(urdu)
    doc = BaseDocTemplate(str(path), pagesize=A4,
        leftMargin=14 * mm, rightMargin=14 * mm,
        topMargin=14 * mm, bottomMargin=14 * mm,
        title=f"BGL Monthly Freight Report {year}-{month:02d}")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="m")
    doc.addPageTemplates([PageTemplate(id="m", frames=[frame])])
    month_rows = [r for r in daily if r.d.year == year and r.d.month == month]
    month_name = date(year, month, 1).strftime("%B %Y").upper()
    periods = []
    if month_rows:
        cs = month_rows[0].d; cr = month_rows[0].current_rate; prev = month_rows[0].d
        for r in month_rows[1:]:
            if r.current_rate != cr:
                periods.append((cs, prev, cr)); cs = r.d; cr = r.current_rate
            prev = r.d
        periods.append((cs, prev, cr))
    story = _header_flowables(doc.width, f"{month_name} | FREIGHT GAP SUMMARY",
        f"Monthly Freight Report | {month_name}", st, urdu)
    story.append(Spacer(1, 6 * mm))
    story.append(_band(_shape("FULL MONTH SUMMARY", urdu), st))
    if month_rows:
        summary_rows = [
            [_shape("Metric", urdu), _shape("Value", urdu), _shape("Note", urdu)],
            [_shape("Days in month", urdu), f"{len(month_rows)}",
             _shape("Days with daily impact data", urdu)],
            [_shape("Distinct rate periods", urdu), f"{len(periods)}",
             _shape("Rate-change windows", urdu)],
            [_shape("Rate range", urdu),
             f"Rs {min(r.current_rate for r in month_rows):,.0f} - "
             f"Rs {max(r.current_rate for r in month_rows):,.0f}/T",
             _shape("Selling rate across month", urdu)],
            [_shape("TOTAL TRIPS", urdu), _shape("NOT AVAILABLE", urdu),
             _shape("Trips data not present in operational workbook", urdu)],
            [_shape("TOTAL TONNAGE", urdu), _shape("NOT AVAILABLE", urdu),
             _shape("Tonnage data not present in operational workbook", urdu)],
            [_shape("ACTUAL MONTHLY FREIGHT", urdu), _shape("NOT AVAILABLE", urdu),
             _shape("Cannot be computed without trips x tonnage", urdu)],
            [_shape("MONTHLY GAP", urdu), _shape("NOT AVAILABLE", urdu),
             _shape("Requires actual freight amount", urdu)],
        ]
        t = Table(summary_rows, colWidths=[doc.width * 0.30, doc.width * 0.24, doc.width * 0.46])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY_DARK)),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), URDU_FONT if urdu else "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor(BORDER)),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
        story.append(t)
    else:
        story.append(Paragraph(_shape("No daily impact data for this month.", urdu), st["body"]))
    story.append(Spacer(1, 8 * mm))
    story.append(_band(_shape("FREIGHT RATE CHANGES | PERIOD-WISE", urdu), st))
    if periods:
        pr = [[_shape(h, urdu) for h in
               ["Date Range", "Selling /T", "Recommended /T", "Days", "Gap /T (rate only)"]]]
        for (sd, ed, rate) in periods:
            days = (ed - sd).days + 1
            rec = next((r.recommended for r in month_rows if r.d == sd), rate)
            pr.append([f"{sd:%d-%b} to {ed:%d-%b}",
                       f"Rs {rate:,.0f}", f"Rs {rec:,.0f}", str(days),
                       money_gap(rate - rec)])
        t = Table(pr, colWidths=[doc.width * 0.28, doc.width * 0.16,
                                  doc.width * 0.20, doc.width * 0.10,
                                  doc.width * 0.26])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), URDU_FONT if urdu else "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CBD5E1")),
            ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFD")]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
        story.append(t)
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(_shape("Money totals are intentionally omitted. "
        "The operational workbook does not contain trip or tonnage data, and "
        "this report will not invent them.", urdu), st["small"]))
    story.append(PageBreak())
    story += _header_flowables(doc.width, f"{month_name} | DATE-WISE DETAILS",
        f"Monthly Freight Report | {month_name}", st, urdu)
    story.append(Spacer(1, 4 * mm))
    if month_rows:
        first = [r for r in month_rows if r.d.day <= 15]
        second = [r for r in month_rows if r.d.day > 15]
        def detail(rows):
            data = [[_shape(h, urdu) for h in
                     ["Date", "Diesel Rs/L", "Sell /T", "Formula /T", "Gap /T"]]]
            for r in rows:
                data.append([r.d.strftime("%d-%b"), f"{r.diesel:.2f}",
                             f"{r.current_rate:,.0f}", f"{r.recommended:,.0f}",
                             money_gap(r.impact)])
            if rows:
                rmn = min(r.current_rate for r in rows)
                rmx = max(r.current_rate for r in rows)
                data.append([_shape("Rate range", urdu), "",
                             f"Rs {rmn:,.0f}-{rmx:,.0f}", "", ""])
            t = Table(data, colWidths=[doc.width * w for w in (0.14, 0.18, 0.22, 0.24, 0.22)],
                      repeatRows=1)
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(NAVY)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), URDU_FONT if urdu else "Helvetica-Bold"),
                ("FONTNAME", (0, -1), (-1, -1), URDU_FONT if urdu else "Helvetica-Bold"),
                ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#E8F0FA")),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CBD5E1")),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#F7FAFD")]),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
            return t
        story.append(_band(_shape(f"01 - 15 {month_name}", urdu), st))
        story.append(detail(first))
        story.append(Spacer(1, 8 * mm))
        story.append(_band(_shape(f"16 - {month_rows[-1].d.day} {month_name}", urdu), st))
        story.append(detail(second))
    doc.build(story)
    return path


def render_email_html(s, calc, daily, report_date):
    """Approved BGL_Email_PDF_Source renderer (email_pdf_zip package) par delegate karta hai.

    Ye function sirf precalculated values ko approved payload keys me format karta hai;
    koi calculation yahan nahi hoti (email module display-only hai).
    """
    from email_renderer import render_email_html as _approved_render

    def pct(v): return f"{v * 100:.2f}%"
    def passthrough(): return f"{s.pass_through:.0%}"

    daily_rows = [{
        "Date": f"{r.d:%d-%b-%Y}",
        "Diesel Rs/L": f"{r.diesel:,.2f}",
        "Current Rate": f"Rs {r.current_rate:,.0f}/T",
        "Recommended": f"Rs {r.recommended:,.0f}/T",
        "Impact": money_gap(r.impact),
    } for r in daily]

    date_range = (f"{daily[0].d:%d %b} TO {daily[-1].d:%d %b %Y}"
                  if daily_rows else f"{report_date:%d %b %Y}")

    payload = {
        "location": "Faisalabad",
        "date_range": date_range,
        "combined": {
            "Current Diesel": f"{(s.last_diesel_date or report_date):%d-%b-%Y} - Rs {s.last_diesel_rate:,.2f}/L",
            "Current Market Base Rate": f"Rs {s.market_rate:,.0f}/T",
            "Current Retail Rate": f"Rs {s.retail_rate:,.0f}/T",
            "Current Combined Freight": f"Rs {s.current_total:,.0f}/T",
            "Calculated Market Rate": f"Rs {calc.calculated_market:,.0f}/T",
            "Calculated Retail Rate": f"Rs {calc.calculated_retail:,.0f}/T",
            "Calculated Combined Freight": f"Rs {calc.recommended:,.0f}/T",
            "Gap vs Recommended": money_gap(calc.impact),
        },
        "market": {
            "Confirmed Rate": f"Rs {s.market_rate:,.0f}/T",
            "Diesel Change": pct(calc.market_change_pct),
            "50% Impact": pct(calc.market_impact_pct),
            "Calculated Rate": f"Rs {calc.calculated_market:,.0f}/T",
            "Change vs Current": money_gap(calc.calculated_market - s.market_rate),
        },
        "retail": {
            "Confirmed Rate": f"Rs {s.retail_rate:,.0f}/T",
            "Original Retail Base": f"Rs {s.retail_base:,.0f}/T",
            "Original Diesel Base": f"Rs {s.retail_diesel_base:,.2f}/L",
            "Cumulative 50% Impact": pct(calc.retail_impact_pct),
            "Calculated Rate": f"Rs {calc.calculated_retail:,.0f}/T",
            "Gap vs Current": money_gap(s.retail_rate - calc.calculated_retail),
        },
        "market_formula": (
            f"{s.market_rate:,.0f} × [1 + ({pct(calc.market_change_pct)} × {passthrough()})] = "
            f"Rs {calc.calculated_market:,.0f}/T"
        ),
        "retail_formula": (
            f"{s.retail_base:,.0f} × [1 + ({pct(calc.cumulative_change_pct)} × {passthrough()})] = "
            f"Rs {calc.calculated_retail:,.0f}/T"
        ),
        "daily": daily_rows,
    }
    return _approved_render(payload)


def send_via_outlook(subject, html, to_addrs, cc_addrs, sender):
    import win32com.client
    ol = win32com.client.Dispatch("Outlook.Application")
    mail = ol.CreateItem(0)
    mail.To = to_addrs
    if cc_addrs: mail.CC = cc_addrs
    mail.Subject = subject
    mail.HTMLBody = html
    if sender:
        accounts = [acc for acc in ol.Session.Accounts if acc.SmtpAddress.lower() == sender.lower()]
        if not accounts:
            raise ValueError("Selected sender account is not available in Outlook")
        mail.SendUsingAccount = accounts[0]
    mail.Save()
    mail.Display()


def stylesheet():
    return f"""
    *{{font-family:"Segoe UI","Arial",sans-serif;font-size:13px;color:{TEXT_PRIMARY};}}
    QMainWindow,QWidget#Root{{background:{BG_MAIN};}}
    QFrame#Sidebar{{background:{NAVY_DARK};border-right:1px solid {NAVY};}}
    QFrame#LogoCard{{background:#FFFFFF;border-radius:10px;margin:14px 14px 6px 14px;border:1px solid rgba(255,255,255,0.3);}}
    QLabel#SidebarBrand{{color:white;font-size:15px;font-weight:700;padding:8px 16px 2px 16px;}}
    QLabel#SidebarSub{{color:#B6CCE2;font-size:11px;padding:0 16px 16px 16px;}}
    QPushButton#NavBtn{{background:transparent;color:#DCE7F3;border:none;text-align:left;padding:11px 18px;font-size:13px;border-left:3px solid transparent;}}
    QPushButton#NavBtn:hover{{background:rgba(255,255,255,0.06);color:white;}}
    QPushButton#NavBtn:checked{{background:{NAVY};color:white;border-left:3px solid #FFFFFF;font-weight:600;}}
    QFrame#Header{{background:{BG_CARD};border-bottom:1px solid {BORDER};}}
    QLabel#HeaderTitle{{font-size:18px;font-weight:700;color:{NAVY_DARK};}}
    QLabel#HeaderSub{{font-size:12px;color:{TEXT_MUTED};}}
    QFrame#Card{{background:{BG_CARD};border:1px solid {BORDER};border-radius:12px;}}
    QLabel#CardTitle{{font-size:11px;font-weight:700;color:{TEXT_MUTED};letter-spacing:.8px;}}
    QLabel#CardValue{{font-size:22px;font-weight:700;color:{NAVY_DARK};}}
    QLabel#CardDeltaPos{{color:{ACCENT};font-size:12px;font-weight:600;}}
    QLabel#CardDeltaNeg{{color:{ACCENT_DANGER};font-size:12px;font-weight:600;}}
    QLabel#CardSub{{color:{TEXT_MUTED};font-size:11px;}}
    QPushButton{{background:{NAVY};color:white;border:none;border-radius:8px;padding:9px 18px;font-weight:600;}}
    QPushButton:hover{{background:{NAVY_LIGHT};}}
    QPushButton:pressed{{background:{NAVY_DARK};}}
    QPushButton:disabled{{background:#B8C4D4;}}
    QPushButton[variant="ghost"]{{background:transparent;color:{NAVY};border:1px solid {BORDER};}}
    QPushButton[variant="ghost"]:hover{{background:#EDF3FA;}}
    QPushButton[variant="accent"]{{background:{ACCENT};}}
    QPushButton[variant="accent"]:hover{{background:#2A8856;}}
    QPushButton#PrimaryBtn{{background:{NAVY};color:white;border:none;border-radius:6px;padding:7px 15px;font-weight:600;}}
    QPushButton#PrimaryBtn:hover{{background:{NAVY_LIGHT};}}
    QPushButton#DangerBtn{{background:#B00020;color:white;border:none;border-radius:6px;padding:7px 15px;font-weight:600;}}
    QPushButton#DangerBtn:hover{{background:#D32F2F;}}
    QPushButton#DangerBtn:disabled{{background:#E2A0A8;}}
    QPushButton#SecondaryBtn{{background:#146C52;color:white;border:none;border-radius:6px;padding:7px 15px;font-weight:600;}}
    QPushButton#SecondaryBtn:hover{{background:#1F8A6B;}}
    QPushButton#RowEditBtn{{background:#1E6BB0;color:white;border:none;border-radius:4px;padding:2px 7px;font-size:11px;font-weight:600;}}
    QPushButton#RowEditBtn:hover{{background:{NAVY};}}
    QPushButton#RowDelBtn{{background:#F3D6DA;color:#8E0020;border:none;border-radius:4px;padding:2px 7px;font-size:11px;font-weight:600;}}
    QPushButton#RowDelBtn:hover{{background:#B00020;color:white;}}
    QTableWidget,QTableView{{background:white;border:1px solid {BORDER};border-radius:10px;gridline-color:#EEF2F7;selection-background-color:#DCE9F7;}}
    QHeaderView::section{{background:#F1F5F9;color:{NAVY_DARK};padding:8px 10px;border:none;border-right:1px solid {BORDER};border-bottom:1px solid {BORDER};font-weight:700;font-size:12px;}}
    QLineEdit,QComboBox,QDateEdit,QSpinBox,QDoubleSpinBox,QTextEdit{{background:white;border:1px solid {BORDER};border-radius:8px;padding:8px 10px;}}
    QLineEdit:focus,QComboBox:focus,QDateEdit:focus,QSpinBox:focus,QDoubleSpinBox:focus{{border:1px solid {NAVY};}}
    QDialog{{background:{BG_MAIN};}}
    QDialog QLabel{{color:{TEXT_PRIMARY};font-size:12px;font-weight:500;}}
    QGroupBox{{background:{BG_CARD};border:1px solid {BORDER};border-radius:12px;margin-top:14px;padding:16px 12px 12px 12px;font-weight:600;}}
    QGroupBox::title{{subcontrol-origin:margin;subcontrol-position:top left;left:14px;top:2px;padding:0 6px;color:{NAVY_DARK};font-weight:700;font-size:12px;}}
    QLabel#SectionTitle{{font-size:15px;font-weight:700;color:{NAVY_DARK};}}
    """


class KpiCard(QFrame):
    def __init__(self, title, value="—", delta="", sub=""):
        super().__init__(); self.setObjectName("Card")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        v = QVBoxLayout(self); v.setContentsMargins(16, 14, 16, 14); v.setSpacing(6)
        t = QLabel(title.upper()); t.setObjectName("CardTitle"); v.addWidget(t)
        self.lbl_value = QLabel(value); self.lbl_value.setObjectName("CardValue")
        v.addWidget(self.lbl_value)
        row = QHBoxLayout(); row.setSpacing(8)
        self.lbl_delta = QLabel(delta); self.lbl_delta.setObjectName("CardDeltaPos")
        self.lbl_sub = QLabel(sub); self.lbl_sub.setObjectName("CardSub")
        row.addWidget(self.lbl_delta); row.addWidget(self.lbl_sub); row.addStretch(1)
        v.addLayout(row)
    def set_value(self, t): self.lbl_value.setText(t)
    def set_delta(self, t, positive=None):
        self.lbl_delta.setText(t)
        self.lbl_delta.setObjectName(
            "CardDeltaPos" if positive is True else
            "CardDeltaNeg" if positive is False else "CardDeltaPos")
        self.lbl_delta.style().unpolish(self.lbl_delta)
        self.lbl_delta.style().polish(self.lbl_delta)
    def set_sub(self, t): self.lbl_sub.setText(t)


class Sidebar(QFrame):
    nav_changed = Signal(str)
    ITEMS = [
        ("dashboard", "Dashboard"),
        ("calculator", "Calculator"),
        ("freight", "Freight Rates"),
        ("fuel", "Fuel / Diesel"),
        ("daily", "Daily Impact"),
        ("reports", "Reports"),
        ("email", "Email"),
        ("automation", "Automation"),
        ("settings", "Settings"),
        ("backup", "Backup"),
    ]
    def __init__(self):
        super().__init__(); self.setObjectName("Sidebar"); self.setFixedWidth(230)
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(0)
        logo_card = QFrame(); logo_card.setObjectName("LogoCard")
        logo_lay = QVBoxLayout(logo_card); logo_lay.setContentsMargins(10, 8, 10, 8)
        logo = QLabel()
        pm = QPixmap(str(RES_DIR / "logo.png"))
        if not pm.isNull():
            logo.setPixmap(pm.scaled(150, 60, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo.setAlignment(Qt.AlignCenter)
        logo_lay.addWidget(logo)
        v.addWidget(logo_card)
        b = QLabel("BGL Freight & Fuel"); b.setObjectName("SidebarBrand"); b.setAlignment(Qt.AlignCenter); v.addWidget(b)
        s = QLabel("Bridgeline Global Logistics"); s.setObjectName("SidebarSub"); s.setAlignment(Qt.AlignCenter); v.addWidget(s)
        self.group = QButtonGroup(self); self.group.setExclusive(True)
        self.buttons = {}
        for k, lbl in self.ITEMS:
            btn = QPushButton(lbl); btn.setObjectName("NavBtn"); btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _=False, kk=k: self.nav_changed.emit(kk))
            v.addWidget(btn); self.group.addButton(btn); self.buttons[k] = btn
        v.addSpacerItem(QSpacerItem(0, 0, QSizePolicy.Minimum, QSizePolicy.Expanding))
        ver = QLabel(f"v{APP_VERSION}")
        ver.setStyleSheet("color:#8FA8C2;padding:12px 16px;")
        v.addWidget(ver)
    def set_active(self, k):
        if k in self.buttons: self.buttons[k].setChecked(True)


class Header(QFrame):
    def __init__(self):
        super().__init__(); self.setObjectName("Header"); self.setFixedHeight(70)
        h = QHBoxLayout(self); h.setContentsMargins(20, 12, 20, 12)
        left = QVBoxLayout()
        self.title = QLabel("Dashboard"); self.title.setObjectName("HeaderTitle")
        self.subtitle = QLabel(date.today().strftime("%d-%b-%Y"))
        self.subtitle.setObjectName("HeaderSub")
        left.addWidget(self.title); left.addWidget(self.subtitle)
        h.addLayout(left); h.addStretch(1)
        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet("color:#1F6F43;font-weight:600;font-size:12px;padding-right:14px;")
        h.addWidget(self.status_lbl)
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.setProperty("variant", "ghost")
        h.addWidget(self.refresh_btn)
    def set_title(self, t, s=""):
        self.title.setText(t)
        if s: self.subtitle.setText(s)


class ChartSlide(QWidget):
    """Self-painted chart (no extra Qt modules needed). kind: 'line' or 'bar'."""
    def __init__(self, title, subtitle, kind="line", color="#0B4F8A"):
        super().__init__()
        self.title, self.subtitle, self.kind, self.color = title, subtitle, kind, QColor(color)
        self.points = []   # [(label, value)]
        self.setMinimumHeight(300)
    def set_points(self, pts):
        self.points = pts; self.update()
    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor("#FFFFFF"))
        p.setPen(QColor("#16244A")); f = p.font(); f.setPointSize(13); f.setBold(True); p.setFont(f)
        p.drawText(18, 28, self.title)
        f.setPointSize(9); f.setBold(False); p.setFont(f); p.setPen(QColor("#64748B"))
        p.drawText(18, 48, self.subtitle)
        if len(self.points) < 1:
            p.drawText(self.rect(), Qt.AlignCenter, "No data in workbook yet"); return
        L, R, T, B = 70, 24, 66, 44
        pw, ph = w - L - R, h - T - B
        vals = [v for _, v in self.points]
        lo, hi = min(vals + [0] if self.kind == "bar" else vals), max(vals + [0] if self.kind == "bar" else vals)
        if hi == lo: hi = lo + 1
        pad = (hi - lo) * 0.08; lo -= pad; hi += pad
        y = lambda v: T + ph - (v - lo) / (hi - lo) * ph
        p.setPen(QPen(QColor("#E3E8EF"), 1))
        for i in range(5):
            gv = lo + (hi - lo) * i / 4; gy = y(gv)
            p.drawLine(L, int(gy), w - R, int(gy))
            p.setPen(QColor("#64748B")); p.drawText(QRectF(0, gy - 9, L - 8, 18), Qt.AlignRight | Qt.AlignVCenter, f"{gv:,.0f}" if hi - lo > 20 else f"{gv:,.2f}")
            p.setPen(QPen(QColor("#E3E8EF"), 1))
        n = len(self.points); step = pw / max(n - 1, 1) if self.kind == "line" else pw / n
        xs = [L + (i * step if self.kind == "line" else i * step + step / 2) for i in range(n)]
        if self.kind == "line":
            poly = QPolygonF([QPointF(x, y(v)) for x, (_, v) in zip(xs, self.points)])
            area = QPolygonF([QPointF(xs[0], T + ph)] + [poly.at(i) for i in range(poly.count())] + [QPointF(xs[-1], T + ph)])
            fill = QColor(self.color); fill.setAlpha(40); p.setPen(Qt.NoPen); p.setBrush(fill); p.drawPolygon(area)
            p.setBrush(Qt.NoBrush); p.setPen(QPen(self.color, 2.4)); p.drawPolyline(poly)
            p.setBrush(self.color)
            for x, (_, v) in zip(xs, self.points): p.drawEllipse(QPointF(x, y(v)), 3.5, 3.5)
        else:
            bw = max(4, step * 0.6); zero = y(0)
            for x, (_, v) in zip(xs, self.points):
                col = QColor("#C0392B") if v > 0 else QColor("#1E7B4A")   # fuel up = red, down = green
                p.setPen(Qt.NoPen); p.setBrush(col)
                p.drawRect(QRectF(x - bw / 2, min(y(v), zero), bw, abs(zero - y(v))))
        p.setPen(QColor("#64748B")); f.setPointSize(8); p.setFont(f)
        every = max(1, n // 8)
        for i in range(0, n, every):
            p.drawText(QRectF(xs[i] - 40, h - B + 6, 80, 16), Qt.AlignHCenter, self.points[i][0])
        p.setPen(QColor("#16244A")); f.setBold(True); f.setPointSize(10); p.setFont(f)
        lv = self.points[-1][1]
        p.drawText(QRectF(w - 260, 12, 240, 20), Qt.AlignRight, f"Latest: {lv:,.2f}" if abs(lv) < 1000 else f"Latest: {lv:,.0f}")


class ChartSlideshow(QFrame):
    def __init__(self):
        super().__init__(); self.setObjectName("Card")
        v = QVBoxLayout(self); v.setContentsMargins(12, 10, 12, 10); v.setSpacing(6)
        self.stack = QStackedWidget()
        self.s_hsd = ChartSlide("HSD Diesel Rate Trend", "New HSD rate (Rs/L) per revision - from workbook", "line", "#0B4F8A")
        self.s_frt = ChartSlide("Total Freight Trend", "Total freight (Rs/Ton) per revision - from workbook", "line", "#1E7B4A")
        self.s_chg = ChartSlide("HSD Change per Revision", "New - Old HSD (Rs/L): red = increase, green = decrease", "bar")
        for sl in (self.s_hsd, self.s_frt, self.s_chg): self.stack.addWidget(sl)
        v.addWidget(self.stack, 1)
        nav = QHBoxLayout(); nav.addStretch(1)
        self.btn_prev = QPushButton("◀"); self.btn_next = QPushButton("▶")
        for b in (self.btn_prev, self.btn_next): b.setFixedWidth(40); b.setCursor(Qt.PointingHandCursor)
        self.dots = QLabel(); self.dots.setStyleSheet("color:#0B4F8A;font-size:16px;padding:0 8px;")
        nav.addWidget(self.btn_prev); nav.addWidget(self.dots); nav.addWidget(self.btn_next); nav.addStretch(1)
        v.addLayout(nav)
        self.btn_prev.clicked.connect(lambda: self.go(-1)); self.btn_next.clicked.connect(lambda: self.go(1))
        self.timer = QTimer(self); self.timer.setInterval(9000); self.timer.timeout.connect(lambda: self.go(1)); self.timer.start()
        self._dots()
    def go(self, d):
        self.stack.setCurrentIndex((self.stack.currentIndex() + d) % self.stack.count()); self._dots()
    def _dots(self):
        i = self.stack.currentIndex()
        self.dots.setText(" ".join("●" if k == i else "○" for k in range(self.stack.count())))
    def load(self, hsd_rows, frt_rows):
        fm = lambda d: d.strftime("%d-%b")
        h = [(fm(r.start), float(r.new_rate)) for r in hsd_rows if r.start and r.new_rate]
        f = [(fm(r.start), float(r.total_freight)) for r in frt_rows if r.start and r.total_freight]
        c = [(fm(r.start), float(r.new_rate) - float(r.old_rate)) for r in hsd_rows if r.start and r.new_rate and r.old_rate]
        self.s_hsd.set_points(h[-30:]); self.s_frt.set_points(f[-30:]); self.s_chg.set_points(c[-30:])


class DashboardScreen(QWidget):
    def __init__(self, db):
        super().__init__(); self.db = db
        v = QVBoxLayout(self); v.setContentsMargins(20, 16, 20, 20); v.setSpacing(14)
        grid = QGridLayout(); grid.setHorizontalSpacing(12); grid.setVerticalSpacing(12)
        self.c_diesel = KpiCard("Current HSD Diesel", "—", sub="PSO official")
        self.c_market = KpiCard("Market Base Rate", "—", sub="Approved")
        self.c_retail = KpiCard("Retail Rate", "—", sub="Approved")
        self.c_curr = KpiCard("Current Combined", "—", sub="Implemented")
        self.c_rec = KpiCard("Recommended Freight", "—")
        self.c_imp = KpiCard("Impact vs Current", "—")
        grid.addWidget(self.c_diesel, 0, 0); grid.addWidget(self.c_market, 0, 1)
        grid.addWidget(self.c_retail, 0, 2); grid.addWidget(self.c_curr, 1, 0)
        grid.addWidget(self.c_rec, 1, 1); grid.addWidget(self.c_imp, 1, 2)
        v.addLayout(grid)
        self.charts = ChartSlideshow(); v.addWidget(self.charts, 1)
        self.refresh()
    def refresh(self):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists():
            self.c_diesel.set_sub("Set workbook in Settings"); return
        try:
            s = read_settings(Path(wb)); calc = calculate(s.last_diesel_rate, s)
        except Exception as e:
            self.db.log("dashboard", "warn", f"Read failed: {e}"); return
        self.c_diesel.set_value(f"Rs {s.last_diesel_rate:.2f}/L")
        self.c_diesel.set_sub(s.last_diesel_date.strftime("%d-%b-%Y")
                               if s.last_diesel_date else "—")
        self.c_market.set_value(f"Rs {s.market_rate:,.0f}/T")
        self.c_retail.set_value(f"Rs {s.retail_rate:,.0f}/T")
        self.c_curr.set_value(f"Rs {s.current_total:,.0f}/T")
        self.c_rec.set_value(f"Rs {calc.recommended:,.0f}/T")
        self.c_rec.set_delta(f"Delta {money_gap(calc.recommended - s.current_total)}",
                              positive=calc.recommended <= s.current_total)
        self.c_imp.set_value(money_gap(calc.impact))
        self.c_imp.set_delta("Under-recovery" if calc.impact < 0 else "Over-recovery",
                              positive=calc.impact >= 0)
        try: self.charts.load(read_hsd(Path(wb)), read_freight(Path(wb)))
        except Exception as e: self.db.log("dashboard", "warn", f"Chart data failed: {e}")


class FreightDialog(QDialog):
    def __init__(self, parent=None, initial_data=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Freight Rate" if initial_data else "Add Freight Rate")
        self.resize(460, 480)
        self.initial_data = initial_data or {}
        v = QVBoxLayout(self); v.setSpacing(12); v.setContentsMargins(20, 20, 20, 20)
        form = QFormLayout(); form.setSpacing(10)
        
        self.dt_start = QDateEdit(); self.dt_start.setCalendarPopup(True)
        st = self.initial_data.get("start") or date.today()
        self.dt_start.setDate(QDate(st.year, st.month, st.day))
        form.addRow("Effective Start Date:", self.dt_start)

        self.dt_end = QDateEdit(); self.dt_end.setCalendarPopup(True)
        en = self.initial_data.get("end") or date.today()
        self.dt_end.setDate(QDate(en.year, en.month, en.day))
        form.addRow("End Date:", self.dt_end)

        self.sp_old_mkt = QDoubleSpinBox(); self.sp_old_mkt.setRange(0, 500000); self.sp_old_mkt.setDecimals(2)
        self.sp_old_mkt.setValue(float(self.initial_data.get("old_market") or 0))
        form.addRow("Old Market Rate:", self.sp_old_mkt)

        self.sp_new_mkt = QDoubleSpinBox(); self.sp_new_mkt.setRange(0, 500000); self.sp_new_mkt.setDecimals(2)
        self.sp_new_mkt.setValue(float(self.initial_data.get("new_market") or 0))
        form.addRow("New Market Rate:", self.sp_new_mkt)

        self.sp_old_ret = QDoubleSpinBox(); self.sp_old_ret.setRange(0, 500000); self.sp_old_ret.setDecimals(2)
        self.sp_old_ret.setValue(float(self.initial_data.get("old_retail") or 0))
        form.addRow("Old Retail Rate:", self.sp_old_ret)

        self.sp_new_ret = QDoubleSpinBox(); self.sp_new_ret.setRange(0, 500000); self.sp_new_ret.setDecimals(2)
        self.sp_new_ret.setValue(float(self.initial_data.get("new_retail") or 0))
        form.addRow("New Retail Rate:", self.sp_new_ret)

        self.sp_total = QDoubleSpinBox(); self.sp_total.setRange(0, 500000); self.sp_total.setDecimals(2)
        self.sp_total.setValue(float(self.initial_data.get("total_freight") or 0) or self._auto_total())
        form.addRow("Total Freight:", self.sp_total)

        self.sp_diesel_rate = QDoubleSpinBox(); self.sp_diesel_rate.setRange(0, 5000); self.sp_diesel_rate.setDecimals(2)
        self.sp_diesel_rate.setValue(float(self.initial_data.get("diesel_rate") or 0))
        form.addRow("Diesel Rate (Rs/L):", self.sp_diesel_rate)

        self.txt_remarks = QLineEdit(); self.txt_remarks.setText(str(self.initial_data.get("remarks") or ""))
        form.addRow("Remarks:", self.txt_remarks)

        self.sp_new_mkt.valueChanged.connect(self._auto_calc_total)
        self.sp_new_ret.valueChanged.connect(self._auto_calc_total)
        self.sp_old_ret.valueChanged.connect(self._auto_calc_total)

        v.addLayout(form)
        btns = QHBoxLayout(); btns.addStretch(1)
        btn_cancel = QPushButton("Cancel"); btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Save"); btn_save.setObjectName("PrimaryBtn"); btn_save.clicked.connect(self.accept)
        btns.addWidget(btn_cancel); btns.addWidget(btn_save)
        v.addLayout(btns)

    def _auto_total(self):
        # Workbook rule: retail continues at New Retail when set, else Old Retail
        # (e.g. Sr 25: New Market 3128 + Old Retail 575 = Total 3703).
        retail = self.sp_new_ret.value() if self.sp_new_ret.value() > 0 else self.sp_old_ret.value()
        return self.sp_new_mkt.value() + retail

    def _auto_calc_total(self):
        self.sp_total.setValue(self._auto_total())

    def get_data(self):
        qd_s = self.dt_start.date(); st = date(qd_s.year(), qd_s.month(), qd_s.day())
        qd_e = self.dt_end.date(); en = date(qd_e.year(), qd_e.month(), qd_e.day())
        om = self.sp_old_mkt.value(); nm = self.sp_new_mkt.value()
        inc_m = nm - om; pct_m = (inc_m / om) if om else 0.0
        ort = self.sp_old_ret.value(); nrt = self.sp_new_ret.value()
        inc_r = nrt - ort; pct_r = (inc_r / ort) if ort else 0.0
        return {
            "start": st, "end": en,
            "old_market": om, "inc_mkt": inc_m, "pct_mkt": pct_m, "new_market": nm,
            "old_retail": ort, "inc_ret": inc_r, "pct_ret": pct_r, "new_retail": nrt,
            "total_freight": self.sp_total.value(),
            "diesel_rate": self.sp_diesel_rate.value(),
            "remarks": self.txt_remarks.text().strip()
        }


class FuelDialog(QDialog):
    def __init__(self, parent=None, initial_data=None):
        super().__init__(parent)
        self.setWindowTitle("Edit HSD Fuel Rate" if initial_data else "Add HSD Fuel Rate")
        self.resize(440, 360)
        self.initial_data = initial_data or {}
        v = QVBoxLayout(self); v.setSpacing(12); v.setContentsMargins(20, 20, 20, 20)
        form = QFormLayout(); form.setSpacing(10)

        self.dt_start = QDateEdit(); self.dt_start.setCalendarPopup(True)
        st = self.initial_data.get("start") or date.today()
        self.dt_start.setDate(QDate(st.year, st.month, st.day))
        form.addRow("Effective Start Date:", self.dt_start)

        self.dt_end = QDateEdit(); self.dt_end.setCalendarPopup(True)
        en = self.initial_data.get("end") or date.today()
        self.dt_end.setDate(QDate(en.year, en.month, en.day))
        form.addRow("Effective End Date:", self.dt_end)

        self.sp_old_rate = QDoubleSpinBox(); self.sp_old_rate.setRange(0, 5000); self.sp_old_rate.setDecimals(2)
        self.sp_old_rate.setValue(float(self.initial_data.get("old_rate") or 0))
        form.addRow("Old Diesel Rate (Rs/L):", self.sp_old_rate)

        self.sp_new_rate = QDoubleSpinBox(); self.sp_new_rate.setRange(0, 5000); self.sp_new_rate.setDecimals(2)
        self.sp_new_rate.setValue(float(self.initial_data.get("new_rate") or 0))
        form.addRow("New Diesel Rate (Rs/L):", self.sp_new_rate)

        self.lbl_diff = QLabel("Difference: 0.00 (0.00%)")
        self.lbl_diff.setStyleSheet("font-weight:600;color:#0B4F8A;")
        form.addRow("Calculated Impact:", self.lbl_diff)

        self.txt_remarks = QLineEdit(); self.txt_remarks.setText(str(self.initial_data.get("remarks") or "Manual entry"))
        form.addRow("Remarks / Source:", self.txt_remarks)

        self.sp_old_rate.valueChanged.connect(self._update_diff)
        self.sp_new_rate.valueChanged.connect(self._update_diff)
        self._update_diff()

        v.addLayout(form)
        btns = QHBoxLayout(); btns.addStretch(1)
        btn_cancel = QPushButton("Cancel"); btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Save"); btn_save.setObjectName("PrimaryBtn"); btn_save.clicked.connect(self.accept)
        btns.addWidget(btn_cancel); btns.addWidget(btn_save)
        v.addLayout(btns)

    def _update_diff(self):
        o = self.sp_old_rate.value(); n = self.sp_new_rate.value()
        diff = n - o; pct = (diff / o * 100) if o else 0.0
        sign = "+" if diff > 0 else ""
        self.lbl_diff.setText(f"{sign}{diff:.2f} Rs/L ({sign}{pct:.2f}%)")

    def get_data(self):
        qd_s = self.dt_start.date(); st = date(qd_s.year(), qd_s.month(), qd_s.day())
        qd_e = self.dt_end.date(); en = date(qd_e.year(), qd_e.month(), qd_e.day())
        return {
            "start": st, "end": en,
            "old_rate": self.sp_old_rate.value(),
            "new_rate": self.sp_new_rate.value(),
            "remarks": self.txt_remarks.text().strip()
        }


class FreightScreen(QWidget):
    def __init__(self, db):
        super().__init__(); self.db = db
        v = QVBoxLayout(self); v.setContentsMargins(20, 16, 20, 20); v.setSpacing(12)
        top = QHBoxLayout()
        t = QLabel("Freight Rate History"); t.setObjectName("SectionTitle")
        top.addWidget(t); top.addStretch(1)

        self.btn_add = QPushButton("➕ Add Freight"); self.btn_add.setObjectName("PrimaryBtn")
        self.btn_edit = QPushButton("✏️ Edit Selected"); self.btn_edit.setEnabled(False)
        self.btn_del = QPushButton("🗑️ Delete Selected"); self.btn_del.setObjectName("DangerBtn"); self.btn_del.setEnabled(False)
        self.btn_refresh = QPushButton("🔄 Refresh")

        top.addWidget(self.btn_add); top.addWidget(self.btn_edit); top.addWidget(self.btn_del); top.addWidget(self.btn_refresh)
        v.addLayout(top)

        self.table = QTableWidget(0, 12)
        self.table.setHorizontalHeaderLabels(["Start", "End", "Old Market", "INC",
            "%", "New Market", "Old Retail", "INC Retail", "New Retail",
            "Total Freight", "Diesel Rate", "Remarks"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setAlternatingRowColors(True)
        v.addWidget(self.table)

        self.table.itemSelectionChanged.connect(self._on_select)
        self.btn_add.clicked.connect(self._add)
        self.btn_edit.clicked.connect(self._edit)
        self.btn_del.clicked.connect(self._delete)
        self.btn_refresh.clicked.connect(self.refresh)
        self.cached_rows = []
        self.refresh()

    def _on_select(self):
        has_sel = len(self.table.selectedItems()) > 0
        self.btn_edit.setEnabled(has_sel)
        self.btn_del.setEnabled(has_sel)

    def refresh(self):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists(): return
        try: self.cached_rows = read_freight(Path(wb))
        except Exception as e: self.db.log("freight", "warn", str(e)); return
        self.table.setRowCount(len(self.cached_rows))
        for i, r in enumerate(self.cached_rows):
            def s(x): return "" if x is None else str(x)
            def f(x, d=0): return "" if x is None else f"{x:,.{d}f}"
            vals = [s(r.start), s(r.end), f(r.old_market), f(r.inc),
                    f(r.percent, 4), f(r.new_market), f(r.old_retail),
                    f(r.inc_retail), f(r.new_retail), f(r.total_freight),
                    f(r.diesel_rate, 2), r.remarks]
            for c, val in enumerate(vals):
                item = QTableWidgetItem(val)
                if c == 0: item.setData(Qt.UserRole, r.row_num)
                self.table.setItem(i, c, item)
        self._on_select()

    def _add(self):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists():
            QMessageBox.warning(self, "No Workbook", "Please configure workbook in Settings.")
            return
        latest = self.cached_rows[-1] if self.cached_rows else None
        init = {
            "start": date.today(), "end": date.today(),
            "old_market": latest.new_market if latest else 0,
            "new_market": latest.new_market if latest else 0,
            "old_retail": latest.new_retail if latest else 0,
            "new_retail": latest.new_retail if latest else 0,
            "total_freight": latest.total_freight if latest else 0,
            "diesel_rate": latest.diesel_rate if latest else 0,
            "remarks": "Manual addition"
        }
        dlg = FreightDialog(self, initial_data=init)
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            try:
                save_freight_row_to_workbook(wb, data)
                self.db.log("freight", "info", f"Added freight record effective {data['start']} (Total: {data['total_freight']})")
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Save Error", f"Failed to save to workbook:\n{e}")

    def _edit(self):
        r_idx = self.table.currentRow()
        if r_idx < 0 or r_idx >= len(self.cached_rows): return
        wb = self.db.get("workbook_path", "")
        r = self.cached_rows[r_idx]
        init = {
            "start": r.start, "end": r.end,
            "old_market": r.old_market or 0, "new_market": r.new_market or 0,
            "old_retail": r.old_retail or 0, "new_retail": r.new_retail or 0,
            "total_freight": r.total_freight or 0,
            "diesel_rate": r.diesel_rate or 0,
            "remarks": r.remarks
        }
        dlg = FreightDialog(self, initial_data=init)
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            try:
                save_freight_row_to_workbook(wb, data, edit_row_idx=r.row_num)
                self.db.log("freight", "info", f"Edited freight record row {r.row_num}")
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Edit Error", f"Failed to update workbook:\n{e}")

    def _delete(self):
        r_idx = self.table.currentRow()
        if r_idx < 0 or r_idx >= len(self.cached_rows): return
        r = self.cached_rows[r_idx]
        ans = QMessageBox.question(self, "Confirm Delete",
            f"Are you sure you want to delete freight record for {r.start} (Total Rs {r.total_freight})?",
            QMessageBox.Yes | QMessageBox.No)
        if ans == QMessageBox.Yes:
            wb = self.db.get("workbook_path", "")
            try:
                delete_freight_row_from_workbook(wb, r.row_num)
                self.db.log("freight", "info", f"Deleted freight record row {r.row_num}")
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Delete Error", f"Failed to delete row:\n{e}")


class FuelScreen(QWidget):
    def __init__(self, db):
        super().__init__(); self.db = db
        v = QVBoxLayout(self); v.setContentsMargins(20, 16, 20, 20); v.setSpacing(12)
        top = QHBoxLayout()
        t = QLabel("HSD Diesel Rate History"); t.setObjectName("SectionTitle")
        top.addWidget(t); top.addStretch(1)

        self.btn_add = QPushButton("➕ Add Fuel Rate"); self.btn_add.setObjectName("PrimaryBtn")
        self.btn_edit = QPushButton("✏️ Edit Selected"); self.btn_edit.setEnabled(False)
        self.btn_del = QPushButton("🗑️ Delete Selected"); self.btn_del.setObjectName("DangerBtn"); self.btn_del.setEnabled(False)
        self.btn_refresh = QPushButton("🔄 Refresh")

        top.addWidget(self.btn_add); top.addWidget(self.btn_edit); top.addWidget(self.btn_del); top.addWidget(self.btn_refresh)
        v.addLayout(top)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels(["Effective", "End", "Old Rate",
            "New Rate", "Change", "%", "Remarks", "Action"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.Stretch)
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setAlternatingRowColors(True)
        v.addWidget(self.table)

        self.table.itemSelectionChanged.connect(self._on_select)
        self.btn_add.clicked.connect(self._add)
        self.btn_edit.clicked.connect(self._edit)
        self.btn_del.clicked.connect(self._delete)
        self.btn_refresh.clicked.connect(self.refresh)
        self.cached_rows = []
        self.refresh()

    def _on_select(self):
        has_sel = len(self.table.selectedItems()) > 0
        self.btn_edit.setEnabled(has_sel)
        self.btn_del.setEnabled(has_sel)

    def refresh(self):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists(): return
        try: self.cached_rows = read_hsd(Path(wb))
        except Exception as e: self.db.log("fuel", "warn", str(e)); return
        self.table.setRowCount(len(self.cached_rows))
        for i, r in enumerate(self.cached_rows):
            def s(x): return "" if x is None else str(x)
            def f(x, d=2): return "" if x is None else f"{x:,.{d}f}"
            vals = [s(r.start), s(r.end), f(r.old_rate), f(r.new_rate), f(r.inc), f(r.percent, 4), r.remarks]
            for c, val in enumerate(vals):
                item = QTableWidgetItem(val)
                if c == 0: item.setData(Qt.UserRole, r.row_num)
                self.table.setItem(i, c, item)
            self.table.setCellWidget(i, 7, self._action_widget(i))
        self._on_select()

    def _action_widget(self, i):
        w = QWidget(); h = QHBoxLayout(w)
        h.setContentsMargins(2, 0, 2, 0); h.setSpacing(4)
        be = QPushButton("Edit"); be.setObjectName("RowEditBtn"); be.setFixedSize(46, 24)
        bd = QPushButton("Delete"); bd.setObjectName("RowDelBtn"); bd.setFixedSize(52, 24)
        be.setToolTip("Edit this HSD entry")
        bd.setToolTip("Delete this HSD entry")
        be.clicked.connect(lambda _=False, idx=i: self._edit_row(idx))
        bd.clicked.connect(lambda _=False, idx=i: self._delete_row(idx))
        h.addWidget(be); h.addWidget(bd); h.addStretch(1)
        return w

    def _add(self):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists():
            QMessageBox.warning(self, "No Workbook", "Please configure workbook in Settings.")
            return
        latest = self.cached_rows[-1] if self.cached_rows else None
        init = {
            "start": date.today(), "end": date.today(),
            "old_rate": latest.new_rate if latest else 0,
            "new_rate": latest.new_rate if latest else 0,
            "remarks": "Manual addition"
        }
        dlg = FuelDialog(self, initial_data=init)
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            try:
                save_hsd_row_to_workbook(wb, data)
                self.db.log("fuel", "info", f"Added HSD rate {data['new_rate']} effective {data['start']}")
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Save Error", f"Failed to save to workbook:\n{e}")

    def _edit(self):
        self._edit_row(self.table.currentRow())

    def _edit_row(self, r_idx):
        if r_idx < 0 or r_idx >= len(self.cached_rows): return
        wb = self.db.get("workbook_path", "")
        r = self.cached_rows[r_idx]
        init = {
            "start": r.start, "end": r.end,
            "old_rate": r.old_rate or 0, "new_rate": r.new_rate or 0,
            "remarks": r.remarks
        }
        dlg = FuelDialog(self, initial_data=init)
        if dlg.exec() == QDialog.Accepted:
            data = dlg.get_data()
            try:
                save_hsd_row_to_workbook(wb, data, edit_row_idx=r.row_num)
                self.db.log("fuel", "info", f"Edited HSD rate row {r.row_num}")
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Edit Error", f"Failed to update workbook:\n{e}")

    def _delete(self):
        self._delete_row(self.table.currentRow())

    def _delete_row(self, r_idx):
        if r_idx < 0 or r_idx >= len(self.cached_rows): return
        r = self.cached_rows[r_idx]
        ans = QMessageBox.question(self, "Confirm Delete",
            f"Are you sure you want to delete HSD rate for {r.start} ({r.new_rate} Rs/L)?",
            QMessageBox.Yes | QMessageBox.No)
        if ans == QMessageBox.Yes:
            wb = self.db.get("workbook_path", "")
            try:
                delete_hsd_row_from_workbook(wb, r.row_num)
                self.db.log("fuel", "info", f"Deleted HSD rate row {r.row_num}")
                self.refresh()
            except Exception as e:
                QMessageBox.critical(self, "Delete Error", f"Failed to delete row:\n{e}")


class CalculatorScreen(QWidget):
    def __init__(self, db):
        super().__init__(); self.db = db
        v = QVBoxLayout(self); v.setContentsMargins(20, 16, 20, 20); v.setSpacing(14)

        t_row = QHBoxLayout()
        t = QLabel("HSD & Freight Calculator"); t.setObjectName("SectionTitle")
        sub = QLabel("Exact formula — click Calculate or Save this entry to send to tables")
        sub.setStyleSheet("color:#64748B;font-size:12px;margin-left:12px;")
        t_row.addWidget(t); t_row.addWidget(sub); t_row.addStretch(1)
        v.addLayout(t_row)

        box_ctrl = QGroupBox("Calculator Controls"); lay_ctrl = QVBoxLayout(box_ctrl)
        grid_ctrl = QGridLayout(); grid_ctrl.setHorizontalSpacing(14); grid_ctrl.setVerticalSpacing(10)

        grid_ctrl.addWidget(QLabel("Old HSD Date:"), 0, 0)
        self.c_old_date = QDateEdit(); self.c_old_date.setCalendarPopup(True)
        grid_ctrl.addWidget(self.c_old_date, 1, 0)

        grid_ctrl.addWidget(QLabel("Old HSD (auto):"), 0, 1)
        self.c_old_hsd = QDoubleSpinBox(); self.c_old_hsd.setRange(0, 5000); self.c_old_hsd.setDecimals(2)
        grid_ctrl.addWidget(self.c_old_hsd, 1, 1)

        grid_ctrl.addWidget(QLabel("Current HSD Date:"), 0, 2)
        self.c_new_date = QDateEdit(); self.c_new_date.setCalendarPopup(True)
        grid_ctrl.addWidget(self.c_new_date, 1, 2)

        grid_ctrl.addWidget(QLabel("Current HSD:"), 0, 3)
        self.c_new_hsd = QDoubleSpinBox(); self.c_new_hsd.setRange(0, 5000); self.c_new_hsd.setDecimals(2)
        grid_ctrl.addWidget(self.c_new_hsd, 1, 3)

        grid_ctrl.addWidget(QLabel("Freight Effective From:"), 2, 0)
        self.c_eff_date = QDateEdit(); self.c_eff_date.setCalendarPopup(True)
        grid_ctrl.addWidget(self.c_eff_date, 3, 0)

        grid_ctrl.addWidget(QLabel("Old Freight:"), 2, 1)
        self.c_old_freight = QDoubleSpinBox(); self.c_old_freight.setRange(0, 100000); self.c_old_freight.setDecimals(0)
        grid_ctrl.addWidget(self.c_old_freight, 3, 1)

        grid_ctrl.addWidget(QLabel("Impact %:"), 2, 2)
        self.c_impact_pct = QDoubleSpinBox(); self.c_impact_pct.setRange(0, 100); self.c_impact_pct.setValue(50.0); self.c_impact_pct.setDecimals(2)
        grid_ctrl.addWidget(self.c_impact_pct, 3, 2)

        grid_ctrl.addWidget(QLabel("Actual Freight (MLCF):"), 2, 3)
        self.c_actual_freight = QDoubleSpinBox(); self.c_actual_freight.setRange(0, 100000); self.c_actual_freight.setDecimals(0)
        grid_ctrl.addWidget(self.c_actual_freight, 3, 3)

        lay_ctrl.addLayout(grid_ctrl)

        btn_bar = QHBoxLayout()
        self.btn_calc = QPushButton("⚡ Calculate"); self.btn_calc.setObjectName("PrimaryBtn")
        self.btn_calc.setCursor(Qt.PointingHandCursor)
        self.btn_save_entry = QPushButton("💾 Save this entry"); self.btn_save_entry.setObjectName("SecondaryBtn")
        self.btn_save_entry.setCursor(Qt.PointingHandCursor)
        self.btn_reset = QPushButton("🔄 Reset / Sync Latest")
        self.btn_reset.setCursor(Qt.PointingHandCursor)

        self.btn_print = QPushButton("🖨 Print"); self.btn_print.setCursor(Qt.PointingHandCursor)
        btn_bar.addWidget(self.btn_calc); btn_bar.addWidget(self.btn_save_entry); btn_bar.addWidget(self.btn_print); btn_bar.addWidget(self.btn_reset)
        btn_bar.addStretch(1)
        lay_ctrl.addLayout(btn_bar)
        v.addWidget(box_ctrl)

        kpi_row = QHBoxLayout()
        self.k_diff = KpiCard("HSD Difference", "—")
        self.k_pct = KpiCard("HSD Change %", "—")
        self.k_impact = KpiCard("Impact %", "50%")
        self.k_expected = KpiCard("Expected Freight", "—")
        kpi_row.addWidget(self.k_diff); kpi_row.addWidget(self.k_pct)
        kpi_row.addWidget(self.k_impact); kpi_row.addWidget(self.k_expected)
        v.addLayout(kpi_row)

        res_layout = QHBoxLayout()

        card_src = QFrame(); card_src.setObjectName("Card")
        lay_src = QVBoxLayout(card_src); lay_src.setContentsMargins(16, 14, 16, 14); lay_src.setSpacing(8)
        head_src = QLabel("Result"); head_src.setObjectName("CardTitle")
        lay_src.addWidget(head_src)
        self.lbl_src_eff = QLabel(""); self.lbl_src_eff.hide()
        self.view_src = QTextBrowser(); self.view_src.setFrameShape(QFrame.NoFrame)
        self.view_src.setMinimumHeight(470); lay_src.addWidget(self.view_src)
        res_layout.addWidget(card_src, 1)

        card_dtl = QFrame(); card_dtl.setObjectName("Card")
        lay_dtl = QVBoxLayout(card_dtl); lay_dtl.setContentsMargins(16, 14, 16, 14); lay_dtl.setSpacing(8)
        head_dtl = QLabel("Result"); head_dtl.setObjectName("CardTitle")
        lay_dtl.addWidget(head_dtl)

        self.view_dtl = QTextBrowser(); self.view_dtl.setFrameShape(QFrame.NoFrame)
        self.view_dtl.setMinimumHeight(470); lay_dtl.addWidget(self.view_dtl)
        res_layout.addWidget(card_dtl, 1)

        v.addLayout(res_layout)

        self.btn_calc.clicked.connect(self.calculate)
        self.btn_save_entry.clicked.connect(self.save_entry)
        self.btn_print.clicked.connect(self.print_html)
        self.btn_reset.clicked.connect(self.sync_from_workbook)
        self.c_old_date.dateChanged.connect(self._on_old_date_changed)

        self.sync_from_workbook()

    @staticmethod
    def compute(o, n, f, a, impact_pct):
        """Full-precision business formula. Rounding is display-only."""
        d = n - o
        p = d / o * 100.0
        imp = p * impact_pct / 100.0
        er = f * imp / 100.0
        en = f + er
        diff = (a - en) if a else None
        return d, p, imp, er, en, diff

    def _validate(self):
        o = self.c_old_hsd.value(); n = self.c_new_hsd.value(); f = self.c_old_freight.value()
        if o <= 0: return "Old HSD is missing or zero."
        if n <= 0: return "Current HSD is missing or zero."
        if f <= 0: return "Old Freight is missing or zero."
        if self.c_old_date.date() > self.c_new_date.date():
            return "Old HSD Date is after Current HSD Date."
        return None

    def calculate(self, silent=False):
        msg = self._validate()
        if msg:
            if not silent: QMessageBox.information(self, "Inputs Required", msg)
            return False
        o = self.c_old_hsd.value(); n = self.c_new_hsd.value(); f = self.c_old_freight.value()
        impact_pct = self.c_impact_pct.value(); a = self.c_actual_freight.value()
        d, p, imp, er, en, diff = self.compute(o, n, f, a, impact_pct)

        sign = "+" if d > 0 else ""
        self.k_diff.set_value(f"{sign}Rs {d:.2f}/L")
        self.k_pct.set_value(f"{sign}{p:.2f}%")
        self.k_impact.set_value(f"{impact_pct:g}%")
        self.k_expected.set_value(f"Rs {en:,.0f}/T")

        self.view_src.setHtml(self._html_source(o, n, f, a, impact_pct, d, p, imp, er, en))
        self.view_dtl.setHtml(self._html_detail(o, n, a, impact_pct, d, p, imp, er, en, diff))
        return True

    def _dstr(self, qd): return qd.toString("dd-MMM-yy")

    def _html_source(self, o, n, f, a, impact_pct, d, p, imp, er, en):
        # Same rows/colours as the HTML reference "source-sheet"; rounding is display-only.
        eff = self._dstr(self.c_eff_date.date()); od = self._dstr(self.c_old_date.date()); nd = self._dstr(self.c_new_date.date())
        inc_r = round(er); new_retail = round(f + inc_r)
        cell = "border-bottom:1px solid #777; padding:6px 8px; font-size:15px;"
        def row(desc, val, extra="", style=""):
            return (f"<tr{style}><td style='{cell} border-right:1px solid #777; {extra}'>{desc}</td>"
                    f"<td align='center' style='{cell} {extra}'>{val}</td></tr>")
        link = "color:#4A73A7;text-decoration:underline;font-weight:bold;"
        orange = "color:#E77D25;font-weight:bold;"
        black = " bgcolor='#050505'"; bw = "color:#ffffff;font-weight:bold;"
        return f"""<table width='100%' cellspacing='0' cellpadding='0' style='border:2px solid #1d1d1d; background:#fff; font-family:Arial;'>
<tr><td colspan='2' align='center' bgcolor='#C7E1B6' style='font-size:18px;font-weight:bold;padding:7px;border-bottom:2px solid #111;'>BGL Freight impact</td></tr>
<tr><td bgcolor='#FFF900' style='font-size:15px;font-weight:bold;padding:7px 8px;border-bottom:2px solid #111;'>New FREIGHT EFFECTIVE FROM</td>
<td bgcolor='#FFF900' align='right' style='font-size:15px;font-weight:bold;padding:7px 8px;border-bottom:2px solid #111;color:#E33424;'>{eff}</td></tr>
<tr><td colspan='2' align='center' style='font-size:21px;font-weight:bold;padding:8px;border-bottom:2px solid #111;'>Diesel Price impact on Freight</td></tr>
{row("<b>Description</b>", "<b>Value</b>")}
{row(f"Old Diesel Price &nbsp;<span style='{link}'>{od}&nbsp; PKR/LTR</span>", f"{o:.2f}")}
{row("Diesel Increase (PKR/Ltr)", f"{d:.2f}")}
{row(f"New Diesel Price &nbsp;<span style='{link}'>{nd}&nbsp; PKR /LTR</span>", f"{n:.2f}")}
{row("% Increase in Diesel Price", f"<span style='{orange}'>{p:.2f}%</span>")}
{row(f"Impact Transferred <span style='{link}'>({impact_pct:g}%)</span>", f"<span style='{orange}'>{round(imp)}%</span>")}
{row("Old Rates <span style='font-size:12px'>(before change in fuel price)</span>", f"{round(f):,}")}
{row(f"Freight Increase <span style='{orange}'>({round(imp)}%)</span>", f"{inc_r:,}")}
{row("New Retail Freight", f"{new_retail:,}", bw, black)}
{row("MLCF Announcement rate", f"{round(a):,}" if a else "-", bw, black)}
</table>"""

    def _html_detail(self, o, n, a, impact_pct, d, p, imp, er, en, diff):
        navy, green, orange, red = "#16244A", "#1E7B4A", "#E77D25", "#E00000"
        m = lambda x: f"{x:,.2f}"
        def r(label, val, col=None):
            c = f"color:{col};" if col else ""
            return (f"<tr><td style='padding:9px 0;font-size:14px;font-weight:bold;color:{navy};'>{label}</td>"
                    f"<td align='right' style='padding:9px 0;font-size:14px;font-weight:bold;font-family:Consolas,monospace;{c}'>{val}</td></tr>")
        sep = "<tr><td colspan='2' style='border-top:2px dotted #B8C0CC;font-size:2px;'>&nbsp;</td></tr>"
        sign = "+" if d > 0 else ""
        dcol = None if diff is None else (green if diff >= 0 else red)
        return f"""<table width='100%' cellspacing='0' cellpadding='0' style='border:1px solid #B8C0CC;'>
<tr><td colspan='2' align='center' bgcolor='{navy}' style='color:#fff;font-size:16px;font-weight:bold;padding:6px;'>Result</td></tr>
<tr><td colspan='2'><table width='100%' cellspacing='0' cellpadding='0' style='margin:8px 16px;'>
{r("Old HSD:", m(o))}{r("Current HSD:", m(n))}{r("HSD Difference:", m(d), green)}{sep}
{r("HSD Change:", f"{sign}{p:.2f}%", orange)}{r("Impact %:", f"{sign}{imp:.2f}%", orange)}{sep}
{r("Expected Freight INC/DEC:", m(er), green)}{r("Expected New Freight:", m(en), green)}{sep}
{r("Actual Freight:", m(a) if a else "-")}{sep}
{r("Actual vs Expected Difference:", m(diff) if diff is not None else "-", dcol)}
</table></td></tr></table>"""

    def print_html(self):
        """Print the complete calculator results locally through Qt (no browser/URL)."""
        if not self.calculate():
            return
        from PySide6.QtGui import QTextDocument
        from PySide6.QtPrintSupport import QPrinter, QPrintDialog
        from PySide6.QtCore import QMarginsF
        from PySide6.QtGui import QPageLayout, QPageSize

        # The source and detail widgets use scrolling on screen; printing the
        # widgets would clip their contents. Their full HTML is printed instead.
        # A separate table for each avoids losing the bottom rows on narrow paper.
        o, n = self.c_old_hsd.value(), self.c_new_hsd.value()
        f, actual = self.c_old_freight.value(), self.c_actual_freight.value()
        impact = self.c_impact_pct.value()
        diff_hsd, pct, imp, inc, expected, variance = self.compute(o, n, f, actual, impact)
        source_table = self._html_source(o, n, f, actual, impact,
                                         diff_hsd, pct, imp, inc, expected)
        detail_table = self._html_detail(o, n, actual, impact,
                                        diff_hsd, pct, imp, inc, expected, variance)
        doc = QTextDocument(self)
        doc.setHtml("""<!DOCTYPE html><html><head><meta charset='utf-8'></head>
        <body style='font-family:Arial;color:#16244A;'>
        <h2 style='text-align:center;'>BGL — HSD &amp; Freight Calculator</h2>
        <p style='text-align:center;font-size:10pt;'>Freight Effective From:
        """ + escape(self._dstr(self.c_eff_date.date())) + """</p>
        <h3>Calculator Source Result</h3>""" + source_table + """
        <p style='margin-top:14px;'></p><h3>Detailed Calculation Result</h3>"""
        + detail_table + "</body></html>")
        printer = QPrinter(QPrinter.HighResolution)
        printer.setPageSize(QPageSize(QPageSize.A4))
        printer.setPageOrientation(QPageLayout.Landscape)
        printer.setPageMargins(QMarginsF(12, 12, 12, 12), QPageLayout.Millimeter)
        dialog = QPrintDialog(printer, self)
        dialog.setWindowTitle("Print BGL Calculator Results")
        if dialog.exec() == QDialog.Accepted:
            doc.print_(printer)

    def save_entry(self):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists():
            QMessageBox.warning(self, "No Workbook", "Please configure workbook in Settings.")
            return
        if not self.calculate(): return
        a = self.c_actual_freight.value()
        if a <= 0:
            QMessageBox.warning(self, "Actual Freight Required",
                "Enter the Actual Freight (MLCF). Expected freight is never saved as Actual.")
            return
        ans = QMessageBox.question(self, "Confirm Save",
            "Save this entry to Freight and HSD Fuel history?\n"
            "(An entry with the same date is updated, not duplicated.)",
            QMessageBox.Yes | QMessageBox.No)
        if ans != QMessageBox.Yes: return

        qd = self.c_eff_date.date(); eff_d = date(qd.year(), qd.month(), qd.day())
        qd = self.c_old_date.date(); old_d = date(qd.year(), qd.month(), qd.day())
        qd = self.c_new_date.date(); new_d = date(qd.year(), qd.month(), qd.day())
        o = self.c_old_hsd.value(); n = self.c_new_hsd.value()
        impact_pct = self.c_impact_pct.value()
        wbp = Path(wb)
        try:
            snapshot = create_backup(wbp)
        except Exception as e:
            QMessageBox.critical(self, "Save Failed", f"Could not create backup, nothing saved:\n{e}")
            return
        try:
            hsd_rows = read_hsd(wbp); fr_rows = read_freight(wbp)
            hsd_hit = next((r for r in hsd_rows if r.start == new_d), None)
            fr_hit = next((r for r in fr_rows if r.start == eff_d), None)
            hsd_data = {"start": new_d, "end": new_d, "old_rate": o, "new_rate": n,
                        "remarks": f"From Calculator · {impact_pct:g}% impact"}
            hsd_note = ""
            if hsd_hit is None:
                save_hsd_row_to_workbook(wbp, hsd_data, adjust_prev=False)
            else:   # existing HSD history is never overwritten from the Calculator
                same = abs((hsd_hit.new_rate or 0) - n) < 0.005
                hsd_note = ("\nHSD History already has this date - left unchanged." if same else
                            f"\nHSD History already has {new_d} with Rs {hsd_hit.new_rate} - left unchanged "
                            f"(you entered Rs {n}). Edit it from the Fuel menu if needed.")
            # Market/Retail split is NOT estimated: only the confirmed total is written.
            freight_data = {"start": eff_d, "end": eff_d, "total_freight": a,
                "old_market": None, "inc_mkt": None, "pct_mkt": None, "new_market": None,
                "old_retail": None, "inc_ret": None, "pct_ret": None, "new_retail": None,
                "diesel_rate": n,
                "remarks": f"From Calculator · HSD {old_d} -> {new_d} ({impact_pct:g}% impact)"}
            save_freight_row_to_workbook(wbp, freight_data,
                edit_row_idx=fr_hit.row_num if fr_hit else None, adjust_prev=False)
            self.db.log("calculator", "info", f"Saved calculator entry: HSD {n} Rs/L, Freight {a} Rs/T")
            QMessageBox.information(self, "Saved",
                ("Updated" if fr_hit else "Added") +
                " in the local workbook (Freight" + ("" if hsd_hit else " + HSD Fuel") + "). Backup kept in Backups folder." + hsd_note)
        except Exception as e:
            try: shutil.copy2(snapshot, wbp); rb = "Workbook restored to its state before this save."
            except Exception as e2: rb = f"ROLLBACK FAILED ({e2}). Restore manually from: {snapshot}"
            self.db.log("calculator", "error", f"Save failed: {e}")
            QMessageBox.critical(self, "Save Failed", f"Entry NOT saved.\n{e}\n\n{rb}")

    def sync_from_workbook(self):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists(): return
        try:
            h_rows = read_hsd(Path(wb))
            s = read_settings(Path(wb))
            if h_rows:
                latest_h = h_rows[-1]
                prev_h = h_rows[-2] if len(h_rows) > 1 else None
                # Old date and Old rate come from the same record (no mismatched pair).
                if prev_h and prev_h.start:
                    od = prev_h.end if (prev_h.end and prev_h.end >= prev_h.start) else prev_h.start
                    self.c_old_date.setDate(QDate(od.year, od.month, od.day))
                    self.c_old_hsd.setValue(float(prev_h.new_rate or 0))
                elif latest_h.start:
                    self.c_old_date.setDate(QDate(latest_h.start.year, latest_h.start.month, latest_h.start.day))
                    self.c_old_hsd.setValue(float(latest_h.old_rate or 0))
                if latest_h.start:
                    self.c_new_date.setDate(QDate(latest_h.start.year, latest_h.start.month, latest_h.start.day))
                self.c_new_hsd.setValue(float(latest_h.new_rate or 0))
            today = date.today()
            self.c_eff_date.setDate(QDate(today.year, today.month, today.day))
            self.c_old_freight.setValue(float(s.current_total or 0))   # no hard-coded default
            self.c_actual_freight.setValue(0)                          # Actual must be entered
            self.calculate(silent=True)
        except Exception as e:
            self.db.log("calculator", "warn", f"Sync failed: {e}")

    def refresh(self):
        self.sync_from_workbook()

    def _on_old_date_changed(self, qd):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists(): return
        try:
            t = date(qd.year(), qd.month(), qd.day())
            rate = None
            for r in read_hsd(Path(wb)):            # exact Start/End match first (HTML reference)
                if r.start == t: rate = r.old_rate; break
                if r.end == t: rate = r.new_rate; break
            if rate is None:                         # else date inside an HSD record's range
                for r in read_hsd(Path(wb)):
                    if r.start and r.end and r.start <= t <= r.end: rate = r.new_rate
            if rate:                                 # no match: keep manual value, never invent
                self.c_old_hsd.setValue(float(rate))
            self.calculate(silent=True)
        except Exception:
            pass


class DailyImpactScreen(QWidget):
    def __init__(self, db):
        super().__init__(); self.db = db
        v = QVBoxLayout(self); v.setContentsMargins(20, 16, 20, 20)
        t = QLabel("Daily Impact"); t.setObjectName("SectionTitle"); v.addWidget(t)
        self.table = QTableWidget(0, 11)
        self.table.setHorizontalHeaderLabels(["Date", "Diesel Rs/L", "Current",
            "Mkt d%", "Mkt Impact %", "Calc Market", "Cum %", "Retail Impact %",
            "Calc Retail", "Recommended", "Impact"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        v.addWidget(self.table); self.refresh()
    def refresh(self):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists(): return
        try: rows = list(reversed(read_daily_impact(Path(wb))))
        except Exception as e: self.db.log("daily", "warn", str(e)); return
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            cells = [r.d.strftime("%Y-%m-%d"), f"{r.diesel:.2f}",
                     f"{r.current_rate:,.0f}", f"{r.market_change_pct:.2%}",
                     f"{r.market_impact_pct:.2%}", f"{r.calculated_market:,.0f}",
                     f"{r.cumulative_change_pct:.2%}", f"{r.retail_impact_pct:.2%}",
                     f"{r.calculated_retail:,.0f}", f"{r.recommended:,.0f}",
                     f"{r.impact:,.0f}"]
            for c, val in enumerate(cells):
                self.table.setItem(i, c, QTableWidgetItem(val))


class ReportsScreen(QWidget):
    def __init__(self, db):
        super().__init__(); self.db = db
        v = QVBoxLayout(self); v.setContentsMargins(20, 16, 20, 20); v.setSpacing(14)
        t = QLabel("Reports"); t.setObjectName("SectionTitle"); v.addWidget(t)
        b1 = QGroupBox("Current Freight Rate Report"); bv1 = QVBoxLayout(b1)
        bv1.addWidget(QLabel("Matches the approved FREIGHT RATE CALCULATION SUMMARY layout."))
        r1 = QHBoxLayout()
        self.cur_lang = QComboBox(); self.cur_lang.addItems(["English", "Urdu"])
        r1.addWidget(QLabel("Language:")); r1.addWidget(self.cur_lang)
        r1.addStretch(1)
        btn1 = QPushButton("Generate Current Report")
        btn1.setProperty("variant", "accent"); btn1.clicked.connect(self._current)
        r1.addWidget(btn1); bv1.addLayout(r1); v.addWidget(b1)
        b2 = QGroupBox("Monthly Freight Report"); bv2 = QVBoxLayout(b2)
        bv2.addWidget(QLabel("Two-page Urdu A4 landscape report from individual dispatch rows only (pivot ignored)."))
        pathrow = QHBoxLayout()
        self.dispatch_path = QLineEdit(self.db.get("dispatch_workbook_path", ""))
        self.dispatch_path.setPlaceholderText("Select monthly dispatch workbook (*.xlsx)")
        choose = QPushButton("Browse Dispatch File")
        choose.clicked.connect(self._pick_dispatch)
        pathrow.addWidget(self.dispatch_path, 1); pathrow.addWidget(choose)
        bv2.addLayout(pathrow)
        r2 = QHBoxLayout()
        r2.addWidget(QLabel("Month:"))
        self.month_edit = QDateEdit(QDate.currentDate())
        self.month_edit.setDisplayFormat("MMMM yyyy"); r2.addWidget(self.month_edit)
        self.mon_lang = QComboBox(); self.mon_lang.addItems(["Urdu"])
        r2.addWidget(QLabel("Language:")); r2.addWidget(self.mon_lang)
        r2.addStretch(1)
        btn2 = QPushButton("Generate Monthly Report")
        btn2.setProperty("variant", "accent"); btn2.clicked.connect(self._monthly)
        r2.addWidget(btn2); bv2.addLayout(r2); v.addWidget(b2)
        v.addStretch(1)
    def _wb(self):
        p = self.db.get("workbook_path", "")
        return Path(p) if p and Path(p).exists() else None
    def _lang(self, combo): return "ur" if combo.currentText().lower() == "urdu" else "en"
    def _save(self, src, kind):
        gd = self.db.get("gdrive_dir", "")
        status = "not_configured"
        target = ""
        message = f"Saved locally:\n{src}"
        if gd:
            try:
                folder = Path(gd)
                if not folder.is_dir():
                    raise ValueError("Google Drive sync folder does not exist")
                target = str(folder / src.name)
                if Path(target).resolve() != src.resolve():
                    if Path(target).exists():
                        raise FileExistsError(target)
                    shutil.copy2(src, target)
                status = "copied"
                message += f"\n\nCopied to sync folder:\n{target}"
            except Exception as exc:
                status = "failed"
                target = ""
                message += f"\n\nDrive copy failed: {exc}"
                self.db.log("reports", "error", str(exc))
        self.db.record_report(kind, str(src), target, status)
        QMessageBox.information(self, "Report Saved", message)
    def _current(self):
        wb = self._wb()
        if not wb:
            QMessageBox.warning(self, "No Workbook", "Set workbook in Settings."); return
        try:
            s = read_settings(wb); calc = calculate(s.last_diesel_rate, s)
            daily = current_daily(wb)
        except Exception as e:
            QMessageBox.critical(self, "Read Failed", str(e)); return
        out = Path(self.db.get("reports_dir", str(DEFAULT_REPORTS_DIR)))
        out.mkdir(parents=True, exist_ok=True)
        pdf = out / f"BGL_Current_Freight_Report_{datetime.now():%Y%m%d_%H%M%S_%f}.pdf"
        try:
            build_current_pdf(pdf, s, calc, daily, date.today(),
                               lang=self._lang(self.cur_lang))
        except Exception as e:
            QMessageBox.critical(self, "PDF Failed", str(e)); return
        self.db.log("reports", "info", f"Current PDF: {pdf.name}")
        self._save(pdf, "current")
    def _pick_dispatch(self):
        file, _ = QFileDialog.getOpenFileName(self, "Dispatch source", "", "Excel (*.xlsx)")
        if file:
            self.dispatch_path.setText(file)
            self.db.set("dispatch_workbook_path", file)

    def _monthly(self):
        dispatch = Path(self.dispatch_path.text().strip())
        if not dispatch.is_file():
            QMessageBox.warning(self, "Dispatch Workbook Required",
                "Select the source workbook containing individual vehicle, Ton, Date and Per ton entries. Pivot summaries are ignored.")
            return
        qd = self.month_edit.date()
        out = Path(self.db.get("reports_dir", str(DEFAULT_REPORTS_DIR)))
        out.mkdir(parents=True, exist_ok=True)
        pdf = out / f"BGL_Monthly_Freight_{qd.year()}_{qd.month():02d}_{datetime.now():%H%M%S_%f}.pdf"
        try:
            from bgl_monthly_dispatch import generate
            self.db.set("dispatch_workbook_path", str(dispatch))
            result = generate(pdf, dispatch, qd.year(), qd.month(), RES_DIR / "logo.png")
            try:
                from pypdf import PdfReader
                count = len(PdfReader(str(pdf)).pages)
                if count != 2:
                    raise RuntimeError(f"PDF has {count} pages, not the approved two. HTML preview kept: {result['html']}")
            except ImportError as exc:
                raise RuntimeError("Cannot validate PDF page count; install pypdf.") from exc
        except Exception as e:
            QMessageBox.critical(self, "Monthly Report Failed", str(e)); return
        if result['issues']:
            QMessageBox.warning(self, "Dispatch Audit Warnings",
                f"{len(result['issues'])} invalid rows were excluded. Verify source before approving this report.\n" +
                "\n".join(result['issues'][:10]))
        self.db.log("reports", "info", f"Monthly dispatch PDF: {pdf.name}")
        self._save(pdf, "monthly_dispatch")


class EmailScreen(QWidget):
    def __init__(self, db):
        super().__init__(); self.db = db
        v = QVBoxLayout(self); v.setContentsMargins(20, 16, 20, 20); v.setSpacing(12)
        t = QLabel("Email - Current Freight Report"); t.setObjectName("SectionTitle")
        v.addWidget(t)
        box = QGroupBox("Composition"); bv = QVBoxLayout(box)
        bv.addWidget(QLabel("No addresses are pre-filled. Enter them here or in Settings."))
        self.sender = QLineEdit(self.db.get("sender_email", ""))
        self.to = QLineEdit(self.db.get("to_emails", ""))
        self.cc = QLineEdit(self.db.get("cc_emails", ""))
        self.subj = QLineEdit()
        for lbl, w in [("From:", self.sender), ("To:", self.to),
                       ("CC:", self.cc), ("Subject:", self.subj)]:
            r = QHBoxLayout(); l = QLabel(lbl); l.setFixedWidth(80)
            r.addWidget(l); r.addWidget(w); bv.addLayout(r)
        actions = QHBoxLayout(); actions.addStretch(1)
        pv = QPushButton("Refresh Preview"); pv.setProperty("variant", "ghost")
        pv.clicked.connect(self.refresh); actions.addWidget(pv)
        sb = QPushButton("Open in Outlook (manual send)")
        sb.setProperty("variant", "accent"); sb.clicked.connect(self.send)
        actions.addWidget(sb); bv.addLayout(actions); v.addWidget(box)
        pb = QGroupBox("HTML Preview"); pv_layout = QVBoxLayout(pb)
        self.preview = QTextEdit(); self.preview.setReadOnly(True)
        pv_layout.addWidget(self.preview); v.addWidget(pb, 1); self.refresh()
    def refresh(self):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists():
            self.preview.setHtml("<i>Set workbook in Settings.</i>"); return
        try:
            s = read_settings(Path(wb)); calc = calculate(s.last_diesel_rate, s)
            daily = current_daily(Path(wb))
        except Exception as e:
            self.preview.setHtml(f"<i>Read failed: {e}</i>"); return
        html = render_email_html(s, calc, daily, date.today())
        if not self.subj.text().strip():
            self.subj.setText(f"BGL Freight Rate Calculation Summary - Faisalabad - "
                               f"{date.today():%d-%b-%Y}")
        self.preview.setHtml(html)
    def send(self):
        to = self.to.text().strip()
        if not to:
            QMessageBox.warning(self, "Recipient", "Enter a To address."); return
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists():
            QMessageBox.warning(self, "No Workbook", "Set workbook in Settings."); return
        try:
            s = read_settings(Path(wb)); calc = calculate(s.last_diesel_rate, s)
            daily = current_daily(Path(wb))
        except Exception as e:
            QMessageBox.critical(self, "Read Failed", str(e)); return
        html = render_email_html(s, calc, daily, date.today())
        try:
            send_via_outlook(self.subj.text(), html, to,
                             self.cc.text().strip(), self.sender.text().strip())
            self.db.record_email(to, self.cc.text(), self.subj.text(), "prepared")
            QMessageBox.information(self, "Draft Created",
                "Outlook draft opened. Review and press Send to deliver.")
        except Exception as e:
            self.db.record_email(to, self.cc.text(), self.subj.text(), "error", str(e))
            QMessageBox.critical(self, "Email Failed", str(e))


class AutomationScreen(QWidget):
    def __init__(self, db):
        super().__init__(); self.db = db
        v = QVBoxLayout(self); v.setContentsMargins(20, 16, 20, 20); v.setSpacing(12)
        t = QLabel("Automation - PSO Diesel Update"); t.setObjectName("SectionTitle")
        v.addWidget(t)
        box = QGroupBox("Manual Run (Safe Append-Only)"); bv = QVBoxLayout(box)
        bv.addWidget(QLabel(
            "1. Fetch latest rate from psopk.com\n"
            "2. Backup the workbook (timestamped)\n"
            "3. Add all missing official HSD effective dates\n"
            "4. Validate historical rates and append new daily records\n"
            "5. Validate and replace workbook atomically"))
        r = QHBoxLayout()
        self.run_btn = QPushButton("Check PSO Now (Safe Update)")
        self.run_btn.setProperty("variant", "accent")
        self.run_btn.clicked.connect(self.run_now)
        r.addWidget(self.run_btn); r.addStretch(1); bv.addLayout(r)
        v.addWidget(box)
        hist = QGroupBox("Run History"); hv = QVBoxLayout(hist)
        self.tbl = QTableWidget(0, 5)
        self.tbl.setHorizontalHeaderLabels(["Time", "Kind", "Status",
            "Duration (ms)", "Summary"])
        self.tbl.horizontalHeader().setStretchLastSection(True)
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.tbl.verticalHeader().setVisible(False)
        self.tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        hv.addWidget(self.tbl); v.addWidget(hist, 1); self.refresh()
    def refresh(self):
        rows = self.db.recent_runs(200)
        self.tbl.setRowCount(len(rows))
        for i, r in enumerate(rows):
            for c, v in enumerate([r["ts"], r["kind"], r["status"],
                                    str(r["duration_ms"]), r["summary"] or ""]):
                self.tbl.setItem(i, c, QTableWidgetItem(v))
    def run_now(self):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists():
            QMessageBox.warning(self, "No Workbook", "Set workbook path in Settings first.")
            return
        wb_path = Path(wb)
        t0 = time.monotonic()
        self.run_btn.setEnabled(False); self.run_btn.setText("Fetching PSO...")
        QApplication.processEvents()
        try:
            rates = fetch_pso_hsd_rates()
            last_date, last_rate = rates[-1]
            self.run_btn.setText("Backing up..."); QApplication.processEvents()
            backup = create_backup(wb_path)
            self.run_btn.setText("Appending to workbook..."); QApplication.processEvents()
            result = write_pso_update_safe(wb_path, rates)
            ms = int((time.monotonic() - t0) * 1000)
            self.db.record_run("pso_update", "ok", ms,
                f"Rate {last_rate:.2f} @ {last_date} | HSD added: "
                f"{result['hsd_row_added']} | daily added: {result['daily_appended']}")
            self.db.log("pso", "info",
                f"Update: {last_rate:.2f} @ {last_date} | backup {backup.name}")
            self.refresh()
            QMessageBox.information(self, "Update Complete",
                f"Latest PSO rate: Rs {last_rate:.2f}/L effective {last_date}\n\n"
                f"HSD row added: {'Yes' if result['hsd_row_added'] else 'No'}\n"
                f"Daily Impact days appended: {result['daily_appended']}\n"
                f"Update completed on a validated working copy.\n"
                f"Backup: {backup.name}")
        except Exception as e:
            ms = int((time.monotonic() - t0) * 1000)
            self.db.record_run("pso_update", "error", ms, str(e))
            self.db.log("pso", "err", f"Update failed: {e}")
            self.refresh()
            QMessageBox.critical(self, "Update Failed",
                f"{e}\n\nThe original workbook was not replaced. Your backup is retained.")
        finally:
            self.run_btn.setEnabled(True)
            self.run_btn.setText("Check PSO Now (Safe Update)")


class SettingsScreen(QWidget):
    def __init__(self, db):
        super().__init__(); self.db = db
        v = QVBoxLayout(self); v.setContentsMargins(20, 16, 20, 20); v.setSpacing(12)
        t = QLabel("Settings"); t.setObjectName("SectionTitle"); v.addWidget(t)
        paths = QGroupBox("Paths"); pf = QFormLayout(paths)
        self.wb_edit = QLineEdit(self.db.get("workbook_path", ""))
        pf.addRow("Workbook:", self._path_row(self.wb_edit, self._pick_wb))
        self.migrate_btn = QPushButton("Migrate a copy to 5-sheet workbook")
        self.migrate_btn.setProperty("variant", "ghost")
        self.migrate_btn.clicked.connect(self._migrate)
        pf.addRow("", self.migrate_btn)
        self.rep_edit = QLineEdit(str(self.db.get("reports_dir", DEFAULT_REPORTS_DIR)))
        pf.addRow("Reports folder:", self._path_row(self.rep_edit, self._pick_rep))
        self.gd_edit = QLineEdit(self.db.get("gdrive_dir", ""))
        pf.addRow("Google Drive sync:", self._path_row(self.gd_edit, self._pick_gd))
        v.addWidget(paths)
        mail = QGroupBox("Email (no defaults - fill in yourself)")
        mf = QFormLayout(mail)
        self.sender = QLineEdit(self.db.get("sender_email", ""))
        self.to = QLineEdit(self.db.get("to_emails", ""))
        self.cc = QLineEdit(self.db.get("cc_emails", ""))
        mf.addRow("Sender:", self.sender); mf.addRow("To:", self.to)
        mf.addRow("CC:", self.cc); v.addWidget(mail)
        r = QHBoxLayout(); r.addStretch(1)
        save = QPushButton("Save Settings"); save.setProperty("variant", "accent")
        save.clicked.connect(self._save); r.addWidget(save)
        v.addLayout(r); v.addStretch(1)
    def _path_row(self, edit, cb):
        w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0)
        h.addWidget(edit, 1)
        b = QPushButton("Browse..."); b.setProperty("variant", "ghost")
        b.clicked.connect(cb); h.addWidget(b); return w
    def _pick_wb(self):
        f, _ = QFileDialog.getOpenFileName(self, "Workbook", "", "Excel (*.xlsx *.xlsm)")
        if f: self.wb_edit.setText(f)
    def _pick_rep(self):
        d = QFileDialog.getExistingDirectory(self, "Reports Folder")
        if d: self.rep_edit.setText(d)
    def _pick_gd(self):
        d = QFileDialog.getExistingDirectory(self, "Google Drive Folder")
        if d: self.gd_edit.setText(d)
    def _migrate(self):
        src = self.wb_edit.text().strip()
        if not src or not Path(src).exists():
            QMessageBox.warning(self, "No Workbook", "Pick an existing workbook."); return
        dst, _ = QFileDialog.getSaveFileName(
            self, "Save migrated copy as",
            str(Path(src).with_name(Path(src).stem + "_5sheets.xlsx")),
            "Excel (*.xlsx)")
        if not dst: return
        try:
            migrate_workbook(Path(src), Path(dst))
            QMessageBox.information(self, "Done",
                f"Created 5-sheet workbook:\n{dst}\nOriginal file untouched.")
            self.wb_edit.setText(dst)
        except Exception as e:
            QMessageBox.critical(self, "Migration Failed", str(e))
    def _save(self):
        self.db.set("workbook_path", self.wb_edit.text().strip())
        self.db.set("reports_dir", self.rep_edit.text().strip())
        self.db.set("gdrive_dir", self.gd_edit.text().strip())
        self.db.set("sender_email", self.sender.text().strip())
        self.db.set("to_emails", self.to.text().strip())
        self.db.set("cc_emails", self.cc.text().strip())
        self.db.log("settings", "info", "Settings saved")
        QMessageBox.information(self, "Saved", "Settings saved.")


class BackupScreen(QWidget):
    def __init__(self, db):
        super().__init__(); self.db = db
        v = QVBoxLayout(self); v.setContentsMargins(20, 16, 20, 20); v.setSpacing(12)
        t = QLabel("Backup / Restore"); t.setObjectName("SectionTitle"); v.addWidget(t)
        box = QGroupBox("Workbook Backup"); bv = QVBoxLayout(box)
        bv.addWidget(QLabel("Creates a timestamped copy into your backups folder."))
        r = QHBoxLayout()
        b = QPushButton("Create Backup Now"); b.setProperty("variant", "accent")
        b.clicked.connect(self._backup); r.addWidget(b); r.addStretch(1); bv.addLayout(r)
        v.addWidget(box)
        self.status = QLabel(""); v.addWidget(self.status); v.addStretch(1)
    def _backup(self):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists():
            QMessageBox.warning(self, "No Workbook", "Set workbook first."); return
        try:
            dest = create_backup(Path(wb))
            self.status.setText(f"Backup: {dest}")
            self.db.log("backup", "info", str(dest))
            QMessageBox.information(self, "Backup Created", str(dest))
        except Exception as e:
            QMessageBox.critical(self, "Backup Failed", str(e))


def run_self_test(db):
    R = []
    def add(name, status, note=""): R.append((name, status, note))
    add("Python 3.9+", "PASS" if sys.version_info >= (3, 9) else "FAIL",
        f"Python {sys.version_info.major}.{sys.version_info.minor}")
    add("openpyxl", "PASS" if openpyxl is not None else "FAIL",
        "needed to read workbook" if openpyxl is None else "ok")
    add("requests + bs4",
        "PASS" if (requests is not None and BeautifulSoup is not None) else "FAIL",
        "needed for PSO fetch" if requests is None or BeautifulSoup is None else "ok")
    try:
        import win32com.client
        add("pywin32", "PASS", "needed to write workbook / Outlook")
    except ImportError as e:
        add("pywin32", "FAIL", f"py -m pip install pywin32 ({e})")
    try:
        import reportlab
        add("reportlab", "PASS", "needed for PDFs")
    except ImportError:
        add("reportlab", "FAIL", "py -m pip install reportlab")
    try:
        Database().bootstrap()
        add("SQLite database", "PASS", str(DB_PATH))
    except Exception as e:
        add("SQLite database", "FAIL", str(e))
    try:
        c = calculate(D_BASE_MK, replace(Settings(), retail_diesel_base=D_BASE_MK))
        assert abs(c.market_impact_pct) < 1e-9
        assert abs(c.retail_impact_pct) < 1e-9
        add("Calculation engine", "PASS", "at base diesel, impacts are 0")
    except Exception as e:
        add("Calculation engine", "FAIL", str(e))
    try:
        from reportlab.pdfgen import canvas
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tf:
            tmp = Path(tf.name)
        cv = canvas.Canvas(str(tmp)); cv.drawString(72, 72, "test"); cv.save()
        size = tmp.stat().st_size; tmp.unlink()
        add("reportlab dry-run", "PASS", f"wrote {size} bytes")
    except Exception as e:
        add("reportlab dry-run", "FAIL", str(e))
    try:
        import win32com.client
        xl = win32com.client.DispatchEx("Excel.Application")
        xl.Visible = False; ver = str(xl.Version); xl.Quit()
        add("Excel COM", "PASS", f"Excel {ver}")
    except Exception as e:
        add("Excel COM", "FAIL", str(e))
    try:
        import win32com.client
        _ = win32com.client.Dispatch("Outlook.Application")
        add("Outlook COM", "PASS", "Outlook.Application created")
    except Exception as e:
        add("Outlook COM", "FAIL", str(e))
    urdu = RES_DIR / "fonts" / "JameelNooriNastaleeq.ttf"
    if urdu.exists():
        add("Urdu font", "PASS", str(urdu))
    else:
        add("Urdu font", "WARN", f"Not found. Place in {RES_DIR / 'fonts'}")
    wb = db.get("workbook_path", "")
    if not wb:
        add("Workbook set", "NOT TESTED", "Set workbook path in Settings")
        add("Required sheets", "NOT TESTED", "no workbook")
        add("Formulas preserved (spot)", "NOT TESTED", "no workbook")
    elif not Path(wb).exists():
        add("Workbook set", "FAIL", f"path does not exist: {wb}")
        add("Required sheets", "NOT TESTED", "workbook missing")
        add("Formulas preserved (spot)", "NOT TESTED", "workbook missing")
    else:
        add("Workbook set", "PASS", wb)
        try:
            wbo = openpyxl.load_workbook(wb, read_only=True)
            sheets = set(wbo.sheetnames)
            missing = [s for s in REQUIRED_SHEETS if s not in sheets]
            extra = sorted(sheets - set(REQUIRED_SHEETS))
            if missing: add("Required sheets", "FAIL", f"missing: {missing}")
            elif extra: add("Required sheets", "WARN",
                f"management sheets still present: {extra}. Use Migrate.")
            else: add("Required sheets", "PASS", "exactly the 5 required sheets (formula semantics checked separately)")
            wbo.close()
        except Exception as e:
            add("Required sheets", "FAIL", str(e))
        try:
            wbo = openpyxl.load_workbook(wb, data_only=False)
            ws = wbo["Freight"]; e3 = ws["F3"].value
            if isinstance(e3, str) and e3.startswith("="):
                add("Formulas preserved (spot)", "WARN", f"Formula exists only; not a full formula audit: Freight!F3 = {e3}")
            else:
                add("Formulas preserved (spot)", "WARN", f"Freight!F3 is not formula: {e3!r}")
            wbo.close()
        except Exception as e:
            add("Formulas preserved (spot)", "FAIL", str(e))
    add("PSO live fetch", "NOT TESTED", "Click 'Check PSO Now' in Automation")
    add("Monthly PDF correctness", "NOT TESTED", "Generate and review")
    add("Scheduled Task", "NOT TESTED", "This app does not register a task by itself")
    add("Windows EXE build", "NOT TESTED",
        "py -m PyInstaller --onefile --windowed ... bgl_app.py")
    return R


def show_startup_report(results, log_to=None):
    passed = sum(1 for _, s, _ in results if s == "PASS")
    failed = sum(1 for _, s, _ in results if s == "FAIL")
    warned = sum(1 for _, s, _ in results if s == "WARN")
    ntested = sum(1 for _, s, _ in results if s == "NOT TESTED")
    header = (f"Startup self-test:\n  PASS: {passed}   FAIL: {failed}   "
              f"WARN: {warned}   NOT TESTED: {ntested}\n")
    lines = [header]
    for name, status, note in results:
        lines.append(f"[{status:<10}] {name}")
        if note: lines.append(f"               {note}")
    if log_to:
        for name, status, note in results:
            log_to.log("selftest", status.lower(), name, note)
    box = QMessageBox()
    box.setWindowTitle("BGL - Startup Self-Test")
    box.setText("\n".join(lines))
    if failed: box.setIcon(QMessageBox.Critical)
    elif warned: box.setIcon(QMessageBox.Warning)
    else: box.setIcon(QMessageBox.Information)
    box.exec()


SCREEN_TITLES = {
    "dashboard": ("Dashboard", "Live operational overview"),
    "calculator": ("Calculator", "HSD-linked freight rate formula calculator"),
    "freight": ("Freight Rates", "Approved freight rate history"),
    "fuel": ("Fuel / Diesel", "HSD Diesel effective rate history"),
    "daily": ("Daily Impact", "Day-by-day HSD-linked impact"),
    "reports": ("Reports", "Generate PDF reports"),
    "email": ("Email", "Send Current Freight Report inline"),
    "automation": ("Automation", "PSO diesel update (safe)"),
    "settings": ("Settings", "Paths and preferences"),
    "backup": ("Backup", "Workbook backups"),
}


from bgl_support import install_support
install_support(globals())


class AutoUpdateWorker(QThread):
    done_signal = Signal(dict)
    err_signal = Signal(str)

    def __init__(self, wb_path):
        super().__init__()
        self.wb_path = wb_path

    def run(self):
        try:
            rates = fetch_pso_hsd_rates()
            res = write_pso_update_safe(self.wb_path, rates)
            self.done_signal.emit(res)
        except Exception as e:
            self.err_signal.emit(str(e))


class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__(); self.db = db
        self.setWindowTitle(APP_NAME); self.resize(1400, 880)
        root = QWidget(); root.setObjectName("Root"); self.setCentralWidget(root)
        h = QHBoxLayout(root); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(0)
        self.sidebar = Sidebar(); h.addWidget(self.sidebar)
        right = QVBoxLayout(); right.setContentsMargins(0, 0, 0, 0); right.setSpacing(0)
        self.header = Header(); right.addWidget(self.header)
        self.stack = QStackedWidget(); right.addWidget(self.stack, 1)
        wrap = QWidget(); wrap.setLayout(right); h.addWidget(wrap, 1)
        self.screens = {
            "dashboard": DashboardScreen(db),
            "calculator": CalculatorScreen(db),
            "freight": FreightScreen(db),
            "fuel": FuelScreen(db),
            "daily": DailyImpactScreen(db),
            "reports": ReportsScreen(db),
            "email": EmailScreen(db),
            "automation": AutomationScreen(db),
            "settings": SettingsScreen(db),
            "backup": BackupScreen(db),
        }
        for w in self.screens.values(): self.stack.addWidget(w)
        self.sidebar.nav_changed.connect(self._goto)
        self.header.refresh_btn.clicked.connect(self._refresh)
        self._goto("dashboard")

        self.auto_worker = None
        QTimer.singleShot(1200, self._start_auto_update)
        self.auto_timer = QTimer(self)
        self.auto_timer.timeout.connect(self._start_auto_update)
        self.auto_timer.start(7200000)

    def _start_auto_update(self):
        wb = self.db.get("workbook_path", "")
        if not wb or not Path(wb).exists(): return
        if self.auto_worker and self.auto_worker.isRunning(): return
        self.header.status_lbl.setText("Checking PSO live...")
        self.header.status_lbl.setStyleSheet("color:#0B4F8A;font-size:12px;")
        self.auto_worker = AutoUpdateWorker(wb)
        self.auto_worker.done_signal.connect(self._on_auto_update_done)
        self.auto_worker.err_signal.connect(self._on_auto_update_err)
        self.auto_worker.start()

    def _on_auto_update_done(self, res):
        added = res.get("hsd_row_added", 0)
        days = res.get("daily_appended", 0)
        msg = f"Auto-sync: {added} new rates, {days} days updated" if (added or days) else "Up to date with PSO"
        self.header.status_lbl.setText(f"✓ {msg}")
        self.header.status_lbl.setStyleSheet("color:#1F6F43;font-weight:600;font-size:12px;")
        self.db.log("auto_sync", "info", msg)
        self._refresh()

    def _on_auto_update_err(self, err):
        self.header.status_lbl.setText("PSO sync: check internet / logs")
        self.header.status_lbl.setStyleSheet("color:#B00020;font-size:12px;")
        self.db.log("auto_sync", "warn", err)

    def _goto(self, key):
        w = self.screens.get(key)
        if w is None: return
        self.stack.setCurrentWidget(w)
        t, s = SCREEN_TITLES.get(key, (key.title(), ""))
        self.header.set_title(t, s); self.sidebar.set_active(key)
        if hasattr(w, "refresh"):
            try: w.refresh()
            except Exception as e: self.db.log("ui", "warn", str(e))

    def _refresh(self):
        w = self.stack.currentWidget()
        if hasattr(w, "refresh"):
            try: w.refresh()
            except Exception as e: self.db.log("ui", "warn", str(e))

def main():
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(str(RES_DIR / "bgl.ico")))
    app.setApplicationName(APP_NAME)
    app.setOrganizationName("Bridgeline Global Logistics")
    app.setStyle("Fusion"); app.setStyleSheet(stylesheet())
    for ttf in (RES_DIR / "fonts").glob("*.ttf"):
        QFontDatabase.addApplicationFont(str(ttf))
    db = Database(); db.bootstrap()
    seed_workbook(db)
    win = MainWindow(db); win.setWindowIcon(app.windowIcon()); win.show()

    return app.exec()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        traceback.print_exc(); sys.exit(1)