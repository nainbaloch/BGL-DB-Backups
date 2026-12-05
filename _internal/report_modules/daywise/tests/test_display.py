import importlib.util, pathlib, tempfile, unittest
P=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('bgl_pdf',P/'generate_pdf.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class DisplayTests(unittest.TestCase):
 def test_amount(self):
  self.assertEqual(m.format_amount('100.00'),'100')
  self.assertEqual(m.format_amount('100.50'),'100.50')
 def test_dynamic_english(self):
  with tempfile.TemporaryDirectory() as d:
   p=m.render('en',10,2026,pathlib.Path(d)/'demo.pdf',data={'end_day':19,'period_rows':[['']*7], 'day_rows':{'19':['']*7}})
   h=p.with_suffix('.html').read_text(encoding='utf-8')
   self.assertIn('DAYS 16–19',h)
   self.assertNotIn('DAYS 16–31',h)
   self.assertEqual(h.count('<table class="day">'),2)
 def test_under_15(self):
  with tempfile.TemporaryDirectory() as d:
   p=m.render('ur',2,2028,pathlib.Path(d)/'demo.pdf',data={'end_day':10})
   h=p.with_suffix('.html').read_text(encoding='utf-8')
   self.assertNotIn('دن 16 تا',h)
   self.assertEqual(h.count('<table class="day">'),1)
 def test_invalid_day(self):
  with self.assertRaises(ValueError):m.render('en',2,2026,data={'end_day':31})
if __name__=='__main__': unittest.main()
