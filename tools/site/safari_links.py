"""Ways into the Wild Match Safari Finder from the rest of the site. Safe to run again: every insert is marked.

  - Destinations mega menu: a link at the end of the Africa & Middle East column, and a card in "Not sure where yet?"
  - Mobile menu and footer: a "Safari Finder" link
  - Safari and bush-to-beach guides: a "Find your Wild Match" banner above their itineraries

build_launch.py runs this before publishing, so a rebuilt guide or menu gets the links back.
    python3 tools/site/safari_links.py
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(ROOT, 'preview-site')
BANNER_GUIDES = ['kenya-tanzania', 'rwanda', 'botswana-victoria-falls', 'namibia', 'cape-town-winelands', 'zanzibar', 'seychelles', 'mauritius']
COPY = {'zanzibar': 'Pair your beach days with the right safari.', 'seychelles': 'Pair your beach days with the right safari.',
        'mauritius': 'Pair your beach days with the right safari.'}


def banner(pre, slug):
    lede = COPY.get(slug, 'Pick your month and the animals you most want to see.')
    return f'''<!--SF-BANNER-->
<style>.sfb{{padding:0!important;background:#161616;color:#F2EADC}}.sfb .wrap{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);align-items:stretch;gap:0}}.sfb .ph{{background:#333 url({pre}assets/img/safari/cats.webp) center/cover;min-height:280px}}.sfb .tx{{padding:44px 48px}}.sfb .kick{{color:#E9CF94}}.sfb h2{{color:#fff;margin:6px 0 10px;font-size:clamp(28px,3vw,40px)}}.sfb p{{color:#D9D1BF;margin:0 0 22px;max-width:520px}}.sfb .btn{{background:#F0E3C2;border-color:#F0E3C2;color:#161616}}.sfb .tiers{{display:flex;gap:10px;align-items:center;margin:0 0 22px;font-size:13px;color:#B9B09C}}.sfb .tiers img{{width:34px;height:34px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 2px #E8D5A8}}@media(max-width:800px){{.sfb .wrap{{grid-template-columns:1fr;padding:0}}.sfb .ph{{min-height:200px}}.sfb .tx{{padding:28px 22px 34px}}}}</style>
<section class="sfb" aria-label="Wild Match Safari Finder"><div class="wrap">
 <div class="ph" role="img" aria-label="Leopard resting on an acacia branch"></div>
 <div class="tx"><p class="kick">Wild Match · Safari Finder</p><h2>Not sure which safari is yours?</h2>
  <p>{lede} Six quick questions match you with sample safaris, lodges, the best months and an honest price range.</p>
  <div class="tiers"><img src="{pre}assets/img/safari/tier-lion.webp" alt=""><img src="{pre}assets/img/safari/tier-rhino.webp" alt=""><img src="{pre}assets/img/safari/tier-gor.webp" alt=""><span>From The Lion to The Gorilla</span></div>
  <a class="btn" href="{pre}safari/">Find my Wild Match</a></div>
</div></section>
<!--/SF-BANNER-->
'''


def add_links(s):
    m = re.search(r'<a href="([^"]*?)madeira/">', s)
    if not m:
        return s
    pre = m.group(1)
    sf = pre + 'safari/'
    # mega menu: end of the Africa & Middle East column
    if 'data-sf="mega"' not in s:
        s = re.sub(r'(<h4 style="margin-top:16px">Africa &amp; Middle East</h4>.*?)(<a href="[^"]*destinations/#africa-the-middle-east")',
                   lambda x: x.group(1) + f'<a data-sf="mega" href="{sf}" style="font-weight:600;color:var(--gold-d)">Safari Finder: find your Wild Match →</a>' + x.group(2), s, count=1, flags=re.S)
    # "Not sure where yet?" card
    if 'data-sf="side"' not in s:
        s = re.sub(r'(<a class="card" href="[^"]*#styles"><b>Browse by trip style</b>.*?</a>)',
                   lambda x: x.group(1) + f'<a class="card" data-sf="side" href="{sf}"><b>Safari Finder</b><br><span style="color:var(--muted)">Match your must-see animals to a safari</span></a>', s, count=1, flags=re.S)
    # thumbnails on the "Not sure where yet?" cards
    if 'class="card th"' not in s:
        def th(x):
            href, inner = x.group(1), x.group(2)
            key = 'safari' if 'safari' in href else ('when' if '#when' in href else ('styles' if '#styles' in href else None))
            if not key:
                return x.group(0)
            return (f'<a class="card th"{x.group(3) or ""} href="{href}"><img src="{pre}assets/img/menu/{key}.webp" alt="" width="56" height="56" loading="lazy">'
                    f'<span>{inner}</span></a>')
        side = re.search(r'<div class="side">.*?</div>', s, re.S)
        if side:
            new = re.sub(r'<a class="card"((?: data-sf="side")?) href="([^"]+)">(.*?)</a>', lambda x: th(type('m', (), {'group': lambda self, i: [x.group(0), x.group(2), x.group(3), x.group(1)][i]})()), side.group(0), flags=re.S)
            s = s[:side.start()] + new + s[side.end():]
    # top nav: a Safari dropdown after Cruises
    if 'data-sf="nav"' not in s:
        g = lambda slug: f'{pre}{slug}/'
        nav = (f'<li data-sf="nav"><a href="{sf}">Safari</a>\n    <div class="drop"><div class="wrap mini">\n'
               f'     <a href="{sf}"><b>Safari Finder</b><small>Pick your animals, find your Wild Match</small></a>\n'
               f'     <a href="{sf}#signature"><b>Signature safaris</b><small>14 routes, 7 to 10 nights</small></a>\n'
               f'     <a href="{sf}#pricing"><b>What a safari costs</b><small>The Lion, The Rhino, The Gorilla</small></a>\n'
               f'     <a href="{g("kenya-tanzania")}"><b>Kenya &amp; Tanzania</b><small>The Great Migration</small></a>\n'
               f'     <a href="{g("rwanda")}"><b>Rwanda</b><small>Gorilla trekking</small></a>\n'
               f'     <a href="{g("botswana-victoria-falls")}"><b>Botswana &amp; Victoria Falls</b><small>The Okavango Delta</small></a>\n'
               f'     <a href="{g("cape-town-winelands")}"><b>South Africa</b><small>Big Five &amp; Cape Town</small></a>\n'
               f'     <a href="{g("namibia")}"><b>Namibia</b><small>Dunes &amp; desert wildlife</small></a>\n'
               f'    </div></div></li>\n   ')
        s = re.sub(r'(<ul class="nav"[^>]*>.*?<a href="[^"]*cruises/">Cruises</a>.*?</li>\s*)(<li>)', lambda x: x.group(1) + nav + x.group(2), s, count=1, flags=re.S)
    # home page's pop-up phone menu
    if 'class="mnav"' in s and 'data-sf="mnav"' not in s:
        s = re.sub(r'(<nav class="mnav"[^>]*>.*?<a href="[^"]*cruises/">Cruises</a>)', lambda x: x.group(1) + f'<a data-sf="mnav" href="{sf}">Safari</a>', s, count=1, flags=re.S)
    # mobile menu
    if 'data-sf="mm"' not in s:
        s = re.sub(r'(<details class="mm">.*?<a href="[^"]*trip-styles/">Trip Styles</a>)', lambda x: x.group(1) + f'<a data-sf="mm" href="{sf}">Safari</a>', s, count=1, flags=re.S)
    # footer, Destinations column
    if 'data-sf="ft"' not in s:
        s = re.sub(r'(<footer>.*?<h4>Destinations</h4>.*?)(</div>)', lambda x: x.group(1) + f'<a data-sf="ft" href="{sf}">Safari Finder</a>' + x.group(2), s, count=1, flags=re.S)
    return s


def home_bits(s):
    """Home page: hero link, a Safari Finder band after Trip styles, and a small balloon by the chat button."""
    if 'href="#when">See where to go when</a>' in s and 'data-sf="alt"' not in s:
        s = s.replace('href="#when">See where to go when</a>', 'href="#when">See where to go when</a> · <a data-sf="alt" href="../safari/">Find your safari</a>', 1)
    if '<!--SF-HOME-->' not in s and 'id="styles"' in s:
        i = s.find('</section>', s.find('id="styles"')) + len('</section>')
        band = banner('../', 'home').replace('<!--SF-BANNER-->', '<!--SF-HOME-->').replace('<!--/SF-BANNER-->', '<!--/SF-HOME-->')
        band = band.replace('<p class="kick">Wild Match · Safari Finder</p><h2>Not sure which safari is yours?</h2>', '<p class="kick">New · Wild Match Safari Finder</p><h2>Pick your animals.<br> We’ll find your safari.</h2>')
        band = band.replace('<p>Pick your month and the animals you most want to see. Six quick', '<p>Gorillas, the Great Migration, leopards, elephants: tell us what is on your list. Six quick')
        band = band.replace('aria-label="Wild Match Safari Finder">', 'aria-label="Wild Match Safari Finder" id="safari">')
        band = band.replace('<a class="btn" href="../safari/">Find my Wild Match</a>', '<a class="btn" href="../safari/">Find my Wild Match</a> <a class="sfb-2" href="../safari/#signature">Browse 14 signature safaris →</a>')
        band = band.replace('.sfb .btn{', '.sfb-2{color:#E9CF94;margin-left:16px;font:400 14px var(--fj);letter-spacing:.1em;text-transform:uppercase}.sfb .btn{')
        s = s[:i] + '\n' + band + s[i:]
    if '<!--SF-NAVFIT-->' not in s:
        s = s.replace('</head>', '<!--SF-NAVFIT--><style>.nav>li>a{white-space:nowrap}@media (max-width:1200px){.nav>li>a{padding:0 8px!important;letter-spacing:.08em!important;font-size:12.5px!important}}@media (max-width:1060px){.nav>li>a{padding:0 6px!important;letter-spacing:.04em!important;font-size:12px!important}}</style>\n</head>', 1)
    if '<!--SF-BALLOON-->' not in s:
        s = s.replace('</body>', BALLOON + '</body>', 1)
    return s


BALLOON = """<!--SF-BALLOON-->
<style>.sfbal{position:fixed;z-index:48;display:none;align-items:center;gap:10px;max-width:290px;padding:8px 34px 8px 8px;border-radius:16px;background:#161616;color:#F2EADC;text-decoration:none;box-shadow:0 12px 30px rgba(0,0,0,.3);font-size:13px;line-height:1.35;animation:sfpop .35s ease-out}
.sfbal.on{display:flex}.sfbal img{width:46px;height:46px;border-radius:12px;object-fit:cover;flex:none}.sfbal b{display:block;font:400 14px 'Fjalla One',sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#E9CF94}
.sfbal:after{content:"";position:absolute;right:34px;width:12px;height:12px;background:#161616;transform:rotate(45deg)}.sfbal.dn:after{top:-6px}.sfbal.up:after{bottom:-6px}
.sfbal button{position:absolute;top:4px;right:4px;width:28px;height:28px;border:0;border-radius:50%;background:transparent;color:#B9B09C;font-size:18px;cursor:pointer}
@keyframes sfpop{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}@media (prefers-reduced-motion:reduce){.sfbal{animation:none}}</style>
<a class="sfbal" href="../safari/" id="sfBal"><img src="../assets/img/menu/safari.webp" alt=""><span><b>New: Safari Finder</b>Pick your animals and find your safari.</span><button type="button" aria-label="Close">×</button></a>
<script>(function(){var b=document.getElementById('sfBal');if(!b)return;try{if(localStorage.getItem('tvSfBal'))return}catch(e){}
b.querySelector('button').addEventListener('click',function(e){e.preventDefault();e.stopPropagation();b.classList.remove('on');try{localStorage.setItem('tvSfBal','1')}catch(x){}});
function place(){var c=document.querySelector('.cchat');if(!c){b.classList.remove('on');return}var r=c.getBoundingClientRect(),W=innerWidth;b.style.right=Math.max(12,W-r.right)+'px';
if(r.top>innerHeight/2){b.style.top='auto';b.style.bottom=(innerHeight-r.top+12)+'px';b.className='sfbal on up'}else{b.style.bottom='auto';b.style.top=(r.bottom+12)+'px';b.className='sfbal on dn'}}
setTimeout(function(){place();addEventListener('scroll',function(){requestAnimationFrame(place)},{passive:true});addEventListener('resize',place)},1500);})();</script>
<!--/SF-BALLOON-->
"""


def run():
    files = glob.glob(os.path.join(P, '*', 'index.html')) + glob.glob(os.path.join(P, 'trip-styles', '*', 'index.html')) \
        + glob.glob(os.path.join(P, 'blog', '*', 'index.html')) + glob.glob(os.path.join(P, 'safari', '*', 'index.html'))
    hdr = os.path.join(ROOT, 'tools', 'cruise_build', 'hdr.html')
    if os.path.exists(hdr):
        files.append(hdr)
    n = b = 0
    for f in files:
        s = open(f).read()
        t = add_links(s)
        slug = os.path.basename(os.path.dirname(f))
        if slug == 'home':
            t = home_bits(t)
        if slug in BANNER_GUIDES and '<!--SF-BANNER-->' not in t and '<section id="itineraries">' in t:
            pre = re.search(r'<a href="([^"]*?)madeira/">', t).group(1)
            t = t.replace('<section id="itineraries">', banner(pre, slug) + '\n<section id="itineraries">', 1)
            b += 1
        if t != s:
            open(f, 'w').write(t)
            n += 1
    print('safari links:', n, 'files updated,', b, 'banners added')


if __name__ == '__main__':
    run()
