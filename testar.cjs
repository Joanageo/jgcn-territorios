const fs=require('fs'),vm=require('vm'),assert=require('assert')
let html=fs.readFileSync('Previa-indigena.html','utf8'), nodes={}
const document={getElementById:id=>nodes[id]??={value:id=='idade'?'5':'BR',add(){}}}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+ `
assert.equal(Object.keys(d).length,28)
for (const u in d)for (const i of ['2','5']){
 el('uf').value=u;el('idade').value=i;render()
 assert(!['cards','fala','listas','fases'].some(k=>/undefined|NaN/.test(el(k).innerHTML??el(k).textContent)))
 if (u=='PE') {assert(el('listas').innerHTML.includes('Yathê'));assert(el('ti').textContent.startsWith('16 '))}
}
`,{document,Option:function(){},assert})
console.log('56 combinações OK')

