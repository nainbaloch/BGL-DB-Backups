import sys, tempfile, unittest
from datetime import date
from pathlib import Path
from decimal import Decimal
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bgl_monthly_dispatch import read_detail, calculate_expected, html_report,generate
from openpyxl import Workbook
class MonthlyTests(unittest.TestCase):
 def test_comparison_sign_and_basis(self):
  rows=[dict(date=date(2026,2,1),ton=10,rate=105,amount=1050)]
  basis={'market':{'verified':True,'old_freight':90,'old_hsd':100},'retail':{'verified':True,'old_freight':10,'old_hsd':100}}
  self.assertIsNone(calculate_expected(rows,basis,{}))
  actual=calculate_expected(rows,basis,{date(2026,2,1):100})[0]
  self.assertEqual(actual['difference'],Decimal('50'))
  self.assertIn('class="gap high"',html_report(rows,[],'dummy.xlsx',2026,2,language='en',basis=basis,hsd_by_date={date(2026,2,1):100}))
  rows[0]['rate']=95;rows[0]['amount']=950
  self.assertIn('class="gap low"',html_report(rows,[],'dummy.xlsx',2026,2,language='ur',basis=basis,hsd_by_date={date(2026,2,1):100}))
 def test_generated_bilingual_and_pivot_ignored(self):
  with tempfile.TemporaryDirectory() as t:
   x=Path(t)/'synthetic.xlsx';wb=Workbook();s=wb.active;s.title='Detail';s.append(['vehicle','ton','date','per ton']);s.append(['V1',10,date(2026,2,1),105]);s.append(['V2',20,date(2026,2,2),100]);pv=wb.create_sheet('Pivot');pv.append(['Date','TOTAL']);pv.append(['all',30]);wb.save(x)
   rows,issues=read_detail(x,2026,2);self.assertEqual(len(rows),2)
   for lang in ('ur','en'):
    out=generate(Path(t)/f'{lang}.pdf',x,2026,2,language=lang)
    self.assertEqual(out['total']['trips'],2)
    self.assertEqual(out['comparison_status'],'BASIS PENDING')
    self.assertTrue(Path(out['pdf']).stat().st_size>1000)
    import fitz
    pdf=fitz.open(out['pdf']);self.assertEqual(len(pdf),2,lang)
    self.assertEqual(round(pdf[0].rect.width),842)
    pdf.close()
if __name__=='__main__':unittest.main()
