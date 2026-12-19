// Esta aba usa apenas categorias censitárias por UF de residência.
const normalizar=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]/g,'')
function categoriaAtual(){
 return catalogo.find(c=>c.grupo===$('grupo').value&&c.codigo===$('categoria').value)
}
function filtrarNomes(padrao){
 const grupo=$('grupo').value,termo=normalizar($('termo').value)
 const resultados=catalogo.filter(c=>c.grupo===grupo&&normalizar(c.nome).includes(termo))
 resultados.sort((a,b)=>Number(normalizar(b.nome)===termo)-Number(normalizar(a.nome)===termo)||a.nome.localeCompare(b.nome,'pt-BR'))
 choices('categoria',resultados.map(c=>[c.codigo,c.nome]))
 $('quantidade').textContent='Resultados · '+resultados.length
 $('categoria').disabled=!resultados.length
 if(!resultados.length)$('categoria').add(new Option('Nenhuma correspondência',''))
 const exemplo=grupo==='etnia'?'Xukuru':'Yathê'
 $('termo').placeholder='Ex.: '+exemplo
 if(padrao||!termo){
  const c=resultados.find(x=>x.nome===exemplo)
  if(c)$('categoria').value=c.codigo
 }
}
function configurarBusca(t){
 const ativo=t==='b'
 for(const id of ['campoGrupo','campoTermo','campoCategoria','entidade','rodapeBusca'])$(id).hidden=!ativo
 $('avisoBusca').hidden=true
 $('barras').classList.toggle('distribuicao',ativo)
 if(ativo){
  $('termo').value=''
  $('grupo').value='etnia'
  filtrarNomes(true)
 }
}
// Nunca transformar uma célula omitida em zero.
function valorBusca(c,uf,k){
 if(!c)return null
 const n=uf==='BR'?c.brasil:c.estados[uf]
 if(n==null)return null
 return k==='participacao'?100*n/c.brasil:n
}
function mostrarDistribuicao(c,atual,escolher){
 $('detalhe').hidden=true
 $('barras').replaceChildren()
 $('titulo').textContent='Distribuição por UF'
 $('avisoBusca').hidden=!!c
 $('avisoBusca').textContent=c?'':'Nenhum nome encontrado. Tente outra grafia ou limpe a busca.'
 $('entidade').textContent=c?c.nome:'Nenhuma correspondência'
 $('dica').textContent='Clique em uma barra para selecionar a UF no mapa. Cinza indica ausência de registro ou menos de 20 declarações.'
 $('rodapeBusca').textContent=''
 if(!c){
  for(const id of ['unidade','nota','valor','nome','legenda'])$(id).textContent=''
  return
 }
 const lingua=c.grupo==='lingua'
 const n=valorBusca(c,atual.uf,'declaracoes'),pct=valorBusca(c,atual.uf,'participacao')
 const vezes=lingua?'língua utilizada no domicílio · 2 anos ou mais':'etnia declarada por residentes indígenas'
 $('unidade').textContent=n==null?'Sem registro ou abaixo de 20':$('metrica').value==='participacao'?'das declarações nacionais · '+fmt(n)+' declarações':'declarações'
 $('nota').textContent=vezes.charAt(0).toUpperCase()+vezes.slice(1)+'. '+(c.brasil?'Brasil: '+fmt(c.brasil)+' declarações. ':'Total nacional abaixo de 20. ')+(atual.uf!=='BR'&&n!=null?atual.uf+' responde por '+fmt(pct)+'% desse total.':'')
 $('legenda').firstElementChild.textContent=c.nome+' · '+info[$('metrica').value][0]+' por UF'
 const linhas=ufs.filter(p=>c.estados[p.uf]!=null).sort((a,b)=>c.estados[b.uf]-c.estados[a.uf])
 $('titulo').textContent='Distribuição · '+linhas.length+' de 27 UFs exibidas'
 for(const p of linhas){
  const btn=document.createElement('button'),v=document.createElement('strong')
  const parte=valorBusca(c,p.uf,'participacao')
  btn.className='bar'
  btn.setAttribute('aria-pressed',p.uf===atual.uf)
  btn.style.setProperty('--w',parte+'%')
  btn.textContent=p.nome
  v.textContent=fmt(c.estados[p.uf])+' · '+fmt(parte)+'%'
  btn.append(v)
  btn.onclick=()=>{const y=$('barras').scrollTop;escolher(p);$('barras').scrollTop=y}
  $('barras').append(btn)
 }
 $('rodapeBusca').textContent=linhas.length?'Barras de 0 a 100% do total nacional desta categoria. Contagens estaduais abaixo de 20 ficam ocultas, mas entram no total nacional.':'Nenhuma UF atingiu o mínimo de 20 declarações para exibição.'
}
document.getElementById('termo').oninput=()=>{filtrarNomes(false);render()}
document.getElementById('grupo').onchange=()=>{$('termo').value='';filtrarNomes(true);render()}
document.getElementById('categoria').onchange=()=>render()
