from pathlib import Path
import requests,json,zipfile,io,concurrent.futures as cf
def baixar(item):
    nome,url=item
    f=Path('originais')/nome
    if f.exists():return
    r=requests.get(url,timeout=120)
    r.raise_for_status()
    if f.suffix=='.pdf':
        if not r.content.startswith(b'%PDF'):raise ValueError(nome)
    else:
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            if z.testzip():raise ValueError('ZIP corrompido')
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_bytes(r.content)
    f.with_suffix(f.suffix+'.data').write_text(r.headers.get('Last-Modified','sem data'))
with cf.ThreadPoolExecutor(4) as pool:
    list(pool.map(baixar,json.loads(Path('fontes.json').read_text(encoding='utf-8-sig')).items()))
