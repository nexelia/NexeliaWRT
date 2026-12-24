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
function path(values,w,h,max){return values.map(function(v,i){return (i?'L':'M')+(i*w/Math.max(1,values.length-1)).toFixed(1)+','+(h-Math.min(max,Math.max(0,v))*h/max).toFixed(1);}).join(' ');}
function svg(lines,w,h,max,grid){
 var el=document.createElementNS('http://www.w3.org/2000/svg','svg');el.setAttribute('viewBox','0 0 '+w+' '+h);el.setAttribute('preserveAspectRatio','none');el.setAttribute('aria-hidden','true');
 if(grid)for(var j=1;j<5;j++){var g=document.createElementNS(el.namespaceURI,'path');g.setAttribute('d','M0 '+j*h/5+' H'+w);g.setAttribute('stroke','#35517066');g.setAttribute('stroke-width','1');el.appendChild(g);}
 lines.forEach(function(line){if(!line[0].length)return;var p=document.createElementNS(el.namespaceURI,'path');p.setAttribute('d',path(line[0],w,h,max));p.setAttribute('stroke',line[1]);p.setAttribute('fill','none');p.setAttribute('stroke-width',grid?'2.5':'2');p.setAttribute('vector-effect','non-scaling-stroke');el.appendChild(p);});return el;
}
return view.extend({
 load:function(){return Promise.all([metrics(),board(),info()]);},
 render:function(data){
  var history={cpu:[],ram:[],radio0:[],radio1:[],rx:[],tx:[]},previous=null,root=E('div',{'class':'nx-dashboard'}),lastSuccess=Date.now();
  function metric(name,key,unit,color,note){
   var spark=svg([[history[key],palette[key]]],150,50,key.indexOf('radio')===0?100:100,false);spark.classList.add('nx-spark');
   return E('section',{'class':'nx-card '+color},[E('h3',{},[name,E('a',{href:L.url('admin','status','overview'),'aria-label':'Szczegóły: '+name},'→')]),spark,E('div',{'class':'nx-metric-value'},[text(data[0][key],'',0),E('span',{'class':'nx-metric-unit'},unit)]),E('div',{'class':'nx-metric-note'},note)]);
  }
  function draw(d,b,i){
   data=[d,b,i];var now=Date.now(),rx=null,tx=null;
   if(previous && now>previous.time && d.uptime>=previous.uptime){var seconds=(now-previous.time)/1000;if(d.rx_bytes>=previous.rx)rx=(d.rx_bytes-previous.rx)*8/seconds/1000000;if(d.tx_bytes>=previous.tx)tx=(d.tx_bytes-previous.tx)*8/seconds/1000000;}
   previous={time:now,rx:d.rx_bytes,tx:d.tx_bytes,uptime:d.uptime};
   ['cpu','ram','radio0','radio1'].forEach(function(k){if(Number.isFinite(d[k])){history[k].push(d[k]);if(history[k].length>40)history[k].shift();}});
   if(rx!==null){history.rx.push(rx);if(history.rx.length>40)history.rx.shift();}if(tx!==null){history.tx.push(tx);if(history.tx.length>40)history.tx.shift();}
   var mem=i.memory||{},total=mem.total?text(mem.total/1048576,' MiB',0):'Pamięć systemowa';
   var cpuNote=(b.system||'Intel-MIPS')+' · '+(b.kernel||'');
   var orbit=E('div',{'class':'nx-orbit'},[E('div',{'class':'nx-orbit-glow'}),E('div',{},[E('img',{'class':'nx-product',src:L.env.media + '/ax50.png',alt:'TP-Link Archer AX50 v1, cztery anteny'}),E('p',{'class':'nx-orbit-caption'},'✓ Router odpowiada')])]);
   var graph=svg([[history.rx,palette.rx],[history.tx,palette.tx]],800,200,Math.max(1,...history.rx,...history.tx)*1.15,true);graph.classList.add('nx-chart');
   var ports=[];for(var p=1;p<=4;p++){var speed=d['lan'+p];ports.push(E('div',{'class':'nx-port'},[E('strong',{},'▤  LAN'+p),E('span',{'class':speed>0?'nx-good':'nx-muted'},Number.isFinite(speed)?speed>0?text(speed/1000,' Gb/s',2):'Niepodłączony':'Brak danych')]));}
   var traffic=E('section',{'class':'nx-card'},[E('h3',{},'Ruch sieciowy'),E('div',{'class':'nx-traffic-values'},[E('span',{},'↓ '+text(rx,' Mb/s')),E('span',{},'↑ '+text(tx,' Mb/s'))]),graph,E('div',{'class':'nx-chart-labels'},[E('span',{},'Historia bieżącej sesji'),E('span',{},'Teraz')])]);
   root.replaceChildren(E('div',{'class':'nx-heading'},[E('h2',{},'Twoja sieć pod kontrolą'),E('p',{},'Nexelia WRT · '+(b.model||'Archer AX50')+' · '+(d.release||''))]),E('div',{'class':'nx-overview'},[E('div',{'class':'nx-metrics'},[metric('Procesor','cpu','%','nx-cyan',cpuNote),metric('Wi-Fi 2,4 GHz','radio0','°C','nx-cyan','Temperatura układu radiowego')]),orbit,E('div',{'class':'nx-metrics'},[metric('Pamięć','ram','%','nx-purple',total),metric('Wi-Fi 5 GHz','radio1','°C','nx-purple','Sygnał łącza: '+text(d.signal,' dBm',0))])]),E('div',{'class':'nx-overview-bottom'},[traffic,E('section',{'class':'nx-card'},[E('h3',{},'Porty Ethernet'),...ports])]),E('div',{'class':'nx-status-strip'},[E('span',{},d.relayd?'◇ AP + relayd':'◇ Tryb sieciowy routera'),E('span',{'class':Number.isFinite(d.signal)?'nx-good':'nx-muted'},Number.isFinite(d.signal)?'◉ Łącze Wi-Fi połączone':'◉ Brak danych łącza Wi-Fi'),E('a',{href:L.url('admin','system','ax50_home')},d.ha_enabled?'⌂ Home Assistant: udostępnianie włączone':'⌂ Home Assistant: wyłączone'),E('span',{},'Czas pracy: '+text(d.uptime/3600,' h'))]));
  }
  draw(...data);
  poll.add(function(){return Promise.all([metrics(),info()]).then(function(d){lastSuccess=Date.now();draw(d[0],data[1],d[1]);}).catch(function(){var badge=root.querySelector('.nx-orbit-caption');if(badge){badge.textContent='Brak aktualnych danych';badge.className='nx-orbit-caption nx-error';}});},5);
  return root;
 },handleSaveApply:null,handleSave:null,handleReset:null
});
