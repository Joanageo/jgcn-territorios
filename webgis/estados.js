// As fichas são únicas por código. UF é vínculo cadastral, não recorte geométrico.
(()=>{
 const painel=$('porUF'), lista=$('linhasUF')
 const dados=fichas.map(t=>{
  const n=t.focos[0].reduce((a,b)=>a+b,0)
  return {...t,n,densidade:n*100000/t.ha,estados:t.uf.split(',').map(u=>u.trim())}
 })
 let anterior
 function atualizar(){
  const uf=$('uf').value,ti=tema==='t'
  painel.hidden=!ti&&!(tema==='i'&&uf)
  if(painel.hidden)return
  if(anterior!==tema)painel.open=ti
  anterior=tema
  const base=dados.filter(t=>!ti||((!$('fase').value||t.fase===$('fase').value)&&(!$('modalidade').value||t.modalidade===$('modalidade').value)))
  const recorte=base.filter(t=>!uf||t.estados.includes(uf))
  $('regiaoUF').textContent=uf||'Brasil'
  $('quantUF').textContent=recorte.length
  $('compararUF').hidden=!recorte.length
  $('vazioUF').hidden=!!recorte.length
  if(!recorte.length){lista.replaceChildren();return}
  const comFocos=recorte.filter(t=>t.n).length
  $('fogoUF').textContent=comFocos+' / '+recorte.length
  $('regularUF').textContent=recorte.filter(t=>t.fase==='Regularizada').length+' / '+recorte.length
  for(const [id,valor] of [['localUF',100*comFocos/recorte.length],['brUF',100*base.filter(t=>t.n).length/base.length]]){
   $(id).textContent=fmt(valor)+'%'
   $(id).parentElement.style.setProperty('--taxa',valor+'%')
  }
  $('linhaBR').hidden=!uf
  const termo=normalizar($('buscarUF').value),ordenar=$('ordemUF').value
  const resultado=recorte.filter(t=>normalizar(t.nome).includes(termo)||String(t.id)===termo)
  resultado.sort((a,b)=>(ordenar==='nome'?0:b[ordenar]-a[ordenar])||a.nome.localeCompare(b.nome,'pt-BR'))
  $('semUF').hidden=!!resultado.length
  lista.replaceChildren()
  for(const t of resultado){
   const row=lista.insertRow(),b=document.createElement('button')
   b.type='button';b.textContent=t.nome+' ↗'
   b.onclick=()=>{
    iniciar('f')
    $('nomeTI').value=String(t.id);filtrarTI()
    $('voltarUF').hidden=false
    $('voltarUF').onclick=()=>{
     $('ficha').hidden=true;$('atlasPrincipal').hidden=false
     for(const tab of document.querySelectorAll('nav button'))tab.setAttribute('aria-pressed',tab.dataset.t===tema)
     map.invalidateSize();b.focus()
    }
    $('voltarUF').focus()
    $('ficha').scrollIntoView()
   }
   row.insertCell().append(b)
   for(const v of [t.uf,t.fase,fmt(t.ha),fmt(t.n),fmt(t.densidade)])row.insertCell().textContent=v
  }
  $('rolagemUF').scrollTop=0
 }
 window.addEventListener('filtrosAtlas',()=>{
  $('buscarUF').value=''
  $('voltarUF').hidden=true
  atualizar()
 })
 $('buscarUF').oninput=$('ordemUF').onchange=atualizar
 atualizar()
})()
