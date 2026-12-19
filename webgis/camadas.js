// Cada camada usa seu próprio plano de desenho acima do mapa coroplético.
const config={
 uc:{cor:'#006749',rotulo:'UC',ano:2026,z:410},
 ti:{cor:'#31209a',rotulo:'TI',ano:2026,z:420},
 tq:{cor:'#a40751',rotulo:'TQ',ano:2022,z:430}
}
const grupos={}
for(const [id,c] of Object.entries(config)){
 const pane=map.createPane(id)
 pane.style.zIndex=c.z
 // O clique continua chegando à UF ou ao município abaixo dos contornos.
 pane.style.pointerEvents='none'
 c.canvas=L.canvas({pane:id,padding:.25})
 $(id).parentElement.style.setProperty('--tom',c.cor)
 $(id).addEventListener('change',atualizarCamadas)
}
// Os filtros de fase e modalidade só dizem respeito às TIs.
function atualizarCamadas(){
 const ativos=[]
 for(const [id,c] of Object.entries(config)){
  const fase=id==='ti'&&tema==='t'?$('fase').value:''
  const tipo=id==='ti'&&tema==='t'?$('modalidade').value:''
  const chave=tipo+'|'+fase
  if(grupos[id]&&(!$(id).checked||c.chave!==chave)){
   map.removeLayer(grupos[id])
   delete grupos[id]
  }
  if(!$(id).checked)continue
  if(!grupos[id]){
   c.chave=chave
   const dados=limites[id].filter(f=>(!fase||f.properties.classe===fase)&&(!tipo||f.properties.tipo===tipo))
   grupos[id]=L.geoJSON(dados,{
    pane:id,renderer:c.canvas,interactive:false,
    style:{color:c.cor,weight:id==='tq'?2.4:1.45,fillOpacity:.21,dashArray:id==='tq'?'5 3':null}
   }).addTo(map)
  }
  ativos.push(c.rotulo+' '+c.ano+' · '+fmt(grupos[id].getLayers().length))
 }
 $('resumo').textContent=ativos.length?'Brasil: '+ativos.join('  /  '):'Marque uma ou mais camadas para comparar limites.'
 $('limpar').disabled=!ativos.length
 $('consulta').hidden=!ativos.length
 $('consulta').textContent='Passe o cursor ou toque em uma área para identificar os limites. Use + para aproximar.'
}
// Teste ponto em polígono em coordenadas geográficas para leitura exploratória.
function dentro(anel,x,y){
 let sim=false
 for(let i=0,j=anel.length-1;i<anel.length;j=i++){
  const [a,b]=anel[i],[c,d]=anel[j]
  if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)sim=!sim
 }
 return sim
}
function consultar({latlng}){
 if($('consulta').hidden)return
 const lista=[]
 for(const [id,g] of Object.entries(grupos))g.eachLayer(l=>{
  if(!l.getBounds().contains(latlng))return
  const {geometry:h,properties:p}=l.feature
  const areas=h.type==='Polygon'?[h.coordinates]:h.coordinates
  if(areas.some(area=>area.reduce((r,anel)=>r!==dentro(anel,latlng.lng,latlng.lat),false))){
   lista.push([config[id].rotulo+' '+config[id].ano,p.nome,p.classe,p.tipo].filter(Boolean).join(' · '))
  }
 })
 $('consulta').textContent=lista.join('\n')||'Nenhum limite ativo identificado aqui na malha de visualização.'
}
map.on('mousemove',L.Util.throttle(consultar,90)).on('click',consultar)
function ajustar(){
 for(const id of Object.keys(config))map.getPane(id).style.opacity=$('alpha').value/100
 $('percent').textContent=$('alpha').value+'%'
}
function limpar(){
 for(const id of Object.keys(config))$(id).checked=false
 atualizarCamadas()
}
$('alpha').oninput=ajustar
$('limpar').onclick=limpar
$('reset').addEventListener('click',()=>{limpar();$('alpha').value=85;ajustar()})
window.addEventListener('filtrosAtlas',atualizarCamadas)
ajustar()
atualizarCamadas()
