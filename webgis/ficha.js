const porId=new Map(fichas.map(r=>[String(r.id),r]))
const geometrias=new Map(limites.ti.map(f=>[f.properties.codigo,f]))
const fasesTI={
 'Em Estudo':'A área está em estudo. A camada poligonal não inclui todas as áreas nessa etapa.',
 Delimitada:'Os estudos de identificação e delimitação foram aprovados e publicados.',
 Declarada:'A portaria declaratória reconhece os limites e determina a demarcação física.',
 Homologada:'A demarcação foi homologada por decreto presidencial.',
 Regularizada:'A Funai registra a terra como regularizada. A forma de regularização depende da modalidade.',
 'Encaminhada RI':'Rótulo da Funai associado ao encaminhamento para constituição de reserva. Confira a modalidade e os atos específicos.'
}
let mapaFicha,desenhos,limiteAtual
function ajustarFicha(){
 if(mapaFicha&&limiteAtual&&!$('ficha').hidden&&!$('corpoTI').hidden){
  mapaFicha.invalidateSize({pan:false})
  mapaFicha.fitBounds(limiteAtual,{padding:[18,18],animate:false})
 }
}
function filtrarTI(){
 const termo=normalizar($('nomeTI').value)
 const lista=fichas.filter(t=>normalizar(t.nome).includes(termo)||String(t.id)===termo)
 lista.sort((a,b)=>Number(normalizar(b.nome)===termo)-Number(normalizar(a.nome)===termo)||a.nome.localeCompare(b.nome,'pt-BR'))
 choices('listaTI',lista.map(t=>[t.id,t.nome+' · '+t.uf+' · '+t.id]))
 if(!termo)$('listaTI').value='17302'
 $('totalTI').textContent='Terras encontradas · '+lista.length
 $('semTI').hidden=!!lista.length
 $('corpoTI').hidden=!lista.length
 $('imprimir').disabled=$('listaTI').disabled=!lista.length
 if(lista.length)desenharFicha()
}
function abrirFicha(){
 if(!mapaFicha){
  mapaFicha=L.map('mapaTI',{zoomSnap:.1,scrollWheelZoom:false,attributionControl:false})
  L.control.attribution({prefix:'Leaflet'}).addAttribution('IBGE · Funai · MMA').addTo(mapaFicha)
  desenhos=L.layerGroup().addTo(mapaFicha)
  new ResizeObserver(ajustarFicha).observe($('mapaTI'))
  filtrarTI()
 }else ajustarFicha()
}
function desenharFicha(){
 const id=$('listaTI').value,r=porId.get(id)
 if(!r)return
 const i=$('km').selectedIndex,km=[5,10,20][i]
 const area=entornos[id][i],g=geometrias.get(id)
 desenhos.clearLayers()
 const b=L.geoJSON(area,{style:{color:'#ad4728',fillOpacity:.15,dashArray:'6 4',weight:2}})
 limiteAtual=b.getBounds()
 const perto=f=>L.geoJSON(f).getBounds().intersects(limiteAtual.pad(.65))
 const contexto=r.uf.split(',').flatMap(u=>atlas.local[u.trim()]||[]).filter(perto)
 const tooltip=(l,s)=>{const el=document.createElement('span');el.textContent=s;l.bindTooltip(el)}
 L.geoJSON(contexto,{style:{color:'#8fa5a4',weight:1,fillColor:'#faf7eb',fillOpacity:.94},onEachFeature:(f,l)=>tooltip(l,f.properties.nome)}).addTo(desenhos)
 b.options.interactive=false
 b.eachLayer(l=>l.options.interactive=false)
 b.addTo(desenhos)
 if($('ucTI').checked)L.geoJSON(limites.uc.filter(perto),{style:{color:'#006749',weight:1.5,fillOpacity:.22},onEachFeature:(f,l)=>tooltip(l,f.properties.nome)}).addTo(desenhos)
 L.geoJSON(g,{style:{color:'#31209a',weight:2,fillOpacity:.48},onEachFeature:(f,l)=>tooltip(l,r.nome)}).addTo(desenhos)
 $('anel').textContent='┄ Entorno de '+km+' km'
 $('codigoTI').textContent='FUNAI · '+id+' / '+r.uf
 $('tituloTI').textContent=r.nome
 $('dadosTI').replaceChildren()
 for(const [label,value] of [['Área calculada',fmt(r.ha)+' ha'],['Municípios informados pela Funai',r.municipios],['Modalidade',r.modalidade],['Fase registrada',r.fase]]){
  const div=document.createElement('div'),strong=document.createElement('strong')
  strong.textContent=label
  div.append(strong,value)
  $('dadosTI').append(div)
 }
 $('faseTI').textContent=fasesTI[r.fase]||''
 const soma=a=>a.reduce((s,x)=>s+x,0)
 const interior=r.focos[0],fora=r.focos[i+1]
 $('totaisTI').textContent=fmt(soma(interior))+' no interior · '+fmt(soma(fora))+' no entorno de '+km+' km'
 const max=Math.max(...interior,...fora,1)
 $('meses').replaceChildren()
 'Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez'.split(' ').forEach((m,j)=>{
  const col=document.createElement('div')
  col.innerHTML='<div class="dupla"><i style="height:'+100*interior[j]/max+'%"></i><i style="height:'+100*fora[j]/max+'%"></i></div>'+m+'<br><b>'+interior[j]+'</b><br><em>'+fora[j]+'</em>'
  col.title=m+' · interior: '+interior[j]+' · entorno: '+fora[j]
  $('meses').append(col)
 })
 $('serieTI').replaceChildren()
 if(!r.prodes)$('serieTI').textContent='Sem cobertura integral no recorte disponível. Isso não significa desmatamento zero.'
 else r.prodes.forEach((v,j)=>{
  const row=document.createElement('div')
  row.className='bar'
  row.style.setProperty('--w',100*v/Math.max(...r.prodes,.001)+'%')
  row.innerHTML=(2020+j)+'<b>'+fmt(v)+' ha</b>'
  $('serieTI').append(row)
 })
 const ucs=r.ucs.filter(u=>u[0]<=km)
 $('resumoUC').textContent='Unidades de conservação em contato ou até '+km+' km · '+ucs.length
 $('listaUC').replaceChildren()
 for(const [dist,nome,tipo] of ucs){
  const p=document.createElement('p')
  p.textContent=nome+' · '+tipo+' · '+(dist?fmt(dist)+' km':'Contato ou sobreposição')
  $('listaUC').append(p)
 }
 ajustarFicha()
}
$('nomeTI').oninput=filtrarTI
for(const x of ['listaTI','km','ucTI'])$(x).onchange=desenharFicha
$('imprimir').onclick=()=>window.print()
if(location.hash==='#ficha')iniciar('f')
