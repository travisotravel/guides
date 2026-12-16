"""Cruise landing pages by region and month, built from the date-search data (data/sailings/).

  /cruises/<region>/                 region hub (best months, fares, lines, ports, FAQ)
  /cruises/<region>/<month>-<year>/  one page per busy month

Run after the sailing data is refreshed, then build_launch.py (which adds them to the sitemap):
    python3 tools/site/build_cruise_regions.py          # preview: pages carry noindex
    python3 tools/site/build_cruise_regions.py --live   # approved: indexable
Prices on the pages also refresh in the browser from /data/sailings/, so they stay current between builds.
Written content lives in cruise_regions_content.py.
"""
import collections, datetime, glob, json, os, re, statistics, sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_styles import shell  # noqa: E402
from cruise_regions_content import REGIONS, SEASON, NOTES  # noqa: E402
from cruise_port_photos import PORTS as PHOTO_PORTS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = lambda *a: os.path.join(ROOT, *a)
SITE = 'https://travisotravel.com'
YEAR = 2027
LIVE = '--live' in sys.argv
MN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
e = lambda s: escape(str(s), quote=True)

PORTS = {
    'alaska': r'juneau|ketchikan|skagway|sitka|glacier bay|hubbard|icy strait|tracy arm|endicott|haines|college fjord|seward|whittier|wrangell|petersburg|misty fjord|kodiak|valdez|inside passage|dawes glacier|sawyer glacier',
    'caribbean': r'cozumel|nassau|cococay|perfect day|st\.? thomas|charlotte amalie|st\.? maarten|philipsburg|grand cayman|george town|roatan|roatán|costa maya|aruba|oranjestad|curacao|curaçao|willemstad|bonaire|barbados|bridgetown|antigua|st\.? john.?s|st\.? lucia|castries|castaway cay|lookout cay|labadee|ocho rios|falmouth|montego|san juan|bimini|half moon cay|great stirrup|harvest caye|belize|puerto plata|amber cove|samana|st\.? kitts|basseterre|grenada|martinique|fort de france|guadeloupe|dominica|roseau|tortola|virgin gorda|jost van dyke|st\.? barth|gustavia|st\.? croix|frederiksted|princess cays|ocean cay|celebration key|key west|progreso|grand turk|punta cana|la romana|st\.? vincent|bequia|mayreau|tobago|mahogany bay|puerto limon',
    'mediterranean': r'barcelona|civitavecchia|rome|naples|santorini|mykonos|piraeus|athens|dubrovnik|kotor|venice|marseille|monte carlo|monaco|nice|villefranche|cannes|palma|ibiza|valletta|malta|messina|palermo|livorno|florence|la spezia|genoa|portofino|corfu|rhodes|kusadasi|ephesus|split|hvar|korcula|zadar|valencia|malaga|cartagena,? spain|ajaccio|bastia|sorrento|amalfi|capri|taormina|heraklion|chania|katakolon|nafplio|bodrum|trieste|ravenna|gibraltar|cadiz|seville|tunis|haifa|limassol|cagliari|olbia|alghero|portoferraio|saint-tropez|st\.? tropez|sete|toulon|mahon|menorca|syros|patmos|milos|volos|thessaloniki|skiathos|argostoli|zakynthos|sibenik|rovinj|koper|bari|brindisi|sarande|durres|chios|kos|savona|almeria|motril|alicante',
    'northern-europe': r'copenhagen|stockholm|helsinki|tallinn|oslo|bergen|geiranger|flam|flåm|flaam|stavanger|alesund|ålesund|tromso|tromsø|honningsvag|north cape|reykjavik|akureyri|isafjordur|seydisfjordur|kirkwall|lerwick|invergordon|edinburgh|leith|rosyth|greenock|glasgow|belfast|dublin|cork|cobh|le havre|zeebrugge|bruges|kiel|warnemunde|rostock|gdansk|gdynia|klaipeda|riga|visby|skagen|torshavn|faroe|lofoten|leknes|molde|kristiansand|hellesylt|olden|nordfjordeid|longyearbyen|holyhead|liverpool|waterford|portree|stornoway|tobermory|hammerfest|trondheim|haugesund|eidfjord|ulvik|maloy|bodo|svolvaer|aarhus|nynashamn|mariehamn|turku',
    'rhine-danube': r'budapest|vienna|passau|regensburg|bratislava|melk|durnstein|dürnstein|linz|vilshofen|nuremberg|bamberg|wurzburg|würzburg|wertheim|miltenberg|cologne|koblenz|rudesheim|rüdesheim|strasbourg|breisach|speyer|mainz|basel|lucerne|kinderdijk|boppard|cochem|bernkastel|trier|krems|esztergom|kalocsa|mohacs|vukovar|belgrade|engelhartszell|weissenkirchen|frankfurt|heidelberg|mannheim|ludwigshafen|dusseldorf|düsseldorf|emmerich|nijmegen|kehl|lahnstein|bingen|oberwesel|st\.? goar',
}
RX = {k: re.compile(r'\b(?:' + v + r')\b', re.I) for k, v in PORTS.items()}
LAND = re.compile(r'^at hotel|or similar|airport|hotel|^scenic|^cruise |^cruising|^transit|^crossing|^at sea|^sea day|^day at sea|^panama canal|scenic sailing|scenic cruising|lodge\b|wilderness', re.I)
COUNTRY = re.compile(r'\s+(Florida|Texas|Italy|Spain|Greece|France|Denmark|Turkey|Türkiye|Malta|Croatia|Norway|Sweden|Germany|Netherlands|Portugal|Iceland|Ireland|Scotland|Puerto Rico|Dominican Republic|United Kingdom|Alaska|Washington|British Columbia|Canada|Bahamas|Montenegro|Monaco)$')
CANON = [(r'lauderdale|everglades', 'Fort Lauderdale'), (r'canaveral|orlando', 'Port Canaveral (Orlando)'), (r'piraeus|^athens', 'Athens (Piraeus)'),
         (r'civitavecchia|^rome', 'Rome (Civitavecchia)'), (r'cape liberty|bayonne', 'Cape Liberty (New York)'), (r'^venice', 'Venice'),
         (r'southampton', 'Southampton (London)'), (r'^miami', 'Miami'), (r'^barcelona', 'Barcelona'), (r'^copenhagen', 'Copenhagen'),
         (r'^amsterdam', 'Amsterdam'), (r'^budapest', 'Budapest'), (r'^basel', 'Basel'), (r'^galveston', 'Galveston'), (r'^san juan', 'San Juan'),
         (r'^seattle', 'Seattle'), (r'^vancouver', 'Vancouver'), (r'^genoa', 'Genoa'), (r'^marseille', 'Marseille'), (r'^lisbon', 'Lisbon'),
         (r'^new york', 'New York'), (r'^tampa', 'Tampa'), (r'^anchorage', 'Anchorage'), (r'^fairbanks', 'Fairbanks'), (r'^istanbul', 'Istanbul'),
         (r'^naples', 'Naples'), (r'^nuremberg', 'Nuremberg'), (r'^vienna', 'Vienna'), (r'^passau', 'Passau'), (r'^vilshofen', 'Vilshofen (near Passau)'),
         (r'^dover', 'Dover (London)'), (r'^bridgetown|^barbados', 'Bridgetown, Barbados'), (r'^la romana', 'La Romana'), (r'^seward', 'Seward'),
         (r'^whittier', 'Whittier')]


def clean_port(p):
    p = re.sub(r'\s*\(\d+ days\)$', '', p).strip()
    for pat, name in CANON:
        if re.search(pat, p, re.I):
            return name
    p = COUNTRY.sub('', p)
    p = re.sub(r'\s*\((Alaska|Hawaii|Bahamas|Greece|Italy|Spain|France|Norway|Iceland|Croatia|Montenegro|Hokkaido)\)$', '', p)
    return p.title() if p.isupper() else p


def stops(r):
    raw = r[10] if r[10] else r[6].split(' · ')
    return [re.sub(r'\s*\(\d+ days\)$', '', x) for x in raw]


def ports_only(r):
    return [p for p in stops(r) if not LAND.search(p)]


def region_of(r):
    if r[14] == 'ta':
        return 'transatlantic'
    st = set(stops(r))
    if r[9] == 'river':
        return 'rhine-danube' if sum(1 for p in st if RX['rhine-danube'].search(p)) >= 2 else None
    best, bn = None, 0
    for k in ('alaska', 'caribbean', 'mediterranean', 'northern-europe'):
        n = sum(1 for p in st if RX[k].search(p))
        if n > bn:
            best, bn = k, n
    return best if bn >= 2 else None


PH = [(re.compile(r'\b(?:' + pat + r')', re.I), name, pid, cr) for pat, name, pid, cr in PHOTO_PORTS]
USED_CREDITS = set()


def photo_of(port):
    for rx, name, pid, cr in PH:
        if rx.search(port):
            return (name, pid, cr) if pid else None
    return None


def img_url(pid, w, h):
    return f'https://images.unsplash.com/{pid}?auto=format&fit=crop&w={w}&h={h}&q=60'


def stop_photos(r):
    """Photos for the places a sailing visits, in order, embarkation and disembarkation ports last."""
    st = stops(r)
    mid, ends, seen = [], [], set()
    for i, p in enumerate(st):
        ph = photo_of(p)
        if not ph or ph[0] in seen:
            continue
        seen.add(ph[0])
        (ends if i in (0, len(st) - 1) else mid).append(ph)
    return mid + ends


def port_strip(r, n=4):
    phs = stop_photos(r)[:n]
    if not phs:
        return ''
    for _, _, cr in phs:
        if cr:
            USED_CREDITS.add(cr)
    return '<div class="cr-strip">' + ''.join(
        f'<figure><img loading="lazy" src="{img_url(pid, 240, 160)}" alt="{e(name)}" width="120" height="80"><figcaption>{e(name)}</figcaption></figure>'
        for name, pid, _ in phs) + '</div>'


def port_gallery(rows, n=8):
    c = collections.Counter()
    info = {}
    for r in rows:
        for ph in stop_photos(r):
            c[ph[0]] += 1
            info[ph[0]] = ph
    top = [k for k, _ in c.most_common(n)]
    if len(top) < 4:
        return ''
    cards = []
    for k in top:
        name, pid, cr = info[k]
        if cr:
            USED_CREDITS.add(cr)
        cards.append(f'<div class="cr-port"><img loading="lazy" src="{img_url(pid, 600, 420)}" alt="{e(name)}"><div class="t"><h3>{e(name)}</h3>'
                     f'<p>On {c[k]:,} sailing{"s" if c[k] != 1 else ""}</p></div></div>')
    return '<div class="cr-ports">' + ''.join(cards) + '</div>'


def low(r):
    return min(x[1] for x in r[7]) if r[7] else 0


def money(v):
    return '${:,.0f}'.format(v)


def fit(options, limit=65):
    return next((t for t in options if len(t) <= limit), options[-1])


def slug_m(m):
    return f'{MN[m - 1].lower()}-{YEAR}'


def load():
    idx = json.load(open(P('data', 'sailings', 'index.json')))
    by = collections.defaultdict(list)
    seen = set()
    for f in sorted(glob.glob(P('data', 'sailings', f'{YEAR}-*.json'))):
        for r in json.load(open(f)):
            if not r[7] or low(r) <= 0:
                continue
            k = (r[0], r[4], r[5])
            if k in seen:
                continue
            seen.add(k)
            g = region_of(r)
            if g:
                by[g].append(r)
    for g in by:
        by[g].sort(key=lambda r: (r[0], low(r)))
    return idx, by


def offers(r, idx):
    today = datetime.date.today().isoformat()
    out = [p['label'] for p in idx.get('promos', []) if p.get('kind') == r[9] and p.get('until', '9999') >= today]
    out += [o[0] for o in (r[15] or [])]
    return out[:2]


def route(r):
    ps = ports_only(r) or stops(r)
    a, b = clean_port(ps[0]), clean_port(ps[-1])
    return f'Round trip from {a}' if a == b else f'{a} to {b}'


def card(r, idx, label=None):
    line = idx['lines'][r[3]]
    ps = [clean_port(p) for p in ports_only(r)]
    mid = list(dict.fromkeys(ps[1:-1]))
    via = ' · '.join(mid[:5]) + (' · …' if len(mid) > 5 else '')
    key = f'{r[0]}|{r[4]}|{r[11]}|{r[5]}'
    req = f'{line} · {r[4]}\n{r[5]}\n{r[1]} ({r[2]} nights)\n{route(r)}' + (f'\nSailing code: {r[11]}' if r[11] else '')
    badges = ''.join(f'<span class="badge">✦ {e(o)}</span> ' for o in offers(r, idx))
    lab = f'<span class="badge pick">{e(label)}</span> ' if label else ''
    ship = f'<a class="more" href="{e(r[8])}">See the ship →</a>' if r[8] else ''
    pn = money(round(low(r) / max(r[2], 1)))
    return (f'<div class="sail nomap" data-k="{e(key)}" data-m="{r[0][:7]}" data-line="{e(line)}"><div>'
            f'<div class="ln">{e(line)} · {e(r[4])}</div><h3>{e(r[5])}</h3>'
            f'<div class="meta">{e(r[1])} · {r[2]} nights · {e(route(r))}</div>'
            + (f'<div class="meta via">Visiting {e(via)}</div>' if via else '') + lab + badges + port_strip(r) +
            f'</div><div class="pr"><span class="meta">from, per person</span><b class="fare">{money(low(r))}</b>'
            f'<span class="meta pn">about {pn} a night</span>'
            f'<a class="btn solid req" href="#plan" data-req="{e(req)}">Request this sailing</a>{ship}</div></div>')


def picks(rows, n, kinds=None):
    out, ships = [], set()
    pool = [r for r in rows if (kinds is None or r[9] in kinds) and r[2] >= 3]
    for r in sorted(pool, key=lambda r: low(r) / r[2]):
        if r[4] in ships:
            continue
        ships.add(r[4])
        out.append(r)
        if len(out) == n:
            break
    return sorted(out, key=lambda r: r[0])


def stats(rows, idx):
    lows = [low(r) for r in rows]
    lines = collections.Counter(idx['lines'][r[3]] for r in rows)
    emb = collections.Counter(clean_port((ports_only(r) or stops(r))[0]) for r in rows)
    nights = [r[2] for r in rows]
    return {'nf': f'{len(rows):,}', 'n': len(rows), 'from': min(lows), 'median': statistics.median(lows), 'lines': lines, 'emb': emb,
            'nmin': min(nights), 'nmax': max(nights), 'ships': len({r[4] for r in rows}),
            'pn': min(low(r) / r[2] for r in rows if r[2] >= 3)}


CSS = '''<style>
.sail.nomap{grid-template-columns:1fr auto}.sail .via{margin-top:2px}.sail .pr{display:flex;flex-direction:column;align-items:flex-end;gap:6px;min-width:190px}
.sail .pr .btn{padding:10px 16px;font-size:13px}.sail .pr .pn{font-size:13px}.badge.pick{background:#161616;color:#fff}
.cr-list{display:flex;flex-direction:column;gap:12px}.cr-chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}
.cr-chips button{font:500 12px var(--cond,'Oswald',sans-serif);letter-spacing:.1em;text-transform:uppercase;border:1px solid #EADFC6;background:#FFFDF8;color:#1C1A17;border-radius:20px;padding:8px 14px;cursor:pointer}
.cr-chips button.on{background:#161616;color:#fff;border-color:#161616}
.cr-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:0 0 8px}.cr-stats div{background:#F9F3E3;border:1px solid #EADFC6;border-radius:8px;padding:16px}
.cr-stats b{display:block;font:400 28px 'Fjalla One','Arial Narrow',sans-serif}.cr-stats span{font-size:13px;color:#5E584F}
.cr-months{width:100%;border-collapse:collapse;font-size:15px}.cr-months th,.cr-months td{border-bottom:1px solid #EADFC6;padding:12px 10px;text-align:left;vertical-align:top}
.cr-months th{background:#F9F3E3;font-weight:600}.cr-months a{color:#8A6D2C;font-weight:600}
.cr-perks{background:#161616;color:#fff;border-radius:8px;padding:20px 24px;margin:26px 0 0}.cr-perks b{color:#E8D5A8}
.cr-strip{display:flex;gap:8px;margin-top:12px;overflow-x:auto;scrollbar-width:none}.cr-strip::-webkit-scrollbar{display:none}
.cr-strip figure{margin:0;flex:none;width:120px}.cr-strip img{width:120px;height:80px;object-fit:cover;border-radius:6px;display:block;background:#F2EADC}
.cr-strip figcaption{font-size:11.5px;color:#5E584F;margin-top:4px;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cr-ports{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}.cr-port{position:relative;border-radius:8px;overflow:hidden;aspect-ratio:4/3;background:#222}
.cr-port img{width:100%;height:100%;object-fit:cover;display:block}.cr-port .t{position:absolute;left:0;right:0;bottom:0;padding:40px 14px 12px;background:linear-gradient(transparent,rgba(0,0,0,.72));color:#fff}
.cr-port h3{font:400 20px 'Fjalla One','Arial Narrow',sans-serif;letter-spacing:.03em;text-transform:uppercase;margin:0;color:#fff}.cr-port p{margin:2px 0 0;font-size:13px;color:#eee}
@media(max-width:800px){.cr-ports{grid-template-columns:repeat(2,1fr)}.cr-strip figure{width:96px}.cr-strip img{width:96px;height:66px}}
.cr-mnav{display:flex;flex-wrap:wrap;gap:8px}.cr-mnav a{border:1px solid #EADFC6;border-radius:20px;padding:8px 14px;text-decoration:none;color:#1C1A17;background:#FFFDF8;font-size:14px}
.cr-mnav a.on{background:#161616;color:#fff;border-color:#161616}.cr-gone{opacity:.55}
@media(max-width:800px){.sail.nomap{grid-template-columns:1fr}.cr-stats{grid-template-columns:repeat(2,1fr)}.sail .pr{align-items:flex-start}.cr-months{font-size:13px}.cr-months th,.cr-months td{padding:8px 6px}}
</style>'''

JS = '''<script>
(function(){
  var money=function(v){return '$'+Math.round(v).toLocaleString('en-US')};
  document.addEventListener('click',function(ev){
    var a=ev.target.closest('.req'); if(!a) return;
    var t=document.querySelector('#plan textarea'); if(t){t.value='I\\'d like to check this sailing:\\n'+a.getAttribute('data-req')+'\\n\\nGuests: \\nStateroom I\\'m interested in: ';}
    setTimeout(function(){var n=document.querySelector('#plan input');if(n)n.focus({preventScroll:true});},400);
  });
  var chips=document.querySelectorAll('.cr-chips button');
  chips.forEach(function(b){b.addEventListener('click',function(){
    chips.forEach(function(x){x.classList.toggle('on',x===b)});var v=b.getAttribute('data-line');
    document.querySelectorAll('#all .sail').forEach(function(s){s.style.display=(!v||s.getAttribute('data-line')===v)?'':'none'});
  })});
  var cards=[].slice.call(document.querySelectorAll('.sail[data-k]')); if(!cards.length) return;
  var months={}; cards.forEach(function(c){months[c.getAttribute('data-m')]=1});
  fetch('/data/sailings/index.json',{cache:'no-cache'}).then(function(r){return r.json()}).then(function(idx){
    document.querySelectorAll('.asof').forEach(function(x){x.textContent=idx.asof});
  }).catch(function(){});
  Object.keys(months).forEach(function(m){
    fetch('/data/sailings/'+m+'.json',{cache:'no-cache'}).then(function(r){return r.json()}).then(function(rows){
      var map={}; rows.forEach(function(r){map[r[0]+'|'+r[4]+'|'+r[11]+'|'+r[5]]=r});
      cards.forEach(function(c){ if(c.getAttribute('data-m')!==m) return; var r=map[c.getAttribute('data-k')];
        if(!r||!r[7]||!r[7].length){c.classList.add('cr-gone');var f=c.querySelector('.fare');if(f)f.textContent='Ask Ryan';var p=c.querySelector('.pn');if(p)p.textContent='Fare no longer listed';return;}
        var lo=Math.min.apply(null,r[7].map(function(x){return x[1]}));
        c.querySelector('.fare').textContent=money(lo); var pn=c.querySelector('.pn'); if(pn) pn.textContent='about '+money(lo/Math.max(r[2],1))+' a night';
      });
    }).catch(function(){});
  });
})();
</script>'''


def faq_html(faq):
    return ''.join(f'<details{" open" if i == 0 else ""}><summary>{e(q)}</summary><p>{e(a)}</p></details>' for i, (q, a) in enumerate(faq))


def guide_cards(slugs, G):
    out = []
    for s in slugs[:6]:
        g = G.get(s)
        if g:
            out.append(f'<a class="dest" href="/destinations/{s}/" style="background-image:url(\'{g["i"].replace("w=640", "w=900")}\')">'
                       f'<div class="t"><h3>{e(g["n"])}</h3><p>{e(g["l"])}</p></div></a>')
    return ''.join(out)


def perks_box(idx):
    house = idx.get('house') or ''
    return (f'<div class="cr-perks"><b>BOOK WITH RYAN AND GET MORE.</b> {e(house)} '
            'Fares are the same as booking direct; Traviso adds the perks and handles the details.</div>')


def plan_section(tpl, heading):
    s = tpl[tpl.find('<section id="plan"'):]
    return re.sub(r'(<h2[^>]*>).*?(</h2>)', lambda m: m.group(1) + e(heading) + m.group(2), s, count=1)


def assemble(tpl, title, desc, url, hero_img, ld, body, plan_h):
    head, nav, _ = shell(tpl, title, desc, url, hero_img, ld)
    if not LIVE:
        head = head.replace('<head>', '<head>\n<meta name="robots" content="noindex">', 1)
    head = head.replace('</head>', CSS + '</head>')
    foot = plan_section(tpl, plan_h)
    foot = foot.replace('</body>', JS + '\n</body>')
    if USED_CREDITS:
        foot = foot.replace('Photos via Unsplash.', 'Photos via Unsplash: ' + e(', '.join(sorted(USED_CREDITS))) + '.', 1)
    return head + nav + body + foot


def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


def faq_ld(faq):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}


def top(counter, n):
    return [k for k, _ in counter.most_common(n)]


def join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def month_page(gk, m, rows, allrows, idx, tpl, G):
    R = REGIONS[gk]
    name, short = R['name'], R.get('short', R['name'])
    mn = MN[m - 1]
    st = stats(rows, idx)
    url = f'{SITE}/cruises/{gk}/{slug_m(m)}/'
    head_s, para = SEASON[gk][m]
    hero = G[R['hero']]['i'].replace('w=640', 'w=2000').replace('q=60', 'q=70')
    title = fit([f'{short} Cruises {mn} {YEAR}: Fares, Ships & Itineraries | Traviso',
                 f'{short} Cruises {mn} {YEAR}: Fares & Ships | Traviso', f'{short} Cruises {mn} {YEAR} | Traviso'])
    desc = (f'{st["n"]} {short} cruises in {mn} {YEAR} from {money(st["from"])} per person, on {len(st["lines"])} cruise lines. '
            f'Compare live fares and itineraries, and book with Ryan for Traviso perks.')
    lines3 = top(st['lines'], 4)
    emb3 = top(st['emb'], 3)
    faq = [
        (f'How much does a {short} cruise cost in {mn} {YEAR}?',
         f'Fares for {short} cruises in {mn} {YEAR} start at {money(st["from"])} per person, and the typical starting fare is about {money(st["median"])}, '
         f'including taxes and fees for two sharing. Balconies and suites cost more; Ryan can price the exact stateroom.'),
        (f'Is {mn} a good time for a {short} cruise?', para),
        (f'Which cruise lines sail {short} in {mn} {YEAR}?',
         f'{len(st["lines"])} lines have {short} sailings this month, led by {join(lines3)}. Across them, {st["ships"]} ships are sailing.'),
        (f'Where do {short} cruises leave from in {mn}?', f'The most common departure ports this month are {join(emb3)}.'),
        ('Why book through Traviso?', (idx.get('house') or '') + ' The fare is the same as booking with the cruise line.'),
    ]
    ld = {"@context": "https://schema.org", "@graph": [
        crumbs_ld([('Home', SITE + '/'), ('Cruises', SITE + '/cruises/'), (f'{short} cruises', f'{SITE}/cruises/{gk}/'), (f'{mn} {YEAR}', url)]),
        faq_ld(faq)]}
    best = picks(rows, 6)
    lux = picks(rows, 6, kinds={'luxury', 'expedition'})
    lux = [r for r in lux if r not in best]
    shown = rows[:80]
    chips = ''.join(f'<button data-line="{e(l)}">{e(l)}</button>' for l in top(collections.Counter(idx['lines'][r[3]] for r in shown), 8))
    months_nav = ''.join(f'<a href="/cruises/{gk}/{slug_m(x)}/"{" class=on" if x == m else ""}>{MN[x - 1]}</a>' for x in R['months'])
    USED_CREDITS.clear()
    gallery = port_gallery(rows)
    gal_sec = f'''<section>
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Ports of call</p><h2>Where you'll stop in {mn}</h2><p>The places these sailings visit most often.</p></div></div>
  {gallery}
 </div>
</section>
''' if gallery else ''
    note = NOTES.get(gk, {}).get(m)
    note_html = f'<div class="card" style="margin-top:18px"><p class="eyebrow" style="color:var(--gold-d)">Ryan\'s Notes</p><p>{e(note)}</p></div>' if note else ''
    body = f'''<section class="hero" style="padding:0;min-height:460px;background-image:url('{hero}')">
 <div class="in">
  <div class="crumbs"><a href="/">Home</a> › <a href="/cruises/">Cruises</a> › <a href="/cruises/{gk}/">{e(short)} cruises</a> › {mn} {YEAR}</div>
  <p class="eyebrow">{e(head_s)}</p>
  <h1 style="font-size:clamp(34px,5vw,60px)">{e(short)} cruises in {mn} {YEAR}</h1>
  <p class="lede" style="color:#f1ece2">{st["nf"]} sailings from {money(st["from"])} per person, with live Fora fares and Traviso perks.</p>
  <div class="btns"><a class="btn solid" href="#all">See the sailings</a><a class="btn" href="#plan">Ask Ryan</a></div>
 </div>
</section>
<section>
 <div class="wrap">
  <div class="cr-stats"><div><b>{st["nf"]}</b><span>sailings in {mn}</span></div><div><b>{money(st["from"])}</b><span>lowest fare, per person</span></div>
  <div><b>{len(st["lines"])}</b><span>cruise lines · {st["ships"]} ships</span></div><div><b>{st["nmin"]}–{st["nmax"]}</b><span>nights</span></div></div>
  <div class="two" style="margin-top:34px">
   <div class="prose"><h2>What {mn} is like</h2><p>{e(para)}</p><p>{e(R["intro"])}</p>{note_html}</div>
   <aside class="aside"><h3>{mn} at a glance</h3><ul class="facts">
    <li><span>Main lines</span><span>{e(", ".join(lines3[:3]))}</span></li>
    <li><span>Leaves from</span><span>{e(", ".join(emb3))}</span></li>
    <li><span>Typical fare</span><span>from {money(st["median"])} pp</span></li>
    <li><span>Best value</span><span>about {money(st["pn"])} a night</span></li></ul>
    <div class="btns" style="margin-top:18px"><a class="btn dark" href="#plan">Plan my cruise</a></div></aside>
  </div>
 </div>
</section>
{gal_sec}<section class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Lowest fare per night</p><h2>Best values in {mn}</h2><p>One sailing per ship, ranked by fare per night. Fares are per person, double occupancy, including taxes and fees, as of <span class="asof">{e(idx["asof"])}</span>.</p></div></div>
  <div class="cr-list">{"".join(card(r, idx, "Best value") for r in best)}</div>
  {perks_box(idx)}
 </div>
</section>
''' + (f'''<section>
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Smaller ships, more included</p><h2>Luxury and small-ship picks</h2><p>Luxury and expedition lines this month, best value first.</p></div></div>
  <div class="cr-list">{"".join(card(r, idx) for r in lux)}</div>
 </div>
</section>
''' if lux else '') + f'''<section id="all" class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">By date</p><h2>{mn} {YEAR} sailings</h2><p>{"The first " + str(len(shown)) + " of " + str(st["n"]) + " sailings by date." if st["n"] > len(shown) else "Every sailing this month, by date."} Filter by cruise line, or <a href="/cruises/#dates">search all {st["n"]} with every filter</a>.</p></div><a class="more" href="/cruises/#dates">Search by date →</a></div>
  <div class="cr-chips"><button class="on" data-line="">All lines</button>{chips}</div>
  <div class="cr-list">{"".join(card(r, idx) for r in shown)}</div>
 </div>
</section>
<section>
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Other months</p><h2>{e(short)} cruises by month</h2></div><a class="more" href="/cruises/{gk}/">{e(short)} cruise guide →</a></div>
  <div class="cr-mnav">{months_nav}</div>
 </div>
</section>
<section class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Before and after you sail</p><h2>Destination guides</h2></div><a class="more" href="/destinations/">All guides →</a></div>
  <div class="grid3">{guide_cards(R["guides"], G)}</div>
 </div>
</section>
<section>
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Questions</p><h2>{e(short)} cruises in {mn}: FAQ</h2></div></div>
  {faq_html(faq)}
 </div>
</section>
'''
    return assemble(tpl, title, desc, url, hero.replace('w=2000', 'w=1200'), ld, body, f'Plan your {short} cruise')


def hub_page(gk, rows, idx, tpl, G, built):
    R = REGIONS[gk]
    short = R.get('short', R['name'])
    st = stats(rows, idx)
    url = f'{SITE}/cruises/{gk}/'
    hero = G[R['hero']]['i'].replace('w=640', 'w=2000').replace('q=60', 'q=70')
    title = fit([f'{short} Cruises {YEAR}: Best Months, Ships & Live Fares | Traviso',
                 f'{short} Cruises {YEAR}: Best Months & Live Fares | Traviso', f'{short} Cruises {YEAR}: Best Months & Fares | Traviso'])
    desc = (f'Plan a {short} cruise in {YEAR}: the best months, {st["nf"]} sailings from {money(st["from"])} per person, the lines and ships, '
            f'and where they leave from. Book with Ryan for Traviso perks.')
    bym = collections.defaultdict(list)
    for r in rows:
        bym[int(r[0][5:7])].append(r)
    trs = []
    for m in range(1, 13):
        rs = bym.get(m)
        if not rs or len(rs) < 3:
            continue
        lo = min(low(r) for r in rs)
        name = f'<a href="/cruises/{gk}/{slug_m(m)}/">{MN[m - 1]}</a>' if m in built else MN[m - 1]
        sea = SEASON.get(gk, {}).get(m, ('', ''))[0]
        trs.append(f'<tr><td>{name}</td><td>{len(rs)}</td><td>{money(lo)}</td><td>{e(sea)}</td></tr>')
    lines = top(st['lines'], 8)
    emb = top(st['emb'], 6)
    best = picks(rows, 6)
    busiest = max(bym, key=lambda m: len(bym[m]))
    USED_CREDITS.clear()
    gallery = port_gallery(rows)
    gal_sec = (f'''<section class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Ports of call</p><h2>Where you'll stop</h2><p>The places {e(short)} sailings visit most often in {YEAR}.</p></div></div>
  {gallery}
 </div>
</section>
''' if gallery else '')
    tips = ''.join(f'<div class="card"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in R['tips'])
    if gk == 'transatlantic':
        spring = sum(len(bym.get(m, [])) for m in (3, 4, 5))
        fall = sum(len(bym.get(m, [])) for m in (9, 10, 11))
        when_a = (f'Most crossings sail in spring (March to May, {spring} sailings in {YEAR}) and autumn (September to November, {fall} sailings), '
                  'as ships move between the Caribbean and Europe. A few lines, like Cunard, cross at other times of year too.')
    else:
        good = ', '.join(MN[m - 1] for m in R['months'])
        when_a = f'The main season covers {good}. {MN[busiest - 1]} has the most sailings in {YEAR}; the shoulder months usually have the best fares.'
    faq = [
        (f'When is the best time for a {short} cruise?', when_a),
        (f'How much does a {short} cruise cost?', f'In {YEAR}, fares start at {money(st["from"])} per person, and the typical starting fare is about {money(st["median"])}, including taxes and fees for two sharing. Luxury lines include more, such as drinks, gratuities and excursions.'),
        (f'Which cruise lines sail {short}?', f'{len(st["lines"])} lines are sailing {short} in {YEAR}, including {join(lines[:5])}.'),
        (f'Where do {short} cruises leave from?', f'The most common departure ports are {join(emb[:4])}.'),
        ('Why book through Traviso?', (idx.get('house') or '') + ' The fare is the same as booking with the cruise line.'),
    ]
    ld = {"@context": "https://schema.org", "@graph": [
        crumbs_ld([('Home', SITE + '/'), ('Cruises', SITE + '/cruises/'), (f'{short} cruises', url)]), faq_ld(faq)]}
    if gk == 'transatlantic':
        lists = ''
        for m in range(1, 13):
            rs = bym.get(m)
            if rs:
                lists += f'<h3 style="margin:26px 0 12px">{MN[m - 1]} {YEAR}</h3><div class="cr-list">{"".join(card(r, idx) for r in rs[:12])}</div>'
        extra = f'''<section id="all" class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">By month</p><h2>{YEAR} crossings</h2><p>Fares are per person, double occupancy, including taxes and fees, as of <span class="asof">{e(idx["asof"])}</span>.</p></div><a class="more" href="/cruises/#dates">Search by date →</a></div>
  {lists}
 </div>
</section>
'''
    else:
        extra = f'''<section>
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Month by month</p><h2>When to cruise {e(short)}</h2><p>Number of {YEAR} sailings and the lowest fare per person each month. Pick a month for its sailings.</p></div></div>
  <table class="cr-months"><tr><th>Month</th><th>Sailings</th><th>From</th><th>What to expect</th></tr>{"".join(trs)}</table>
 </div>
</section>
<section class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Lowest fare per night</p><h2>Best values in {YEAR}</h2><p>One sailing per ship. Fares are per person, double occupancy, including taxes and fees, as of <span class="asof">{e(idx["asof"])}</span>.</p></div><a class="more" href="/cruises/#dates">Search by date →</a></div>
  <div class="cr-list">{"".join(card(r, idx, "Best value") for r in best)}</div>
  {perks_box(idx)}
 </div>
</section>
'''
    body = f'''<section class="hero" style="padding:0;min-height:500px;background-image:url('{hero}')">
 <div class="in">
  <div class="crumbs"><a href="/">Home</a> › <a href="/cruises/">Cruises</a> › {e(short)} cruises</div>
  <p class="eyebrow">{YEAR} cruise guide</p>
  <h1 style="font-size:clamp(36px,5.4vw,64px)">{e(short)} cruises</h1>
  <p class="lede" style="color:#f1ece2">{st["nf"]} sailings in {YEAR} from {money(st["from"])} per person on {len(st["lines"])} cruise lines, with live Fora fares and Traviso perks.</p>
  <div class="btns"><a class="btn solid" href="#{'all' if gk == 'transatlantic' else 'months'}">{'See the crossings' if gk == 'transatlantic' else 'Pick a month'}</a><a class="btn" href="#plan">Ask Ryan</a></div>
 </div>
</section>
<section id="months">
 <div class="wrap">
  <div class="cr-stats"><div><b>{st["nf"]}</b><span>sailings in {YEAR}</span></div><div><b>{money(st["from"])}</b><span>lowest fare, per person</span></div>
  <div><b>{len(st["lines"])}</b><span>cruise lines · {st["ships"]} ships</span></div><div><b>{st["nmin"]}–{st["nmax"]}</b><span>nights</span></div></div>
  <div class="two" style="margin-top:34px">
   <div class="prose"><h2>About {e(short)} cruises</h2><p>{e(R["intro"])}</p><p>{e(R["intro2"])}</p></div>
   <aside class="aside"><h3>At a glance</h3><ul class="facts">
    <li><span>Main lines</span><span>{e(", ".join(lines[:3]))}</span></li>
    <li><span>Leaves from</span><span>{e(", ".join(emb[:3]))}</span></li>
    <li><span>Busiest month</span><span>{MN[busiest - 1]}</span></li>
    <li><span>Typical fare</span><span>from {money(st["median"])} pp</span></li></ul>
    <div class="btns" style="margin-top:18px"><a class="btn dark" href="#plan">Plan my cruise</a></div></aside>
  </div>
  {('<div class="cr-mnav" style="margin-top:30px">' + "".join(f'<a href="/cruises/{gk}/{slug_m(x)}/">{MN[x - 1]} {YEAR}</a>' for x in sorted(built)) + '</div>') if built else ''}
 </div>
</section>
''' + gal_sec + extra + f'''<section>
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Planning tips</p><h2>Getting it right</h2></div></div>
  <div class="grid3">{tips}</div>
 </div>
</section>
<section class="cream">
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Before and after you sail</p><h2>Destination guides</h2></div><a class="more" href="/destinations/">All guides →</a></div>
  <div class="grid3">{guide_cards(R["guides"], G)}</div>
 </div>
</section>
<section>
 <div class="wrap">
  <div class="sec-h"><div><p class="eyebrow" style="color:var(--gold-d)">Questions</p><h2>{e(short)} cruise FAQ</h2></div></div>
  {faq_html(faq)}
 </div>
</section>
'''
    return assemble(tpl, title, desc, url, hero.replace('w=2000', 'w=1200'), ld, body, f'Plan your {short} cruise')


def write(rel, html):
    out = P(rel, 'index.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w').write(html)


def link_guides():
    """Point each matching destination guide's cruise section at its region page (preview source; build_launch publishes it)."""
    done = {}
    for gk, R in REGIONS.items():
        for slug in R['guides']:
            done.setdefault(slug, (gk, R.get('short', R['name'])))
    n = 0
    for slug, (gk, short) in done.items():
        f = P('preview-site', slug, 'index.html')
        if not os.path.exists(f):
            continue
        h = open(f).read()
        new = re.sub(r'<a class="more" href="[^"]*">(?:See all sailings|[^<]* cruises by month) →</a>',
                     f'<a class="more" href="/cruises/{gk}/">{e(short)} cruises by month →</a>', h, count=1)
        if new != h:
            open(f, 'w').write(new)
            n += 1
    return n


def cruise_page_tiles(by, idx, G):
    """Write the "Cruise by region" tiles into the Cruises page intro (tools/cruise_build/cruise_intro.html)."""
    tiles = []
    for gk, R in REGIONS.items():
        rows = by.get(gk, [])
        if not rows:
            continue
        short = R.get('short', R['name'])
        img = G[R['hero']]['i'].replace('w=640', 'w=900')
        tiles.append(f'<a class="tvst" href="/cruises/{gk}/" style="background-image:url(\'{img}\')"><div class="t"><h3>{e(short)}</h3>'
                     f'<p>From {money(min(low(r) for r in rows))} per person</p><span>{len(rows):,} sailings in {YEAR}</span></div></a>')
    block = ('<!--REGIONS--><section class="tvsec cream" aria-label="Cruises by region"><div class="tw">'
             '<div class="tvhead"><div><p class="tv-k">Where to sail</p><h2>Cruises by region and month</h2>'
             '<p>The best months, live fares and the ports you\'ll visit, region by region.</p></div></div>'
             f'<div class="tvstyles">{"".join(tiles)}</div></div></section><!--/REGIONS-->')
    f = P('tools', 'cruise_build', 'cruise_intro.html')
    h = open(f).read()
    if '<!--REGIONS-->' in h:
        h = re.sub(r'<!--REGIONS-->.*?<!--/REGIONS-->', lambda m: block, h, flags=re.S)
    else:
        anchor = '<section class="tvsec cream" aria-label="Sailings with perks">'
        h = h.replace(anchor, block + '\n\n' + anchor, 1)
    open(f, 'w').write(h)


def main():
    tpl = open(P('blog', 'madeira-vs-azores', 'index.html')).read()
    G = {g['s']: g for g in json.load(open(P('preview-site', 'assets', 'map', 'guides.json')))}
    idx, by = load()
    n = 0
    for gk, R in REGIONS.items():
        rows = by.get(gk, [])
        built = set()
        for m in R['months']:
            mr = [r for r in rows if int(r[0][5:7]) == m]
            if len(mr) < 20:
                continue
            write(os.path.join('cruises', gk, slug_m(m)), month_page(gk, m, mr, rows, idx, tpl, G))
            built.add(m)
            n += 1
        write(os.path.join('cruises', gk), hub_page(gk, rows, idx, tpl, G, built))
        n += 1
        print(f'{gk}: {len(rows)} sailings, hub + {len(built)} month pages')
    print(n, 'pages', '(live)' if LIVE else '(preview, noindex)')
    if LIVE:
        print(link_guides(), 'destination guides linked')
        cruise_page_tiles(by, idx, G)
        print('Cruises page tiles updated: now run tools/cruise_build/build_cruise_live.py, then tools/site/build_launch.py')


if __name__ == '__main__':
    main()
