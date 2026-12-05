"""Detail-only dispatch monthly reporting. Never reads pivot/summary columns."""
from __future__ import annotations
from collections import defaultdict
from datetime import date, datetime
from html import escape
from pathlib import Path
import openpyxl
from decimal import Decimal, ROUND_HALF_UP

MONTHS = ('','جنوری','فروری','مارچ','اپریل','مئی','جون','جولائی','اگست','ستمبر','اکتوبر','نومبر','دسمبر')

def read_detail(path, year, month):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    issues=[]; rows=[]
    try:
        for ws in wb:
            header = next(ws.iter_rows(min_row=1, max_row=1, values_only=True), ())
            fields=[str(v or '').strip().lower() for v in header]
            if not all(v in fields for v in ('vehicle','ton','date','per ton')):
                continue
            idx={key:fields.index(key) for key in ('vehicle','ton','date','per ton')}
            if 'bags' in fields: idx['bags']=fields.index('bags')
            for excel_row, cells in enumerate(ws.iter_rows(min_row=2,values_only=True),2):
                def val(k): return cells[idx[k]] if idx[k]<len(cells) else None
                if not any(val(k) is not None for k in ('vehicle','ton','date','per ton')): continue
                d=val('date')
                if isinstance(d,datetime): d=d.date()
                if isinstance(d,str):
                    try: d=datetime.fromisoformat(d).date()
                    except ValueError:
                        try:d=datetime.strptime(d,'%d/%m/%Y').date()
                        except ValueError: d=None
                if not isinstance(d,date):
                    issues.append(f'{ws.title}!{excel_row}: invalid date');continue
                if (d.year,d.month)!=(year,month):continue
                try: ton=float(val('ton'));rate=float(val('per ton'))
                except (ValueError,TypeError):
                    issues.append(f'{ws.title}!{excel_row}: invalid ton/rate');continue
                if ton<=0 or rate<=0 or not str(val('vehicle') or '').strip():
                    issues.append(f'{ws.title}!{excel_row}: missing vehicle or nonpositive ton/rate');continue
                rows.append(dict(date=d, vehicle=str(val('vehicle')).strip(),ton=ton,rate=rate,
                                 amount=ton*rate,source_row=excel_row))
        if not rows:raise ValueError('No valid individual dispatch rows for selected month (pivot not used).')
        return rows,issues
    finally:wb.close()

def calculate(rows):
    by_day=defaultdict(list)
    for r in rows:by_day[r['date']].append(r)
    daily=[]
    for day,group in sorted(by_day.items()):
        rates={x['rate'] for x in group}
        daily.append(dict(date=day,trips=len(group),ton=sum(x['ton'] for x in group),
                          freight=sum(x['amount'] for x in group),rate=next(iter(rates)) if len(rates)==1 else None))
    return daily, dict(trips=len(rows),ton=sum(x['ton'] for x in rows),freight=sum(x['amount'] for x in rows))



LABELS = {
 'en': dict(title='Monthly Freight & Fuel Report', trips='TOTAL TRIPS', ton='TOTAL TONNAGE', actual='ACTUAL FREIGHT', expected='EXPECTED FREIGHT', difference='TOTAL DIFFERENCE', summary='FREIGHT RATE SUMMARY', date='DATE', trip='TRIPS', tons='TON', rate='SELL/T', amount='ACTUAL (Rs)', hsd='HSD', recommended='EXPECTED/T', exp_amount='EXPECTED (Rs)', gap='DIFFERENCE (Rs)', daily='DATE-WISE FREIGHT COMPARISON', basis='BASIS PENDING', pending='Expected values require verified historical HSD bases and date-wise HSD rates. No rate was inferred.', period='PERIOD', source='Source', total='TOTAL', no_data='No records', unavailable='N/A'),
 'ur': dict(title='ماہانہ فریٹ اور ایندھن کی رپورٹ', trips='کل چکر', ton='کل وزن (ٹن)', actual='اصل کل فریٹ', expected='متوقع فریٹ', difference='کل فریٹ کا فرق', summary='فریٹ ریٹ کی تفصیل', date='تاریخ', trip='چکر', tons='ٹن', rate='اصل فی ٹن', amount='اصل فریٹ (روپے)', hsd='ایچ ایس ڈی', recommended='متوقع فی ٹن', exp_amount='متوقع رقم (روپے)', gap='فرق (روپے)', daily='تاریخ وار فریٹ کا موازنہ', basis='بنیاد کی تصدیق باقی', pending='متوقع فریٹ کے لیے تصدیق شدہ پرانا HSD، بنیادی فریٹ اور روزانہ HSD لازمی ہیں۔ کوئی ریٹ فرض نہیں کیا گیا۔', period='مدت', source='ذریعہ', total='کل', no_data='کوئی اندراج نہیں', unavailable='دستیاب نہیں')
}
MONTH_EN = ('','January','February','March','April','May','June','July','August','September','October','November','December')

def _dec(value):
    return Decimal(str(value))

def _fmt(value, places=2):
    if value is None: return '—'
    q = Decimal('1') if places == 0 else Decimal('0.'+'0'*(places-1)+'1')
    v = _dec(value).quantize(q, rounding=ROUND_HALF_UP)
    return f'{v:,.{places}f}'

def _classify(value):
    return 'high' if value is not None and value > 0 else 'low' if value is not None and value < 0 else 'even'

def calculate_expected(rows, basis=None, hsd_by_date=None, impact=Decimal('0.50')):
    """Separate verified Market and Retail bases only; all daily rates must be explicit.

    basis = {'market': {'old_freight': ..., 'old_hsd': ...},
             'retail': {'old_freight': ..., 'old_hsd': ...}}
    hsd_by_date = {date(...): rate, ...}; no interpolation/carry-forward.
    Returns row-level comparisons and None on missing/unverified data.
    """
    if not basis or not hsd_by_date: return None
    if not all(k in basis for k in ('market','retail')): return None
    bases=[]
    for name in ('market','retail'):
        entry=basis[name]
        if not entry.get('verified', False): return None
        if 'old_freight' not in entry or 'old_hsd' not in entry: return None
        freight=_dec(entry['old_freight']); old_hsd=_dec(entry['old_hsd'])
        if freight < 0 or old_hsd <= 0: raise ValueError('Invalid approved freight/HSD base')
        bases.append((freight,old_hsd))
    impact=_dec(impact)
    if impact < 0: raise ValueError('Impact cannot be negative')
    out=[]
    for row in rows:
        if row['date'] not in hsd_by_date: return None
        current=_dec(hsd_by_date[row['date']])
        if current <= 0: raise ValueError('Invalid current HSD')
        recommended=sum((freight*(Decimal(1)+(current-old_hsd)/old_hsd*impact)
                         for freight,old_hsd in bases),Decimal(0))
        # Keep full precision throughout; UI rounds only.
        ton=_dec(row['ton']); actual=_dec(row['rate'])*ton; expected=recommended*ton
        out.append(dict(date=row['date'], hsd=current, recommended=recommended,
                        actual=actual, expected=expected, difference=actual-expected, ton=ton))
    return out

def html_report(rows, issues, source, year, month, logo_uri='', language='ur',
                basis=None, hsd_by_date=None, impact=Decimal('0.50'), mode='available'):
    """Renders month-independent two-page layout; no historical values embedded."""
    if language not in LABELS: raise ValueError('language must be ur or en')
    if mode not in ('available','full'): raise ValueError('mode must be available or full')
    if not 1 <= int(month) <= 12: raise ValueError('invalid month')
    from calendar import monthrange
    labels=LABELS[language]; direction='rtl' if language=='ur' else 'ltr'
    month_title=(MONTHS[month] if language=='ur' else MONTH_EN[month])+f' {year}'
    per_row=calculate_expected(rows,basis,hsd_by_date,impact)
    daily,total=calculate(rows)
    by_date=defaultdict(list)
    for i,r in enumerate(rows): by_date[r['date']].append(i)
    by_comp=defaultdict(list)
    if per_row:
        for c in per_row: by_comp[c['date']].append(c)
    expected_total=sum((x['expected'] for x in per_row),Decimal(0)) if per_row else None
    difference_total=_dec(total['freight'])-expected_total if expected_total is not None else None
    def safe(x): return escape(str(x),quote=True)
    def cell(value,cls=''): return f'<td class="{cls}">{safe(value)}</td>'
    def tr(values,kind=''): return '<tr class="'+kind+'">'+''.join(cell(v) for v in values)+'</tr>'
    def table(head,body):
        return '<table><thead><tr>'+''.join(f'<th>{safe(v)}</th>' for v in head)+'</tr></thead><tbody>'+''.join(body)+'</tbody></table>'
    rate_periods=[]
    for d in daily:
        if rate_periods and rate_periods[-1]['rate']==d['rate'] and d['rate'] is not None:
            rate_periods[-1]['end']=d['date'];rate_periods[-1]['trips']+=d['trips'];rate_periods[-1]['ton']+=d['ton'];rate_periods[-1]['freight']+=d['freight']
        else:rate_periods.append(dict(start=d['date'],end=d['date'],rate=d['rate'],trips=d['trips'],ton=d['ton'],freight=d['freight']))
    period_rows=[tr([(f"{p['start']:%d %b} – {p['end']:%d %b}"),p['trips'],_fmt(p['ton']),
                     _fmt(p['rate']) if p['rate'] is not None else 'MIXED',_fmt(p['freight'])]) for p in rate_periods]
    period_table=table([labels['period'],labels['trip'],labels['tons'],labels['rate'],labels['amount']],period_rows)
    daily_rows=[]
    for d in daily:
        comps=by_comp[d['date']]
        hsd=comps[0]['hsd'] if comps else None
        exp=sum((c['expected'] for c in comps),Decimal(0)) if comps else None
        dif=_dec(d['freight'])-exp if exp is not None else None
        rec=(exp/_dec(d['ton'])) if exp is not None else None
        vals=[d['date'].strftime('%d %b'), d['trips'], _fmt(d['ton']), _fmt(hsd),
              _fmt(d['rate']),_fmt(rec),_fmt(d['freight']),_fmt(exp),_fmt(dif)]
        daily_rows.append('<tr>'+''.join(cell(v, 'gap '+_classify(dif) if idx==8 else '') for idx,v in enumerate(vals))+'</tr>')
    totals=['TOTAL' if language=='en' else labels['total'], total['trips'],_fmt(total['ton']),'—','—','—',
            _fmt(total['freight']),_fmt(expected_total),_fmt(difference_total)]
    daily_rows.append('<tr class="total">'+''.join(cell(v,'gap '+_classify(difference_total) if idx==8 else '') for idx,v in enumerate(totals))+'</tr>')
    daily_table=table([labels[x] for x in ('date','trip','tons','hsd','rate','recommended','amount','exp_amount','gap')],daily_rows)
    def card(label,value,cls=''):
        return f'<div class="card"><small>{safe(label)}</small><b class="{cls}">{safe(value)}</b></div>'
    cards=''.join([card(labels['trips'],_fmt(total['trips'],0)),card(labels['ton'],_fmt(total['ton'])),
                   card(labels['actual'],_fmt(total['freight'])),card(labels['expected'],_fmt(expected_total)),
                   card(labels['difference'],_fmt(difference_total),'gap '+_classify(difference_total))])
    note=labels['pending'] if per_row is None else ''
    if issues:note+=f' | {len(issues)} excluded invalid source entries — review audit'
    if mode=='available': coverage=f"01–{max(x['date'].day for x in daily):02d} {month_title}"
    else:coverage=f'01–{monthrange(year,month)[1]:02d} {month_title} (available entries only)'
    logo=f'<img class="logo" alt="BGL logo" src="{safe(logo_uri)}">' if logo_uri else ''
    html_template=(Path(__file__).resolve().parent/'resources'/'monthly_print_template.html').read_text(encoding='utf8')
    slots={'LANG':language,'DIR':direction,'MONTH':safe(month_title),'TITLE':safe(labels['title']),
           'LOGO':logo,'CARDS':cards,'SUMMARY_TITLE':safe(labels['summary']), 'PERIOD_TABLE':period_table,
           'DAILY_TITLE':safe(labels['daily']),'DAILY_TABLE':daily_table,'COVERAGE':safe(coverage),
           'NOTICE':safe(note),'SOURCE':safe(Path(source).name)}
    for k,v in slots.items():html_template=html_template.replace('{{'+k+'}}',v)
    return html_template

def generate(path,source,year,month,logo=None, language='ur',basis=None,hsd_by_date=None,
             impact=Decimal('0.50'),mode='available', selected_dates=None):
    """Generate local HTML and PDF; never call Netlify or a network service."""
    rows,issues=read_detail(source,year,month)
    if selected_dates is not None:
        chosen=set(selected_dates)
        if any(not isinstance(d,date) or (d.year,d.month)!=(year,month) for d in chosen):
            raise ValueError('Selected dates must belong to selected month/year')
        if not chosen: raise ValueError('Select at least one calendar date')
        rows=[row for row in rows if row['date'] in chosen]
        if not rows: raise ValueError('No detail dispatch entries on selected dates')
    logo_uri=Path(logo).resolve().as_uri() if logo and Path(logo).exists() else ''
    html=html_report(rows,issues,source,year,month,logo_uri,language,basis,hsd_by_date,impact,mode)
    if selected_dates is not None:
        selected_label=', '.join(str(d.day) for d in sorted(set(selected_dates)))
        html=html.replace('01–'+f'{max(r["date"].day for r in rows):02d}', selected_label)
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    html_path=path.with_suffix('.html');html_path.write_text(html,encoding='utf-8')
    import os,subprocess
    if os.name=='nt':
        browser_paths=[Path(os.environ.get('PROGRAMFILES(X86)','C:/Program Files (x86)'))/'Microsoft/Edge/Application/msedge.exe',
                       Path(os.environ.get('PROGRAMFILES','C:/Program Files'))/'Microsoft/Edge/Application/msedge.exe',
                       Path(os.environ.get('PROGRAMFILES','C:/Program Files'))/'Google/Chrome/Application/chrome.exe']
        browser=next((b for b in browser_paths if b.is_file()),None)
        if browser is None:raise RuntimeError('PDF export needs Edge/Chrome; HTML saved: '+str(html_path))
        cmd=[str(browser),'--headless','--disable-gpu','--no-first-run','--no-pdf-header-footer',
             '--print-to-pdf-no-header','--print-to-pdf='+str(path),html_path.resolve().as_uri()]
        result=subprocess.run(cmd,capture_output=True,timeout=90,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        if result.returncode!=0 or not path.is_file() or path.stat().st_size<1000:
            raise RuntimeError('PDF export failed; HTML saved: '+str(html_path))
    else:
        from weasyprint import HTML
        HTML(string=html,base_url=str(path.parent)).write_pdf(str(path))
    return {'pdf':str(path),'html':str(html_path),'total':calculate(rows)[1],
            'comparison_status':'VERIFIED' if calculate_expected(rows,basis,hsd_by_date,impact) is not None else 'BASIS PENDING',
            'issues':issues,'language':language}
