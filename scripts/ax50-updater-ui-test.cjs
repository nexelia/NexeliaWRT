const fs=require('fs'), assert=require('assert');
const src=fs.readFileSync(process.argv[2],'utf8');
function node(tag,attrs={},children=[]) {
 if(!Array.isArray(children)) children=[children];
 return {tag,attrs,children,disabled:false,querySelectorAll(){return this.children.flatMap(x=>x&&x.tag?[...(x.tag==='button'?[x]:[]),...x.querySelectorAll()]:[]);},replaceChildren(...v){this.children=v;}};
}
function all(n,tag){return n&&n.tag?[...(n.tag===tag?[n]:[]),...n.children.flatMap(x=>all(x,tag))]:[];}
let calls=[],modal,task;
const data={state:'available',current:'RTM.04',version:'RTM.05',digest:'a'.repeat(64),size:9000000,changelog:'Nowe funkcje <script>test</script>',progress:0};
const view=new Function('rpc','document','view','L','E','ui','poll','window',src)(
 {declare:d=>(digest)=>{calls.push([d.method,digest]);return Promise.resolve({...data,state:'downloading'});}},
 {documentElement:{lang:'pl'}},{extend:x=>x},{env:{media:'/luci-static/nexelia'},hasViewPermission:()=>true,url:()=>'/backup'},node,
 {showModal:(t,c)=>modal=c,hideModal:()=>{},addNotification:()=>{},awaitReconnect:()=>{}},{add:f=>task=f},{setTimeout:()=>{},location:{host:'test'}});
async function main(){
 const screen=view.render(data);let buttons=all(screen,'button');
 assert(buttons.some(b=>b.children[0]==='Sprawdź aktualizacje'));
 assert(buttons.some(b=>b.children[0]==='Pobierz'));
 buttons.find(b=>b.children[0]==='Pobierz i zaktualizuj').attrs.click();
 assert.equal(calls.length,0);let flat=modal.flatMap(n=>all(n,'button'));
 const confirm=flat.find(b=>b.children[0]==='Pobierz i zaktualizuj');assert(confirm.disabled);
 let ack=modal.flatMap(n=>all(n,'input'))[0];ack.checked=true;ack.attrs.change();assert(!confirm.disabled);
 await confirm.attrs.click();assert.deepEqual(calls,[['upgrade','a'.repeat(64)]]);
 calls=[];const second=view.render(data);await all(second,'button').find(b=>b.children[0]==='Pobierz').attrs.click();assert.equal(calls[0][0],'download');
 const third=view.render({...data,state:'ready',progress:85});assert(all(third,'button').some(b=>b.children[0]==='Sprawdź aktualizacje'));
 const fourth=view.render({...data,state:'installing',progress:-1});assert(!('value' in all(fourth,'progress')[0].attrs));
 assert(!src.includes('innerHTML'));console.log('PASS updater UI actions, confirmation, download-only and indeterminate flash progress');
}
main().catch(e=>{console.error(e);process.exit(1);});
