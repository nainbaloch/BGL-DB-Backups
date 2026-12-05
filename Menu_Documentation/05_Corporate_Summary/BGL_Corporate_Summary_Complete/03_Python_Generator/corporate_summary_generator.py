#!/usr/bin/env python3
"""Generate a one-page BGL Corporate Summary PDF from the approved Excel workbook.

Reads source cells from Corporate Summary, Daily Impact and Automation Settings.
Does not edit the source workbook. Uses workbook formula rules documented alongside.
Requires openpyxl and reportlab.
"""
from __future__ import annotations
import argparse
from datetime import datetime, date
from pathlib import Path
from openpyxl import load_workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, KeepTogether
from reportlab.lib.units import mm


def fmt_num(v): return f"{v:,.0f}"
def fmt_pct(v): return f"{v*100:.2f}%"
def fmt_date(v):
    if isinstance(v, datetime): return v.strftime('%d-%b-%Y')
    if isinstance(v, date): return v.strftime('%d-%b-%Y')
    return str(v)


def build(source: Path, output: Path):
    wb = load_workbook(source, data_only=False)
    required = {'Corporate Summary','Daily Impact','Automation Settings'}
    missing = required - set(wb.sheetnames)
    if missing: raise ValueError(f"Missing required worksheets: {', '.join(sorted(missing))}")
    summary, daily, settings = wb['Corporate Summary'], wb['Daily Impact'], wb['Automation Settings']
    # Confirm the report labels and the source formula-bearing cells are present.
    if summary['C1'].value != 'Bridgeline Global Logistics Pvt Ltd':
        raise ValueError('Unexpected Corporate Summary source layout/version.')
    # Settings values are actual workbook source values.
    market_diesel_base = float(settings['B2'].value)
    market_current = float(settings['B3'].value)
    retail_current = float(settings['B4'].value)
    combined_current = float(settings['B5'].value)
    retail_base = float(settings['B6'].value)
    pass_through = float(settings['B7'].value)
    retail_diesel_base = float(settings['B8'].value)
    report_date = settings['B10'].value
    latest_hsd_date = settings['B11'].value
    latest_hsd = float(settings['B12'].value)

    rows=[]
    for r in range(2, daily.max_row+1):
        d=daily.cell(r,1).value
        diesel=daily.cell(r,2).value
        current=daily.cell(r,3).value
        if isinstance(d,(datetime,date)) and isinstance(diesel,(int,float)) and isinstance(current,(int,float)):
            rows.append((d,float(diesel),float(current)))
    if not rows: raise ValueError('Daily Impact contains no usable dated source rows.')
    rows.sort(key=lambda x:x[0])
    latest_date, latest_daily_hsd, latest_current = rows[-1]
    # Formula-equivalent calculations from the actual Daily Impact formulas.
    market_diesel_change=(latest_daily_hsd-market_diesel_base)/market_diesel_base
    market_impact=market_diesel_change*pass_through
    calculated_market=round(market_current*(1+market_impact))
    cumulative_diesel_change=(latest_daily_hsd-retail_diesel_base)/retail_diesel_base
    retail_impact=cumulative_diesel_change*pass_through
    calculated_retail=round(retail_base*(1+retail_impact))
    recommended=calculated_market+calculated_retail
    gap=latest_current-recommended  # workbook AI Audit sign convention: Current - Recommended

    styles=getSampleStyleSheet()
    title=ParagraphStyle('title',parent=styles['Title'],fontName='Helvetica-Bold',fontSize=15,leading=18,alignment=TA_CENTER,textColor=colors.HexColor('#17365D'),spaceAfter=2)
    sub=ParagraphStyle('sub',parent=styles['Normal'],fontSize=8,leading=10,alignment=TA_CENTER,textColor=colors.HexColor('#555555'))
    head=ParagraphStyle('head',parent=styles['Heading2'],fontSize=8,leading=10,textColor=colors.white)
    small=ParagraphStyle('small',parent=styles['Normal'],fontSize=7,leading=8)
    doc=SimpleDocTemplate(str(output),pagesize=landscape(A4),rightMargin=5*mm,leftMargin=5*mm,topMargin=4*mm,bottomMargin=4*mm)
    story=[Paragraph('Bridgeline Global Logistics Pvt Ltd',title),Paragraph(f'MANAGEMENT REPORT  |  {fmt_date(report_date)}  |  HSD effective {fmt_date(latest_hsd_date)}',sub),Spacer(1,4*mm)]

    def section(title_text, data, widths):
        t=Table([[Paragraph(title_text,head)]],colWidths=[sum(widths)])
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#17365D')),('LEFTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        body=Table(data,colWidths=widths)
        body.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.35,colors.HexColor('#B7C9D6')),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#D9EAF7')),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),7),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]))
        return [t,body,Spacer(1,3*mm)]

    combined=[['COMBINED DETAIL','VALUE'],['Current Diesel',f'Rs {latest_hsd:,.2f}/L'],['Current Market Base Rate',f'Rs {fmt_num(market_current)}/T'],['Current Retail Rate',f'Rs {fmt_num(retail_current)}/T'],['Current Combined Freight',f'Rs {fmt_num(combined_current)}/T'],['Calculated Market Rate',f'Rs {fmt_num(calculated_market)}/T'],['Calculated Retail Rate',f'Rs {fmt_num(calculated_retail)}/T'],['Calculated Combined Freight',f'Rs {fmt_num(recommended)}/T'],['Gap vs Recommended (Current - Recommended)',f'Rs {fmt_num(gap)}/T']]
    market=[['MARKET BASE RATE','VALUE'],['Market Diesel Base',f'Rs {market_diesel_base:,.2f}/L'],['Diesel Change',fmt_pct(market_diesel_change)],['Impact',fmt_pct(market_impact)],['Calculated Market',f'Rs {fmt_num(calculated_market)}/T']]
    retail=[['RETAIL RATE','VALUE'],['Original Retail Base',f'Rs {fmt_num(retail_base)}/T'],['Original Retail Diesel Base',f'Rs {retail_diesel_base:,.2f}/L'],['Cumulative Diesel Change',fmt_pct(cumulative_diesel_change)],['Cumulative Impact',fmt_pct(retail_impact)],['Calculated Retail',f'Rs {fmt_num(calculated_retail)}/T']]
    left=Table([[Table(combined,colWidths=[66*mm,49*mm]),Table(market,colWidths=[50*mm,37*mm]),Table(retail,colWidths=[50*mm,37*mm])]],colWidths=[105*mm,80*mm,80*mm])
    left.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),2),('RIGHTPADDING',(0,0),(-1,-1),2)]))
    for inner in left._cellvalues[0]:
        inner.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.35,colors.HexColor('#B7C9D6')),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#D9EAF7')),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),7),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]))
    story.extend([left,Spacer(1,3*mm)])
    # Latest 21 dated records, as configured in Automation Settings B19.
    window=int(settings['B19'].value or 21)
    recent=rows[-window:]
    hist=[['DATE','DIESEL Rs/L','CURRENT Rs/T','MARKET CHANGE %','MARKET IMPACT %','CALC MARKET','CUMULATIVE %','RETAIL IMPACT %','CALC RETAIL','RECOMMENDED','IMPACT*']]
    for d,diesel,current in recent:
        md=(diesel-market_diesel_base)/market_diesel_base; mi=md*pass_through; cm=round(market_current*(1+mi))
        cd=(diesel-retail_diesel_base)/retail_diesel_base; ri=cd*pass_through; cr=round(retail_base*(1+ri)); rec=cm+cr
        hist.append([fmt_date(d),f'{diesel:.2f}',fmt_num(current),fmt_pct(md),fmt_pct(mi),fmt_num(cm),fmt_pct(cd),fmt_pct(ri),fmt_num(cr),fmt_num(rec),fmt_num(current-rec)])
    ht=Table(hist,repeatRows=1,colWidths=[24*mm,21*mm,23*mm,24*mm,23*mm,22*mm,23*mm,22*mm,22*mm,25*mm,21*mm])
    ht.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#17365D')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),0.25,colors.HexColor('#AAB7C4')),('FONTSIZE',(0,0),(-1,-1),5.3),('ALIGN',(1,1),(-1,-1),'RIGHT'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F2F6FA')]),('TOPPADDING',(0,0),(-1,-1),1),('BOTTOMPADDING',(0,0),(-1,-1),1)]))
    story.extend([Paragraph('DATE-WISE FREIGHT IMPACT',styles['Heading3']),ht,Spacer(1,2*mm),Paragraph('* Impact = Current - Recommended. Negative means recommended freight is higher than current. Market and Retail remain separate; calculated recommendation does not change implemented freight.',small)])
    output.parent.mkdir(parents=True,exist_ok=True)
    doc.build(story)
    return output

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('workbook',type=Path); p.add_argument('--output',type=Path,default=Path('Corporate_Summary.pdf')); a=p.parse_args(); print(build(a.workbook,a.output))
