"""Traviso Insider Tips for each destination guide (replaces the "Ryan's Notes" placeholder).

Written as expert advice, not first-hand claims. When Ryan shares his own first-hand notes for a
destination, add them under FIRST_HAND[slug] and they show as "Ryan's Notes" above the tips.
Run: python3 tools/site/insider_tips.py && python3 tools/site/build_launch.py
"""
import glob, html, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

TIPS = {
 'alaska': ["Book a waterfront cabin at Tutka Bay Lodge, reached by water taxi from Homer, for bear and glacier days by boat.",
            "Take a Kenai Fjords day cruise from Seward in June or July, the best window for humpbacks and orcas.",
            "Ride the Alaska Railroad in GoldStar dome class between Anchorage, Seward and Denali for the views and the outdoor deck."],
 'amalfi-coast': ["At Le Sirenuse, ask for a sea-view room with a terrace facing Positano's majolica church dome.",
            "Book a private boat day to Capri and leave early: you reach the grottoes and coves before the day-trip ferries.",
            "Walk the Path of the Gods from Bomerano to Nocelle in the morning cool, never at midday in July or August."],
 'antarctica': ["Build in two nights in Buenos Aires before your Ushuaia flight: weather and flight delays are common.",
            "Reserve kayaking and camping slots as soon as you book the voyage; they're limited and fill first.",
            "Not a fan of rough seas? Choose a fly-the-Drake itinerary to King George Island instead of crossing by ship."],
 'australia': ["At Park Hyatt Sydney, an Opera View room looks straight across Circular Quay to the Opera House.",
            "Do the Bondi to Coogee coastal walk early, before the heat and the crowds.",
            "In the Whitsundays, fly by seaplane over Heart Reef and time Whitehaven Beach for low tide at Hill Inlet, when the sand swirls show best."],
 'azores': ["Stay in Furnas and soak in Terra Nostra Park's warm, iron-rich thermal pool late in the day, after the day-trippers leave.",
            "Order cozido das Furnas, the stew slow-cooked in the volcanic ground, for lunch in the valley.",
            "Hike the Sete Cidades crater rim early: clouds often roll in by midday. Whale watching runs about April to October."],
 'bali': ["At Four Seasons Sayan, book a villa above the Ayung River valley; it's the quiet side of Ubud.",
            "Visit Tirta Empul and the Tegallalang rice terraces right at opening, before the tour buses.",
            "End a day at Uluwatu Temple for sunset and the Kecak fire dance on the cliff edge."],
 'cape-town-winelands': ["Ride the Table Mountain cableway on a clear, calm morning: it shuts in high wind, so keep the day flexible.",
            "At Babylonstoren, book the garden tour and a table at Babel well ahead.",
            "Drive Chapman's Peak to Cape Point and stop at Boulders Beach for the African penguins."],
 'caribbean': ["At Eden Rock, the rooms on the rock itself sit right above St-Jean Bay.",
            "Rent a Mini Moke in St Barths to reach Gouverneur and Saline, the island's two wild beaches.",
            "The season runs December to April; Christmas and New Year weeks book up a year out."],
 'cartagena': ["Stay inside the walled city, at Casa San Agustín, so you can walk to dinner, galleries and the walls.",
            "Watch sunset from the city walls; Café del Mar on the old bastion is the classic spot.",
            "Leave early for a private boat day to the Rosario Islands: calmer water and the beach clubs before the crowds."],
 'costa-rica': ["In Arenal, book a Nayara Springs villa with its own hot-spring plunge pool.",
            "Go out with a naturalist guide at dawn, when birds, sloths and monkeys are most active.",
            "The Pacific dry season runs December to April; the green season brings fewer people and lush scenery."],
 'croatia': ["Walk Dubrovnik's city walls at opening or in the late afternoon, and check cruise-ship days before you plan the Old Town.",
            "Villa Dubrovnik's sea-view rooms look back across the water to the Old Town walls.",
            "Charter a private boat to the Elaphiti Islands, or island-hop to Hvar and Brač, for swim stops away from the crowds."],
 'egypt-nile': ["Be at the Giza pyramids at opening, then visit the Grand Egyptian Museum in the afternoon.",
            "Take sunset drinks on the Old Cataract terrace in Aswan, looking over the Nile to Elephantine Island.",
            "In Luxor, take a dawn hot-air balloon over the West Bank, then visit the Valley of the Kings before the heat."],
 'french-polynesia': ["At Four Seasons Bora Bora, ask for an overwater bungalow facing Mount Otemanu.",
            "On Tetiaroa, borrow a bike at The Brando to explore the motu and the bird sanctuary.",
            "May to October is the drier, less humid season; snorkel with rays and blacktip reef sharks in the lagoon."],
 'french-riviera': ["Reserve a cabana at Hôtel du Cap-Eden-Roc's Club Dauphin for a classic Riviera day by the sea.",
            "Walk the coastal path around Cap-Ferrat, then visit the gardens of Villa Ephrussi de Rothschild.",
            "In Saint-Tropez, book lunch at Club 55 on Pampelonne beach well ahead in summer."],
 'greek-islands': ["In Santorini, book a caldera-view suite with a private plunge pool, such as Canaves Oia, and watch sunset from your own terrace.",
            "Skip the crowds at Oia castle and see the sunset from a catamaran instead.",
            "From Mykonos, take the morning boat to Delos; in July and August the meltemi winds can cancel afternoon sailings."],
 'hawaii': ["At Halekulani, an ocean-front room looks along Waikīkī to Diamond Head; stay for sunset hula at House Without a Key.",
            "On Maui, Haleakalā sunrise needs a park reservation, which opens about 60 days ahead.",
            "On the Big Island, do the night manta-ray snorkel off Kona."],
 'iceland': ["Come September to March for the northern lights and stay out of town to see them; book an ice-cave tour November to March.",
            "The Retreat at Blue Lagoon includes its own private lagoon, quieter than the main one.",
            "Drive the South Coast to the Jökulsárlón glacier lagoon and Diamond Beach, with an overnight on the way."],
 'ireland': ["At Ashford Castle, try a lesson at Ireland's School of Falconry on the estate.",
            "See the Cliffs of Moher early in the morning, or from the water on a boat trip.",
            "In Dublin, book afternoon tea at The Merrion; the pastries are inspired by its art collection."],
 'istanbul-turkiye': ["Book a Bosphorus-view room at Four Seasons at the Bosphorus, and a private yacht for sunset on the strait.",
            "See Hagia Sophia and the Blue Mosque early, and avoid Friday midday prayers.",
            "In Cappadocia, stay in a cave suite at Museum Hotel and take the dawn balloon flight over the valleys."],
 'japan': ["At Aman Tokyo, clear winter mornings can bring views of Mount Fuji.",
            "In Kyoto, walk Fushimi Inari's gates at dawn and Arashiyama's bamboo grove early, before the crowds.",
            "For cherry blossom (late March to early April), book hotels and ryokan six months or more ahead."],
 'kenya-tanzania': ["For Great Migration river crossings, aim for the Masai Mara from about July to October.",
            "Descend into Ngorongoro Crater at first light, when the animals are active and before the vehicles arrive.",
            "Book a private vehicle and guide, and add a dawn balloon flight over the Serengeti."],
 'london': ["Book afternoon tea at Claridge's ahead, and ask for a table in the Foyer.",
            "Reserve free Sky Garden tickets for sunset views over the City.",
            "Go to the Columbia Road flower market on a Sunday morning and Borough Market on a weekday."],
 'madeira': ["At Reid's Palace, book a sea-view room and afternoon tea on the terrace above the bay.",
            "Hike from Pico do Arieiro to Pico Ruivo at sunrise, above the clouds; a guide makes the return easy.",
            "Walk a levada trail such as 25 Fontes, then end the day with a Madeira wine tasting at Blandy's Wine Lodge in Funchal."],
 'maldives': ["Seaplane transfers fly in daylight only, so land in Malé before mid-afternoon.",
            "At Four Seasons Landaa Giraavaru, ask about Hanifaru Bay, where manta rays gather from about June to November.",
            "Choose a water villa facing sunset, and look for resorts with a house reef you can snorkel straight from your deck."],
 'mallorca-andalusia': ["From Belmond La Residencia in Deià, drive the Serra de Tramuntana road down to Sa Calobra.",
            "Book Alhambra tickets, including the Nasrid Palaces, months ahead; they sell out.",
            "In Seville, visit the Real Alcázar at opening with timed tickets."],
 'mexico': ["At Las Ventanas al Paraíso, book a suite with a private plunge pool; December to April is whale season off Los Cabos.",
            "Near Mayakoba, swim in the cenotes early, before the tour groups.",
            "In San Miguel de Allende, have dinner on a rooftop at sunset with the Parroquia lit up."],
 'morocco': ["At La Mamounia, have tea in the gardens even if you stay elsewhere.",
            "Visit Jardin Majorelle at opening, when it's quiet.",
            "Add a night or two in the Atlas Mountains at Kasbah Tamadot, or a luxury desert camp, for contrast with Marrakech."],
 'new-zealand': ["At Rosewood Matakauri, the lodge looks straight across Lake Wakatipu to the Remarkables.",
            "See Milford Sound by scenic flight from Queenstown, landing for a cruise, instead of the long drive.",
            "At Cape Kidnappers, the gannet colony is in season roughly October to April."],
 'paris': ["At Le Bristol, ask for a room overlooking the courtyard garden; it's the quiet side of the hotel.",
            "Visit Sainte-Chapelle on a sunny morning, when the stained glass is at its brightest.",
            "Book timed tickets for the Louvre and Versailles and go first thing; take a Seine cruise after dark."],
 'patagonia-peru': ["Stay a night at Belmond Sanctuary Lodge, at the gate of Machu Picchu, for the earliest and latest visits.",
            "Start in the Sacred Valley, lower than Cusco, to ease into the altitude.",
            "In Torres del Paine, Awasi gives you a private guide and vehicle; start the Base of the Towers hike early."],
 'portugal': ["In Sintra, reach Pena Palace at opening, then walk down through the park.",
            "In Porto, have sunset drinks on The Yeatman's terrace, looking over the river to the city.",
            "Visit the Douro Valley in September for the grape harvest, with a port tasting at a family quinta."],
 'scotland': ["At Gleneagles, try the falconry and gundog schools as well as the golf.",
            "Climb Arthur's Seat in Edinburgh at sunrise; book well ahead for the August festivals.",
            "In the Highlands, plan a whisky distillery visit with a private driver, so everyone can taste."],
 'switzerland': ["Book seats on the Glacier Express between Zermatt and St. Moritz well in advance; reservations are required.",
            "Ride up to Gornergrat early for the Matterhorn at sunrise.",
            "At Bürgenstock, the spa and its infinity pool look out over Lake Lucerne."],
 'thailand': ["At Mandarin Oriental Bangkok, book a river-view room and take afternoon tea in the Authors' Lounge.",
            "Visit the Grand Palace right at opening, dressed to cover shoulders and knees.",
            "From Phuket, explore Phang Nga Bay by private longtail boat early in the morning."],
 'tuscany': ["In Florence, book timed tickets for the Uffizi and the Accademia, then watch sunset from Piazzale Michelangelo.",
            "At Rosewood Castiglion del Bosco, do a Brunello tasting at the estate's own winery.",
            "Drive the Val d'Orcia slowly; in autumn, add a truffle hunt."],
 'venice-dolomites': ["Arrive in Venice by private water taxi from the airport; it's the best first view of the city.",
            "Have dinner on The Gritti Palace's terrace on the Grand Canal, and see St. Mark's Basilica at opening.",
            "From Aman Rosa Alpina in Alta Badia, hike to Seceda in summer, or ski the Sella Ronda in winter."],
}

FIRST_HAND = {}  # slug -> list of Ryan's own first-hand notes (only from Ryan)

BOX = ('<div class="ttips" style="border:1.5px solid #E8D5A8;border-radius:12px;padding:16px 18px;margin:20px 0;background:#F9F3E3">'
       '{first}<b style="font-size:12px;letter-spacing:.12em;color:var(--gold-d)">TRAVISO INSIDER TIPS</b>'
       '<ul style="margin:8px 0 0;padding-left:18px;font-size:15px;line-height:1.55">{items}</ul></div>')


def box(slug):
    first = ''
    if FIRST_HAND.get(slug):
        first = ('<b style="font-size:12px;letter-spacing:.12em;color:var(--gold-d)">RYAN\'S NOTES</b>'
                 '<ul style="margin:8px 0 14px;padding-left:18px;font-size:15px;line-height:1.55">'
                 + ''.join(f'<li>{html.escape(t)}</li>' for t in FIRST_HAND[slug]) + '</ul>')
    return BOX.format(first=first, items=''.join(f'<li>{html.escape(t)}</li>' for t in TIPS[slug]))


def main():
    pat = re.compile(r'<div style="border:1\.5px dashed var\(--gold\)[^>]*><b[^>]*>RYAN\'S NOTES</b><p[^>]*>.*?</p></div>'
                     r'|<div class="ttips".*?</ul></div>', re.S)
    n = 0
    for slug in TIPS:
        f = os.path.join(ROOT, 'preview-site', slug, 'index.html')
        s = open(f).read()
        new, k = pat.subn(lambda m: box(slug), s, count=1)
        if k:
            open(f, 'w').write(new); n += 1
        else:
            print('no box in', slug)
    print(n, 'guides updated')


if __name__ == '__main__':
    main()
