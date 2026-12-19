from obter_diversidade import *
import openpyxl
for p in sorted(root.glob('*.xlsx')):
 w=openpyxl.load_workbook(p,read_only=True,data_only=True);s=w.worksheets[0]
 print(p.stem,s.max_row,' '.join(str(v) for r in s.iter_rows(min_row=3,max_row=5,max_col=3,values_only=True) for v in r if v)[:91])

