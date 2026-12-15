"""Safari lodge finder: pick a region, see the lodges worth it. Shares look and chrome with the Safari Finder.

  preview-site/safari-lodges/index.html   (preview only: build_launch.py does not publish it until it is added to SPECIAL)

Lodges from Ryan's guides keep their guide photo, description and Fora Reserve badge; the rest are a curated list
marked by style (The Lion / The Rhino / The Gorilla). Edit LODGES below, then run:
    python3 tools/site/safari_lodges.py
"""
import os, json, html, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import safari_finder as SF  # reuses chrome, lodge data from the guides, trips and helpers (also rebuilds the finder)

esc = html.escape
OUT = os.path.join(SF.P, 'safari-lodges')

# region id, country, area, photo key, one-line note
REGIONS = [
    ('mara', 'Kenya', 'Masai Mara', 'mig', 'River crossings Jul–Oct and big cats all year'),
    ('amboseli', 'Kenya', 'Amboseli & Chyulu Hills', 'amb', 'Elephants beneath Kilimanjaro'),
    ('laikipia', 'Kenya', 'Laikipia & Lewa', 'rhino2', 'Private conservancies, rhino and wild dogs'),
    ('serengeti', 'Tanzania', 'Serengeti', 'cats', 'The Migration year-round, calving Jan–Mar'),
    ('ngorongoro', 'Tanzania', 'Ngorongoro & Tarangire', 'big5', 'The crater, black rhino and baobab country'),
    ('volcanoes', 'Rwanda', 'Volcanoes, Akagera & Nyungwe', 'gor', 'Gorillas, chimps and Big Five savanna'),
    ('uganda', 'Uganda', 'Bwindi, Kibale & Queen Elizabeth', 'chimp2', 'Gorillas, chimps and tree-climbing lions'),
    ('okavango', 'Botswana', 'Okavango Delta', 'dogs', 'Water and land safaris, wild dogs'),
    ('chobe', 'Botswana', 'Chobe, Linyanti & the Kalahari', 'ele', 'Huge elephant herds and salt pans'),
    ('falls', 'Zimbabwe', 'Victoria Falls, Hwange & Mana Pools', 'ele', 'The Falls and wild river country'),
    ('zambia', 'Zambia', 'South Luangwa & Lower Zambezi', 'dogs2', 'Walking safaris and canoeing'),
    ('sabi', 'South Africa', 'Sabi Sand & Greater Kruger', 'cats', 'Leopards and off-road tracking'),
    ('malariafree', 'South Africa', 'Malaria-free reserves', 'rhino2', 'Madikwe and the Eastern Cape, great for kids'),
    ('cape', 'South Africa', 'Cape Town & the Winelands', 'sea', 'Before or after the bush'),
    ('namibia', 'Namibia', 'Sossusvlei, Damaraland & Etosha', 'desert', 'Dunes, desert wildlife and waterholes'),
]
# region, lodge, style (lion/rhino/gor), why it is worth it, best for
LODGES = [
    ('mara', 'Fairmont Mara Safari Club', 'rhino', '', 'Couples, first safari'),
    ('mara', 'Angama Mara', 'gor', 'Glass-fronted tented suites on the Oloololo Escarpment, high above the Mara Triangle.', 'Honeymoons, photographers'),
    ('mara', 'Mahali Mzuri', 'gor', "Sir Richard Branson's tented camp in the private Olare Motorogi Conservancy.", 'Couples, fewer vehicles'),
    ('mara', "Cottar's 1920s Safari Camp", 'gor', 'Old-world tented camp with its own private conservancy on the Tanzanian border.', 'Classic-safari romantics'),
    ('mara', 'Governors’ Camp', 'lion', 'A long-loved tented camp on the Mara River, right in the Migration’s path.', 'First safari, value'),
    ('amboseli', 'Angama Amboseli', 'gor', 'Suites facing Kilimanjaro in a private conservancy next to Amboseli.', 'Elephant lovers, photographers'),
    ('amboseli', 'Tortilis Camp', 'rhino', 'Classic tented camp with Kilimanjaro views and excellent elephant viewing.', 'Couples, families'),
    ('amboseli', 'ol Donyo Lodge', 'gor', 'Rooftop "star beds" and horseback safaris in the Chyulu Hills.', 'Active travelers'),
    ('laikipia', 'Segera', 'gor', 'Art-filled retreat on a vast conservancy, with villas and a wellness focus.', 'Families, design lovers'),
    ('laikipia', 'Lewa Wilderness', 'rhino', 'Family-run homestead on Lewa, one of Kenya’s rhino strongholds.', 'Families, rhino'),
    ('laikipia', 'Loisaba Tented Camp', 'rhino', 'Tented camp on an escarpment with star beds and walking and riding options.', 'Repeat safari-goers'),
    ('serengeti', 'Four Seasons Safari Lodge Serengeti', 'rhino', '', 'Families, first safari'),
    ('serengeti', 'Singita Sasakwa Lodge', 'gor', 'Edwardian-style manor in the private Grumeti reserve, on the Migration route.', 'Ultra-luxury, exclusivity'),
    ('serengeti', 'andBeyond Serengeti Under Canvas', 'gor', 'Seasonal mobile camp that moves to follow the herds.', 'Migration chasers'),
    ('serengeti', 'Nomad Lamai', 'rhino', 'Camp tucked into a kopje in the far north, near the Mara River crossings.', 'River crossings, Jul–Oct'),
    ('ngorongoro', 'Elewana The Manor at Ngorongoro', 'rhino', '', 'Couples, families'),
    ('ngorongoro', 'andBeyond Ngorongoro Crater Lodge', 'gor', 'Theatrical, opulent suites perched on the crater rim.', 'Honeymoons, bucket list'),
    ('ngorongoro', "Gibb's Farm", 'lion', 'Historic coffee farm with cottages and farm-to-table food in the highlands.', 'Foodies, a slower day'),
    ('ngorongoro', 'Little Chem Chem', 'rhino', 'Small, stylish camp in a corridor beside Tarangire with walking safaris.', 'Privacy, walking'),
    ('volcanoes', 'Singita Kwitonda Lodge', 'gor', '', 'Gorillas in ultra-luxury'),
    ('volcanoes', 'Wilderness Bisate Lodge', 'gor', '', 'Design lovers, gorillas'),
    ('volcanoes', "One&Only Gorilla's Nest", 'rhino', '', 'Spa, easy access to the park'),
    ('volcanoes', 'Wilderness Magashi', 'rhino', 'Lakeside camp in Akagera, Rwanda’s Big Five savanna park.', 'Pairing gorillas with game drives'),
    ('volcanoes', 'One&Only Nyungwe House', 'rhino', 'Rainforest lodge on a tea estate for chimp tracking in Nyungwe.', 'Chimps, canopy walks'),
    ('uganda', 'Clouds Mountain Gorilla Lodge', 'rhino', 'Stone cottages high in the hills above Bwindi Impenetrable Forest.', 'Gorillas, cool mountain air'),
    ('uganda', 'Sanctuary Gorilla Forest Camp', 'rhino', 'Tented camp right on the forest edge inside Bwindi.', 'Gorillas, forest atmosphere'),
    ('uganda', 'Kyambura Gorge Lodge', 'rhino', 'Lodge above a forested gorge known for its chimps, near Queen Elizabeth.', 'Chimps and savanna'),
    ('uganda', 'Kyaninga Lodge', 'lion', 'Log cottages above a crater lake, close to Kibale Forest.', 'Chimp tracking base'),
    ('okavango', 'Wilderness Mombo', 'gor', '', 'Bucket list, big cats'),
    ('okavango', 'andBeyond Sandibe Okavango Safari Lodge', 'gor', '', 'Design lovers, couples'),
    ('okavango', 'Belmond Eagle Island Lodge', 'rhino', '', 'Water activities, helicopter flights'),
    ('okavango', 'Wilderness Vumbura Plains', 'gor', 'Water-and-land camp in the northern Delta, known for wild dogs and big cats.', 'Photographers'),
    ('okavango', 'Jao Camp', 'gor', 'Sculptural treehouse-style suites on a private reserve in the western Delta.', 'Design lovers, honeymoons'),
    ('okavango', 'Duba Plains Camp', 'gor', 'Remote island camp famous for lion and buffalo encounters.', 'Big cats, photographers'),
    ('chobe', 'Chobe Game Lodge', 'lion', 'The only lodge inside Chobe National Park, on the river.', 'Elephants, boat safaris'),
    ('chobe', 'Sanctuary Chobe Chilwero', 'rhino', 'Hilltop lodge near Kasane with views over the Chobe floodplains.', 'Short stays, families'),
    ('chobe', 'Zarafa Camp', 'gor', 'Intimate camp in the private Selinda Reserve, between the Delta and Linyanti.', 'Wild dogs, privacy'),
    ('chobe', "Jack's Camp", 'gor', 'Vintage-style tented camp on the edge of the Makgadikgadi Pans, with meerkats.', 'Something different'),
    ('falls', 'The Victoria Falls Hotel', 'lion', 'Grand Edwardian hotel within earshot of the Falls.', 'Classic stays, high tea'),
    ('falls', 'Matetsi Victoria Falls', 'rhino', 'Riverfront suites on a private reserve upstream of the Falls.', 'Privacy, river sunsets'),
    ('falls', 'Wilderness Linkwasha', 'rhino', 'Camp in a private concession of Hwange, Zimbabwe’s largest park.', 'Elephants, value'),
    ('falls', 'Wilderness Ruckomechi', 'rhino', 'Camp on the Zambezi in Mana Pools, with walking and canoeing.', 'Walking, canoeing'),
    ('zambia', 'Time + Tide Chinzombo', 'gor', 'Villas with plunge pools on the Luangwa River, the home of walking safaris.', 'Walking safaris, luxury'),
    ('zambia', 'Puku Ridge', 'rhino', 'Tented camp overlooking a vast plain in South Luangwa.', 'Leopards, value'),
    ('zambia', 'Chiawa Camp', 'rhino', 'Pioneering camp in the Lower Zambezi with canoeing and fishing.', 'Canoeing, river life'),
    ('zambia', 'Thorntree River Lodge', 'rhino', 'Riverside lodge near Livingstone, close to Victoria Falls.', 'The Falls, rhino walks'),
    ('sabi', 'Lion Sands River Lodge', 'rhino', '', 'Leopards, families'),
    ('sabi', 'Singita Boulders Lodge', 'gor', 'Sculptural suites on the Sand River in the Sabi Sand.', 'Ultra-luxury, leopards'),
    ('sabi', 'Londolozi Tree Camp', 'gor', 'Suites built into the trees in the Sabi Sand, famed for its leopards.', 'Leopards, photographers'),
    ('sabi', 'Sabi Sabi Earth Lodge', 'gor', 'Architect-designed lodge sunk into the earth.', 'Design lovers'),
    ('sabi', 'MalaMala Main Camp', 'rhino', 'Legendary camp with a long Sand River frontage.', 'Serious game viewing'),
    ('malariafree', 'Madikwe Safari Lodge', 'rhino', 'Family-friendly Big Five lodge in malaria-free Madikwe.', 'Families with young kids'),
    ('malariafree', 'Kwandwe Great Fish River Lodge', 'rhino', 'Riverside lodge on a private Big Five reserve in the Eastern Cape.', 'Families, malaria-free'),
    ('malariafree', 'Gondwana Game Reserve', 'lion', 'Fynbos Big Five reserve on the Garden Route, an easy add-on to Cape Town.', 'Short safari from Cape Town'),
    ('cape', 'Mount Nelson, A Belmond Hotel', 'rhino', '', 'Classic Cape Town'),
    ('cape', 'Babylonstoren', 'rhino', '', 'Food and garden lovers'),
    ('cape', 'Ellerman House', 'gor', 'Art-filled villa hotel on the Atlantic seaboard in Bantry Bay.', 'Art and ocean views'),
    ('cape', 'Delaire Graff Estate', 'gor', 'Wine estate lodges above Stellenbosch with sweeping valley views.', 'Wine lovers, couples'),
    ('namibia', 'andBeyond Sossusvlei Desert Lodge', 'gor', '', 'Stargazing, design lovers'),
    ('namibia', 'Wilderness Little Kulala', 'rhino', '', 'Early access to the dunes'),
    ('namibia', 'Wilderness Hoanib Skeleton Coast Camp', 'rhino', '', 'Desert elephants, remoteness'),
    ('namibia', 'Wilderness Damaraland Camp', 'lion', 'Community-run camp among Damaraland’s rocky hills.', 'Desert elephants, value'),
    ('namibia', 'Onguma The Fort', 'rhino', 'Moroccan-inspired lodge on a private reserve on Etosha’s eastern edge.', 'Etosha, families'),
    ('namibia', 'Little Ongava', 'gor', 'Three hilltop suites on a private reserve bordering Etosha, with rhino tracking.', 'Privacy, rhino'),
]
TIER = {t[0]: t for t in SF.TIERS}
RTRIP = {}
for t in SF.TRIPS:
    for s in t['stops']:
        for n in s['stay']:
            RTRIP.setdefault(n, (t['slug'], t['short']))
REGION_TRIPS = {'mara': ['great-migration', 'kenya-classic'], 'amboseli': ['kenya-classic'], 'laikipia': ['kenya-classic'],
                'serengeti': ['great-migration', 'serengeti-calving-season', 'gorillas-serengeti'], 'ngorongoro': ['great-migration', 'serengeti-calving-season'],
                'volcanoes': ['gorillas-serengeti'], 'uganda': ['uganda-gorillas-chimps'], 'okavango': ['okavango-victoria-falls'],
                'chobe': ['okavango-victoria-falls'], 'falls': ['okavango-victoria-falls', 'zambia-walking-safari'], 'zambia': ['zambia-walking-safari'],
                'sabi': ['big-five-cape-town'], 'malariafree': ['south-africa-family-safari'], 'cape': ['big-five-cape-town', 'south-africa-family-safari'],
                'namibia': ['namibia-dunes-etosha']}
BY_SLUG = {t['slug']: t for t in SF.TRIPS}


def data():
    lodges = []
    for r, name, tier, why, best in LODGES:
        g = SF.L.get(name)
        img = None
        if g:
            img = g['img']
        lodges.append(dict(r=r, n=name, t=tier, w=why or (g['desc'] if g else ''), b=best, res=bool(g and g['reserve']),
                           img=img, guide=g['guide'] if g else None))
    regions = [dict(id=a, c=c, n=n, ph=ph, note=note, trips=[dict(s=s, n=BY_SLUG[s]['short']) for s in REGION_TRIPS.get(a, []) if s in BY_SLUG]) for a, c, n, ph, note in REGIONS]
    return dict(regions=regions, lodges=lodges)


def build():
    os.makedirs(OUT, exist_ok=True)
    D = data()
    d = 1
    img = '../assets/img/safari/'
    countries = []
    for r in REGIONS:
        if r[1] not in countries:
            countries.append(r[1])
    page = SF.head('Safari lodges worth it, by region', 'Pick a safari region and see the lodges and camps worth booking, from The Lion to The Gorilla, with Fora Reserve perks where available.',
                   'safari-lodges/', 'ele-wide.webp', d)
    page = page.replace('</head>', '<link rel="stylesheet" href="../assets/safari-lodges.css?v=1">\n</head>')
    page += f'''
<section class="hero sf-hero sl-hero" style="padding:0;background-image:url('{img}ele-wide.webp')" role="img" aria-label="Elephants">
 <div class="in">
  <div class="crumbs"><a href="../home/">Home</a> › <a href="../safari-finder/">Safari Finder</a> › Safari lodges</div>
  <p class="eyebrow">Wild Match · Safari lodges</p>
  <h1>The lodges worth it,<br> region by region.</h1>
  <p class="lede">Pick where you want to go and see the camps and lodges Ryan books, from The Lion to The Gorilla, with Fora Reserve perks where you see the badge.</p>
  <div class="btns"><a class="btn solid" href="#lodges">Find my lodge</a><a class="btn" href="../safari-finder/">Not sure where yet? Find my Wild Match</a></div>
 </div>
</section>

<section id="lodges" class="sl-sec"><div class="wrap">
 <div class="sl-bar">
  <div class="sl-countries" role="group" aria-label="Country" data-countries></div>
  <div class="sl-tools">
   <div class="sf-seg" role="group" aria-label="Style" data-tiers></div>
   <label class="sl-res"><input type="checkbox" data-reserve> Fora Reserve only</label>
   <label class="sl-q"><span class="sr">Search lodges</span><input type="search" placeholder="Search a lodge or area" data-q></label>
  </div>
 </div>
 <div class="sl-regions" role="group" aria-label="Region" data-regions></div>
 <div data-out aria-live="polite"></div>
</div></section>

<section class="cream"><div class="wrap sl-how">
 <div><p class="kick">How to read this</p><h2>Three ways to stay</h2><p>Every lodge here is one Ryan would book. The style tells you where it sits on price and feel; your proposal confirms rooms, rates and perks for your dates.</p></div>
 <div class="sf-tcards">{''.join(f'<div class="sf-tcard"><img src="{img}tier-{tid}.webp" alt="" width="96" height="96"><b>{name}</b><small>{kind}</small><p>{esc(note)}</p></div>' for tid, name, kind, note in SF.TIERS)}</div>
</div></section>

{SF.plan_form('safari lodge request', 'Safari lodges', 'Found a lodge you love?', 'Tell Ryan which lodges caught your eye, your dates and who is coming. He checks live availability, rates and perks, usually within one business day.')}
<section class="sf-finepr"><div class="wrap"><p>Lodge selections and styles are a guide; rates, availability and perks are confirmed in your written quote. Lodge photos and descriptions marked Fora Reserve come from Ryan’s destination guides.</p></div></section>
'''
    page += SF.foot(d, '<script>window.SAFARI_LODGES=' + json.dumps(D, ensure_ascii=False) + ';</script>\n<script src="../assets/safari-lodges.js?v=1"></script>')
    open(os.path.join(OUT, 'index.html'), 'w').write(page)
    print('wrote safari-lodges with', len(LODGES), 'lodges in', len(REGIONS), 'regions')


if __name__ == '__main__':
    for r, n, *_ in LODGES:
        assert r in {x[0] for x in REGIONS}, n
    build()
