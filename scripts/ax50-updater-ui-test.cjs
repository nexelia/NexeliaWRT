const fs=require('fs'), assert=require('assert');
const src=fs.readFileSync(process.argv[2],'utf8');
function node(tag,attrs={},children=[]) {
 if(!Array.isArray(children)) children=[children];
 return {tag,attrs,children,disabled:false,querySelectorAll(){return this.children.flatMap(x=>x&&x.tag?[...(x.tag==='button'?[x]:[]),...x.querySelectorAll()]:[]);},replaceChildren(...v){this.children=v;}};
}
function all(n,tag){return n&&n.tag?[...(n.tag===tag?[n]:[]),...n.children.flatMap(x=>all(x,tag))]:[];}
let calls=[],modal,task;
const storage={};const browserWindow={setTimeout:()=>{},location:{host:'test'},sessionStorage:{getItem:k=>storage[k]||null,setItem:(k,v)=>storage[k]=v,removeItem:k=>delete storage[k]}};
const data={state:'available',current:'RTM.04',version:'RTM.05',digest:'a'.repeat(64),size:9000000,changelog:'Nowe funkcje <script>test</script>',progress:0};
const view=new Function('rpc','document','view','L','E','ui','poll','window',src)(
 {declare:d=>(digest)=>{calls.push([d.method,digest]);return Promise.resolve({...data,state:'downloading'});}},
 {documentElement:{lang:'pl'}},{extend:x=>x},{env:{media:'/luci-static/nexelia'},hasViewPermission:()=>true,url:()=>'/backup'},node,
 {showModal:(t,c)=>modal=c,hideModal:()=>{},addNotification:()=>{},awaitReconnect:()=>{}},{add:f=>task=f},browserWindow);
async function main(){
 const screen=view.render(data);let buttons=all(screen,'button');
 assert(buttons.some(b=>b.children[0]==='Sprawdź aktualizacje'));
 assert(buttons.some(b=>b.children[0]==='Pobierz'));
 buttons.find(b=>b.children[0]==='Pobierz i zaktualizuj').attrs.click();
 assert.equal(calls.length,0);let flat=modal.flatMap(n=>all(n,'button'));
 const confirm=flat.find(b=>b.children[0]==='Pobierz i zaktualizuj');assert(confirm.disabled);
 let ack=modal.flatMap(n=>all(n,'input'))[0];ack.checked=true;ack.attrs.change();assert(!confirm.disabled);
 await confirm.attrs.click();assert.deepEqual(calls,[['upgrade','a'.repeat(64)]]);
 calls=[];const second=view.render(data), secondPoll=task;
 const headingBefore=all(second,'h3')[0], notesBefore=all(second,'details')[0];notesBefore.open=true;
 await all(second,'button').find(b=>b.children[0]==='Pobierz').attrs.click();assert.equal(calls[0][0],'download');
 for(let i=0;i<10;i++) await secondPoll();
 assert.strictEqual(all(second,'h3')[0],headingBefore,'release heading stays mounted during progress');
 assert.strictEqual(all(second,'details')[0],notesBefore,'signed notes stay mounted during progress');
 assert.equal(notesBefore.open,true,'expanded changelog stays open');
 const third=view.render({...data,state:'ready',progress:85});assert(all(third,'button').some(b=>b.children[0]==='Sprawdź aktualizacje'));
 const fourth=view.render({...data,state:'installing',progress:-1});assert(!('value' in all(fourth,'progress')[0].attrs));
 const downloading=view.render({...data,state:'downloading',received:4500000});assert.equal(all(downloading,'progress')[0].attrs.value,50);
 const verifying=view.render({...data,state:'verifying',progress:80});assert(!('value' in all(verifying,'progress')[0].attrs));
 assert.equal(all(third,'progress')[0].attrs.value,100);
 assert.equal(all(verifying,'ol')[0].children.length,4);
 assert(all(verifying,'button').every(b=>b.disabled));
 const current=view.render({...data,state:'current'});assert(!all(current,'button').some(b=>b.children[0]==='Pobierz'));
 const restarting=view.render({...data,state:'restarting'});assert(!('value' in all(restarting,'progress')[0].attrs));
 assert.equal(all(restarting,'ol')[0].children[3].attrs['class'],'nx-step-active');
 storage['nx-update-pending']=JSON.stringify({version:data.current,time:Date.now()});
 const completed=view.render({...data,state:'idle'});assert.equal(all(completed,'progress')[0].attrs.value,100);assert(!storage['nx-update-pending']);
 storage['nx-update-pending']=JSON.stringify({version:'other-release',time:Date.now()});
 const wrongVersion=view.render({...data,state:'idle'});assert.equal(all(wrongVersion,'progress').length,0);
 assert(!src.includes('innerHTML'));console.log('PASS updater UI actions, confirmation, download-only and indeterminate flash progress');
}
main().catch(e=>{console.error(e);process.exit(1);});
