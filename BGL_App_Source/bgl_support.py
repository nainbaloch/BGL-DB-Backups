"""BGL v1.3 support operations. Windows Excel COM required for workbook writes.
No side effects at import time. Installation exposes functions to legacy main module.
"""
from __future__ import annotations
import os, shutil, tempfile, json
from datetime import date, timedelta
from pathlib import Path

REQUIRED = ('Freight','HSD Fuel','Freight Recommendation','Daily Impact','Corporate Summary')
REMOVED = ('Power BI Data','Power BI Dashboard','Automation Settings','AI Audit')


def install_support(ns):
    def read_settings(path):
        s = ns['_legacy_read_settings'](Path(path))
        # Keep approved settings after the management sheet is removed.
        sidecar = ns['DATA_DIR'] / ('settings_' + __import__('hashlib').sha256(str(Path(path).resolve()).encode()).hexdigest()[:16] + '.json')
        if sidecar.exists():
            data = json.loads(sidecar.read_text(encoding='utf-8'))
            for key in ('market_diesel_base','market_rate','retail_rate','current_total','retail_base','pass_through','retail_diesel_base'):
                if key in data: setattr(s, key, float(data[key]))
        return s

    def current_daily(path):
        path=Path(path)
        freight=[x for x in ns['read_freight'](path) if x.start and x.total_freight is not None]
        daily=ns['read_daily_impact'](path)
        if not freight: return daily
        start=max(x.start for x in freight)
        return [x for x in daily if start <= x.d <= date.today()]

    def seed_workbook(db):
        # Never silently replace a user's selected workbook.
        existing=db.get('workbook_path','')
        if existing: return
        bundled=ns['RES_DIR']/'BGL_Original.xlsx'
        if not bundled.is_file(): return
        target=ns['DATA_DIR']/'BGL_Original.xlsx'
        if not target.exists(): shutil.copy2(bundled,target)
        db.set('workbook_path',str(target))

    def _open_com(path):
        import win32com.client
        xl=win32com.client.DispatchEx('Excel.Application')
        xl.Visible=False;xl.DisplayAlerts=False
        try: wb=xl.Workbooks.Open(str(Path(path).resolve()),UpdateLinks=0,ReadOnly=False)
        except BaseException:
            xl.Quit();raise
        if wb.ReadOnly:
            wb.Close(SaveChanges=False);xl.Quit()
            raise RuntimeError('Excel opened workbook read-only')
        return xl,wb

    def _validate(path):
        import openpyxl
        wb=openpyxl.load_workbook(str(path),read_only=False,data_only=False)
        try:
            sheets=set(wb.sheetnames)
            if not set(REQUIRED).issubset(sheets):
                raise ValueError('Missing required sheets: '+str(sorted(set(REQUIRED)-sheets)))
            for sn in REQUIRED:
                if wb[sn].max_row is None: raise ValueError('Unreadable worksheet: '+sn)
        finally: wb.close()

    def _working_copy(src):
        src=Path(src).resolve()
        if src.suffix.lower() not in ('.xlsx','.xlsm') or not src.is_file():
            raise ValueError('Select an existing .xlsx or .xlsm workbook')
        f=tempfile.NamedTemporaryFile(prefix='.bgl_work_',suffix=src.suffix,dir=str(src.parent),delete=False)
        p=Path(f.name);f.close();shutil.copy2(src,p)
        return p

    def write_pso_update_safe(wb_path, rates):
        """Apply NEW official effective dates to validated temp Excel copy, then replace.
        Reject corrections/backdated rates to prevent silent changes to history.
        """
        src=Path(wb_path).resolve();_validate(src)
        official={d:float(v) for d,v in rates}
        if not official: raise ValueError('No PSO rates supplied')
        if any(not isinstance(d,date) or d>date.today() or not 100<=v<=1000 for d,v in official.items()):
            raise ValueError('Invalid official effective date/rate')
        s=read_settings(src)
        # Required constants validated by calculation rather than replaced by guesses.
        ns['calculate'](next(iter(official.values())),s)
        tmp=_working_copy(src)
        xl=wb=None; added=0; days=0
        try:
            xl,wb=_open_com(tmp)
            h=wb.Worksheets('HSD Fuel'); dws=wb.Worksheets('Daily Impact')
            last_h=h.Cells(h.Rows.Count,3).End(-4162).Row
            entries={}
            for rr in range(3,last_h+1):
                dd=ns['_from_serial'](h.Cells(rr,3).Value2)
                val=h.Cells(rr,6).Value2
                if dd is not None and val not in (None,''): entries[dd]=float(val)
            if not entries: raise ValueError('No historical HSD rate in workbook')
            most_recent=max(entries)
            for eff,rate in sorted(official.items()):
                if eff in entries:
                    if abs(entries[eff]-rate)>0.001:
                        raise ValueError(f'Official rate differs from existing history on {eff}; manual review required')
                    continue
                if eff<most_recent:
                    raise ValueError(f'Missing backdated rate {eff}; manual review required')
                prev_rate=entries[most_recent]
                rr=h.Cells(h.Rows.Count,3).End(-4162).Row+1
                h.Cells(rr,2).Value2='HSD'
                h.Cells(rr,3).Value2=ns['_to_serial'](eff)
                h.Cells(rr,4).Value2=ns['_to_serial'](eff)
                h.Cells(rr,5).Value2=prev_rate
                h.Cells(rr,6).Value2=rate
                h.Cells(rr,7).Value2=rate-prev_rate
                h.Cells(rr,8).Value2=(rate-prev_rate)/prev_rate if prev_rate else 0
                h.Cells(rr,9).Value2='PSO POL Archive | '+ns['PSO_URL']
                h.Cells(rr-1,4).Value2=ns['_to_serial'](eff-timedelta(days=1))
                entries[eff]=rate;most_recent=eff;added+=1
            last_d=dws.Cells(dws.Rows.Count,1).End(-4162).Row
            if last_d>=2:
                last_day=ns['_from_serial'](dws.Cells(last_d,1).Value2)
                if last_day is None: raise ValueError('Invalid last Daily Impact date')
                next_day=last_day+timedelta(days=1);out_row=last_d+1
            else:
                next_day=min(entries);out_row=2
            freight=[r for r in ns['read_freight'](src) if r.start and r.total_freight is not None]
            if not freight: raise ValueError('Freight rate history missing')
            while next_day<=date.today():
                hdates=[x for x in entries if x<=next_day]
                frows=[r for r in freight if r.start<=next_day and (r.end is None or next_day<=r.end)]
                if not hdates or not frows: break
                diesel=entries[max(hdates)]
                frow=max(frows,key=lambda r:r.start)
                from dataclasses import replace
                ds=replace(s,current_total=frow.total_freight,
                           market_rate=frow.new_market if frow.new_market is not None else s.market_rate,
                           retail_rate=frow.new_retail if frow.new_retail is not None else s.retail_rate)
                cr=ns['calculate'](diesel,ds)
                values=[ns['_to_serial'](next_day),diesel,ds.current_total,cr.market_change_pct,
                        cr.market_impact_pct,cr.calculated_market,cr.cumulative_change_pct,
                        cr.retail_impact_pct,cr.calculated_retail,cr.recommended,cr.impact,
                        ns['PSO_URL'],'PSO effective rate / carry-forward']
                for col,value in enumerate(values,1):dws.Cells(out_row,col).Value2=value
                out_row+=1;days+=1;next_day+=timedelta(days=1)
            try:
                ws_auto=wb.Worksheets('Automation Settings')
                ws_auto.Range('B11').Value2=ns['_to_serial'](max(entries))
                ws_auto.Range('B12').Value2=entries[max(entries)]
            except Exception:pass
            xl.CalculateFull();wb.Save();wb.Close(SaveChanges=False);wb=None
            xl.Quit();xl=None
            _validate(tmp)
            # Avoid unsafe direct overwrite when no backup exists.
            backup=ns['create_backup'](src)
            os.replace(tmp,src)
            return {'ok':True,'hsd_row_added':added,'daily_appended':days,'backup':str(backup)}
        finally:
            if wb is not None:
                try:wb.Close(SaveChanges=False)
                except Exception:pass
            if xl is not None:
                try:xl.Quit()
                except Exception:pass
            if tmp.exists():tmp.unlink()

    def migrate_workbook(src,dst):
        src=Path(src).resolve();dst=Path(dst).resolve()
        if src==dst:raise ValueError('Source/destination must differ')
        if dst.exists():raise FileExistsError('Migration target exists: '+str(dst))
        _validate(src)
        # Capture settings BEFORE deleting its worksheet, with no inferred values.
        settings=ns['_legacy_read_settings'](src)
        tmp=_working_copy(src)
        xl=wb=None
        try:
            xl,wb=_open_com(tmp)
            for name in REMOVED:
                try: wb.Worksheets(name).Delete()
                except Exception:pass
            actual={sh.Name for sh in wb.Worksheets}
            if actual!=set(REQUIRED):raise ValueError('Migration did not produce exactly five sheets: '+str(actual))
            wb.Save();wb.Close(SaveChanges=False);wb=None;xl.Quit();xl=None
            _validate(tmp)
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(tmp,dst)
            import hashlib
            sidecar=ns['DATA_DIR']/('settings_'+hashlib.sha256(str(dst).encode()).hexdigest()[:16]+'.json')
            sidecar.write_text(json.dumps({key:getattr(settings,key) for key in ('market_diesel_base','market_rate','retail_rate','current_total','retail_base','pass_through','retail_diesel_base')}),encoding='utf-8')
            return dst
        finally:
            if wb is not None:
                try:wb.Close(SaveChanges=False)
                except Exception:pass
            if xl is not None:
                try:xl.Quit()
                except Exception:pass
            if tmp.exists():tmp.unlink()

    ns.update(read_settings=read_settings,current_daily=current_daily,seed_workbook=seed_workbook,
              write_pso_update_safe=write_pso_update_safe,migrate_workbook=migrate_workbook)
