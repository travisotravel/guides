(async function(){
var ROOTP=(window.TV_MAP&&TV_MAP.assets)||'../assets/map/',GL=(window.TV_MAP&&TV_MAP.guide)||function(s){return '../'+s+'/'},NEWDAYS=30,isNew=function(d){return d.added&&(Date.now()-new Date(d.added+'T12:00:00'))<NEWDAYS*864e5};
var small=innerWidth<700,W=small?800:1320,H=small?620:660,G=await (await fetch(ROOTP+'guides.json')).json(),topo=await (await fetch(ROOTP+'countries-110m.json')).json();
var feats=topojson.feature(topo,topo.objects.countries).features;
var byC={};G.forEach(function(g){g.c.forEach(function(c){(byC[c]=byC[c]||[]).push(g)})});
var proj=d3.geoNaturalEarth1(),path=d3.geoPath(proj),svg=document.getElementById('world'),g=document.getElementById('g'),card=document.getElementById('card'),wrap=document.getElementById('mwrap');
var NS='http://www.w3.org/2000/svg',stuck=false,cur=null;svg.setAttribute('viewBox','0 0 '+W+' '+H);
function fitTo(fs){proj.fitExtent([[20,20],[W-20,H-20]],{type:'FeatureCollection',features:fs});}
var world=feats.filter(function(f){return f.properties.name!=='Antarctica'});
fitTo(world);if(small){proj.scale(proj.scale()*1.55);proj.translate([W*0.52,H*0.55]);}
var grat=document.createElementNS(NS,'path');grat.setAttribute('class','grat');g.appendChild(grat);
var paths=feats.map(function(f){var p=document.createElementNS(NS,'path');var gs=byC[f.properties.name];p.setAttribute('class','land'+(gs?' has':''));p.__f=f;p.__g=gs;g.appendChild(p);
 if(gs){p.addEventListener('mouseenter',function(e){if(!stuck)show(gs,e,p)});p.addEventListener('mousemove',function(e){if(!stuck)place(e)});p.addEventListener('mouseleave',function(){if(!stuck)hide()});p.addEventListener('click',function(e){e.stopPropagation();show(gs,e,p);stick()});}
 return p});
var pinG=document.createElementNS(NS,'g');g.appendChild(pinG);
var pins=G.map(function(d){var a=document.createElementNS(NS,'g');a.setAttribute('class','pin'+(d.pick?' pick':'')+(isNew(d)?' new':''));a.innerHTML=(d.pick||isNew(d)?'<circle class="r" r="5"></circle>':'')+'<circle class="c" r="5"></circle>';a.__d=d;pinG.appendChild(a);
 a.addEventListener('mouseenter',function(e){if(!stuck)show([d],e,a)});a.addEventListener('mousemove',function(e){if(!stuck)place(e)});a.addEventListener('mouseleave',function(){if(!stuck)hide()});a.addEventListener('click',function(e){e.stopPropagation();show([d],e,a);stick()});return a});
function draw(){grat.setAttribute('d',path(d3.geoGraticule10?d3.geoGraticule10():{type:'Sphere'}));paths.forEach(function(p){p.setAttribute('d',path(p.__f)||'')});pins.forEach(function(a){var xy=proj([a.__d.p[1],a.__d.p[0]]);a.setAttribute('transform','translate('+xy[0]+','+xy[1]+')')});}
draw();
function esc(t){return String(t).replace(/&/g,'&amp;').replace(/</g,'&lt;')}
function show(gs,e,el){if(cur&&cur!==el)cur.classList.remove('hot');cur=el;el.classList.add('hot');
 card.querySelector('.ph').style.backgroundImage="url('"+gs[0].i+"')";
 var bd=card.querySelector('.bd');
 if(gs.length===1){var d=gs[0];bd.innerHTML='<div class="eb">'+(isNew(d)?'<span class="nw">New</span> ':'')+esc(d.e)+'</div><h3>'+esc(d.n)+'</h3><p>'+esc(d.l)+'</p><a class="go" href="'+GL(d.s)+'">Open the guide →</a>';}
 else{bd.innerHTML='<div class="eb">'+esc(el.__f?el.__f.properties.name:'')+' · '+gs.length+' guides</div><div class="many">'+gs.map(function(d){return '<a href="'+GL(d.s)+'"><span style="background-image:url(\''+d.i+'\')"></span><div><b>'+esc(d.n)+(isNew(d)?' <span class="nw">New</span>':'')+'</b><small>Open the guide →</small></div></a>'}).join('')+'</div>';card.querySelector('.ph').style.backgroundImage="url('"+gs[0].i+"')";}
 card.classList.add('show');place(e);}
function place(e){var r=wrap.getBoundingClientRect(),x=e.clientX-r.left+18,y=e.clientY-r.top+18;var cw=card.offsetWidth,ch=card.offsetHeight;if(x+cw>r.width)x=e.clientX-r.left-cw-18;if(y+ch>r.height)y=Math.max(8,r.height-ch-8);card.style.left=Math.max(8,x)+'px';card.style.top=y+'px';}
function hide(){card.classList.remove('show','stuck');if(cur)cur.classList.remove('hot');cur=null;stuck=false}
function stick(){stuck=true;card.classList.add('stuck')}
card.querySelector('.x').addEventListener('click',function(e){e.stopPropagation();hide()});
card.addEventListener('click',function(e){e.stopPropagation()});
document.addEventListener('click',function(){if(stuck)hide()});
// region zoom with a smooth transition
document.getElementById('chips').addEventListener('click',function(e){var b=e.target.closest('.mchip');if(!b)return;[].forEach.call(this.children,function(c){c.classList.toggle('on',c===b)});hide();
 var r=b.dataset.r,from={s:proj.scale(),t:proj.translate()};
 if(!r){fitTo(world);if(small){proj.scale(proj.scale()*1.55);proj.translate([W*0.52,H*0.55]);}}else{var pts=G.filter(function(d){return d.r===r}).map(function(d){return [d.p[1],d.p[0]]});var fs=feats.filter(function(f){return (byC[f.properties.name]||[]).some(function(d){return d.r===r})});
  fitTo(fs.concat([{type:'Feature',geometry:{type:'MultiPoint',coordinates:pts}}]));proj.scale(proj.scale()*.92);}
 var to={s:proj.scale(),t:proj.translate()},t0=performance.now();
 (function step(now){var k=Math.min(1,(now-t0)/700),e2=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;proj.scale(from.s+(to.s-from.s)*e2).translate([from.t[0]+(to.t[0]-from.t[0])*e2,from.t[1]+(to.t[1]-from.t[1])*e2]);draw();if(k<1)requestAnimationFrame(step)})(t0);});
// list below the map
var order=['Europe','Africa & Middle East','Asia & Pacific','The Americas','Polar'];
var colsEl=document.getElementById('cols');if(colsEl)colsEl.innerHTML=order.map(function(r){return '<div><h4>'+esc(r)+'</h4>'+G.filter(function(d){return d.r===r}).map(function(d){return '<a href="'+GL(d.s)+'">'+esc(d.n)+(isNew(d)?' <span class="nw">New</span>':'')+'</a>'}).join('')+'</div>'}).join('');
if(matchMedia('(hover:none)').matches)document.getElementById('hint').textContent='Prototype: tap a highlighted country or pin.';
})();
