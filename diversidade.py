from obter_diversidade import root,urls
from pathlib import Path
import pandas as pd,geopandas as gp,hashlib,openpyxl
out=Path('derivados/diversidade')
out.mkdir(exist_ok=True)
def save(a,n):
 a.to_csv(out/(n+'.csv'),index=False,encoding='utf-8-sig')
def read(k):
 return pd.read_excel(root/(k+'.xlsx'),header=None,dtype=object)
catalog=[]
for f,url in urls.items():
 p=root/f
 w=openpyxl.load_workbook(p,read_only=True)
 catalog.append([f,url,hashlib.sha256(p.read_bytes()).hexdigest(),','.join(w.sheetnames)])
 w.close()
save(pd.DataFrame(catalog,columns=['arquivo','url','sha256','abas']),'fontes')
siglas='RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF'.split()
ufs=dict(zip('11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53'.split(),siglas))
a=read('c12').iloc[12:40,[0,1,14,15,17,18]].copy()
a.columns=['codigo','nome','populacao','base5','fala5','nao5']
a.iloc[0,:2]=['BR','Brasil']
a.codigo=a.codigo.astype(str)
a['uf']=a.codigo.map({**ufs,'BR':'BR'})
b=read('c13').iloc[10:38,[0,2,3,4]].copy()
b.columns=['codigo','base2','fala2','nao2']
b.codigo=b.codigo.astype(str).replace('Brasil','BR')
a=a.merge(b,validate='1:1')
for k,l in [('s03','etnias'),('s07','linguas5')]:
 b=read(k).iloc[5:33,[0,1,2]].copy()
 b.columns=['nome',l+'_2010',l]
 b.nome=b.nome.str.strip()
 a.nome=a.nome.str.strip()
 a=a.merge(b,on='nome',validate='1:1')
print(len(a),a.uf.tolist())
assert len(a)==28 and a.uf.nunique()==28
for t in ['2','5']:
 x,y,z=['base'+t,'fala'+t,'nao'+t]
 assert (a[x]==a[y]+a[z]).all()
 for col in [x,y,z,'populacao']:
  assert a[col].iloc[0]==a[col].iloc[1:].sum(),col
 a['pct_fala'+t]=(a[y].astype(float)*100/a[x].astype(float)).round(2)
save(a,'indicadores')
print(a[a.uf.isin(['BR','PE','MT','AM'])].to_string(index=False))
for k,n in [('c25','etnias'),('c26','linguas2')]:
 b=read(k).iloc[:,:7]
 b=b[b[2].astype(str).str.fullmatch(r'[0-9]{7}')].copy()
 b['uf']=b[0].astype(str).map(ufs)
 assert b.uf.notna().all() and not b.duplicated([2,4]).any()
 skip=b[5].str.contains('^Sem declaração$|^Não determinada$|^Mal definida$|^Não sabe$|^Outra .* das Américas$|não especificado',case=False)
 c=b[~skip].groupby(['uf',4,5],as_index=False)[6].sum()
 c.columns=['uf','codigo','nome','declaracoes']
 c=c.sort_values(['uf','declaracoes'],ascending=[True,False])
 print(n,c.codigo.nunique(),c[c.uf=='PE'].head(3).to_string(index=False))
 save(c,n+'_uf')
 if k=='c25':
  print('divergências',a.set_index('uf').etnias.iloc[1:].astype(int).sub(c.groupby('uf').size()).loc[lambda x:x!=0])
 else:assert (b.groupby('uf')[6].sum().sort_index()>=a.set_index('uf').fala2.iloc[1:].sort_index()).all()
ti=gp.read_file('originais/Funai/TI.zip')
assert ti.terrai_cod.is_unique
save(pd.crosstab(ti.modalidade,ti.fase_ti).reset_index(),'modalidades')
e=ti.assign(uf=ti.uf_sigla.str.split(',')).explode('uf')
e.uf=e.uf.str.strip()
assert set(e.uf)<=set(siglas)
save(e.groupby(['uf','modalidade','fase_ti']).terrai_cod.nunique().reset_index(name='terras'),'fases_uf')
c=read('c17').iloc[7:580,:9]
print(c[1].head(),ti.terrai_cod.head(),c[1].isna().sum(),c[1].nunique())
c=c.copy()
c['cod']=pd.to_numeric(c[1]).astype(int)
print('sinais',c.loc[c[8].map(type)==str,8].unique())
print('codigos comuns',c.cod.isin(ti.terrai_cod).sum())
d=read('c18')
d=d[d[0].astype(str).isin(ufs)].copy()
print(len(d),d[3].nunique(),d.loc[d[8].map(type)==str,8].unique())
print(d.groupby(0)[8].apply(lambda x:pd.to_numeric(x,errors='coerce').sum()).sum())
print('codigos c18',set(c.cod)-set(pd.to_numeric(d[3])))
print(c.loc[~c.cod.isin(ti.terrai_cod),[1,3]].head())
assert c.cod.is_unique and len(c)==573 and len(d)==602
assert set(pd.to_numeric(d[3]))==set(c.cod)
cross=c[['cod',3]].rename(columns={3:'nome_censo'}).merge(ti[['terrai_cod','terrai_nom','modalidade','fase_ti']],left_on='cod',right_on='terrai_cod',how='outer',validate='1:1',indicator=True)
cross['resultado']=cross.pop('_merge').map({'both':'mesmo código','left_only':'somente censo','right_only':'somente Funai'})
for col in ['cod','terrai_cod']:cross[col]=cross[col].astype('Int64')
save(cross,'conferencia_ti')
print(cross.resultado.value_counts())
print('C17',c[8].value_counts().reindex(['X','-']))
