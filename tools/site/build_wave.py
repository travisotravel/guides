"""Build the Wave Season cruise deals page: preview-site/wave/index.html (published to /wave/ by build_launch.py).

Deals live in tools/site/wave_deals.json (client-friendly headlines and points, already screened:
no advisor-only, residency-restricted or past offers). Photos are in preview-site/wave/img/.
Deals hide themselves on the page once their book-by date has passed.
    python3 tools/site/build_wave.py && python3 tools/site/build_launch.py
"""
import os, json, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(ROOT, 'preview-site')
DEALS = json.load(open(os.path.join(ROOT, 'tools', 'site', 'wave_deals.json')))
UPDATED = 'December 28, 2026'
# cruise lines with a Traviso ship guide
GUIDE = {'Silversea': 'silversea', 'Viking Cruises': 'viking', 'Celebrity Cruises': 'celebrity', 'Explora Journeys': 'explora',
         'Disney Cruise Lines': 'disney', 'Virgin Voyages': 'virgin', 'Royal Caribbean': 'royal-caribbean', 'Oceania Cruises': 'oceania',
         'The Ritz-Carlton Yacht Collection': 'ritz-carlton', 'AmaWaterways': 'amawaterways', 'HX Expeditions': 'hx',
         'PONANT Cruises': 'ponant', 'Seabourn': 'seabourn', 'Norwegian Cruise Line': 'norwegian'}
SHORT = {'Disney Cruise Lines': 'Disney Cruise Line', 'Costa Cruise Lines': 'Costa Cruises', 'Cunard Cruises': 'Cunard',
         'Scenic Luxury Cruises and Tours': 'Scenic', 'National Geographic x Lindblad Expeditions': 'Lindblad Expeditions',
         'Hapag-Lloyd': 'Hapag-Lloyd Cruises', 'Viking Cruises': 'Viking', 'PONANT Cruises': 'PONANT'}

faq = open(os.path.join(P, 'faq', 'index.html')).read()
HEADER = faq[faq.index('<div class="promo">'):faq.index('</header>') + 9]
FOOTER = faq[faq.index('<footer>'):faq.index('</footer>') + 9]
# the Cruises menu on this page leads with the deals
HEADER = HEADER.replace('<a href="https://guides.travisotravel.com/cruises/#dates"><b>Search by date</b>',
                        '<a href="../wave/"><b>Wave Season deals</b><small>74 cruise offers, book by the dates shown</small></a>\n     <a href="https://guides.travisotravel.com/cruises/#dates"><b>Search by date</b>', 1)

data = []
for d in DEALS:
    data.append({'id': d['id'], 'line': SHORT.get(d['partner'], d['partner']), 'title': d['title'], 'points': [p for p in d['points'] if not p.startswith('Book by')],
                 'kind': d['kind'], 'type': d['type'], 'end': d['book_end'], 'sail': d['sail'], 'start': d['sail_start'],
                 'guide': GUIDE.get(d['partner'], ''), 'pic': d['pic']})
lines = sorted({x['line'] for x in data}, key=str.lower)
kinds = ['Luxury ocean', 'Ocean', 'River', 'Expedition', 'Yacht & small ship']
types = sorted({x['type'] for x in data})
J = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
esc = html.escape

desc = f'{len(data)} wave season cruise deals from {len(lines)} cruise lines: savings, onboard credit, free upgrades and more on ocean, river, expedition and yacht cruises. Book with Traviso Travel.'
page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wave Season Cruise Deals 2027 | Traviso Travel</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="https://travisotravel.com/wave/">
<meta property="og:title" content="Wave Season Cruise Deals 2027 | Traviso Travel">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="https://travisotravel.com/preview-site/assets/wave/{data[0]['pic']}">
<meta property="og:url" content="https://travisotravel.com/wave/">
<link rel="stylesheet" href="../assets/site.css?v=6">
<link rel="stylesheet" href="../assets/theme-b.css?v=12">
<link rel="icon" href="../assets/img/icon.png">
<style>
.lhero{{background:#161616;color:#fff;padding:150px 22px 60px;text-align:center}}
.lhero .eb{{font:400 14px 'Fjalla One',Arial,sans-serif;letter-spacing:.18em;text-transform:uppercase;color:#C9A24D;margin:0 0 10px}}
.lhero h1{{font:400 clamp(38px,6.4vw,66px) 'Fjalla One',Arial,sans-serif;text-transform:uppercase;letter-spacing:.03em;margin:0;line-height:1.05}}
.lhero p.sub{{color:#D9D1BF;margin:14px auto 0;max-width:640px;font-size:18px;line-height:1.55}}
.lhero .acts{{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:26px}}
.lhero .btn{{display:inline-flex;align-items:center;padding:0 26px;text-decoration:none}}
.lhero .btn.w{{background:#fff;border-color:#fff;color:#161616}}
.lhero .btn.ow{{background:transparent;border-color:#fff;color:#fff}}
.bonus{{background:#F9F3E3;border-bottom:1px solid #E8D5A8}}
.bonus .in{{max-width:1180px;margin:0 auto;padding:18px 22px;display:flex;gap:14px;align-items:center;justify-content:center;flex-wrap:wrap;text-align:center;font-size:16px;color:#3F3A33}}
.bonus b{{font:400 15px 'Fjalla One',Arial,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#8A6D2C}}
.wv{{max-width:1180px;margin:0 auto;padding:34px 22px 70px}}
.intro{{max-width:760px;margin:0 auto 26px;text-align:center;color:#55524c;font-size:16px;line-height:1.65}}
.fbar{{position:sticky;top:84px;z-index:20;background:rgba(255,255,255,.97);backdrop-filter:blur(6px);border-bottom:1px solid #ECE6D8;margin:0 -22px 22px;padding:12px 22px}}
.chips{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}}
.chip{{font:400 13px 'Fjalla One',Arial,sans-serif;letter-spacing:.08em;text-transform:uppercase;border:1.5px solid #D8D0BE;background:#fff;color:#3F3A33;border-radius:999px;padding:8px 14px;cursor:pointer;min-height:38px}}
.chip[aria-pressed=true]{{background:#161616;border-color:#161616;color:#fff}}
.frow{{display:flex;gap:10px;flex-wrap:wrap;align-items:center}}
.frow input[type=search],.frow select{{font:inherit;font-size:15px;border:1.5px solid #D8D0BE;border-radius:10px;padding:9px 12px;background:#fff;min-height:42px;color:#161616}}
.frow input[type=search]{{flex:1 1 220px}}
.frow label.soon{{display:flex;gap:7px;align-items:center;font-size:14px;color:#3F3A33;cursor:pointer}}
.count{{font-size:14px;color:#77706a;margin:0 0 14px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:22px}}
.lh{{grid-column:1/-1;font:400 22px 'Fjalla One',Arial,sans-serif;text-transform:uppercase;letter-spacing:.05em;margin:18px 0 -6px;padding-top:12px;border-top:1px solid #ECE6D8;display:flex;justify-content:space-between;align-items:baseline;gap:10px}}
.lh:first-child{{margin-top:0;border-top:0;padding-top:0}}
.lh a{{font-size:13px;color:#8A6D2C;letter-spacing:.1em;text-decoration:none}}
.dc{{background:#fff;border:1px solid #ECE6D8;border-radius:14px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 1px 2px rgba(0,0,0,.03)}}
.dc .ph{{position:relative;aspect-ratio:16/10;background:#EFE9DC}}
.dc .ph img{{width:100%;height:100%;object-fit:cover;display:block}}
.tag{{position:absolute;left:12px;top:12px;background:rgba(22,22,22,.82);color:#fff;font:400 12px 'Fjalla One',Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;border-radius:999px;padding:5px 11px}}
.end{{position:absolute;right:12px;top:12px;background:#C9A24D;color:#161616;font:400 12px 'Fjalla One',Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;border-radius:999px;padding:5px 11px}}
.dc .bd{{padding:18px 18px 20px;display:flex;flex-direction:column;flex:1}}
.dc .ln{{font:400 13px 'Fjalla One',Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#8A6D2C;margin:0 0 6px}}
.dc h3{{font:500 21px/1.25 var(--serif);margin:0 0 10px;color:#161616;text-transform:none;letter-spacing:0}}
.dc ul{{margin:0 0 14px;padding-left:18px;color:#3F3A33;font-size:15px;line-height:1.5}}
.dc li{{margin:3px 0}}
.dc .when{{font-size:14px;color:#55524c;line-height:1.5;margin:auto 0 14px;padding-top:10px;border-top:1px solid #F1ECE1}}
.dc .when b{{color:#161616;font-weight:600}}
.dc .ac{{display:flex;gap:10px;align-items:center;flex-wrap:wrap}}
.dc .ac .btn{{padding:0 20px;min-height:44px;cursor:pointer}}
.dc .ac a.g{{font-size:14px;color:#8A6D2C;text-decoration:none;font-weight:600}}
.none{{text-align:center;color:#77706a;padding:40px 0;display:none}}
.fine{{max-width:760px;margin:40px auto 0;font-size:13px;color:#77706a;line-height:1.6;text-align:center}}
.cta{{background:#161616;color:#fff;text-align:center;padding:56px 22px;border-radius:18px;margin-top:46px}}
.cta h2{{font:400 clamp(26px,4vw,38px) 'Fjalla One',Arial,sans-serif;text-transform:uppercase;letter-spacing:.04em;margin:0 0 10px}}
.cta p{{color:#D9D1BF;max-width:560px;margin:0 auto 22px;font-size:16px;line-height:1.6}}
.cta .btn{{display:inline-flex;align-items:center;padding:0 26px;background:#fff;border-color:#fff;color:#161616;text-decoration:none;margin:4px}}
.cta .btn.ow{{background:transparent;color:#fff}}
dialog.dl{{border:0;border-radius:16px;padding:0;max-width:520px;width:calc(100% - 28px);box-shadow:0 20px 60px rgba(0,0,0,.35)}}
dialog.dl::backdrop{{background:rgba(22,22,22,.6)}}
.dl .hd{{background:#161616;color:#fff;padding:20px 22px;position:relative}}
.dl .hd small{{font:400 12px 'Fjalla One',Arial,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#C9A24D}}
.dl .hd h2{{font:500 21px/1.3 var(--serif);margin:6px 30px 0 0;text-transform:none;letter-spacing:0}}
.dl .x{{position:absolute;right:12px;top:12px;background:none;border:0;color:#fff;font-size:26px;cursor:pointer;width:40px;height:40px}}
.dl form{{padding:20px 22px 22px;display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.dl label{{display:flex;flex-direction:column;gap:5px;font-size:13px;color:#55524c;font-weight:600}}
.dl label.full,.dl .full{{grid-column:1/-1}}
.dl input,.dl select,.dl textarea{{font:inherit;font-size:15px;font-weight:400;border:1.5px solid #D8D0BE;border-radius:10px;padding:10px 12px;color:#161616;background:#fff}}
.dl textarea{{min-height:78px;resize:vertical}}
.dl .opt{{flex-direction:row;align-items:flex-start;gap:8px;font-weight:400;font-size:13px;line-height:1.45}}
.dl .opt input{{width:auto;margin:3px 0 0}}
.dl .btn{{width:100%;cursor:pointer}}
.dl .ok{{padding:28px 24px 30px;text-align:center}}
.dl .ok b{{font:400 22px 'Fjalla One',Arial,sans-serif;text-transform:uppercase;letter-spacing:.04em;display:block;margin-bottom:8px}}
@media (max-width:560px){{.lhero{{padding:120px 18px 44px}}.dl form{{grid-template-columns:1fr}}.grid{{grid-template-columns:1fr}}.fbar{{position:static}}.frow select{{flex:1 1 45%}}}}
</style>
</head>
<body>
{HEADER}
<div class="lhero">
 <p class="eb">Wave Season 2027</p>
 <h1>Cruise deals</h1>
 <p class="sub">{len(data)} offers from {len(lines)} cruise lines, from Antarctica to the Mediterranean. Many end soon, so book by the dates shown.</p>
 <div class="acts"><a class="btn w" href="#deals">See the deals</a><a class="btn ow" href="https://calendar.app.google/tvFMJVp1KqiW3yre7">Book a free call</a></div>
</div>
<div class="bonus"><div class="in"><b>New Traviso clients</b><span>Book any of these with me and you also get $250 onboard credit, free excursion and flight coordination, a free itinerary review, and free repricing if the fare drops.</span></div></div>
<main class="wv" id="deals">
<p class="intro">January through March is wave season, when cruise lines release their best offers of the year. I gathered them here in one place. See one you like? Tap <b>Get this deal</b> and I'll check live fares, cabins and which sailings qualify, then reply personally, usually within one business day.</p>
<div class="fbar" role="search">
 <div class="chips" id="chips"><button class="chip" type="button" data-k="" aria-pressed="true">All</button>{''.join(f'<button class="chip" type="button" data-k="{esc(k)}" aria-pressed="false">{esc(k)}</button>' for k in kinds)}</div>
 <div class="frow">
  <input type="search" id="q" placeholder="Search a line, region or perk" aria-label="Search the deals">
  <select id="line" aria-label="Cruise line"><option value="">All cruise lines</option>{''.join(f'<option>{esc(l)}</option>' for l in lines)}</select>
  <select id="type" aria-label="Deal type"><option value="">All deal types</option>{''.join(f'<option>{esc(t)}</option>' for t in types)}</select>
  <select id="sort" aria-label="Sort"><option value="end">Ending soonest</option><option value="line">By cruise line</option></select>
  <label class="soon"><input type="checkbox" id="soon"> Ending in the next 2 weeks</label>
 </div>
</div>
<p class="count" id="count" aria-live="polite"></p>
<div class="grid" id="grid"></div>
<p class="none" id="none">No deals match those filters. <a href="#" id="clear">Clear filters</a></p>
<div class="cta">
 <h2>Don't see your cruise?</h2>
 <p>Lines add new offers all season, and many sailings have savings that aren't listed here. Tell me where and when you'd like to go, and I'll find the best fare and perks.</p>
 <a class="btn" href="#" data-ask="">Ask Ryan about a cruise</a><a class="btn ow" href="https://guides.travisotravel.com/cruises/#dates">Search 51,000+ sailings</a>
</div>
<p class="fine">Offers are set by each cruise line, apply to select sailings and cabin types, and can change or end without notice. Prices are per person in U.S. dollars unless noted, based on double occupancy, with taxes and fees extra. I'll confirm current pricing, eligibility and full terms before you book. Updated {UPDATED}.</p>
</main>
<dialog class="dl" id="dl" aria-labelledby="dlT">
 <div class="hd"><small id="dlL">Cruise deal</small><h2 id="dlT">Get this deal</h2><button class="x" type="button" id="dlX" aria-label="Close">&times;</button></div>
 <div id="dlBody"></div>
</dialog>
{FOOTER}
<script src="../assets/theme-b.js?v=6"></script><script src="../assets/leads.js?v=5"></script>
<script>
(function(){{
var D={J};
var today=new Date();today.setHours(0,0,0,0);
var M=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
function pd(s){{if(!s)return null;var p=s.split('-');return new Date(+p[0],p[1]-1,+p[2]);}}
function fd(d){{return M[d.getMonth()]+' '+d.getDate()+', '+d.getFullYear();}}
function e(s){{return String(s).replace(/[&<>"]/g,function(c){{return{{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c];}});}}
D=D.filter(function(x){{var b=pd(x.end);return !b||b>=today;}});
D.forEach(function(x){{var b=pd(x.end);x.days=b?Math.round((b-today)/864e5):9999;}});
var st={{k:'',line:'',type:'',q:'',sort:'end',soon:false}};
var qs=new URLSearchParams(location.search);
if(qs.get('line'))st.line=qs.get('line');if(qs.get('style'))st.k=qs.get('style');if(qs.get('type'))st.type=qs.get('type');
var $=function(i){{return document.getElementById(i);}};
$('line').value=st.line;$('type').value=st.type;
function chips(){{[].forEach.call(document.querySelectorAll('.chip'),function(c){{c.setAttribute('aria-pressed',c.dataset.k===st.k?'true':'false');}});}}
chips();
function when(x){{
 var h='';
 if(x.end)h+='<b>Book by '+fd(pd(x.end))+'</b>';
 if(x.sail&&x.sail!=='\u2014'){{var s=pd(x.start),t=x.sail.split(' - ');var last=t[t.length-1];
  if(s&&s<today)h+=(h?'<br>':'')+'For select sailings through '+e(/\\d{{4}}/.test(last)?last:last+', '+s.getFullYear());
  else h+=(h?'<br>':'')+'Sailings '+e(x.sail.replace(' - ',' \u2013 '));}}
 return h;
}}
function card(x){{
 var badge=x.days<=14?'<span class="end">'+(x.days===0?'Ends today':x.days===1?'Ends tomorrow':'Ends in '+x.days+' days')+'</span>':'';
 return '<article class="dc" id="'+x.id+'"><div class="ph">'+(x.pic?'<img src="/preview-site/assets/wave/'+x.pic+'" alt="'+e(x.line)+'" loading="lazy" width="800" height="500">':'')+'<span class="tag">'+e(x.kind)+'</span>'+badge+'</div>'+
  '<div class="bd"><p class="ln">'+e(x.line)+'</p><h3>'+e(x.title)+'</h3><ul>'+x.points.map(function(p){{return '<li>'+e(p)+'</li>';}}).join('')+'</ul>'+
  '<p class="when">'+when(x)+'</p><div class="ac"><button class="btn" type="button" data-get="'+x.id+'">Get this deal</button>'+
  (x.guide?'<a class="g" href="https://guides.travisotravel.com/'+x.guide+'/">'+e(x.line)+' ship guide \u2192</a>':'')+'</div></div></article>';
}}
function render(){{
 var q=st.q.toLowerCase();
 var L=D.filter(function(x){{
  if(st.k&&x.kind!==st.k)return false;if(st.line&&x.line!==st.line)return false;if(st.type&&x.type!==st.type)return false;
  if(st.soon&&x.days>14)return false;
  if(q&&(x.line+' '+x.title+' '+x.points.join(' ')+' '+x.kind).toLowerCase().indexOf(q)<0)return false;return true;}});
 if(st.sort==='line')L.sort(function(a,b){{return a.line.localeCompare(b.line)||a.days-b.days;}});
 else L.sort(function(a,b){{return a.days-b.days||a.line.localeCompare(b.line);}});
 var h='',cur=null;
 L.forEach(function(x){{if(st.sort==='line'&&x.line!==cur){{cur=x.line;h+='<h2 class="lh">'+e(cur)+(x.guide?'<a href="https://guides.travisotravel.com/'+x.guide+'/">Ship guide \u2192</a>':'')+'</h2>';}}h+=card(x);}});
 $('grid').innerHTML=h;
 $('count').textContent='Showing '+L.length+' of '+D.length+' deals';
 $('none').style.display=L.length?'none':'block';
}}
document.getElementById('chips').addEventListener('click',function(ev){{var c=ev.target.closest('.chip');if(!c)return;st.k=c.dataset.k;chips();render();}});
$('line').onchange=function(){{st.line=this.value;render();}};
$('type').onchange=function(){{st.type=this.value;render();}};
$('sort').onchange=function(){{st.sort=this.value;render();}};
$('soon').onchange=function(){{st.soon=this.checked;render();}};
$('q').oninput=function(){{st.q=this.value.trim();render();}};
$('clear').onclick=function(ev){{ev.preventDefault();st={{k:'',line:'',type:'',q:'',sort:st.sort,soon:false}};$('line').value='';$('type').value='';$('q').value='';$('soon').checked=false;chips();render();}};
render();
// Get this deal
var dl=$('dl');
function open(x){{
 $('dlL').textContent=x?x.line:'Cruise request';$('dlT').textContent=x?x.title:'Ask Ryan about a cruise';
 $('dlBody').innerHTML='<form novalidate>'+
  '<label>Name<input id="gN" autocomplete="name" required></label><label>Email<input id="gE" type="email" autocomplete="email" required></label>'+
  '<label>Phone (optional)<input id="gP" type="tel" autocomplete="tel"></label>'+
  '<label>Travelers<select id="gT"><option>2</option><option>1</option><option>3</option><option>4</option><option>5 or more</option></select></label>'+
  '<label class="full">When would you like to sail?<input id="gW" placeholder="e.g. October 2027, or a specific sailing"></label>'+
  (x?'':'<label class="full">Cruise line or destination<input id="gD" placeholder="e.g. Silversea, Alaska, a river cruise in Europe"></label>')+
  '<label class="full">Anything else? (optional)<textarea id="gM" placeholder="Cabin type, celebrations, flexibility on dates"></textarea></label>'+
  '<label class="opt full"><input type="checkbox" id="gO" checked> Also send me the Traviso Insider List: hotel perks and travel offers. Unsubscribe anytime.</label>'+
  '<div class="full"><button class="btn" type="submit">'+(x?'Get this deal':'Send to Ryan')+'</button></div></form>';
 var f=$('dlBody').querySelector('form'),v=function(i){{var el=$(i);return el?el.value.trim():'';}};
 if(window.TravisoLeads)window.TravisoLeads.wire(f,function(){{
  var line=x?x.line:v('gD');
  return {{kind:x?'cruise deal request':'cruise request',name:v('gN'),email:v('gE'),optIn:$('gO').checked,
   fields:[['Name',v('gN')],['Email',v('gE')],['Phone',v('gP')],['Cruise line',line],['Deal',x?x.title+(x.end?' (book by '+fd(pd(x.end))+')':''):''],['When',v('gW')],['Travelers',v('gT')],['Their trip',v('gM')],['Insider List',$('gO').checked?'Yes, opted in':'No']]}};
 }},function(){{$('dlBody').innerHTML='<div class="ok" role="status"><b>Thank you!</b><p style="margin:0">Your request is on its way to Ryan. He\u2019ll check live fares and which sailings qualify, and reply personally, usually within one business day. A confirmation is in your inbox.</p></div>';}});
 if(dl.showModal)dl.showModal();else dl.setAttribute('open','');
 setTimeout(function(){{var n=$('gN');if(n)n.focus();}},50);
 if(typeof gtag==='function')gtag('event','wave_deal_open',{{deal:x?x.id:'general'}});
}}
document.addEventListener('click',function(ev){{
 var b=ev.target.closest('[data-get]');if(b){{open(D.filter(function(x){{return x.id===b.dataset.get;}})[0]);return;}}
 var a=ev.target.closest('[data-ask]');if(a){{ev.preventDefault();open(null);}}
}});
$('dlX').onclick=function(){{dl.close?dl.close():dl.removeAttribute('open');}};
dl.addEventListener('click',function(ev){{if(ev.target===dl)dl.close();}});
if(location.hash.length>1){{var t=document.getElementById(location.hash.slice(1));if(t&&t.classList.contains('dc'))setTimeout(function(){{t.scrollIntoView({{block:'center'}});}},60);}}
}})();
</script>
</body>
</html>
'''
os.makedirs(os.path.join(P, 'wave'), exist_ok=True)
open(os.path.join(P, 'wave', 'index.html'), 'w').write(page)
print('wave:', len(data), 'deals,', len(lines), 'lines')
