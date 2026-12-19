from pathlib import Path
import requests, concurrent.futures as cf,io,zipfile
root=Path('originais/IBGE/diversidade')
root.mkdir(exist_ok=True,parents=True)
base='https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Etnias_e_Linguas_Indigenas_principais_caracteristicas_sociodemograficas_Resultados_do_universo/'
urls={f'{k}{i:02}.xlsx':base+d+'/xlsx/'+f+'.xlsx' for k,d,n,t in [('s','Tabelas_selecionadas',9,'Tabela_selecionada_{}'),('c','Tabelas_complementares',26,'Tabela_complementar_{:02}'),('a','Apendices',9,'Apendice_{:02}')] for i in range(1,n+1) for f in [t.format(i)]}
def get(name):
 p=root/name
 if p.exists():return
 try:
  r=requests.get(urls[name],timeout=45)
  r.raise_for_status()
  with zipfile.ZipFile(io.BytesIO(r.content)) as z:assert not z.testzip()
  p.write_bytes(r.content)
 except Exception as e:print(name,str(e)[:85])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(5) as pool:list(pool.map(get,urls))
 print(len(list(root.glob('*.xlsx'))))
