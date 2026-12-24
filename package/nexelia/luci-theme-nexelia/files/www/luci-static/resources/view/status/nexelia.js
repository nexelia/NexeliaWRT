// SPDX-License-Identifier: Apache-2.0
'use strict';
'require view';
'require rpc';
'require poll';
var metrics=rpc.declare({object:'nexelia.dashboard',method:'status',expect:{'':{}}});
var board=rpc.declare({object:'system',method:'board',expect:{'':{}}});
var info=rpc.declare({object:'system',method:'info',expect:{'':{}}});
var palette={cpu:'#50e5fc',ram:'#b095ff',radio0:'#50e5fc',radio1:'#b095ff',rx:'#50e5fc',tx:'#b095ff'};
function text(v,unit,digits){return Number.isFinite(v)?v.toLocaleString('pl-PL',{maximumFractionDigits:digits==null?1:digits})+(unit||''):'—';}
var chartSerial=0;
function smoothPath(points){
 if(!points.length)return '';
 var d='M'+points[0].join(',');
 for(var i=1;i<points.length;i++){
  var p0=points[Math.max(0,i-2)],p1=points[i-1],p2=points[i],p3=points[Math.min(points.length-1,i+1)];
  var c1=[p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6],c2=[p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6];
  d+=' C'+c1.map(function(v){return v.toFixed(2);}).join(',')+' '+c2.map(function(v){return v.toFixed(2);}).join(',')+' '+p2.map(function(v){return v.toFixed(2);}).join(',');
 }return d;
}
function svg(lines,w,h,max,grid){
 var ns='http://www.w3.org/2000/svg';
 function add(tag,attrs,parent){var node=document.createElementNS(ns,tag);Object.keys(attrs).forEach(function(k){node.setAttribute(k,attrs[k]);});(parent||el).appendChild(node);return node;}
 var el=document.createElementNS(ns,'svg');el.setAttribute('viewBox','0 0 '+w+' '+h);el.setAttribute('preserveAspectRatio','none');el.setAttribute('aria-hidden','true');el.setAttribute('overflow','visible');
 var defs=add('defs',{}),id='nxchart'+(++chartSerial),top=grid?12:5,bottom=h-6;
 var filter=add('filter',{id:id+'glow',x:'-20%',y:'-50%',width:'140%',height:'200%'},defs);
 add('feGaussianBlur',{stdDeviation:grid?'2':'1.4'},filter);
 if(grid)for(var j=0;j<5;j++)add('path',{d:'M0 '+(top+j*(bottom-top)/4)+' H'+w,stroke:'#36557755','stroke-width':'.7'});
 lines.forEach(function(line,index){
  var values=line[0];if(!values.length)return;
  var low=grid?0:Math.max(0,Math.min(...values)-Math.max(2,(Math.max(...values)-Math.min(...values))*.35));
  var scale=grid?max:Math.max(...values)+Math.max(2,(Math.max(...values)-Math.min(...values))*.35);
  var points=values.map(function(v,i){return [values.length===1?w:i*w/(values.length-1),bottom-(Math.min(scale,Math.max(low,v))-low)*(bottom-top)/(scale-low)];});
  var d=smoothPath(points),gradient=add('linearGradient',{id:id+'fill'+index,x1:0,y1:0,x2:0,y2:1},defs);
  add('stop',{offset:'0%','stop-color':line[1],'stop-opacity':grid?'.33':'.38'},gradient);add('stop',{offset:'100%','stop-color':line[1],'stop-opacity':'.015'},gradient);
  if(points.length>1){
   add('path',{d:d+' L'+w+','+h+' L0,'+h+' Z',fill:'url(#'+id+'fill'+index+')'});
   add('path',{d:d,stroke:line[1],fill:'none','stroke-width':grid?'5':'3',opacity:'.25',filter:'url(#'+id+'glow)','vector-effect':'non-scaling-stroke'});
   add('path',{d:d,stroke:line[1],fill:'none','stroke-width':grid?'2.4':'2.2','stroke-linecap':'round','vector-effect':'non-scaling-stroke'});
  }
  var last=points[points.length-1];add('circle',{cx:last[0],cy:last[1],r:grid?'3.5':'3',fill:line[1]});
 });return el;
}

return view.extend({
 load:function(){return Promise.all([metrics(),board(),info()]);},
 render:function(data){
  var history={cpu:[],ram:[],radio0:[],radio1:[],rx:[],tx:[]},previous=null,root=E('div',{'class':'nx-dashboard'}),lastSuccess=Date.now();
  function metric(name,key,unit,color,note){
   var spark=svg([[history[key],palette[key]]],150,50,key.indexOf('radio')===0?100:100,false);spark.classList.add('nx-spark');
   return E('section',{'class':'nx-card '+color},[E('h3',{},[E('span',{'class':'nx-card-label'},[E('img',{'class':'nx-icon',src:L.env.media+'/icons/'+({cpu:'cpu',ram:'memory',radio0:'wifi',radio1:'wifi'}[key])+'.svg',alt:''}),name]),E('a',{href:L.url('admin','status','overview'),'aria-label':'Szczegóły: '+name},'→')]),spark,E('div',{'class':'nx-metric-value'},[text(data[0][key],'',0),E('span',{'class':'nx-metric-unit'},unit)]),E('div',{'class':'nx-metric-note'},note)]);
  }
  function draw(d,b,i){
   data=[d,b,i];var now=Date.now(),rx=null,tx=null;
   if(previous && now>previous.time && d.uptime>=previous.uptime){var seconds=(now-previous.time)/1000;if(d.rx_bytes>=previous.rx)rx=(d.rx_bytes-previous.rx)*8/seconds/1000000;if(d.tx_bytes>=previous.tx)tx=(d.tx_bytes-previous.tx)*8/seconds/1000000;}
   previous={time:now,rx:d.rx_bytes,tx:d.tx_bytes,uptime:d.uptime};
   ['cpu','ram','radio0','radio1'].forEach(function(k){if(Number.isFinite(d[k])){history[k].push(d[k]);if(history[k].length>40)history[k].shift();}});
   if(rx!==null){history.rx.push(rx);if(history.rx.length>40)history.rx.shift();}if(tx!==null){history.tx.push(tx);if(history.tx.length>40)history.tx.shift();}
   var mem=i.memory||{},total=mem.total?text(mem.total/1048576,' MiB',0):'Pamięć systemowa';
   var cpuNote=(b.system||'Intel-MIPS');
   var orbit=E('div',{'class':'nx-orbit nx-reference'},[E('img',{'class':'nx-orbit-ring',src:L.env.media+'/orbit.png?v=nx06',alt:''}),E('div',{},[E('img',{'class':'nx-product',src:L.env.media+'/ax50.png?v=nx06',alt:'TP-Link Archer AX50 v1, cztery anteny'}),E('p',{'class':'nx-orbit-caption'},'✓ Router odpowiada')])]);
   var graph=svg([[history.rx,palette.rx],[history.tx,palette.tx]],800,200,Math.max(1,...history.rx,...history.tx)*1.15,true);graph.classList.add('nx-chart');
   var ports=[];for(var p=1;p<=4;p++){var speed=d['lan'+p];ports.push(E('div',{'class':'nx-port'},[E('strong',{},'▤  LAN'+p),E('span',{'class':speed>0?'nx-good':'nx-muted'},Number.isFinite(speed)?speed>0?text(speed/1000,' Gb/s',2):'Niepodłączony':'Brak danych')]));}
   var traffic=E('section',{'class':'nx-card'},[E('h3',{},[E('img',{'class':'nx-icon',src:L.env.media+'/icons/traffic.svg',alt:''}),'Ruch sieciowy']),E('div',{'class':'nx-traffic-values'},[E('span',{},'↓ '+text(rx,' Mb/s')),E('span',{},'↑ '+text(tx,' Mb/s'))]),graph,E('div',{'class':'nx-chart-labels'},[E('span',{},'Pobieranie / wysyłanie · ostatnie '+Math.max(0,(history.rx.length-1)*5)+' s'),E('span',{},'Teraz')])]);
   root.replaceChildren(E('div',{'class':'nx-heading'},[E('h2',{},'Twoja sieć pod kontrolą'),E('p',{},'Nexelia WRT · '+(b.model||'Archer AX50')+' · '+(d.release||''))]),E('div',{'class':'nx-overview'},[E('div',{'class':'nx-metrics'},[metric('Procesor','cpu','%','nx-cyan',cpuNote),metric('Wi-Fi 2,4 GHz','radio0','°C','nx-cyan','Punkt dostępowy · temperatura radia')]),orbit,E('div',{'class':'nx-metrics'},[metric('Pamięć','ram','%','nx-purple',text((mem.total-mem.available)/1048576,' MiB w użyciu',0)+' / '+total),metric('Wi-Fi 5 GHz','radio1','°C','nx-purple','Sygnał łącza: '+text(d.signal,' dBm',0))])]),E('div',{'class':'nx-overview-bottom'},[traffic,E('section',{'class':'nx-card'},[E('h3',{},[E('img',{'class':'nx-icon',src:L.env.media+'/icons/ethernet.svg',alt:''}),'Porty Ethernet']),...ports])]),E('div',{'class':'nx-status-strip'},[E('span',{},d.relayd?'◇ AP + relayd':'◇ Tryb sieciowy routera'),E('span',{'class':Number.isFinite(d.signal)?'nx-good':'nx-muted'},Number.isFinite(d.signal)?'◉ Łącze Wi-Fi połączone':'◉ Brak danych łącza Wi-Fi'),E('a',{href:L.url('admin','system','ax50_home')},d.ha_enabled?'⌂ Home Assistant: udostępnianie włączone':'⌂ Home Assistant: wyłączone'),E('span',{},'Czas pracy: '+text(d.uptime/3600,' h'))]));
  }
  draw(...data);
  poll.add(function(){return Promise.all([metrics(),info()]).then(function(d){lastSuccess=Date.now();draw(d[0],data[1],d[1]);}).catch(function(){var badge=root.querySelector('.nx-orbit-caption');if(badge){badge.textContent='Brak aktualnych danych';badge.className='nx-orbit-caption nx-error';}});},5);
  return root;
 },handleSaveApply:null,handleSave:null,handleReset:null
});
