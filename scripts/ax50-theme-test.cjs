const fs=require('fs'),assert=require('assert');
class Node {constructor(tag,attrs={},children=[]){this.tag=tag;this.attrs=attrs;this.children=Array.isArray(children)?children:[children];this.classList={add:(s)=>this.attrs.class=(this.attrs.class||'')+' '+s};}setAttribute(k,v){this.attrs[k]=v;}appendChild(c){this.children.push(c);}replaceChildren(...c){this.children=c;}querySelector(sel){return all(this).find(n=>(n.attrs.class||'').split(' ').includes(sel.slice(1)))||null;}}
function all(n){return n instanceof Node?[n,...n.children.flatMap(all)]:[];}function text(n){return n instanceof Node?n.children.map(text).join(' '):typeof n==='string'?n:'';}
let time=10000,callback;Date.now=()=>time;
let data={cpu:8,ram:55,radio0:67,radio1:68,uptime:100,signal:-67,lan1:1000,lan2:1000,lan3:0,lan4:0,rx_bytes:1000000,tx_bytes:100000,release:'RTM.06',ha_enabled:true,relayd:true};
let board={model:'TP-Link Archer AX50',system:'Intel-MIPS',kernel:'7.3.7'},info={memory:{total:200000000,available:100000000}};
const source=fs.readFileSync(process.argv[2],'utf8');
const view=new Function('view','rpc','poll','document','E','L',source)(
 {extend:o=>o},{declare:d=>()=>Promise.resolve(d.object==='nexelia.dashboard'?data:d.method==='board'?board:info)},
 {add:fn=>callback=fn},{createElementNS:(ns,tag)=>{let n=new Node(tag);n.namespaceURI=ns;return n;}},(t,a,c)=>new Node(t,a,c),{env:{media:'/luci-static/nexelia'},url:(...v)=>'/'+v.join('/')});
async function main(){
 const root=view.render([data,board,info]);assert(text(root).includes('Intel-MIPS'));assert(text(root).includes('RTM.06'));
 assert.equal(all(root).filter(n=>n.attrs.src?.includes('orbit.png')).length,1);assert.equal(all(root).filter(n=>n.attrs.src?.includes('ax50.png')).length,1);
 time=15000;data={...data,uptime:105,rx_bytes:2000000,tx_bytes:200000};await callback();
 assert(text(root).includes('1,6 Mb/s'));assert(all(root).some(n=>n.tag==='linearGradient'));assert(all(root).some(n=>n.tag==='path'&&String(n.attrs.d).includes('C')));
 time=20000;data={...data,uptime:1,rx_bytes:100,tx_bytes:10};await callback();assert(!text(root).includes('NaN'));assert(!text(root).includes('Infinity'));
 console.log('PASS dashboard real data, shared orbit/product, rate calculation, restart handling and gradient curves');
}
main().catch(e=>{console.error(e);process.exit(1);});
