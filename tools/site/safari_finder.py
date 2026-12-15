"""Build the Wild Match Safari Finder preview pages.

  preview-site/safari-finder/index.html            the finder, calendar, signature safaris, pricing, FAQ
  preview-site/safari-finder/<slug>/index.html     one page per signature safari
  preview-site/assets/safari-data.js               shared data (trips, calendar, price model) used by both

Header and footer are copied from the Kenya & Tanzania guide so the pages always match the site.
Lodges come only from Ryan's existing guides (names, photos, descriptions, Fora Reserve badges are read from those pages).
Prices are DRAFT estimate ranges until Ryan signs them off: set DRAFT = False to drop the preview banner.
Run from the repo root:  python3 tools/site/safari_finder.py
"""
import os, re, json, html

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(ROOT, 'preview-site')
OUT = os.path.join(P, 'safari-finder')
DRAFT = False
IMG = '../assets/img/safari/'
NAME = 'Wild Match Safari Finder'
CREDITS = ('Wildlife photos via Unsplash: Jorge Tung, Dmitrii Zhodzishskii, David Clode, Catherine Merlin, Fabrizio Frigeni, Zeke Tucker, '
           'Sweder Breet, Joe McDaniel, Casey Allen, Morgan Nott, Datingjungle, Colours of Mauritius, Simone Dinoia, Andrew Liu, Michael Starkie, Colin Watts, Magdalena Kula Manchee, Trav Wade.')
FINE = ('Sample itineraries and price ranges are estimates for planning only: per person, two sharing, not including international flights. '
        'Final pricing, availability and inclusions are confirmed in your written quote. Entry, health and permit rules change; '
        'Ryan confirms current requirements when you book.')
esc = html.escape

# ---------------------------------------------------------------- shared page chrome
KT = open(os.path.join(P, 'kenya-tanzania', 'index.html')).read()
HEADER = KT[KT.index('<div class="promo">'):KT.index('</header>') + 9]
FAYE = re.search(r'<a class="faye".*?</a>', KT, re.S).group(0)
FOOTER = KT[KT.index('<footer>'):KT.index('</div>', KT.index('<div class="mbar">')) + 6]


def chrome(s, depth):
    return s if depth == 1 else s.replace('"../', '"' + '../' * depth)


def lodges_from(guide):
    s = open(os.path.join(P, guide, 'index.html')).read()
    out = {}
    for m in re.finditer(r'<div class="hotel"><div class="img" role="img" aria-label="([^"]+)" style="background-image:url\(\'([^\']+)\'\)">(.*?)</div><div class="b"><h3>.*?</h3><p>(.*?)</p>', s, re.S):
        name, img, badge, desc = html.unescape(m.group(1)), m.group(2), m.group(3), html.unescape(m.group(4))
        out[name] = dict(name=name, img=img, reserve='RESERVE' in badge.upper(), desc=desc, guide=guide)
    return out


L = {}
for g in ['kenya-tanzania', 'rwanda', 'cape-town-winelands', 'botswana-victoria-falls', 'namibia']:
    L.update(lodges_from(g))

# ---------------------------------------------------------------- data
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
ANIMALS = [
    ('mig', 'Great Migration', 'River crossings · Kenya & Tanzania', 'Wildebeest crossing the Mara River'),
    ('gor', 'Gorillas', 'Trekking · Rwanda & Uganda', 'Mountain gorilla in the forest'),
    ('big5', 'The Big Five', 'Lion, leopard, elephant, buffalo, rhino', 'Male lion'),
    ('cats', 'Big cats', 'Leopard & cheetah sightings', 'Leopard resting on an acacia branch'),
    ('chimp', 'Chimpanzees', 'Forest treks · Rwanda, Uganda, Tanzania', 'Two chimpanzees on a branch'),
    ('dogs', 'Wild dogs', 'Botswana, Zambia, Zimbabwe', 'African wild dogs resting'),
    ('ele', 'Elephants', 'Big herds · Botswana & Kenya', 'Elephants'),
    ('desert', 'Desert wildlife', 'Namibia dunes & Skeleton Coast', 'Oryx below the dunes'),
    ('sea', 'Whales & penguins', 'Cape coast add-on', 'African penguins at Boulders Beach'),
]
AREAS = [('kt', 'Kenya & Tanzania', 'The Migration, the Serengeti, the Crater'), ('rw', 'Rwanda & Uganda', 'Gorillas and chimps'),
         ('za', 'South Africa', 'Big Five reserves + Cape Town'), ('bw', 'Botswana & Zimbabwe', 'The Delta, Chobe, the Falls'),
         ('na', 'Namibia', 'Dunes, desert wildlife, Etosha'), ('zm', 'Zambia', 'Walking safaris, leopards, wild dogs')]
ADDONS = [('zanzibar', 'Zanzibar', '+3–5 nights'), ('seychelles', 'Seychelles', '+4–6 nights'), ('mauritius', 'Mauritius', '+4–6 nights'),
          ('capetown', 'Cape Town', '+3 nights'), ('falls', 'Victoria Falls', '+2 nights')]
TIERS = [('lion', 'The Lion', 'Classic', 'Great camps in prime areas, shared vehicles, expert guides.'),
         ('rhino', 'The Rhino', 'Luxury', 'Top lodges, plunge pools, smaller camps and more privacy.'),
         ('gor', 'The Gorilla', 'Ultra-luxury', 'Iconic lodges, private vehicle and guide, charter flights.')]
# per night, per person sharing, peak season, in USD (draft: Ryan to confirm)
PRICE = dict(pn={'lion': [750, 1200], 'rhino': [1200, 2000], 'gor': [2000, 3500]},
             fl={'lion': [1200, 2000], 'rhino': [1500, 2500], 'gor': [2000, 4000]},
             season={'peak': 1.0, 'shoulder': 0.85, 'green': 0.7})
CAL = [  # p = peak, g = good, o = off / wet
    ('Migration river crossings', 'Masai Mara & northern Serengeti', 'ooooogppppoo'),
    ('Serengeti calving season', 'Southern Serengeti, Tanzania', 'ppgoooooooog'),
    ('Gorilla trekking', 'Rwanda & Uganda (drier months)', 'ggoooppppoog'),
    ('Chimpanzee treks', 'Rwanda, Uganda, Tanzania', 'ggooopppppog'),
    ('Big Five & leopards', 'South Africa private reserves', 'ggggpppppggg'),
    ('Okavango & Chobe', 'Botswana', 'oooogpppppgo'),
    ('Etosha & the dunes', 'Namibia', 'ooooppppppgo'),
    ('Whales & penguins', 'Cape coast (penguins all year)', 'gggggppppppg'),
]
GTK = [('Getting there', 'Most US routes connect through Europe or the Middle East. Ryan finds the smartest routing from your home airport.'),
       ('Entry & visas', 'Rules vary by country and change often. Ryan confirms the current visa or e-travel authorization for your passport.'),
       ('Health', 'Some routes need a yellow fever certificate, and malaria precautions are usually advised. See a travel clinic 6–8 weeks before you go.'),
       ('Bush flights', 'Small planes mean soft-sided bags and strict weight limits, often around 15 kg (33 lb) including carry-on.'),
       ('Kids', 'Many camps set minimum ages for game drives. Share ages and Ryan only suggests camps that welcome your whole crew.'),
       ('Insurance', 'Comprehensive travel insurance with medical evacuation cover is a must for remote areas.')]
INCL = ['Hand-picked lodges and camps', 'Meals on safari (most camps are full board; confirmed per lodge)', 'Game drives and listed activities',
        'Bush flights and transfers in the itinerary', 'Park and conservancy fees', 'Airport meet-and-greets', 'Traviso and Fora perks where available']
DAY = [('5:30', 'Wake-up call', 'Coffee and rusks around the fire'), ('6:00', 'Morning game drive', 'Best light, most active animals'),
       ('10:00', 'Brunch', 'Back at camp, or a bush breakfast on the plains'), ('12:00', 'Downtime', 'Pool, spa, siesta or the hide by the waterhole'),
       ('15:30', 'High tea', 'Something sweet before heading out'), ('16:00', 'Afternoon drive', "Following up on the morning's sightings"),
       ('18:30', 'Sundowners', 'A drink as the sun drops'), ('20:00', 'Dinner', 'Under the stars, then stories by the fire')]


def S(nights, where, title, text, photo, getting, highlights, included, stay=None, lat=None, lng=None):
    return dict(nights=nights, where=where, title=title, text=text, photo=photo, getting=getting, highlights=highlights, included=included, stay=stay or [], ll=[lat, lng])


TRIPS = [
 dict(id='mig', slug='great-migration', hero='mig', title='Kenya & Tanzania: The Great Migration', short='The Great Migration', country='Kenya & Tanzania', nights=10,
      best='Best Jul–Oct', months='gggoogppppgg', regf=1.0, areas=['kt'], animals={'mig': 3, 'big5': 2, 'cats': 3, 'ele': 2},
      route='Nairobi → Masai Mara → Serengeti → Ngorongoro', alt='Wildebeest crossing the Mara River',
      lede='River crossings in the Masai Mara, big-cat country in the Serengeti and a day inside the Ngorongoro Crater.',
      why=('Why July to October', 'The herds are in the Masai Mara and the northern Serengeti, so river crossings are in full swing. It is dry season too: short grass, easy spotting.'),
      see=['River crossings', 'Lion', 'Leopard', 'Cheetah', 'Elephant', 'Black rhino (crater)'],
      book='Peak-season camps fill up to a year ahead.',
      glance=[('10', 'nights'), ('2', 'countries'), ('4', 'stops'), ('3', 'small-plane flights'), ('Easy', 'pace'), ('First safari, couples', 'best for')],
      stops=[S('1 night', 'Day 1', 'Arrive Nairobi', 'Met at the airport, then a quiet night to reset before the bush.', None, 'Private meet-and-greet at Nairobi airport.',
               ['Rest after the long-haul flight', 'Optional: elephant orphanage or Giraffe Centre visit'], ['Airport transfer'], None, -1.2921, 36.8219),
             S('4 nights', 'Days 2–5', 'Masai Mara, Kenya', 'Bush flight into the Mara. Game drives timed around the river, plus an optional balloon at sunrise.', 'mig',
               "Short bush flight from Nairobi's Wilson Airport.", ['Game drives timed around the river crossings', 'Optional hot-air balloon at sunrise', 'Maasai community visit'],
               ['Game drives', 'Sundowners', 'Bush breakfast'], ['Fairmont Mara Safari Club'], -1.4061, 35.0109),
             S('3 nights', 'Days 6–8', 'Serengeti, Tanzania', 'Fly across the border. Big-cat country, with the waterhole right below the lodge.', 'cats',
               'Fly across the border via Arusha or Kilimanjaro.', ['Big-cat country on the open plains', 'Waterhole right below the lodge', 'Picnic lunches out on drives'],
               ['Game drives', 'Sundowners'], ['Four Seasons Safari Lodge Serengeti'], -2.4333, 34.8333),
             S('2 nights', 'Days 9–10', 'Ngorongoro Highlands', 'A full day in the crater, your best chance at black rhino, then a slower final evening.', 'big5',
               'Short flight and road transfer into the highlands.', ['A full day inside the crater', 'Your best chance at black rhino', 'Coffee-farm walk and a slow last evening'],
               ['Crater day trip', 'Farm walk'], ['Elewana The Manor at Ngorongoro'], -3.2, 35.5)],
      last=('Day 11', 'Home, or Zanzibar to finish', 'Fly home from Kilimanjaro, or add three to five nights on Zanzibar.'),
      addons=['zanzibar', 'seychelles'], guide=('kenya-tanzania', 'Kenya & Tanzania safari guide'),
      not_incl=['International flights', 'Visas or e-travel authorizations', 'Travel insurance', 'Gratuities for guides and staff', 'Optional extras like the balloon safari']),
 dict(id='gor', slug='gorillas-serengeti', hero='gor', title='Gorillas & the Serengeti', short='Gorillas & the Serengeti', country='Rwanda & Tanzania', nights=10,
      best='Best Jun–Sep, Dec–Feb', months='ggoooppppoog', regf=1.0, areas=['rw', 'kt'], animals={'gor': 3, 'chimp': 2, 'mig': 1, 'big5': 2, 'cats': 2, 'ele': 1},
      route='Kigali → Volcanoes National Park → Serengeti → Ngorongoro', alt='Mountain gorilla in the forest',
      lede='An hour with a mountain gorilla family in Rwanda, then the open plains of the Serengeti and the Ngorongoro Crater.',
      why=('Why these months', 'Gorillas can be trekked year-round, but the drier months make the forest hike easier. Pair it with the Serengeti for the full picture.'),
      see=['Mountain gorillas', 'Golden monkeys', 'Lion', 'Leopard', 'Elephant', 'Black rhino (crater)'],
      book='Gorilla permits are limited each day, so they are secured as soon as your dates are set.', permit=True,
      glance=[('10', 'nights'), ('2', 'countries'), ('4', 'stops'), ('2 flights', '+ 1 scenic drive'), ('Moderate', 'pace (gorilla hike)'), ('Adventurous couples', 'best for')],
      stops=[S('1 night', 'Day 1', 'Arrive Kigali', 'Met at the airport, with time for the city before heading north.', None, 'Met on arrival at Kigali International.',
               ['City tour and the Kigali Genocide Memorial', 'Rwandan coffee and craft markets'], ['Airport transfer', 'City tour'], None, -1.9441, 30.0619),
             S('3 nights', 'Days 2–4', 'Volcanoes National Park, Rwanda', 'Your gorilla trek, plus an optional golden monkey trek.', 'gor',
               'Scenic drive north into the volcanoes (about 2–3 hours).', ['Your gorilla trek: a full hour with a habituated family', 'Optional golden monkey trek', 'Visit to a local community project'],
               ['Guided trek', 'Porter'], ['Singita Kwitonda Lodge', 'Wilderness Bisate Lodge', "One&Only Gorilla's Nest"], -1.4667, 29.5333),
             S('4 nights', 'Days 5–8', 'Serengeti, Tanzania', 'Fly to Kilimanjaro, then a bush flight into the Serengeti for classic big-game drives.', 'mig',
               'Fly to Kilimanjaro, then a bush flight into the Serengeti.', ['Classic big-game drives', 'Following the herds', 'Sundowners on the plains'],
               ['Game drives', 'Sundowners'], ['Four Seasons Safari Lodge Serengeti'], -2.4333, 34.8333),
             S('2 nights', 'Days 9–10', 'Ngorongoro Highlands', 'A full day in the crater and a slow last evening in the highlands.', 'big5',
               'Short flight and road transfer into the highlands.', ['A full day inside the crater', 'Black rhino, lions and flamingos', 'Slow final evening in the highlands'],
               ['Crater day trip'], ['Elewana The Manor at Ngorongoro'], -3.2, 35.5)],
      last=('Day 11', 'Home, or Zanzibar to finish', 'Fly home from Kilimanjaro, or add a beach finish on Zanzibar or in the Seychelles.'),
      addons=['zanzibar', 'seychelles'], guide=('rwanda', 'Rwanda guide'),
      gtk_extra=('Gorilla permits & age', 'Permits are limited and booked per person per day. Trekkers must be 15 or older, and a moderate level of fitness helps.'),
      not_incl=['International flights', 'Gorilla permits (quoted separately)', 'Visas or e-travel authorizations', 'Travel insurance', 'Gratuities for guides, trackers and staff']),
 dict(id='cape', slug='big-five-cape-town', hero='big5', title='Big Five & Cape Town', short='Big Five & Cape Town', country='South Africa', nights=9,
      best='Good all year', months='gggggpppppgg', regf=0.85, areas=['za'], animals={'big5': 3, 'cats': 3, 'sea': 3, 'ele': 2},
      route='Cape Town → Winelands → Sabi Sands', alt='Male lion',
      lede='Table Mountain and the penguins, long lunches in the Winelands, then leopards and lions on a private reserve beside Kruger.',
      why=('Why it works all year', 'Private reserves like the Sabi Sands allow off-road tracking, so leopard sightings are excellent year-round. Dry winter (May–Sep) thins the bush; Cape Town shines in summer (Nov–Mar).'),
      see=['Leopard', 'Lion', 'Elephant', 'Buffalo', 'Rhino', 'Penguins & seasonal whales'],
      book='A great year-round pick. For whales on the coast, aim for June to November.',
      glance=[('9', 'nights'), ('1', 'country'), ('3', 'stops'), ('1', 'domestic flight'), ('Easy', 'pace'), ('First-timers, foodies, families', 'best for')],
      stops=[S('3 nights', 'Days 1–3', 'Cape Town', 'Table Mountain, the Cape Peninsula and the penguins at Boulders Beach.', 'sea',
               'Private transfer from Cape Town International.', ['Table Mountain and the Cape Peninsula', 'Penguins at Boulders Beach', 'Waterfront dining'],
               ['Airport transfer', 'Peninsula tour'], ['Mount Nelson, A Belmond Hotel'], -33.9249, 18.4241),
             S('2 nights', 'Days 4–5', 'Cape Winelands', 'Long lunches and tastings in Franschhoek and Stellenbosch.', None,
               "Around an hour's drive inland.", ['Wine tastings in Franschhoek and Stellenbosch', 'Long lunches among the vineyards'],
               ['Transfers', 'Tastings'], ['Babylonstoren'], -33.83, 18.93),
             S('4 nights', 'Days 6–9', 'Sabi Sands', 'Fly to the Kruger area for twice-daily drives with expert trackers.', 'cats',
               'Fly to the Kruger area, then a short transfer.', ['Twice-daily drives with expert trackers', 'Off-road tracking for leopards', 'Guided bush walks'],
               ['Game drives', 'Bush walks', 'Sundowners'], ['Lion Sands River Lodge'], -24.85, 31.5)],
      last=('Day 10', 'Home, or Victoria Falls or Mauritius', 'Fly home via Johannesburg, or add the Falls or an island finish.'),
      addons=['falls', 'mauritius'], guide=('cape-town-winelands', 'Cape Town & the Winelands guide'),
      not_incl=['International flights', 'Travel insurance', 'Gratuities for guides, trackers and staff', 'Optional extras like helicopter flights or spa']),
 dict(id='bots', slug='okavango-victoria-falls', hero='ele', title='Okavango Delta & Victoria Falls', short='Delta & Victoria Falls', country='Botswana & Zimbabwe', nights=10,
      best='Best Jun–Oct', months='oooogpppppgo', regf=1.3, areas=['bw'], animals={'ele': 3, 'dogs': 3, 'cats': 2, 'big5': 2},
      route='Johannesburg → Okavango Delta → Chobe → Victoria Falls', alt='Elephants',
      lede='Mokoro trips through the Okavango Delta, huge elephant herds on the Chobe River and Victoria Falls at full roar.',
      why=('Why June to October', "The Delta's floodwaters peak in the dry season, drawing wildlife to permanent water. Expect mokoro trips by day and huge elephant herds along the Chobe."),
      see=['Elephant', 'Wild dogs', 'Lion', 'Leopard', 'Hippo', 'Red lechwe'],
      book='Delta camps are small and intimate, so peak months go early.',
      glance=[('10', 'nights'), ('2', 'countries'), ('4', 'stops'), ('3', 'small-plane flights'), ('Easy', 'pace'), ('Repeat safari-goers, photographers', 'best for')],
      stops=[S('1 night', 'Day 1', 'Arrive Johannesburg', 'Overnight near the airport before flying north.', None, 'Met on arrival; overnight close to the airport.',
               ['Rest before flying north'], ['Airport transfer'], None, -26.1367, 28.2411),
             S('4 nights', 'Days 2–5', 'Okavango Delta', 'Mokoro trips, walking safaris and game drives from a water-and-land camp.', 'dogs',
               'Fly to Maun, then a light-aircraft hop into the Delta.', ['Mokoro trips through the channels', 'Walking safaris on the islands', 'Wild dog territory'],
               ['Mokoro trips', 'Game drives', 'Bush walks'], ['Wilderness Mombo', 'andBeyond Sandibe Okavango Safari Lodge', 'Belmond Eagle Island Lodge'], -19.3, 22.9),
             S('3 nights', 'Days 6–8', 'Chobe', 'Boat safaris among elephant herds on the Chobe River.', 'ele',
               'Light-aircraft flight to Kasane.', ['Boat safaris among elephant herds', 'Game drives along the riverfront'], ['Boat safaris', 'Game drives'], None, -17.8, 25.15),
             S('2 nights', 'Days 9–10', 'Victoria Falls', 'A guided tour of the Falls and a sunset cruise on the Zambezi.', None,
               'Short road transfer across the border.', ['Guided tour of the Falls', 'Sunset cruise on the Zambezi', 'Optional helicopter flight over the Falls'],
               ['Falls tour', 'Sunset cruise'], None, -17.9243, 25.8572)],
      last=('Day 11', 'Home, or Mauritius to finish', 'Fly home via Johannesburg, or add an island finish.'),
      addons=['mauritius', 'capetown'], guide=('botswana-victoria-falls', 'Botswana & Victoria Falls guide'),
      not_incl=['International flights', 'Visas where required', 'Travel insurance', 'Gratuities for guides and staff', 'Optional extras like Falls helicopter flights']),
 dict(id='nam', slug='namibia-dunes-etosha', hero='desert', title='Dunes, Desert & Etosha', short='Dunes, Desert & Etosha', country='Namibia', nights=10,
      best='Best May–Oct', months='oooopppppp' + 'go', regf=0.8, areas=['na'], animals={'desert': 3, 'ele': 2, 'big5': 1},
      route='Windhoek → Sossusvlei → Damaraland → Etosha', alt='Oryx below the dunes',
      lede='Red dunes at sunrise, desert-adapted elephants and rhino, then the waterholes of Etosha.',
      why=('Why May to October', "The dry season concentrates game at Etosha's waterholes and brings clear desert skies for the dunes and stargazing."),
      see=['Oryx', 'Desert elephants', 'Black rhino', 'Lion', 'Giraffe', 'Springbok'],
      book='Desert lodges are few and far between, so book early.',
      glance=[('10', 'nights'), ('1', 'country'), ('4', 'stops'), ('Fly-in', 'or self-drive'), ('Moderate', 'pace (long distances)'), ('Photographers, adventurers', 'best for')],
      stops=[S('1 night', 'Day 1', 'Arrive Windhoek', 'Met on arrival for a relaxed first night.', None, 'Met on arrival in Windhoek.',
               ['A relaxed first night'], ['Airport transfer'], None, -22.5609, 17.0658),
             S('3 nights', 'Days 2–4', 'Sossusvlei', 'Climb the red dunes and see Deadvlei at sunrise.', 'desert',
               'Light-aircraft flight or a scenic self-drive.', ['Climb the red dunes at sunrise', "Deadvlei's ancient camel-thorn trees", 'Stargazing under very dark skies'],
               ['Dune excursion', 'Guided walks'], ['andBeyond Sossusvlei Desert Lodge', 'Wilderness Little Kulala'], -24.7275, 15.2894),
             S('3 nights', 'Days 5–7', 'Damaraland & the Hoanib', 'Track desert-adapted elephants and rhino with expert guides.', 'ele',
               'Flight or drive north through changing landscapes.', ['Track desert-adapted elephants', 'Rhino tracking with expert guides', 'Rock engravings at Twyfelfontein'],
               ['Tracking excursions'], ['Wilderness Hoanib Skeleton Coast Camp'], -19.4, 13.1),
             S('3 nights', 'Days 8–10', 'Etosha', 'Waterhole game viewing on the edge of the great salt pan.', 'big5',
               'Continue north to the edge of the salt pan.', ['Waterhole game viewing', 'Vast salt-pan landscapes', 'Night drives on private reserves, where offered'],
               ['Game drives'], None, -18.8556, 16.3293)],
      last=('Day 11', 'Home, or Cape Town to finish', 'Fly home via Johannesburg, or add a few days in Cape Town.'),
      addons=['capetown'], guide=('namibia', 'Namibia guide'),
      not_incl=['International flights', 'Travel insurance', 'Gratuities for guides and staff', 'Optional extras like scenic flights or hot-air ballooning']),
 dict(id='ken', slug='kenya-classic', hero='amb', title='Classic Kenya: Amboseli, Laikipia & the Mara', short='Classic Kenya', country='Kenya', nights=10,
      best='Best Jan–Feb, Jun–Oct', months='ppgoogppppgg', regf=1.0, areas=['kt'], animals={'ele': 3, 'big5': 3, 'cats': 3, 'mig': 2},
      route='Nairobi → Amboseli → Laikipia → Masai Mara', alt='Elephants on the plains',
      lede='Elephants under Kilimanjaro, rhino and wild dogs on the Laikipia conservancies, then big cats in the Masai Mara.',
      why=('Why January–February and June–October', 'Both dry seasons bring easy game viewing, clear views of Kilimanjaro from Amboseli and, from July, the herds in the Mara.'),
      see=['Elephant', 'Black & white rhino', 'Lion', 'Leopard', 'Wild dogs', 'Reticulated giraffe'],
      book='Conservancy camps are small, so the best ones go early for July to October.',
      glance=[('10', 'nights'), ('1', 'country'), ('4', 'stops'), ('3', 'small-plane flights'), ('Easy', 'pace'), ('First safari, photographers', 'best for')],
      stops=[S('1 night', 'Day 1', 'Arrive Nairobi', 'Met at the airport, then a quiet night to reset before the bush.', None, 'Private meet-and-greet at Nairobi airport.',
               ['Rest after the long-haul flight', 'Optional: elephant orphanage or Giraffe Centre visit'], ['Airport transfer'], None, -1.2921, 36.8219),
             S('3 nights', 'Days 2–4', 'Amboseli', 'Big-tusked elephants with Kilimanjaro on the horizon.', 'amb',
               "Short bush flight from Nairobi's Wilson Airport.", ['Elephant herds in the swamps', 'Kilimanjaro views at sunrise', 'Maasai community visit'],
               ['Game drives', 'Sundowners'], None, -2.6527, 37.2606),
             S('3 nights', 'Days 5–7', 'Laikipia', 'Private conservancies with rhino, wild dogs and northern species.', 'rhino2',
               'Bush flight north to the Laikipia plateau.', ['Rhino tracking on a conservancy', 'Night drives and walking safaris', 'Camel or horseback outings, where offered'],
               ['Game drives', 'Night drives', 'Bush walks'], None, 0.3, 36.8),
             S('3 nights', 'Days 8–10', 'Masai Mara', 'Big-cat country, with the river crossings in season.', 'cats',
               'Bush flight across to the Mara.', ['Lion, leopard and cheetah sightings', 'Migration crossings from July to October', 'Optional hot-air balloon at sunrise'],
               ['Game drives', 'Bush breakfast'], ['Fairmont Mara Safari Club'], -1.4061, 35.0109)],
      last=('Day 11', 'Home, or Zanzibar to finish', 'Fly home from Nairobi, or add a beach finish on Zanzibar.'),
      addons=['zanzibar', 'seychelles'], guide=('kenya-tanzania', 'Kenya & Tanzania safari guide'),
      not_incl=['International flights', 'Visas or e-travel authorizations', 'Travel insurance', 'Gratuities for guides and staff', 'Optional extras like the balloon safari']),
 dict(id='calv', slug='serengeti-calving-season', hero='cats', title='Tanzania: The Calving Season', short='Serengeti Calving Season', country='Tanzania', nights=9,
      best='Best Jan–Mar', months='ppgooooooogg', regf=1.0, areas=['kt'], animals={'mig': 3, 'cats': 3, 'big5': 2, 'ele': 2},
      route='Arusha → Tarangire → Ngorongoro → Southern Serengeti', alt='Leopard resting on an acacia branch',
      lede='Hundreds of thousands of newborn wildebeest on the southern plains, and the predators that follow them.',
      why=('Why January to March', 'The herds gather on the short-grass plains of the southern Serengeti to give birth, drawing lions, cheetahs and hyenas. Green, dramatic and quieter than July.'),
      see=['Calving herds', 'Cheetah', 'Lion', 'Elephant', 'Hyena', 'Black rhino (crater)'],
      book='A smart way to see the Migration with fewer vehicles. Book southern Serengeti camps early.',
      glance=[('9', 'nights'), ('1', 'country'), ('4', 'stops'), ('2', 'small-plane flights'), ('Easy', 'pace'), ('Photographers, repeat travelers', 'best for')],
      stops=[S('1 night', 'Day 1', 'Arrive Arusha', 'Met at Kilimanjaro airport for a relaxed first night on a coffee farm.', None, 'Met on arrival at Kilimanjaro International.',
               ['Rest after the long-haul flight'], ['Airport transfer'], None, -3.3869, 36.683),
             S('2 nights', 'Days 2–3', 'Tarangire', 'Baobabs and big elephant herds.', 'ele',
               'Road transfer or a short flight.', ['Elephant herds among the baobabs', 'Walking safaris, where offered'], ['Game drives'], None, -3.8333, 36.0),
             S('2 nights', 'Days 4–5', 'Ngorongoro Highlands', 'A full day inside the crater, your best chance at black rhino.', 'big5',
               'Scenic drive up into the highlands.', ['A full day inside the crater', 'Black rhino, lions and flamingos'], ['Crater day trip'], ['Elewana The Manor at Ngorongoro'], -3.2, 35.5),
             S('4 nights', 'Days 6–9', 'Southern Serengeti', 'Mobile camps follow the herds across the calving grounds.', 'mig',
               'Short drive or flight onto the southern plains.', ['Newborn wildebeest by the thousand', 'Cheetah and lion hunts', 'Picnic lunches out on the plains'],
               ['Game drives', 'Sundowners'], None, -3.0, 35.0)],
      last=('Day 10', 'Home, or Zanzibar to finish', 'Fly home from Kilimanjaro, or add a beach finish on Zanzibar.'),
      addons=['zanzibar'], guide=('kenya-tanzania', 'Kenya & Tanzania safari guide'),
      not_incl=['International flights', 'Visas or e-travel authorizations', 'Travel insurance', 'Gratuities for guides and staff']),
 dict(id='uga', slug='uganda-gorillas-chimps', hero='chimp2', title='Uganda: Gorillas, Chimps & Tree-Climbing Lions', short='Uganda Primates', country='Uganda', nights=10,
      best='Best Jun–Sep, Dec–Feb', months='ggoooppppgog', regf=0.85, areas=['rw'], animals={'gor': 3, 'chimp': 3, 'big5': 1, 'cats': 2, 'ele': 1},
      route='Entebbe → Kibale Forest → Queen Elizabeth → Bwindi', alt='Chimpanzee in the forest',
      lede='Chimp tracking in Kibale, the tree-climbing lions of Ishasha, then a gorilla trek in Bwindi Impenetrable Forest.',
      why=('Why the drier months', 'Forest trails are easier and the trekking more comfortable from June to September and December to February.'),
      see=['Mountain gorillas', 'Chimpanzees', 'Tree-climbing lions', 'Elephant', 'Hippo', 'Shoebill (on request)'],
      book='Gorilla and chimp permits are limited each day, so they are secured as soon as dates are set.', permit=True, permit_note='gorilla permits are extra (US$800 per person per trek in Uganda in 2026)',
      glance=[('10', 'nights'), ('1', 'country'), ('4', 'stops'), ('3', 'small-plane flights'), ('Moderate', 'pace (forest hikes)'), ('Primate lovers, adventurers', 'best for')],
      stops=[S('1 night', 'Day 1', 'Arrive Entebbe', 'Met at the airport for a quiet night on Lake Victoria.', None, 'Met on arrival at Entebbe International.',
               ['Rest after the long-haul flight'], ['Airport transfer'], None, 0.0424, 32.4435),
             S('2 nights', 'Days 2–3', 'Kibale Forest', 'Chimp tracking in one of Africa’s richest primate forests.', 'chimp2',
               'Short scheduled flight west.', ['Chimpanzee tracking with expert guides', 'Bigodi wetland walk'], ['Guided trek'], None, 0.4400, 30.3600),
             S('3 nights', 'Days 4–6', 'Queen Elizabeth National Park', 'Boat safaris on the Kazinga Channel and the lions of Ishasha.', 'cats',
               'Scenic drive south through crater-lake country.', ['Kazinga Channel boat safari', 'Tree-climbing lions in Ishasha', 'Elephant and hippo along the shore'],
               ['Game drives', 'Boat safari'], None, -0.1, 29.9),
             S('4 nights', 'Days 7–10', 'Bwindi Impenetrable Forest', 'Your gorilla trek, with time for a community walk.', 'gor',
               'Drive or short flight to Bwindi.', ['Your gorilla trek: an hour with a habituated family', 'Optional second trek', 'Batwa community visit'],
               ['Guided trek', 'Porter'], None, -1.0, 29.7)],
      last=('Day 11', 'Home, or Zanzibar to finish', 'Fly home from Entebbe, or add a beach finish on Zanzibar.'),
      addons=['zanzibar', 'seychelles'], guide=('rwanda', 'Rwanda guide'),
      gtk_extra=('Permits & age', 'Gorilla trekkers must be 15 or older, and chimp trekkers usually 12 or older. A moderate level of fitness helps.'),
      not_incl=['International flights', 'Gorilla and chimp permits (quoted separately)', 'Visas or e-travel authorizations', 'Travel insurance', 'Gratuities for guides, trackers and staff']),
 dict(id='zam', slug='zambia-walking-safari', hero='dogs2', title='Zambia: Walking Safaris & the Zambezi', short='Zambia Walking Safari', country='Zambia', nights=10,
      best='Best Jun–Oct', months='oooogppppppo', regf=0.9, areas=['zm'], animals={'dogs': 3, 'cats': 3, 'ele': 2, 'big5': 2},
      route='Lusaka → South Luangwa → Lower Zambezi → Victoria Falls', alt='African wild dogs',
      lede='The home of the walking safari: leopards and wild dogs in South Luangwa, canoeing on the Lower Zambezi, then Victoria Falls.',
      why=('Why June to October', 'As the bush dries out, wildlife gathers along the rivers and walking is at its best. Victoria Falls is still full from June to August.'),
      see=['Leopard', 'Wild dogs', 'Lion', 'Elephant', 'Hippo', 'Thornicroft’s giraffe'],
      book='Bush camps are tiny and seasonal, so the best dates go early.',
      glance=[('10', 'nights'), ('1–2', 'countries'), ('4', 'stops'), ('3', 'small-plane flights'), ('Active', 'pace (walking)'), ('Repeat safari-goers', 'best for')],
      stops=[S('1 night', 'Day 1', 'Arrive Lusaka', 'Met at the airport for a relaxed first night.', None, 'Met on arrival at Lusaka International.',
               ['Rest after the long-haul flight'], ['Airport transfer'], None, -15.3875, 28.3228),
             S('4 nights', 'Days 2–5', 'South Luangwa', 'Walking safaris and night drives in leopard country.', 'dogs2',
               'Scheduled flight to Mfuwe.', ['Walking safaris with armed guides', 'Night drives for leopard', 'Wild dog and lion sightings'],
               ['Game drives', 'Night drives', 'Bush walks'], None, -13.1, 31.6),
             S('3 nights', 'Days 6–8', 'Lower Zambezi', 'Canoeing past elephants and hippos on the river.', 'ele',
               'Light-aircraft flight south.', ['Canoe safaris on the Zambezi', 'Boat safaris and tiger fishing', 'Game drives along the floodplain'],
               ['Canoe safaris', 'Game drives'], None, -15.6, 29.6),
             S('2 nights', 'Days 9–10', 'Victoria Falls', 'A guided tour of the Falls and a sunset cruise on the Zambezi.', None,
               'Flight to Livingstone.', ['Guided tour of the Falls', 'Sunset cruise on the Zambezi', 'Optional helicopter flight over the Falls'],
               ['Falls tour', 'Sunset cruise'], None, -17.9243, 25.8572)],
      last=('Day 11', 'Home, or Cape Town to finish', 'Fly home via Johannesburg, or add a few days in Cape Town.'),
      addons=['capetown', 'mauritius'], guide=('botswana-victoria-falls', 'Botswana & Victoria Falls guide'),
      not_incl=['International flights', 'Visas where required', 'Travel insurance', 'Gratuities for guides and staff', 'Optional extras like Falls helicopter flights']),
 dict(id='fam', slug='south-africa-family-safari', hero='rhino2', title='South Africa: Malaria-Free Family Safari', short='Family Safari & Cape Town', country='South Africa', nights=9,
      best='Good all year', months='gggggpppppgg', regf=0.8, areas=['za'], animals={'big5': 3, 'ele': 2, 'cats': 2, 'sea': 3}, family=True,
      route='Cape Town → Eastern Cape (malaria-free) → Winelands', alt='Rhino mother and calf',
      lede='Big Five game drives in a malaria-free reserve, built for families, plus penguins, Table Mountain and the Winelands.',
      why=('Why it works all year', 'Malaria-free reserves in the Eastern Cape and North West mean no anti-malaria tablets for little ones. Cape Town shines in summer (Nov–Mar).'),
      see=['Lion', 'Elephant', 'Rhino', 'Buffalo', 'Leopard', 'Penguins & seasonal whales'],
      book='Family suites and private vehicles are limited, especially over school holidays.',
      glance=[('9', 'nights'), ('1', 'country'), ('3', 'stops'), ('1', 'domestic flight'), ('Easy', 'pace'), ('Families with young kids', 'best for')],
      stops=[S('3 nights', 'Days 1–3', 'Cape Town', 'Table Mountain, the Cape Peninsula and the penguins at Boulders Beach.', 'sea',
               'Private transfer from Cape Town International.', ['Table Mountain and the Cape Peninsula', 'Penguins at Boulders Beach', 'Waterfront aquarium'],
               ['Airport transfer', 'Peninsula tour'], ['Mount Nelson, A Belmond Hotel'], -33.9249, 18.4241),
             S('4 nights', 'Days 4–7', 'Eastern Cape reserve (malaria-free)', 'Big Five drives with kids’ programs and family suites.', 'rhino2',
               'Short flight to Port Elizabeth (Gqeberha), then a transfer.', ['Big Five game drives', 'Junior ranger programs', 'Private vehicle for your family'],
               ['Game drives', 'Kids’ activities'], None, -33.4, 26.4),
             S('2 nights', 'Days 8–9', 'Cape Winelands', 'Farm stays, gardens and long lunches.', None,
               'Fly back to Cape Town, then about an hour inland.', ['Farm and garden tours', 'Long lunches among the vineyards'], ['Transfers'], ['Babylonstoren'], -33.83, 18.93)],
      last=('Day 10', 'Home, or Mauritius to finish', 'Fly home via Johannesburg, or add an island finish.'),
      addons=['mauritius', 'falls'], guide=('cape-town-winelands', 'Cape Town & the Winelands guide'),
      not_incl=['International flights', 'Travel insurance', 'Gratuities for guides, rangers and staff']),
 dict(id='ke7', slug='kenya-7-night-safari', hero='cheetah', title='Kenya in 7 Nights: Masai Mara & Amboseli', short='Kenya in 7 Nights', country='Kenya', nights=7,
      best='Best Jan–Feb, Jun–Oct', months='ppgoogppppgg', regf=1.0, areas=['kt'], animals={'mig': 3, 'big5': 3, 'cats': 3, 'ele': 3},
      route='Nairobi → Masai Mara → Amboseli', alt='Two cheetahs in the grass',
      lede='A week that covers the essentials: big cats and the river crossings in the Masai Mara, then elephants beneath Kilimanjaro.',
      why=('Why the dry seasons', 'January–February and June–October bring short grass and easy viewing, plus the Migration in the Mara from July to October.'),
      see=['Lion', 'Leopard', 'Cheetah', 'Elephant', 'River crossings (Jul–Oct)', 'Kilimanjaro views'],
      book='Short trips fill fast in peak months, so lock in the Mara camp first.',
      glance=[('7', 'nights'), ('1', 'country'), ('3', 'stops'), ('2', 'small-plane flights'), ('Easy', 'pace'), ('First safari, short on time', 'best for')],
      stops=[S('1 night', 'Day 1', 'Arrive Nairobi', 'Met at the airport, then a quiet night to reset before the bush.', None, 'Private meet-and-greet at Nairobi airport.',
               ['Rest after the long-haul flight', 'Optional: Giraffe Centre visit'], ['Airport transfer'], None, -1.2921, 36.8219),
             S('4 nights', 'Days 2–5', 'Masai Mara', 'Twice-daily drives in big-cat country, timed around the river in season.', 'mig',
               "Short bush flight from Nairobi's Wilson Airport.", ['Lion, leopard and cheetah sightings', 'River crossings from July to October', 'Optional hot-air balloon at sunrise'],
               ['Game drives', 'Sundowners', 'Bush breakfast'], ['Fairmont Mara Safari Club'], -1.4061, 35.0109),
             S('2 nights', 'Days 6–7', 'Amboseli', 'Elephant herds with Kilimanjaro on the horizon.', 'amb',
               'Bush flight across to Amboseli.', ['Elephant herds in the swamps', 'Kilimanjaro at sunrise'], ['Game drives'], None, -2.6527, 37.2606)],
      last=('Day 8', 'Home, or Zanzibar to finish', 'Fly home via Nairobi, or add three to five nights on Zanzibar.'),
      addons=['zanzibar', 'seychelles'], guide=('kenya-tanzania', 'Kenya & Tanzania safari guide'),
      not_incl=['International flights', 'Visas or e-travel authorizations', 'Travel insurance', 'Gratuities for guides and staff', 'Optional extras like the balloon safari']),
 dict(id='rw7', slug='rwanda-7-night-gorilla-safari', hero='gor2', title='Rwanda in 7 Nights: Gorillas & Akagera', short='Rwanda in 7 Nights', country='Rwanda', nights=7,
      best='Best Jun–Sep, Dec–Feb', months='ggoooppppoog', regf=1.0, areas=['rw'], animals={'gor': 3, 'chimp': 1, 'big5': 2, 'ele': 2, 'cats': 1},
      route='Kigali → Volcanoes National Park → Akagera', alt='Mountain gorilla in the forest',
      lede='A gorilla trek in the Virunga volcanoes, then Big Five game drives and boat trips in Akagera, all within a short drive of Kigali.',
      why=('Why the drier months', 'Gorillas can be trekked year-round, but June to September and December to February make the forest hike easier.'),
      see=['Mountain gorillas', 'Golden monkeys', 'Elephant', 'Rhino', 'Lion', 'Hippo'],
      book='Gorilla permits are limited each day, so they are secured as soon as your dates are set.', permit=True,
      glance=[('7', 'nights'), ('1', 'country'), ('3', 'stops'), ('No', 'internal flights'), ('Moderate', 'pace (gorilla hike)'), ('Couples, short on time', 'best for')],
      stops=[S('1 night', 'Day 1', 'Arrive Kigali', 'Met at the airport, with time for the city before heading north.', None, 'Met on arrival at Kigali International.',
               ['City tour and the Kigali Genocide Memorial', 'Rwandan coffee and craft markets'], ['Airport transfer', 'City tour'], None, -1.9441, 30.0619),
             S('3 nights', 'Days 2–4', 'Volcanoes National Park', 'Your gorilla trek, plus an optional golden monkey trek.', 'gor',
               'Scenic drive north into the volcanoes (about 2–3 hours).', ['Your gorilla trek: a full hour with a habituated family', 'Optional golden monkey trek', 'Visit to a local community project'],
               ['Guided trek', 'Porter'], ['Singita Kwitonda Lodge', 'Wilderness Bisate Lodge', "One&Only Gorilla's Nest"], -1.4667, 29.5333),
             S('3 nights', 'Days 5–7', 'Akagera National Park', 'Big Five savanna, lakes and boat safaris in Rwanda’s east.', 'ele',
               'Drive east across the country (about 4–5 hours) or a short helicopter hop.', ['Game drives for rhino, lion and elephant', 'Boat safari on Lake Ihema', 'Night drives, where offered'],
               ['Game drives', 'Boat safari'], None, -1.88, 30.71)],
      last=('Day 8', 'Home, or Zanzibar to finish', 'Fly home from Kigali, or add a beach finish on Zanzibar or in the Seychelles.'),
      addons=['zanzibar', 'seychelles'], guide=('rwanda', 'Rwanda guide'),
      gtk_extra=('Gorilla permits & age', 'Permits are limited and booked per person per day. Trekkers must be 15 or older, and a moderate level of fitness helps.'),
      not_incl=['International flights', 'Gorilla permits (quoted separately)', 'Visas or e-travel authorizations', 'Travel insurance', 'Gratuities for guides, trackers and staff']),
 dict(id='za7', slug='south-africa-7-night-safari', hero='giraffe', title='South Africa in 7 Nights: Cape Town & Sabi Sands', short='South Africa in 7 Nights', country='South Africa', nights=7,
      best='Good all year', months='gggggpppppgg', regf=0.85, areas=['za'], animals={'big5': 3, 'cats': 3, 'sea': 2, 'ele': 2},
      route='Cape Town → Sabi Sands', alt='Leopard resting on an acacia branch',
      lede='Three nights in Cape Town, then four in a private reserve beside Kruger with some of Africa’s best leopard sightings.',
      why=('Why it works all year', 'Private reserves allow off-road tracking, so sightings are strong year-round. Dry winter (May–Sep) thins the bush; Cape Town shines in summer.'),
      see=['Leopard', 'Lion', 'Elephant', 'Buffalo', 'Rhino', 'Penguins'],
      book='A great year-round pick with easy connections, ideal when time is short.',
      glance=[('7', 'nights'), ('1', 'country'), ('2', 'stops'), ('1', 'domestic flight'), ('Easy', 'pace'), ('First safari, short on time', 'best for')],
      stops=[S('3 nights', 'Days 1–3', 'Cape Town', 'Table Mountain, the Cape Peninsula and the penguins at Boulders Beach.', 'sea',
               'Private transfer from Cape Town International.', ['Table Mountain and the Cape Peninsula', 'Penguins at Boulders Beach', 'A day in the Winelands'],
               ['Airport transfer', 'Peninsula tour'], ['Mount Nelson, A Belmond Hotel'], -33.9249, 18.4241),
             S('4 nights', 'Days 4–7', 'Sabi Sands', 'Twice-daily drives with expert trackers beside Kruger.', 'cats',
               'Fly to the Kruger area, then a short transfer.', ['Off-road tracking for leopards', 'Big Five game drives', 'Guided bush walks'],
               ['Game drives', 'Bush walks', 'Sundowners'], ['Lion Sands River Lodge'], -24.85, 31.5)],
      last=('Day 8', 'Home, or Mauritius to finish', 'Fly home via Johannesburg, or add an island finish.'),
      addons=['mauritius', 'falls'], guide=('cape-town-winelands', 'Cape Town & the Winelands guide'),
      not_incl=['International flights', 'Travel insurance', 'Gratuities for guides, trackers and staff']),
 dict(id='bw7', slug='botswana-7-night-safari', hero='hippo', title='Botswana in 7 Nights: The Delta & Victoria Falls', short='Botswana in 7 Nights', country='Botswana & Zimbabwe', nights=7,
      best='Best Jun–Oct', months='oooogpppppgo', regf=1.3, areas=['bw'], animals={'ele': 3, 'dogs': 3, 'cats': 2, 'big5': 2},
      route='Maun → Okavango Delta → Victoria Falls', alt='African wild dogs resting',
      lede='Four nights deep in the Okavango Delta by mokoro and on foot, then Victoria Falls to finish.',
      why=('Why June to October', "The Delta's floodwaters peak in the dry season, drawing wildlife to permanent water."),
      see=['Elephant', 'Wild dogs', 'Lion', 'Leopard', 'Hippo', 'Victoria Falls'],
      book='Delta camps are small, so peak months go early.',
      glance=[('7', 'nights'), ('2', 'countries'), ('2', 'stops'), ('2', 'small-plane flights'), ('Easy', 'pace'), ('Couples, photographers', 'best for')],
      stops=[S('4 nights', 'Days 1–4', 'Okavango Delta', 'Mokoro trips, walking safaris and game drives from a water-and-land camp.', 'dogs',
               'Fly into Maun, then a light-aircraft hop into the Delta.', ['Mokoro trips through the channels', 'Walking safaris on the islands', 'Wild dog territory'],
               ['Mokoro trips', 'Game drives', 'Bush walks'], ['Wilderness Mombo', 'andBeyond Sandibe Okavango Safari Lodge', 'Belmond Eagle Island Lodge'], -19.3, 22.9),
             S('3 nights', 'Days 5–7', 'Victoria Falls', 'A guided tour of the Falls, a Zambezi sunset cruise and an optional Chobe day trip.', 'ele',
               'Light-aircraft flight to Kasane, then a short road transfer.', ['Guided tour of the Falls', 'Sunset cruise on the Zambezi', 'Optional day trip to Chobe'],
               ['Falls tour', 'Sunset cruise'], None, -17.9243, 25.8572)],
      last=('Day 8', 'Home, or Cape Town to finish', 'Fly home via Johannesburg, or add a few days in Cape Town.'),
      addons=['capetown', 'mauritius'], guide=('botswana-victoria-falls', 'Botswana & Victoria Falls guide'),
      not_incl=['International flights', 'Visas where required', 'Travel insurance', 'Gratuities for guides and staff', 'Optional extras like Falls helicopter flights']),
]
for t in TRIPS:
    for s in t['stops']:
        for n in s['stay']:
            assert n in L, 'lodge not on a guide: ' + n

BEACH = [('zanzibar', 'Zanzibar', 'Tanzania', 'zan', '+ 3–5 nights', 'Pairs with Kenya & Tanzania',
          'Spice-island culture, Stone Town wandering and dhow sunsets. The easy, natural finish to a Migration or gorilla trip.'),
         ('seychelles', 'Seychelles', 'Indian Ocean', 'sey', '+ 4–6 nights', 'Pairs with East or Southern Africa',
          'Granite boulders, empty coves and private-island hideaways. The honeymoon finish.'),
         ('mauritius', 'Mauritius', 'Indian Ocean', 'mau', '+ 4–6 nights', 'Pairs with South Africa & Botswana',
          'Lagoon swimming, kitesurfing under Le Morne and big resort comfort. Great for families.')]

REVIEWS = [
 ('Myriam R.', 'Pre-cruise stay at The Breakers', "His recommendation of The Breakers for our pre-cruise stay was spot-on — the property was exquisite, and thanks to Ryan, we enjoyed exclusive perks including a room upgrade, daily breakfast, and a generous resort credit."),
 ('Sarah F.', 'Family cruise', "He helped to take the stress out of a large family booking, made sure we understood the options on board and he also provided excellent knowledge of excursions and more."),
 ('Kenneth H.', 'Corsica', "Love how quick and easy this was to book. Ryan secured us the last room with only a day's notice - we love him!"),
 ('Yash S.', 'Cancún', "Ryan helped us find a different weekend at half the price which also worked great for us. He was super easy to work with and even was able to get us room upgrades and confirmed all the travel to and from the hotel and Airport for us."),
 ('Jamie H.', 'Girls trip, Fort Lauderdale', "Ryan went above and beyond to make this girls trip special for us. He helped us to make a last minute change in room type - from 2 rooms to a 2 bedroom suite and was very communicative and helpful."),
 ('Chantelle D.', 'Family cruise', "Family time is very important and I am so glad that he made it all the more special with my family. I highly recommend Ryan for your next family trip- he goes out of his way to make sure we were well taken care of.")]


def r500(x):
    return int(round(x / 500.0) * 500)


def price(trip, tier, nights=None, season='peak'):
    n = nights or trip['nights']
    f = trip['regf'] * PRICE['season'][season]
    lo = n * PRICE['pn'][tier][0] * f + PRICE['fl'][tier][0]
    hi = n * PRICE['pn'][tier][1] * f + PRICE['fl'][tier][1]
    return r500(lo), r500(hi)


def money(v):
    return '${:,}'.format(v)


def rng(lo, hi):
    return money(lo) + '–' + money(hi)


FAQ = [
 ('Planning', [
  ('How does the Safari Finder work?', 'Answer six quick questions about when you want to go, the animals you care about, your style and who is coming. The finder checks them against the wildlife calendar and shows the three safaris that fit best. Send any of them to Ryan and he turns it into a real proposal.'),
  ('When is the best time to go on safari?', 'It depends on what you want to see. The dry season (roughly June to October in East and Southern Africa) is the easiest for game viewing, the Serengeti calving season runs January to March, and the greener months can mean fewer vehicles and better rates. The wildlife calendar on this page shows it month by month.'),
  ('How many nights do I need?', 'Seven to ten nights on safari is the sweet spot for two areas without rushing. Gorilla trekking or a beach finish usually adds three to five nights.'),
  ('How far ahead should I book?', 'For peak months, nine to twelve months ahead is ideal, because the best camps are small and fill early. Gorilla permits are limited each day, so they are secured as soon as dates are set.'),
  ('Can I add a beach or city to my safari?', 'Yes. Zanzibar, the Seychelles and Mauritius are favorite beach finishes, and Cape Town or Victoria Falls work well before or after. Pick add-ons in step 4 of the finder.')]),
 ('Cost & booking', [
  ('How much does a luxury safari cost?', 'More than a hotel stay, because a safari night usually bundles the lodge, meals, game drives, guiding and park fees, and bush flights connect the camps. As a rough guide, ten nights in Kenya and Tanzania in peak season runs about ' + rng(*price(TRIPS[0], 'lion')) + ' per person for The Lion, ' + rng(*price(TRIPS[0], 'rhino')) + ' for The Rhino and ' + rng(*price(TRIPS[0], 'gor')) + ' for The Gorilla, not counting international flights. Every quote is itemized, so you can see exactly what you are paying for.'),
  ('Is there a planning fee?', 'Never for new clients, however complex the trip. For returning clients, planning fees reflect the scope of the journey: how extensive it is, how complex the travel, and the on-call support Ryan provides before, during and after your trip.'),
  ('Why do you show ranges instead of prices?', 'Safari rates move with the season, the camp, the room, the number of areas and how you fly between them. A range is an honest starting point; your written quote has the exact numbers for your dates.'),
  ('What perks do I get?', 'As a Fora-affiliated advisor, Ryan can add perks at many luxury lodges and hotels, such as room upgrades when available, a property credit, and early check-in or late check-out when available. Perks vary by lodge and are listed in your proposal.'),
  ('What happens after I send my safari to Ryan?', 'Ryan checks live availability, pricing and perks, usually within one business day, then you fine-tune by call or email before you get a full proposal. There is no payment and no obligation to send.')]),
 ('Health & safety', [
  ('Is a safari safe?', 'Yes, when it is planned well. You are with experienced guides in well-run camps, and Ryan checks current travel advisories for every country on your route.'),
  ('What vaccines and health precautions do I need?', 'Some routes need a yellow fever certificate, and malaria precautions are usually advised in safari areas. Some South African reserves are malaria-free, which is great for young families. See a travel clinic six to eight weeks before you go.'),
  ('Is safari good for kids?', 'Absolutely, with the right camp. Many camps set minimum ages for game drives, and gorilla trekking is 15+. Share ages in the finder and Ryan only suggests places that welcome your whole crew.'),
  ('Is safari welcoming for LGBTQ+ travelers?', 'It can be, with the right destinations. Laws differ a lot from country to country, so Ryan talks through every route openly, prioritizes welcoming camps, and can steer you toward the most comfortable countries for your trip.')]),
 ('On safari', [
  ('What should I pack?', 'Neutral layers for chilly early drives, a warm jacket, a hat, sunscreen, binoculars and a good camera. Small bush planes need soft-sided bags with strict weight limits, often around 15 kg (33 lb) including carry-on. A packing list comes with every booking.'),
  ('What is a typical day like?', 'Most days start with coffee at dawn and an early game drive, then brunch and downtime in the heat of the day. An afternoon drive ends with a sundowner as the light goes gold, followed by dinner under the stars.'),
  ('Do I need travel insurance?', 'Yes. Choose comprehensive travel insurance with medical evacuation cover, since safari areas are remote.')]),
]

# ---------------------------------------------------------------- JS data file
DATA = dict(months=MONTHS, animals=[dict(id=a, name=n, where=w, alt=al) for a, n, w, al in ANIMALS],
            areas=[dict(id=a, name=n, note=d) for a, n, d in AREAS], addons=[dict(id=a, name=n, note=d) for a, n, d in ADDONS],
            tiers=[dict(id=a, name=n, kind=k, note=d) for a, n, k, d in TIERS], price=PRICE,
            trips=[dict(id=t['id'], slug=t['slug'], title=t['title'], short=t['short'], country=t['country'], nights=t['nights'], best=t['best'],
                        months=t['months'], regf=t['regf'], areas=t['areas'], animals=t['animals'], route=t['route'], hero=t['hero'],
                        permit=bool(t.get('permit')), family=bool(t.get('family')), addons=t['addons'], see=t['see'][:4]) for t in TRIPS])
os.makedirs(OUT, exist_ok=True)
open(os.path.join(P, 'assets', 'safari-data.js'), 'w').write('/* generated by tools/site/safari_finder.py: edit there, not here */\nwindow.SAFARI=' + json.dumps(DATA, ensure_ascii=False) + ';\n')

# ---------------------------------------------------------------- page pieces


def head(title, desc, canon, img, depth, extra_ld=None):
    up = '../' * depth
    ld = extra_ld or []
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | Traviso</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="https://travisotravel.com/{canon}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)} | Traviso Travel">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="https://travisotravel.com/preview-site/assets/img/safari/{img}">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">
<link rel="stylesheet" href="{up}assets/site.css?v=6">
<link rel="stylesheet" href="{up}assets/theme-b.css?v=11">
<link rel="stylesheet" href="{up}assets/safari-finder.css?v=3">
<link rel="icon" href="{up}assets/img/icon.png">
{''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in ld)}
</head>
<body class="sf">
{'<div class="sf-draft"><b>Preview for Ryan:</b> prices are draft estimate ranges for your sign-off. This page is hidden from Google.</div>' if DRAFT else ''}
{chrome(HEADER, depth)}
'''


def foot(depth, scripts=''):
    up = '../' * depth
    f = chrome(FOOTER, depth).replace('Destination photos via Unsplash.', 'Destination photos via Unsplash. ' + CREDITS)
    return f'''{f}
<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
<script src="{up}assets/safari-data.js?v=3"></script>
<script src="{up}assets/safari-finder.js?v=3"></script>
{scripts}
<script src="{up}assets/theme-b.js?v=6"></script>
<script src="{up}assets/leads.js?v=3" defer></script>
</body>
</html>
'''


def tips(items):
    return ('<div class="ttips sf-tips"><b>TRAVISO INSIDER TIPS</b><ul>' + ''.join(f'<li>{esc(x)}</li>' for x in items) + '</ul></div>')


def lodge_card(name, depth, note=None):
    l = L[name]
    img = l['img'] if l['img'].startswith('http') else ('../' * (depth - 1)) + l['img']
    badge = '<span class="resv">FORA RESERVE</span>' if l['reserve'] else ''
    perk = '✦ FORA RESERVE PERKS WITH TRAVISO' if l['reserve'] else '✦ TRAVISO PERKS WHEN AVAILABLE'
    n = f'<p class="sf-where">{esc(note)}</p>' if note else ''
    return (f'<div class="hotel"><div class="img" role="img" aria-label="{esc(name)}" style="background-image:url(\'{img}\')">{badge}</div>'
            f'<div class="b">{n}<h3>{esc(name)}</h3><p>{esc(l["desc"])}</p><div class="perkline">{perk}</div></div></div>')


def reviews_block():
    cards = ''.join(f'<figure class="sf-rv"><blockquote>“{esc(q)}”</blockquote><figcaption><b>{esc(n)}</b> · {esc(t)}</figcaption></figure>' for n, t, q in REVIEWS[:3])
    return f'''<section class="cream"><div class="wrap">
 <div class="sec-h"><div><p class="kick">Client reviews</p><h2>What clients say about planning with Ryan</h2></div><a class="more" href="https://www.foratravel.com/advisor/ryan-ali">Read more reviews on Fora →</a></div>
 <div class="sf-stars" aria-label="5 out of 5 stars">★★★★★</div>
 <div class="grid3">{cards}</div>
</div></section>'''


def plan_form(kind, dest, heading, sub, extra=''):
    return f'''<section id="plan" class="dark">
 <div class="wrap contact">
  <div><p class="eyebrow">Plan with Ryan</p><h2 style="font-size:40px;text-transform:uppercase">{esc(heading)}</h2>
   <p style="color:var(--muted);font-size:17px">{esc(sub)}</p>
   <p style="color:var(--muted)">Prefer to talk it through? <a href="https://calendar.app.google/tvFMJVp1KqiW3yre7">Book a complimentary call</a> or email <a href="mailto:Ryan.Ali@fora.travel">Ryan.Ali@fora.travel</a>.</p>
   {FAYE}
  </div>
  <form class="f" data-kind="{esc(kind)}" data-dest="{esc(dest)}" data-dest-label="Safari">
   <input placeholder="Name" autocomplete="name"><input placeholder="Email*" type="email" required>
   {extra}
   <textarea rows="4" placeholder="Dates, travelers, the animals you most want to see"></textarea>
   <p class="sf-privacy">Ryan uses your details only to plan your trip. See the <a href="{'../' * (2 if kind == 'safari itinerary request' else 1)}privacy/">privacy policy</a>.</p>
   <button class="btn gold" type="submit" style="cursor:pointer">Send to Ryan</button>
  </form>
 </div>
</section>'''


def month_strip(code):
    cls = {'p': 'pk', 'g': 'gd', 'o': 'of'}
    lab = {'p': 'Peak', 'g': 'Good', 'o': 'Off season'}
    return '<div class="sf-months" role="list">' + ''.join(f'<span role="listitem" class="{cls[c]}" title="{m}: {lab[c]}"><b>{m}</b><i>{lab[c]}</i></span>' for m, c in zip(MONTHS, code)) + '</div>'


def legend():
    return '<p class="sf-legend"><span class="pk"></span>Peak <span class="gd"></span>Good <span class="of"></span>Off season / wet</p>'


def tier_prices(trip, depth):
    up = '../' * depth
    cols = ''
    for tid, name, kind, note in TIERS:
        rows = ''.join(f'<span data-season="{s}"{" hidden" if s != "peak" else ""}>{rng(*price(trip, tid, season=s))}</span>' for s in PRICE['season'])
        cols += (f'<div class="sf-tier"><img src="{up}assets/img/safari/tier-{tid}.webp" alt="" width="72" height="72">'
                 f'<div><b>{name}</b><small>{kind}</small><div class="sf-amt">{rows}</div><small>{esc(note)}</small></div></div>')
    return f'''<div class="sf-pricebox" data-pricebox>
 <div class="sf-seg" role="group" aria-label="Season"><button type="button" class="on" data-s="peak">Peak</button><button type="button" data-s="shoulder">Shoulder</button><button type="button" data-s="green">Green season</button></div>
 <div class="sf-tiers">{cols}</div>
 <p class="sf-fine">Estimated per person, two sharing, for {trip['nights']} nights including bush flights and transfers. Not including international flights{(', and ' + trip.get('permit_note', 'gorilla permits are extra (US$1,500 per person per trek in Rwanda in 2026)')) if trip.get('permit') else ''}. Ranges, not quotes.</p>
</div>'''


SEO_TITLE = {'mig': 'Great Migration Safari: 10-Night Kenya & Tanzania Itinerary', 'gor': 'Gorilla Trekking & Serengeti Safari: 10-Night Itinerary',
             'cape': 'Big Five Safari & Cape Town: 9-Night South Africa Itinerary', 'bots': 'Okavango Delta & Victoria Falls: 10-Night Botswana Safari',
             'nam': 'Namibia Safari: Sossusvlei, Damaraland & Etosha Itinerary', 'ken': 'Kenya Safari Itinerary: Amboseli, Laikipia & Masai Mara',
             'calv': 'Serengeti Calving Season Safari: 9-Night Tanzania Itinerary', 'uga': 'Uganda Gorilla & Chimp Trekking Safari Itinerary',
             'zam': 'Zambia Walking Safari: South Luangwa & Lower Zambezi', 'fam': 'Malaria-Free Family Safari: South Africa & Cape Town',
             'ke7': '7-Night Kenya Safari: Masai Mara & Amboseli Itinerary', 'rw7': '7-Night Rwanda Gorilla Safari: Volcanoes & Akagera',
             'za7': '7-Night South Africa Safari: Cape Town & Sabi Sands', 'bw7': '7-Night Botswana Safari: Okavango Delta & Victoria Falls'}


def seo_desc(t):
    lo = price(t, 'lion')[0]
    d = f"{t['lede']} Day-by-day route, best months, lodges and prices from about {money(lo)} per person."
    return d if len(d) <= 165 else f"{t['lede']} Day-by-day route, lodges and prices from {money(lo)} pp."


# ---------------------------------------------------------------- itinerary pages
def itinerary(t):
    d = 2
    up = '../' * d
    img = up + 'assets/img/safari/'
    glance = ''.join(f'<div><b>{esc(a)}</b><span>{esc(b)}</span></div>' for a, b in t['glance'])
    stops = ''
    for i, s in enumerate(t['stops'], 1):
        ph = f'<div class="sf-sph" style="background-image:url(\'{img}{s["photo"]}.webp\')"></div>' if s['photo'] else ''
        stay = ''
        if s['stay']:
            stay = '<p class="sf-stay"><b>Where to stay:</b> ' + ' · '.join(f'<a href="{up}{L[n]["guide"]}/">{esc(n)}</a>' for n in s['stay']) + '</p>'
        else:
            stay = '<p class="sf-stay"><b>Where to stay:</b> matched to your style when Ryan builds your proposal.</p>'
        stops += f'''<li class="sf-stop{' has-ph' if s['photo'] else ''}">
  <div class="sf-num">{i}</div>
  <div class="sf-sb">{ph}
   <p class="sf-when">{esc(s['where'])} · {esc(s['nights'])}</p>
   <h3>{esc(s['title'])}</h3>
   <p>{esc(s['text'])}</p>
   <p class="sf-get"><b>Getting there:</b> {esc(s['getting'])}</p>
   <ul class="sf-hl">{''.join(f'<li>{esc(h)}</li>' for h in s['highlights'])}</ul>
   <div class="sf-chips">{''.join(f'<span>{esc(c)}</span>' for c in s['included'])}</div>
   {stay}
  </div>
 </li>'''
    w, ttl, txt = t['last']
    stops += f'<li class="sf-stop last"><div class="sf-num">✦</div><div class="sf-sb"><p class="sf-when">{esc(w)}</p><h3>{esc(ttl)}</h3><p>{esc(txt)}</p></div></li>'
    pts = json.dumps([[s['ll'][0], s['ll'][1], s['title'].split(',')[0]] for s in t['stops']])
    names = []
    for s in t['stops']:
        for n in s['stay']:
            names.append((n, s['title']))
    lodges = ''.join(lodge_card(n, d, where) for n, where in names)
    day = ''.join(f'<li><b>{a}</b><span><strong>{esc(b)}</strong> {esc(c)}</span></li>' for a, b, c in DAY)
    gtk = GTK + ([t['gtk_extra']] if t.get('gtk_extra') else [])
    gtk_h = ''.join(f'<div><h4>{esc(a)}</h4><p>{esc(b)}</p></div>' for a, b in gtk)
    addons = {a: (n, c, im, nights, pair, txt) for a, n, c, im, nights, pair, txt in BEACH}
    alt_cards = ''
    for a in t['addons']:
        if a in addons:
            n, c, im, nights, pair, txt = addons[a]
            alt_cards += f'<a class="sf-add" href="{up}{a}/"><span class="ph" style="background-image:url(\'{img}{im}.webp\')"></span><span><small>{nights}</small><b>Finish in {n}</b><span>{esc(txt)}</span></span></a>'
        elif a == 'capetown':
            alt_cards += f'<a class="sf-add" href="{up}cape-town-winelands/"><span class="ph" style="background-image:url(\'{img}sea.webp\')"></span><span><small>+ 3 nights</small><b>Add Cape Town</b><span>Table Mountain, the penguins and the Winelands before you fly home.</span></span></a>'
        elif a == 'falls':
            alt_cards += f'<a class="sf-add" href="{up}botswana-victoria-falls/"><span class="ph" style="background-image:url(\'{img}ele.webp\')"></span><span><small>+ 2 nights</small><b>Add Victoria Falls</b><span>The Falls at full roar and a sunset cruise on the Zambezi.</span></span></a>'
    others = ''.join(f'<a class="sf-mini" href="../{o["slug"]}/"><span class="ph" style="background-image:url(\'{img}{o["hero"]}.webp\')"></span><span><small>{esc(o["country"])} · {o["nights"]} nights</small><b>{esc(o["short"])}</b></span></a>' for o in TRIPS if o is not t)
    ld = [{"@context": "https://schema.org", "@type": "TouristTrip", "name": t['title'], "description": t['lede'],
           "provider": {"@type": "TravelAgency", "name": "Traviso Travel", "url": "https://travisotravel.com/"},
           "itinerary": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i, "name": s['title']} for i, s in enumerate(t['stops'], 1)]}}]
    ld[0]['offers'] = {"@type": "AggregateOffer", "priceCurrency": "USD", "lowPrice": price(t, 'lion')[0], "highPrice": price(t, 'gor')[1]}
    ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://travisotravel.com/"},
        {"@type": "ListItem", "position": 2, "name": "Safari Finder", "item": "https://travisotravel.com/safari-finder/"},
        {"@type": "ListItem", "position": 3, "name": t['short'], "item": f"https://travisotravel.com/safari-finder/{t['slug']}/"}]})
    page = head(SEO_TITLE.get(t['id'], t['title']), seo_desc(t), f'safari-finder/{t["slug"]}/', t['hero'] + '-wide.webp', d, ld)
    page += f'''
<section class="hero sf-hero" style="padding:0;background-image:url('{img}{t['hero']}-wide.webp')" role="img" aria-label="{esc(t['alt'])}">
 <div class="in">
  <div class="crumbs"><a href="{up}home/">Home</a> › <a href="../">Safari Finder</a> › {esc(t['short'])}</div>
  <p class="eyebrow">Signature safari · {t['nights']} nights · {esc(t['best'])}</p>
  <h1>{esc(t['title'])}</h1>
  <p class="lede">{esc(t['lede'])}</p>
  <div class="btns"><a class="btn solid" href="#plan">Send this safari to Ryan</a><a class="btn" href="#days">Day by day</a></div>
 </div>
</section>

<section class="sf-glance-wrap"><div class="wrap"><div class="sf-glance">{glance}</div></div></section>

<section><div class="wrap two">
 <div class="prose">
  <p class="kick">{esc(t['why'][0])}</p>
  <h2>The right time to go</h2>
  <p>{esc(t['why'][1])}</p>
  {month_strip(t['months'])}{legend()}
  {tips([t['book'], 'Fly between camps on small planes: it saves long drives and gives you more time on game drives.', 'Add a beach or city finish at the end, never the start, so you land on safari fresh.'])}
 </div>
 <aside class="aside">
  <h3>What you could see</h3>
  <div class="sf-chips big">{''.join(f'<span>{esc(x)}</span>' for x in t['see'])}</div>
  <h3 style="margin-top:22px">The route</h3>
  <p style="margin:0 0 10px">{esc(t['route'])}</p>
  <div class="rmap sf-map" data-pts='{pts}'></div>
  <div class="btns" style="margin-top:18px"><a class="btn dark" href="#plan">Send to Ryan</a></div>
 </aside>
</div></section>

<section class="cream" id="days"><div class="wrap">
 <div class="sec-h"><div><p class="kick">Day by day</p><h2>Your {t['nights']}-night route</h2><p>A starting point, not a package. Ryan tailors dates, pace, lodges and add-ons to you.</p></div></div>
 <ol class="sf-route">{stops}</ol>
</div></section>

<section><div class="wrap">
 <div class="sec-h"><div><p class="kick">Price guide</p><h2>What this safari could cost</h2><p>Three ways to do it, from The Lion to The Gorilla. Switch seasons to see how the range moves.</p></div></div>
 {tier_prices(t, d)}
</div></section>

{'<section class="cream"><div class="wrap"><div class="sec-h"><div><p class="kick">Where to stay</p><h2>Lodges on this route</h2><p>Lodges from Ryan’s ' + esc(t['guide'][1]) + ', with Fora Reserve perks where you see the badge. Other stops are matched to your style in your proposal.</p></div></div><div class="grid3">' + lodges + '</div></div></section>' if lodges else ''}

<section{' class="cream"' if not lodges else ''}><div class="wrap sf-day">
 <div><p class="kick">On safari</p><h2>A typical day</h2><p>Safari days follow the animals: early starts, a slow middle and golden-hour drives.</p></div>
 <ol>{day}</ol>
</div></section>

<section class="{'cream' if lodges else ''}"><div class="wrap">
 <div class="sf-inc">
  <div><h3>Usually included</h3><ul class="yes">{''.join(f'<li>{esc(x)}</li>' for x in INCL)}</ul></div>
  <div><h3>Not included</h3><ul class="no">{''.join(f'<li>{esc(x)}</li>' for x in t['not_incl'])}</ul></div>
 </div>
</div></section>

<section><div class="wrap">
 <div class="sec-h"><div><p class="kick">Good to know</p><h2>Before you go</h2></div></div>
 <div class="sf-gtk">{gtk_h}</div>
</div></section>

<section class="cream"><div class="wrap">
 <div class="sec-h"><div><p class="kick">Make it yours</p><h2>Add-ons that fit this route</h2></div><a class="more" href="{up}{t['guide'][0]}/">Read the {esc(t['guide'][1])} →</a></div>
 <div class="sf-adds">{alt_cards}</div>
 <h3 style="margin:48px 0 16px">Other signature safaris</h3>
 <div class="sf-minis">{others}<a class="sf-mini find" href="../#finder"><span><small>Not quite right?</small><b>Find your match →</b></span></a></div>
</div></section>

{reviews_block()}

{plan_form('safari itinerary request', t['title'], 'Make this safari yours', 'Send this route to Ryan with your dates and who is coming. He checks live availability, pricing and perks, usually within one business day. No payment, no obligation.')}
<section class="sf-finepr"><div class="wrap"><p>{esc(FINE)}</p></div></section>
'''
    page += foot(d)
    os.makedirs(os.path.join(OUT, t['slug']), exist_ok=True)
    open(os.path.join(OUT, t['slug'], 'index.html'), 'w').write(page)


for t in TRIPS:
    itinerary(t)

# ---------------------------------------------------------------- finder page
d = 1
img = '../assets/img/safari/'
cal_rows = ''.join(f'<tr><th scope="row"><b>{esc(a)}</b><small>{esc(b)}</small></th>' + ''.join(f'<td class="{ {"p": "pk", "g": "gd", "o": "of"}[c]}"><span class="sr">{ {"p": "Peak", "g": "Good", "o": "Off"}[c]}</span></td>' for c in code) + '</tr>' for a, b, code in CAL)
cal = f'<div class="sf-calwrap"><table class="sf-cal"><thead><tr><th scope="col">What &amp; where</th>' + ''.join(f'<th scope="col">{m}</th>' for m in MONTHS) + f'</tr></thead><tbody>{cal_rows}</tbody></table></div>'
sig = ''
for t in TRIPS:
    lo, hi = price(t, 'rhino')
    stays = [n for s in t['stops'] for n in s['stay']]
    sub = ' · '.join(stays[:3]) if stays else t['lede']
    sig += f'''<a class="sf-sig" href="{t['slug']}/"><span class="ph" style="background-image:url('{img}{t['hero']}.webp')"><span class="tag">{t['nights']} nights</span><span class="tag r">{esc(t['best'])}</span></span>
 <span class="b"><small>{esc(t['country'])}</small><b>{esc(t['short'])}</b><span class="rt">{esc(t['route'])}</span><span class="st">{esc(sub)}</span>
 <span class="pr">From the Rhino tier: <strong>est. {rng(lo, hi)}</strong> pp</span><span class="more">View day by day →</span></span></a>'''
beach = ''.join(f'''<div class="sf-beach"><span class="ph" style="background-image:url('{img}{im}.webp')"></span><div class="b"><small>{nights} · {c}</small><h3>{n}</h3><p class="pair">{pair}</p><p>{esc(txt)}</p><a class="more" href="../{a}/">See the {n} guide →</a></div></div>''' for a, n, c, im, nights, pair, txt in BEACH)
faq = ''
faq_ld = []
for grp, qs in FAQ:
    faq += f'<h3 class="sf-fgrp">{esc(grp)}</h3>' + ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in qs)
    faq_ld += [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qs]
comp = [('Lodges & meals', 'Most safari camps are full board, so your nightly rate covers meals and often drinks.'),
        ('Game drives & guiding', 'Twice-daily drives, walks, boat or mokoro trips with expert guides and trackers.'),
        ('Park & conservation fees', 'Charged per person per day; some lodges include them, others add them on top.'),
        ('Bush flights & transfers', 'Small planes link the camps; charters cost more but save hours on the road.'),
        ('Permits & extras', 'Gorilla permits in Rwanda are US$1,500 per person per trek; balloons and helicopter flights are optional.'),
        ('International flights', 'Quoted separately, because they depend on your home airport, dates and cabin.')]
comp_h = ''.join(f'<div><b>{i}</b><h4>{esc(a)}</h4><p>{esc(b)}</p></div>' for i, (a, b) in enumerate(comp, 1))
tier_cards = ''.join(f'<div class="sf-tcard" data-tier="{tid}"><img src="{img}tier-{tid}.webp" alt="" width="96" height="96"><b>{name}</b><small>{kind}</small><p>{esc(note)}</p></div>' for tid, name, kind, note in TIERS)

ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": NAME, "applicationCategory": "TravelApplication",
       "description": 'Pick the month, the animals and your style, and get sample safari itineraries from Traviso Travel.',
       "provider": {"@type": "TravelAgency", "name": "Traviso Travel", "url": "https://travisotravel.com/"}},
      {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq_ld}]
page = head('Safari Finder: Match Your African Safari by Animal & Month', 'Pick your month, the animals you want to see and your style. The Wild Match Safari Finder matches you with sample safari itineraries, lodges and price ranges.', 'safari-finder/', 'cats-wide.webp', d, ld)
page += f'''
<section class="hero sf-hero" style="padding:0;background-image:url('{img}cats-wide.webp')" role="img" aria-label="Leopard resting on an acacia branch">
 <div class="in">
  <div class="crumbs"><a href="../home/">Home</a> › <a href="../trip-styles/">Trip styles</a> › Safari Finder</div>
  <p class="eyebrow">Wild Match · Safari Finder</p>
  <h1>Pick your animals.<br> I’ll find your safari.</h1>
  <p class="lede">Six quick questions. You get sample safaris built around the animals you care about most, with lodges, the best months and an honest price range.</p>
  <div class="btns"><a class="btn solid" href="#finder">Find my Wild Match</a><a class="btn" href="#signature">Browse signature safaris</a></div>
 </div>
</section>

<section id="finder" class="sf-finder-sec"><div class="wrap">
 <div class="sf-finder" data-finder>
  <aside class="sf-side">
   <p class="kick">Your safari</p>
   <p class="sf-stepno" data-stepno>Step 1 of 6</p>
   <ol class="sf-steps" data-steps></ol>
   <div class="sf-live"><small>Live match</small><b data-live>5 safaris</b><span data-live-note>could fit so far.</span></div>
  </aside>
  <div class="sf-chat" aria-live="polite">
   <div data-panel></div>
   <div class="sf-nav"><button type="button" class="btn o" data-back>← Back</button><button type="button" class="btn" data-next>Next →</button></div>
  </div>
 </div>
 <div class="sf-results" data-results hidden></div>
</div></section>

<section class="cream" id="calendar"><div class="wrap">
 <div class="sec-h"><div><p class="kick">When to go</p><h2>The wildlife calendar</h2><p>The best months for each experience. The finder uses this calendar for every match.</p></div></div>
 {cal}{legend()}
</div></section>

<section id="signature"><div class="wrap">
 <div class="sec-h"><div><p class="kick">Already know the vibe?</p><h2>Start with a signature safari</h2><p>Fourteen routes Ryan builds most often, from 7 to 10 nights. Open one to see it day by day, then send it to Ryan to tailor.</p></div></div>
 <div class="sf-sigs">{sig}</div>
</div></section>

<section class="cream" id="pricing"><div class="wrap">
 <div class="sec-h"><div><p class="kick">Price guide</p><h2>What a safari costs</h2><p>Pick a season and see estimated ranges by trip length and style. The rarer the sighting, the rarer the stay.</p></div></div>
 <div class="sf-tcards">{tier_cards}</div>
 <div class="sf-pricing" data-pricing></div>
 <h3 style="margin:56px 0 8px">A safari is more than the lodge</h3>
 <p style="color:var(--muted);margin:0 0 22px;max-width:760px">That is why a safari night costs more than a hotel night. Here is what a range usually covers.</p>
 <div class="sf-comp">{comp_h}</div>
 <p class="sf-fine">Ranges are estimates per person, two sharing, in US dollars, including bush flights and transfers but not international flights. Kenya &amp; Tanzania shown; Botswana runs higher and Namibia and South Africa lower. Your written quote has exact prices for your dates.</p>
</div></section>

<section id="beach"><div class="wrap">
 <div class="sec-h"><div><p class="kick">Bush to beach</p><h2>Finish with your toes in the sand</h2><p>After early game drives, a few slow days on the Indian Ocean. Add one to any safari; Ryan handles the flights between.</p></div></div>
 <div class="grid3">{beach}</div>
</div></section>

{reviews_block()}

<section id="faq"><div class="wrap sf-faq">
 <div><p class="kick">Good questions</p><h2>Safari FAQs</h2><p style="color:var(--muted)">The things everyone asks before their first safari. Don’t see yours? <a href="https://calendar.app.google/tvFMJVp1KqiW3yre7">Book a call</a> and ask Ryan directly.</p></div>
 <div>{faq}</div>
</div></section>

{plan_form('safari request', 'African safari', 'Ready to plan your safari?', 'Tell Ryan when you would like to go, who is coming and the animals at the top of your list. He replies personally, usually within one business day.')}
<section class="sf-finepr"><div class="wrap"><p>{esc(FINE)}</p></div></section>

<template id="sf-send">
 <form class="sf-send" novalidate>
  <h3>Send my matches to Ryan</h3>
  <p>Ryan checks live availability, pricing and perks, usually within one business day. No payment, no obligation.</p>
  <div class="row"><label>Name<input name="name" autocomplete="name" required></label><label>Email<input name="email" type="email" autocomplete="email" required></label></div>
  <div class="row"><label>Phone (optional)<input name="phone" type="tel" autocomplete="tel"></label><label>Anything else?<input name="notes" placeholder="Celebrating something? Dream lodge?"></label></div>
  <label class="chk"><input type="checkbox" name="opt"> Also send me the Traviso Insider List: hotel perks and travel offers. Unsubscribe anytime.</label>
  <p class="sf-privacy">Ryan uses your details only to plan your trip. See the <a href="../privacy/">privacy policy</a>.</p>
  <button class="btn" type="submit">Send to Ryan</button>
 </form>
</template>
'''
page += foot(d, '<script>SafariFinder.init();</script>')
open(os.path.join(OUT, 'index.html'), 'w').write(page)
print('wrote', OUT, 'and', len(TRIPS), 'itineraries')
