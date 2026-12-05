"""Run with python -m unittest discover -s tests, from module folder."""
import unittest
import tempfile
from pathlib import Path
from datetime import date
import openpyxl
from bgl_monthly_dispatch import read_detail, generate

class DateSelectionTests(unittest.TestCase):
    def test_month_and_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); sheet=base/'source.xlsx'
            book=openpyxl.Workbook();tab=book.active
            tab.append(['vehicle','ton','date','per ton'])
            tab.append(['A',10,date(2026,10,1),100])
            tab.append(['B',15,date(2026,10,3),100])
            book.save(sheet)
            month=generate(base/'month.pdf',sheet,2026,10,language='en')
            self.assertEqual(month['total']['trips'],2)
            dates=generate(base/'dates.pdf',sheet,2026,10,language='ur',selected_dates={date(2026,10,3)})
            self.assertEqual(dates['total']['trips'],1)
            self.assertEqual(dates['total']['ton'],15)
            self.assertEqual(dates['comparison_status'],'BASIS PENDING')
            with self.assertRaises(ValueError):
                generate(base/'invalid.pdf',sheet,2026,10,selected_dates={date(2026,9,3)})
            with self.assertRaises(ValueError):
                generate(base/'empty.pdf',sheet,2026,10,selected_dates={date(2026,10,2)})
if __name__ == '__main__':unittest.main()
