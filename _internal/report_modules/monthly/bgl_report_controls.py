"""BGL report selection UI: Month or multi-date calendar. Offline; no invented records.

Designed to integrate into the full BGL Windows app later. Uses the already
verified detail-only monthly PDF engine for actual rows. The two-page *Day-wise*
reference-style renderer is separate and is not wired here yet.
"""
from __future__ import annotations
import calendar
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import date
from pathlib import Path

from bgl_monthly_dispatch import generate

ROOT = Path(__file__).resolve().parent
MONTHS = list(calendar.month_name)[1:]


class ReportControls(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=16)
        self.workbook = tk.StringVar()
        self.language = tk.StringVar(value='ur')
        today = date.today()
        self.year = tk.IntVar(value=today.year)
        self.month = tk.IntVar(value=today.month)
        self.selected: set[date] = set()
        self.mode = tk.StringVar(value='month')
        self.buttons = {}

        ttk.Label(self, text='BGL Report Controls', font=('Arial', 15, 'bold')).grid(row=0, column=0, columnspan=7, sticky='w', pady=(0, 15))
        ttk.Label(self, text='Dispatch Excel').grid(row=1, column=0, sticky='w')
        ttk.Entry(self, textvariable=self.workbook, width=54).grid(row=1, column=1, columnspan=5, sticky='ew')
        ttk.Button(self, text='Browse…', command=self.browse).grid(row=1, column=6)

        ttk.Radiobutton(self, text='Month — full selected month', variable=self.mode, value='month', command=self.refresh).grid(row=2,column=0,columnspan=3,sticky='w',pady=8)
        ttk.Radiobutton(self, text='Date-wise — selected calendar dates', variable=self.mode, value='dates', command=self.refresh).grid(row=2,column=3,columnspan=4,sticky='w')

        ttk.Label(self, text='Month').grid(row=3,column=0,sticky='w')
        ttk.Combobox(self, state='readonly', values=MONTHS, width=14, textvariable=tk.StringVar(), name='month_display').grid(row=3,column=1,sticky='w')
        self.month_box = self.nametowidget('month_display')
        self.month_box.current(today.month-1)
        self.month_box.bind('<<ComboboxSelected>>', self.change_month)
        ttk.Label(self, text='Year').grid(row=3,column=2,sticky='e')
        ttk.Spinbox(self, from_=1900,to=2100,textvariable=self.year,width=8,command=self.refresh).grid(row=3,column=3,sticky='w')
        ttk.Label(self, text='🌐 Language').grid(row=3,column=4,sticky='e')
        ttk.Combobox(self,values=['ur','en'],textvariable=self.language,state='readonly',width=7).grid(row=3,column=5,sticky='w')
        self.calendar_frame=ttk.LabelFrame(self,text='Choose multiple dates',padding=8)
        self.calendar_frame.grid(row=4,column=0,columnspan=7,sticky='ew',pady=12)
        self.count_label=ttk.Label(self,text='')
        self.count_label.grid(row=5,column=0,columnspan=7,sticky='w')
        ttk.Button(self,text='Preview / Print PDF',command=self.export).grid(row=6,column=0,columnspan=7,sticky='ew',pady=10)
        ttk.Label(self,text='HSD comparison stays BASIS PENDING without independently verified HSD bases.',wraplength=700).grid(row=7,column=0,columnspan=7,sticky='w')
        self.refresh()

    def browse(self):
        file=filedialog.askopenfilename(title='Select individual dispatch Excel',filetypes=[('Excel workbooks','*.xlsx *.xlsm')])
        if file:self.workbook.set(file)

    def change_month(self, event=None):
        self.month.set(self.month_box.current()+1)
        self.selected.clear()
        self.refresh()

    def toggle_day(self, day):
        d=date(self.year.get(),self.month.get(),day)
        if d in self.selected:self.selected.remove(d)
        else:self.selected.add(d)
        self.refresh()

    def refresh(self):
        for child in self.calendar_frame.winfo_children():child.destroy()
        year=self.year.get(); month=self.month_box.current()+1
        self.month.set(month)
        self.selected={d for d in self.selected if d.year==year and d.month==month}
        if self.mode.get()=='month':
            ttk.Label(self.calendar_frame,text=f'All available individual dispatch entries for {MONTHS[month-1]} {year}').pack(anchor='w')
            self.count_label.configure(text='Month mode: full month; missing dates are not invented.')
            return
        grid=ttk.Frame(self.calendar_frame)
        grid.pack(anchor='w')
        for col,day in enumerate(('Mon','Tue','Wed','Thu','Fri','Sat','Sun')):
            ttk.Label(grid,text=day,width=7,anchor='center').grid(row=0,column=col)
        for row,week in enumerate(calendar.monthcalendar(year,month),start=1):
            for col,day in enumerate(week):
                if day:
                    d=date(year,month,day)
                    style='Selected.TButton' if d in self.selected else 'TButton'
                    b=ttk.Button(grid,text=str(day),width=6,style=style,command=lambda x=day:self.toggle_day(x))
                    b.grid(row=row,column=col,padx=2,pady=2)
        self.count_label.configure(text=f'Selected dates: {", ".join(str(d.day) for d in sorted(self.selected)) or "none"}')

    def export(self):
        path=Path(self.workbook.get())
        if not path.is_file():messagebox.showerror('Excel required','Select a valid individual dispatch Excel file.');return
        if self.mode.get()=='dates' and not self.selected:
            messagebox.showerror('Dates required','Select one or more dates from calendar.');return
        file=filedialog.asksaveasfilename(defaultextension='.pdf',filetypes=[('PDF','*.pdf')],initialfile=f'BGL_{self.year.get()}_{self.month.get():02d}_{self.mode.get()}_{self.language.get()}.pdf')
        if not file:return
        try:
            result=generate(file,path,self.year.get(),self.month.get(),
                            logo=ROOT/'resources'/'BGL_Logo.png',language=self.language.get(),
                            mode='full' if self.mode.get()=='month' else 'available',
                            selected_dates=None if self.mode.get()=='month' else set(self.selected))
        except Exception as exc:
            messagebox.showerror('PDF not generated',str(exc));return
        messagebox.showinfo('PDF generated',f'{result["pdf"]}\nHSD: {result["comparison_status"]}')


def main():
    root=tk.Tk();root.title('BGL — Month / Date-wise PDF');root.minsize(760,550)
    style=ttk.Style(root)
    style.configure('Selected.TButton',foreground='blue')
    ReportControls(root).pack(fill='both',expand=True)
    root.mainloop()

if __name__=='__main__':main()
