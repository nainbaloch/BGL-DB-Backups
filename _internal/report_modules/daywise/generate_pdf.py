"""BGL Day-wise blank master and date-aware print layout.

This generator deliberately does not invent dispatch, HSD or freight data.
For --month/--year the header and date rows adapt to the selected calendar month.
Actual dispatch/expected freight integration belongs to the separately verified report module.
"""
from __future__ import annotations
import argparse
import calendar
import os
from pathlib import Path
from html import escape
from decimal import Decimal, ROUND_HALF_UP
import json
from typing import Optional

ROOT = Path(__file__).resolve().parent
DEFAULT_LOGO = Path('/mnt/data/Bridgeline Global Logistic Logo.png')
LOCAL_LOGO = ROOT / 'resources' / 'BGL_Logo.png'
LOGO = LOCAL_LOGO if LOCAL_LOGO.exists() else DEFAULT_LOGO

TR = {
 'ur': {
  'company':'بریج لائن گلوبل لاجسٹکس پرائیویٹ لمیٹڈ',
  'title':'','p2':'تاریخ وار فریٹ اور فرق',
  'monthyear':'مہینہ / سال','cards':['کل چکر','کل وزن (ٹن)','اصل کل فریٹ (روپے)','متوقع کل فریٹ (روپے)','کل فریٹ کا فرق (روپے)'],
  'section':'فریٹ ریٹ کی تفصیل','heads':['تاریخیں','فی ٹن فریٹ','چکر','ٹن','اصل کل فریٹ','متوقع کل فریٹ','کل فرق'],
  'dayheads':['تاریخ','چکر','ٹن','فی ٹن فریٹ','اصل کل فریٹ','متوقع فی ٹن','متوقع کل فریٹ','فرق'],
  'total':'ماہانہ کل','range':'دن {} تا {}',
  'notes':['اصل اور متوقع فریٹ کا موازنہ صرف تصدیق شدہ HSD Basis سے کیا جائے گا۔',
           'سرخ: فریٹ کی کمی؛ سبز: اضافی وصولی۔',
           'غیر موجود تاریخ، ریٹ یا رقم فرض نہیں کی جائے گی۔']},
 'en': {
  'company':'BRIDGELINE GLOBAL LOGISTICS PVT LTD',
  'title':'','p2':'DATE-WISE FREIGHT & DIFFERENCE',
  'monthyear':'MONTH / YEAR','cards':['TOTAL TRIPS','TOTAL TONNAGE (MT)','ACTUAL FREIGHT (Rs)','EXPECTED FREIGHT (Rs)','TOTAL DIFFERENCE (Rs)'],
  'section':'FREIGHT RATE PERIOD SUMMARY','heads':['DATE RANGE','RATE / TON','TRIPS','TONNAGE','ACTUAL FREIGHT','EXPECTED FREIGHT','DIFFERENCE'],
  'dayheads':['DATE','TRIPS','TON','SELL / T','ACTUAL (Rs)','EXPECTED / T','EXPECTED (Rs)','DIFF. (Rs)'],
  'total':'MONTHLY TOTAL','range':'DAYS {}–{}',
  'notes':['Compare actual freight with expected freight only when the HSD basis is verified.',
           'Red: freight shortfall; green: excess received.',
           'Never invent missing dispatch dates, rates or amounts.']}
}

def format_amount(value) -> str:
    """Display whole rupees without .00; preserve meaningful paisa if present.

    Does not change the original calculation or stored value.
    """
    if value is None or value == '':
        return ''
    amount = Decimal(str(value))
    displayed = amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    if displayed == displayed.to_integral_value():
        return f'{displayed:,.0f}'
    return f'{displayed:,.2f}'


def _write_pdf(html: str, output: Path) -> None:
    if os.name == 'nt':
        import subprocess

        browser_paths = [
            Path(os.environ.get('PROGRAMFILES(X86)', 'C:/Program Files (x86)'))
            / 'Microsoft/Edge/Application/msedge.exe',
            Path(os.environ.get('PROGRAMFILES', 'C:/Program Files'))
            / 'Microsoft/Edge/Application/msedge.exe',
            Path(os.environ.get('PROGRAMFILES', 'C:/Program Files'))
            / 'Google/Chrome/Application/chrome.exe',
        ]
        browser = next((candidate for candidate in browser_paths if candidate.is_file()), None)
        if browser is None:
            raise RuntimeError(
                f'PDF export needs Microsoft Edge or Google Chrome; HTML saved: {output.with_suffix(".html")}'
            )
        command = [
            str(browser),
            '--headless',
            '--disable-gpu',
            '--no-first-run',
            '--no-pdf-header-footer',
            '--print-to-pdf-no-header',
            f'--print-to-pdf={output}',
            output.with_suffix('.html').resolve().as_uri(),
        ]
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=90,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(
                f'Browser PDF export timed out; HTML saved: {output.with_suffix(".html")}'
            ) from exc
        if result.returncode != 0 or not output.is_file() or output.stat().st_size < 1000:
            detail = result.stderr.strip() or result.stdout.strip() or 'no browser diagnostic'
            raise RuntimeError(
                f'Browser PDF export failed ({detail}); HTML saved: {output.with_suffix(".html")}'
            )
        return

    from weasyprint import HTML

    HTML(string=html, base_url=str(ROOT)).write_pdf(str(output))


def render(lang: str, month: int|None = None, year: int|None = None, output: Path|None = None, *, data: Optional[dict]=None) -> Path:
    """Render supplied display values only; never calculate or infer business records.

    JSON keys: end_day, period_rows, optional period_total, day_rows, kpis, total.
    Period rows contain 7 preformatted cells; day_rows maps day string to seven
    preformatted cells after date. period_total, when supplied, contains the six
    cells following its localized total label. A value may be
    {text: ..., status: shortfall/excess}.
    """
    if lang not in TR:
        raise ValueError('Unsupported language')
    data = data or {}
    if not isinstance(data, dict):
        raise ValueError('data must be a mapping')
    def cell(v):
        status = v.get('status','') if isinstance(v, dict) else ''
        text = v.get('text','') if isinstance(v, dict) else v
        status = status if status in ('shortfall','excess') else ''
        if isinstance(text,(int,float,Decimal)):
            text = format_amount(text)
        return f'<td class="{status}"><span class="num-value">{escape(str(text) if text is not None else "")}</span></td>'
    def cells(values, count):
        if len(values)!=count:
            raise ValueError(f'Expected {count} cells, got {len(values)}')
        return ''.join(cell(x) for x in values)

    if (month is None) != (year is None):
        raise ValueError('Supply --month and --year together, or neither for the blank master')
    if month is not None and (month < 1 or month > 12 or year < 1900 or year > 9999):
        raise ValueError('Invalid calendar month/year')
    t = TR[lang]; ur = lang == 'ur'
    direction = 'rtl' if ur else 'ltr'
    font = '"Noto Naskh Arabic", serif' if ur else 'Arial, sans-serif'
    month_label = (f'{calendar.month_name[month]} {year}' if month else '____________')
    last_day = calendar.monthrange(year, month)[1] if month else 31
    end_day = int(data.get('end_day', last_day))
    if end_day < 1 or end_day > last_day:
        raise ValueError('Invalid end_day for selected month')
    day_entries = data.get('day_rows', {})
    if not isinstance(day_entries,dict):
        raise ValueError('day_rows must be day-to-cells mapping')
    if any(not str(d).isdigit() or not 1 <= int(d) <= end_day for d in day_entries):
        raise ValueError('day_rows contains dates outside selected range')
    first_end = min(15,end_day)

    def day_table(first, last):
        heads = ''.join(f'<th>{escape(h)}</th>' for h in t['dayheads'])
        rows = ''
        for day in range(first, last+1):
            values=day_entries.get(str(day),day_entries.get(day))
            slot = cells(values,7) if values is not None else '<td></td>'*7
            cells_html = slot
            rows += '<tr><td class="date">'+str(day)+'</td>'+cells_html+'</tr>'
        return f'<table class="day"><thead><tr>{heads}</tr></thead><tbody>{rows}</tbody></table>'

    logo_src = LOGO.resolve().as_uri() if LOGO.exists() else ''
    logo_html = f'<img alt="BGL" src="{logo_src}">' if logo_src else ''
    # Explicit physical left/right arrangement, independent of page writing direction.
    def header(heading):
        return (f'<header><div class="branding">{logo_html}<div class="company" lang="{lang}" dir="{direction}">'
                f'{escape(t["company"])}</div></div>'
                f'<div class="report-meta"><div class="period-name" dir="{direction}">'
                f'{escape(t["monthyear"])}: <span dir="ltr">{escape(month_label)}</span></div>'
                f'<div class="report-title" dir="{direction}">{escape(heading) if heading else ""}</div></div></header>')

    kpi_values=data.get('kpis', ['']*5)
    if len(kpi_values)!=5: raise ValueError('Expected five KPIs')
    kpis = ''.join(f'<div class="kpi"><div class="label">{escape(x)}</div><div class="value">{escape(str(v)) if v is not None else ""}</div></div>' for x,v in zip(t['cards'],kpi_values))
    rh = ''.join(f'<th>{escape(x)}</th>' for x in t['heads'])
    periods=data.get('period_rows',[])
    if not isinstance(periods,list): raise ValueError('period_rows must be a list')
    rate_rows=''.join('<tr>'+cells(row,7)+'</tr>' for row in periods)
    period_total=data.get('period_total')
    if period_total is None:
        total_row='<tr><td>'+escape(t['total'])+'</td>'+'<td></td>'*6+'</tr>'
    else:
        if not isinstance(period_total,list):
            raise TypeError('period_total must be a list of six display cells')
        total_row='<tr>'+cells([t['total'],*period_total],7)+'</tr>'
    notes = ''.join(f'<p>{escape(x)}</p>' for x in t['notes'])
    html = f'''<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><style>
@page{{size:A3 landscape;margin:12mm 14mm}}*{{box-sizing:border-box}}
body{{font-family:{font};color:#133953;margin:0;direction:{direction}}}
header{{display:flex;flex-direction:row;align-items:center;justify-content:space-between;height:88px;border-bottom:3px solid #0875aa;direction:ltr;gap:20px}}
.branding{{display:flex;align-items:center;flex-direction:row;gap:13px;min-width:0;flex:1}}
.branding img{{width:76px;height:68px;object-fit:contain;flex-shrink:0}}
.company{{font-size:{'19px' if ur else '18px'};white-space:nowrap;font-weight:700;text-align:left}}
.report-meta{{text-align:right;min-width:200px;flex-shrink:0}}
.period-name{{font-size:20px;font-weight:700;white-space:nowrap}}
.report-title{{font-size:15px;font-weight:700;margin-top:5px}}
.kpis{{display:flex;gap:13px;margin:15px 0 45px;direction:ltr}}
.kpi{{flex:1;background:#e8f4fa;border-top:3px solid #0a7baa;min-height:83px;padding:8px;text-align:center}}
.kpi:last-child{{background:#fff1f1;border-color:#cf5757}}.label{{font-size:15px}}.value{{height:27px;margin-top:8px}}
h2{{font-size:22px;text-align:{'right' if ur else 'left'};margin:16px 0}}table{{border-collapse:collapse;width:100%;table-layout:fixed;direction:{direction}}}
th{{background:#106b91;color:white;text-align:center;font-size:15px;padding:10px 3px;border:1px solid #bfd0d8}}
td{{height:39px;text-align:center;border:1px solid #c0d6df;background:#fff}}tr:nth-child(even) td{{background:#eaf4fa}}
.rate td{{height:42px;overflow-wrap:anywhere}}.shortfall{{color:#bb1515!important;font-weight:700}}.excess{{color:#087b32!important;font-weight:700}}.notes{{margin-top:16px;font-size:16px;line-height:1.9}}
.p2{{break-before:auto;page-break-inside:avoid}}.table-wrap{{display:flex;gap:16px;direction:{direction};margin-top:8px}}.half{{width:50%;min-width:0}}
.half h3{{font-size:19px;text-align:center;margin:5px 0}}
.day th{{font-size:{'11px' if ur else '10px'};height:52px;padding:2px;line-height:1.5;overflow-wrap:anywhere}}
.day td{{height:29px;font-size:12px;padding:2px 3px;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}}
.day td.num{{font-size:11px;letter-spacing:-.15px}}
.day td .num-value{{display:block;white-space:nowrap;text-align:center;direction:ltr;unicode-bidi:isolate;font-family:Arial,sans-serif}}.day .date{{font:700 15px Arial;color:#145576}}
.day th:nth-child(1){{width:8%}}.day th:nth-child(2){{width:7%}}.day th:nth-child(3){{width:8%}}
.day th:nth-child(4){{width:13%}}.day th:nth-child(5){{width:20%}}.day th:nth-child(6){{width:12%}}
.day th:nth-child(7){{width:20%}}.day th:nth-child(8){{width:12%}}
.total{{margin-top:13px;border-top:2px solid #126e97;background:#e2edf3;padding:10px 15px;font-size:16px;min-height:44px}}
.footer{{font-size:12px;margin-top:8px;color:#667987}}
.test-watermark{{font:700 17px Arial,sans-serif;color:#a32626;text-align:center;margin:4px}}
</style></head><body>
<section>{header('')}<div class="kpis">{kpis}</div><h2>{t['section']}</h2>
<table class="rate"><thead><tr>{rh}</tr></thead><tbody>{rate_rows}{total_row}</tbody></table>
</section>
<section class="p2">{header('')}<div class="table-wrap">
<div class="half"><h3>{t['range'].format(1,first_end)}</h3>{day_table(1,first_end)}</div>
{'<div class="half"><h3>'+t['range'].format(16,end_day)+'</h3>'+day_table(16,end_day)+'</div>' if end_day>=16 else ''}</div>
<div class="total">{t['total']}: &nbsp; {escape(str(data.get('total','')))}</div><div class="footer">{escape(t['notes'][1])}</div>
</section></body></html>'''
    if output is None:
        output = ROOT / ('Daywise_Blank_Urdu.pdf' if ur else 'Daywise_Blank_English.pdf')
    output = Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.with_suffix('.html').write_text(html,encoding='utf-8')
    _write_pdf(html, output)
    return output

if __name__ == '__main__':
    p=argparse.ArgumentParser(description='BGL blank day-wise PDF layout, A3 landscape')
    p.add_argument('--language',choices=['ur','en','both'],default='both')
    p.add_argument('--month',type=int)
    p.add_argument('--year',type=int)
    p.add_argument('--output',type=Path,help='PDF output (only with one language)')
    p.add_argument('--data-json',type=Path,help='Optional externally prepared display-only JSON; no calculations')
    a=p.parse_args()
    if a.output and a.language=='both': p.error('--output requires --language ur or en')
    for language in (['ur','en'] if a.language=='both' else [a.language]):
        data=json.loads(a.data_json.read_text(encoding='utf-8')) if a.data_json else None
        print(render(language,a.month,a.year,a.output,data=data))
