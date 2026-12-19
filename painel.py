from pathlib import Path
import json,pandas as pd
out=Path('derivados/diversidade')
def read(n):return pd.read_csv(out/(n+'.csv'))
a=read('indicadores')
data={}
for u in a.uf:
 r=a[a.uf==u].iloc[0].to_dict()
 for k in ['etnias_uf','linguas2_uf']:
  b=read(k)
  if u!='BR':b=b[b.uf==u]
  b=b.groupby('nome').declaracoes.sum().sort_values(ascending=False)
  r[k]=[[name,int(v)] for name,v in b.items() if v>=20]
 b=read('fases_uf')
 if u=='BR':
  b=read('modalidades').melt(id_vars='modalidade',var_name='fase_ti',value_name='terras')
 else:b=b[b.uf==u]
 r['fases']=[[x.modalidade,x.fase_ti,int(x.terras)] for x in b.itertuples() if x.terras]
 data[u]=r
assert sum(x[2] for x in data['BR']['fases'])==668
assert sum(x[2] for x in data['PE']['fases'])==16
html=Path('modelo.html').read_text(encoding='utf-8-sig')
Path('Previa-indigena.html').write_text(html.replace('DADOS_AQUI',json.dumps(data,ensure_ascii=False).replace('</','<\\/')),encoding='utf8')
