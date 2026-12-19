// A ordem dos temas também determina o indicador inicial de cada aba.
const $=id=>document.getElementById(id),fmt=x=>x.toLocaleString('pt-BR',{maximumFractionDigits:2})
const temas={i:['pct_fala5','pct_fala2','populacao','etnias','linguas5','li'],q:['lq','cq'],t:['ti']}
const cores={i:['#f6e5bc','#efb37b','#de7c49','#b34b2d','#79263a'],q:['#dcece5','#9bcfc3','#59aa9f','#267878','#123f55'],t:['#efe1ed','#d9b2cc','#b27da5','#85517e','#502955']}
const info={
 pct_fala5:['Uso de língua indígena · 5 anos ou mais',[5,15,30,60],'das pessoas indígenas de 5 anos ou mais'],
 pct_fala2:['Uso de língua indígena · 2 anos ou mais',[5,15,30,60],'das pessoas indígenas de 2 anos ou mais'],
 populacao:['População indígena',[10000,30000,60000,150000],'pessoas indígenas residentes','Contagem de residentes indígenas de todas as idades, dentro e fora de terras indígenas.'],
 etnias:['Diversidade étnica',[80,120,160,200],'etnias declaradas','Categorias declaradas por moradores. A mesma etnia pode aparecer em várias UFs.'],
 linguas5:['Diversidade linguística · 5 anos ou mais',[30,50,80,120],'línguas indígenas declaradas','Considera pessoas indígenas de 5 anos ou mais que utilizam língua indígena no domicílio.'],
 li:['Localidades indígenas',[20,100,300,600],'códigos de localidade indígena','Cada código de localidade é contado uma vez, mesmo quando há várias ocorrências pontuais.'],
 lq:['Localidades quilombolas',[20,100,300,600],'localidades quilombolas','Uma comunidade declarada pode estar associada a várias localidades.'],
 cq:['Comunidades declaradas',[20,100,300,600],'comunidades quilombolas declaradas','Códigos distintos com localidade associada no Censo. A declaração não comprova certificação ou titulação.'],
 ti:['Terras por fase e modalidade',[3,10,30,60],'terras na camada poligonal','Uma terra pode ter vínculo com várias UFs. A contagem nacional usa códigos únicos.']
}
const nacional={populacao:1694836,etnias:391,linguas5:295,li:8579,lq:8441,cq:7666,base2:1626851,fala2:474856,base5:1521956,fala5:433980,pct_fala2:29.19,pct_fala5:28.51,uf:'BR',nome:'Brasil'}
temas.b=['declaracoes','participacao']
cores.b=['#e6ecf2','#b1c8e2','#78a2cc','#416da0','#203c65']
info.declaracoes=['Declarações',[49,199,999,4999],'declarações']
info.participacao=['Participação no Brasil (%)',[1,5,10,25],'% do total nacional']
const ufs=atlas.br.map(x=>x.properties).sort((a,b)=>a.nome.localeCompare(b.nome,'pt-BR'))
for(const p of ufs)$('uf').add(new Option(p.nome,p.uf))
const map=L.map('mapa',{zoomSnap:.1,zoomDelta:.5,scrollWheelZoom:false,minZoom:2,maxZoom:13,attributionControl:false})
L.control.attribution({prefix:'Leaflet'}).addAttribution('Malha IBGE 2022').addTo(map)
let tema='i',layer,labels=L.layerGroup().addTo(map)
function choices(id,arr){
 $(id).replaceChildren(...arr.map(([v,t])=>new Option(t,v)))
}
function fases(){
 let f=atlas.fases.filter(x=>!$('modalidade').value||x.modalidade===$('modalidade').value)
 choices('fase',[['','Todas as fases'],...[...new Set(f.map(x=>x.fase))].sort().map(x=>[x,x])])
}
function iniciar(t){
 $('atlasPrincipal').hidden=t==='f'
 $('ficha').hidden=t!=='f'
 if(t==='f'){
  for(const b of document.querySelectorAll('nav button'))b.setAttribute('aria-pressed',b.dataset.t===t)
  abrirFicha()
  return
 }
 tema=t
 configurarBusca(t)
 for(const b of document.querySelectorAll('nav button'))b.setAttribute('aria-pressed',b.dataset.t===t)
 document.body.style.setProperty('--accent',cores[t][4])
 choices('metrica',temas[t].map(x=>[x,info[x][0]]))
 choices('modalidade',[['','Todas as modalidades'],...[...new Set(atlas.fases.map(x=>x.modalidade))].sort().map(x=>[x,x])])
 fases()
 $('mod').hidden=$('fas').hidden=t!=='t'
 $('esc').hidden=t==='t'||t==='b'
 $('metrica').disabled=t==='t'
 $('nivel').value='br'
 render()
}
// Mesmos cortes para todas as UFs. Sem registro recebe cinza.
function render(){
 window.dispatchEvent(new Event("filtrosAtlas"))
 const k=$('metrica').value,uf=$('uf').value,age=k.endsWith('2')?2:5
 const granular=['li','lq','cq'].includes(k)
 if(!uf||!granular)$('nivel').value='br'
 const mun=$('nivel').value==='mun'
 $('nivel').disabled=!uf
 $('loc').hidden=!mun
 const dados=mun?atlas.local[uf]:atlas.br, pal=cores[tema], [titulo,cortes,unidade,nota]=info[k],lim=mun?[1,3,7,15]:cortes
 const busca=tema==='b',cat=busca?categoriaAtual():null
 const pct=k.startsWith('pct')||k==='participacao',suf=pct?'%':''
 const value=p=>{
  if(busca)return valorBusca(cat,p.uf,k)
  if(k!=='ti')return p[k]
  return atlas.fases.filter(x=>x.uf===p.uf&&(!$('fase').value||x.fase===$('fase').value)&&(!$('modalidade').value||x.modalidade===$('modalidade').value)).reduce((s,x)=>s+x.n,0)||null
 }
 const cor=v=>v==null?'#bcc6c9':pal[lim.filter(x=>v>x).length]
 const texto=v=>v==null?(busca?'Não exibido':'Sem registro'):fmt(v)+suf
 const estado=ufs.find(x=>x.uf===uf)||nacional
 if(mun){
  let old=$('municipio').value
  choices('municipio',[['','Todos os municípios'],...dados.map(f=>[f.properties.codigo,f.properties.nome]).sort((a,b)=>a[1].localeCompare(b[1],'pt-BR'))])
  if(dados.some(f=>f.properties.codigo===old))$('municipio').value=old
 }else $('municipio').replaceChildren()
 const cod=$('municipio').value
 const atual=mun&&cod?dados.find(f=>f.properties.codigo===cod).properties:estado
 const selecionado=p=>mun?p.codigo===cod:p.uf===uf
 function escolher(p){
  if(mun)$('municipio').value=p.codigo
  else $('uf').value=p.uf
  render()
 }
 // Leaflet desenha apenas a escala em uso. O clique seleciona o mesmo código do menu.
 if(layer)map.removeLayer(layer)
 labels.clearLayers()
 layer=L.geoJSON(dados,{style:f=>({fillColor:cor(value(f.properties)),fillOpacity:.97,color:selecionado(f.properties)?'#102c39':'#fffaf2',weight:selecionado(f.properties)?3:mun?.7:1.2}),
 onEachFeature:(f,l)=>{
  const p=f.properties,tip=document.createElement('span')
  tip.textContent=p.nome+' · '+texto(value(p))
  l.bindTooltip(tip,{sticky:true}).on('click',()=>escolher(p))
  l.on('mouseover',()=>l.setStyle({weight:2.4,color:'#142e37'})).on('mouseout',()=>{if(map.hasLayer(l))layer.resetStyle(l)})
 }}).addTo(map)
 map.invalidateSize()
 map.fitBounds(layer.getBounds(),{padding:[12,12],animate:false})
 layer.eachLayer(l=>{
  const p=l.feature.properties
  if(selecionado(p))l.bringToFront()
  if(!mun&&(!['DF','SE','AL','ES','RJ'].includes(p.uf)||map.getSize().x>670)){
   const fix={PE:[-8.35,-37.5],BA:[-12.3,-41.8],GO:[-15.5,-50.4],RN:[-5.9,-36.7],PB:[-7.1,-36.4],SC:[-27.2,-50.4],DF:[-15.7,-47.8],SP:[-22.4,-48.5],MA:[-5.3,-45.4]}
   L.marker(fix[p.uf]||l.getBounds().getCenter(),{interactive:false,keyboard:false,icon:L.divIcon({className:'sigla',html:p.uf,iconSize:[25,14]})}).addTo(labels)
  }
 })
 const ranges=lim.map((v,i)=>i?(pct?'>'+lim[i-1]+' a ':fmt(lim[i-1]+1)+' a ')+fmt(v)+suf:'Até '+fmt(v)+suf)
 ranges.push('Acima de '+fmt(lim[3])+suf,busca?'Sem registro ou abaixo de 20':'Sem registro')
 $('legenda').innerHTML='<b>'+titulo+' · '+(mun?'municípios de '+uf:'por UF')+'</b><div class="escala">'+ranges.map((r,i)=>'<span><i style="background:'+(pal[i]||'#bcc6c9')+'"></i>'+r+'</span>').join('')+'</div>'
 $('ano').textContent=tema==='t'?'FUNAI  /  DEZ 2026':'IBGE  /  CENSO 2022'
 $('nome').textContent=atual.nome+(mun&&cod?' · '+uf:'')
 $('valor').textContent=texto(value(atual))
 $('unidade').textContent=unidade
 if(busca){
  mostrarDistribuicao(cat,atual,escolher)
  return
 }
 $('nota').textContent=pct?fmt(atual['fala'+age])+' de '+fmt(atual['base'+age])+' pessoas nessa faixa etária declararam falar ou utilizar língua indígena em casa.':nota
 $('detalhe').hidden=tema==='t'||!uf
 $('detalhe').textContent=mun?'← Voltar às UFs':granular?'Explorar municípios →':'Ver localidades indígenas por município →'
 $('titulo').textContent=mun?'Maiores valores · '+uf:'Maiores valores · UFs'
 const rank=dados.map(f=>f.properties).filter(p=>value(p)!=null).sort((a,b)=>value(b)-value(a)).slice(0,5)
 $('barras').replaceChildren()
 if(!rank.length)$('barras').textContent='Sem registros para este recorte.'
 for(const p of rank){
  let b=document.createElement('button'),n=document.createElement('b')
  b.className='bar';b.textContent=p.nome;n.textContent=texto(value(p));b.append(n)
  b.style.setProperty('--w',100*value(p)/value(rank[0])+'%');b.onclick=()=>escolher(p);$('barras').append(b)
 }
 $('dica').textContent=mun?'Clique em um município para consultar o valor. A escala municipal mostra contagens de localidades ou comunidades.':tema==='t'?'Os filtros alteram a contagem de terras por UF. Cinza indica que não há registro para a combinação selecionada.':'Selecione uma UF no mapa ou no menu. Na escala municipal, o mapa passa a mostrar localidades ou comunidades.'
}
function escala(){
 if($('nivel').value==='mun'&&tema==='i')$('metrica').value='li'
 render()
}
$('detalhe').onclick=()=>{$('nivel').value=$('nivel').value==='br'?'mun':'br';escala()}
$('nivel').onchange=escala
$('modalidade').onchange=()=>{fases();render()}
for(const id of ['uf','metrica','fase','municipio'])$(id).onchange=render
for(const b of document.querySelectorAll('nav button'))b.onclick=()=>iniciar(b.dataset.t)
$('reset').onclick=()=>{$('uf').value='';iniciar('i')}
iniciar('i')
if(location.hash==='#busca')iniciar('b')

// Reenquadrar ao mudar de tela ou girar o celular, sem interferir no zoom manual.
let larguraAnterior=$('mapa').clientWidth
new ResizeObserver(()=>{
 const largura=$('mapa').clientWidth
 if(largura&&largura!==larguraAnterior&&layer){
  larguraAnterior=largura
  map.invalidateSize({pan:false})
  map.fitBounds(layer.getBounds(),{padding:[12,12],animate:false})
 }
}).observe($('mapa'))
