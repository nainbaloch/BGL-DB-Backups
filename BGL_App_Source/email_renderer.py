"""Pure DISPLAY renderer for BGL Freight Rate Calculation Summary.
No freight/HSD calculations, no date inference, no SMTP/sending.
"""
from __future__ import annotations
from html import escape
from pathlib import Path
from typing import Mapping, Sequence
import base64
import json
import re

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'resources'
LABELS = {
    'combined': ['Current Diesel', 'Current Market Base Rate', 'Current Retail Rate',
                 'Current Combined Freight', 'Calculated Market Rate', 'Calculated Retail Rate',
                 'Calculated Combined Freight', 'Gap vs Recommended'],
    'market': ['Confirmed Rate', 'Diesel Change', '50% Impact', 'Calculated Rate', 'Change vs Current'],
    'retail': ['Confirmed Rate', 'Original Retail Base', 'Original Diesel Base',
               'Cumulative 50% Impact', 'Calculated Rate', 'Gap vs Current'],
    'daily': ['Date', 'Diesel Rs/L', 'Current Rate', 'Recommended', 'Impact'],
}

def _safe(v):
    return escape(str(v)) if v is not None else ''

def _items(labels: Sequence[str], values: Mapping[str, object]):
    return ''.join('<tr><td class="label">{}</td><td class="value">{}</td></tr>'.format(
        _safe(label), _safe(values.get(label))) for label in labels)

def _daily(rows: Sequence[Mapping[str, object]]):
    def cells(row):
        return '<tr>' + ''.join('<td>{}</td>'.format(_safe(row.get(key))) for key in LABELS['daily']) + '</tr>'
    return '<table class="daily"><thead><tr>' + ''.join('<th>{}</th>'.format(_safe(key)) for key in LABELS['daily']) + '</tr></thead><tbody>' + ''.join(cells(row) for row in rows) + '</tbody></table>'

def render_email_html(payload: Mapping[str, object] | None = None) -> str:
    """Generate self-contained Outlook-friendly HTML. `payload=None` renders BLANK format.

    Input fields: report_date, location, combined (mapping), market (mapping),
    retail (mapping), market_formula (precomputed string), retail_formula
    (precomputed string), daily (sequence of data rows). No date filtering here.
    """
    p = payload or {}
    logo = base64.b64encode((ASSETS / 'BGL_Original_Logo.png').read_bytes()).decode('ascii')
    daily = p.get('daily') or []
    if not isinstance(daily, list):
        raise TypeError('daily must be a list of preselected rows')
    pivot = (len(daily) + 1) // 2
    first, second = daily[:pivot], daily[pivot:]
    # Width is deliberately fixed in Outlook desktop (no small raster screenshot).
    return '''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{margin:0;padding:16px;background:#fff;color:#142d43;font-family:Arial,Helvetica,sans-serif;font-size:12px}
.report{max-width:1100px;width:100%;margin:0 auto}table{border-collapse:collapse;width:100%;table-layout:fixed}td,th{padding:5px 7px;vertical-align:top;word-break:normal;overflow-wrap:break-word}
.header td{vertical-align:middle}.brand{font-size:21px;font-weight:bold;color:#152b55;white-space:nowrap}.title{text-align:center;font-size:21px;font-weight:bold;color:#152b55;border-bottom:1px solid #dae4ea;padding:10px}.subtitle{text-align:center;color:#566c7e}
.section{background:#105687;color:white;font-size:13px;font-weight:bold;padding:6px 9px;margin-top:13px}
.data tr:nth-child(odd),.daily tr:nth-child(odd){background:#eaf4fa}.data .label{width:76%}.value{text-align:right;font-weight:600}
.twocol{width:100%;border-collapse:separate;border-spacing:0}.twocol>tbody>tr>td{width:50%;padding:0 4px 0 0}.subhead{background:#d6eaf5;color:#114979;font-weight:bold}.subhead th:first-child{text-align:left}.subhead th:last-child{text-align:right}
.formula{font-size:11px;padding:7px;background:#f7fafb;min-height:24px}.daily th{background:#d6eaf5;color:#114979;font-size:10px;white-space:nowrap}.daily td{font-size:11px;text-align:right}.daily th:first-child,.daily td:first-child{text-align:left}.daily th{padding:5px 3px}.daily td{padding:4px 3px}
.footer{margin-top:16px;text-align:center;color:#6c7b86;font-size:10px}
@page{size:A4 landscape;margin:11mm} @media print{body{padding:0}.report{max-width:none;width:100%} .section,.daily th{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
</style></head><body><div class="report">
<table class="header" role="presentation"><tr><td style="width:90px"><img src="data:image/png;base64,LOGO" alt="BGL" width="70" style="width:70px;height:auto"></td><td class="brand">Bridgeline Global Logistics Pvt Ltd</td></tr></table>
<div class="title">FREIGHT RATE CALCULATION SUMMARY</div><div class="subtitle">@@LOCATION@@</div>
<div class="section">COMBINED DETAIL</div><table class="data">@@COMBINED_ROWS@@</table>
<table class="twocol" role="presentation"><tr><td><div class="section">MARKET BASE RATE</div><table class="data"><thead><tr class="subhead"><th>DETAIL</th><th style="text-align:right">VALUE</th></tr></thead><tbody>@@MARKET_ROWS@@</tbody></table><div class="formula">@@MARKET_FORMULA@@</div></td>
<td><div class="section">RETAIL RATE</div><table class="data"><thead><tr class="subhead"><th>DETAIL</th><th style="text-align:right">VALUE</th></tr></thead><tbody>@@RETAIL_ROWS@@</tbody></table><div class="formula">@@RETAIL_FORMULA@@</div></td></tr></table>
<div class="section">COMBINED FREIGHT — DATE-WISE IMPACT @@DATE_RANGE@@</div>
<table class="twocol" role="presentation"><tr><td>@@FIRST_DAILY@@</td><td>@@SECOND_DAILY@@</td></tr></table>
<div class="footer">BGL Freight Rate Monitoring System</div></div></body></html>'''.replace('LOGO',logo).replace('@@LOCATION@@',_safe(p.get('location'))).replace('@@COMBINED_ROWS@@',_items(LABELS['combined'],p.get('combined') or {})).replace('@@MARKET_FORMULA@@',_safe(p.get('market_formula'))).replace('@@RETAIL_FORMULA@@',_safe(p.get('retail_formula'))).replace('@@MARKET_ROWS@@',_items(LABELS['market'],p.get('market') or {})).replace('@@RETAIL_ROWS@@',_items(LABELS['retail'],p.get('retail') or {})).replace('@@FIRST_DAILY@@',_daily(first)).replace('@@SECOND_DAILY@@',_daily(second)).replace('@@DATE_RANGE@@',_safe(p.get('date_range')))

def save_html(out: str | Path, payload: Mapping[str,object] | None=None) -> Path:
    out=Path(out);out.write_text(render_email_html(payload),encoding='utf-8');return out

if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Render externally calculated report data to Outlook HTML')
    parser.add_argument('--input-json',type=Path,help='approved precomputed display values; optional for BLANK')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    payload=json.loads(args.input_json.read_text(encoding='utf-8')) if args.input_json else None
    save_html(args.output,payload)
    print(args.output)
