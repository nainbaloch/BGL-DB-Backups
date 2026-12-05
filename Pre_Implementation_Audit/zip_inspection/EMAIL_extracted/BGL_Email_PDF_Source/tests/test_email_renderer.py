import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from email_renderer import render_email_html,LABELS
class TestEmailRenderer(unittest.TestCase):
 def test_blank_does_not_contain_history(self):
  h=render_email_html()
  self.assertNotIn('16-Sep',h);self.assertNotIn('2026-10-07',h)
  self.assertIn('FREIGHT RATE CALCULATION SUMMARY',h)
 def test_all_headers(self):
  h=render_email_html()
  self.assertIn('MARKET BASE RATE',h);self.assertIn('RETAIL RATE',h)
  self.assertIn('DETAIL',h);self.assertIn('VALUE',h)
 def test_escapes_untrusted(self):
  h=render_email_html({'location':'<script>alert(1)</script>','combined':{'Current Diesel':'<b>123</b>'}})
  self.assertNotIn('<script>',h);self.assertIn('&lt;script&gt;',h);self.assertNotIn('<b>123</b>',h)
 def test_dynamic_daily(self):
  h=render_email_html({'date_range':'1–19','daily':[{'Date':'1','Current Rate':'123'},{'Date':'19','Impact':'-2'}]})
  self.assertIn('1–19',h);self.assertIn('123',h);self.assertIn('-2',h)
if __name__=='__main__':unittest.main()
