"""Written content for the cruise region and month pages (build_cruise_regions.py).
General seasonal guidance only: no first-hand claims. Ryan's own notes can go in NOTES[region]."""

REGIONS = {
    'alaska': {
        'name': 'Alaska', 'hero': 'alaska', 'months': [5, 6, 7, 8, 9],
        'guides': ['alaska'],
        'intro': ('Alaska is one of the few places where the ship is the best way in: glaciers you can only reach by water, '
                  'humpbacks in the Inside Passage and towns like Juneau, Skagway and Ketchikan that sit between the mountains and the sea. '
                  'The season runs from May to September, on everything from big family ships out of Seattle to small luxury and expedition ships '
                  'that slip into narrower fjords.'),
        'intro2': ('Round trips from Seattle or Vancouver are the easiest to plan. One-way Gulf of Alaska sailings between Vancouver and '
                   'Seward or Whittier (for Anchorage) see more glaciers and pair perfectly with a land tour to Denali.'),
        'tips': [('Round trip or one way?', 'Round trips from Seattle or Vancouver are simplest. One-way sailings to Seward or Whittier add more glaciers and let you continue to Denali.'),
                 ('Get a balcony', 'Scenic cruising days in Glacier Bay or Tracy Arm are when a private balcony pays for itself.'),
                 ('Add Denali', 'Two or three nights at Denali or a wilderness lodge shows a side of Alaska the ports can\'t.')],
    },
    'caribbean': {
        'name': 'Caribbean', 'hero': 'caribbean', 'months': [1, 2, 3, 4, 11, 12],
        'guides': ['caribbean', 'bahamas', 'st-lucia', 'british-virgin-islands', 'antigua', 'cayman-islands', 'turks-caicos', 'barbados', 'curacao', 'puerto-rico'],
        'intro': ('The Caribbean is the easiest warm-weather cruise there is: short flights to Florida, Puerto Rico or Texas, then '
                  'beaches, snorkeling and island hopping without packing and unpacking. Sailings run year round; the dry season, '
                  'December to April, is the most popular.'),
        'intro2': ('Eastern itineraries visit St. Thomas, St. Maarten and the Virgin Islands; Western ones visit Cozumel, Roatán and Grand Cayman; '
                   'Southern ones, often from San Juan or Barbados, reach Aruba, Curaçao and the smaller islands that big ships skip.'),
        'tips': [('East, West or South?', 'Eastern for beaches and the Virgin Islands, Western for Mexico, reefs and ruins, Southern for the quieter islands.'),
                 ('Fly in a day early', 'Most sailings leave from Florida. Arriving the day before protects your cruise from a delayed flight.'),
                 ('Think smaller', 'Small luxury ships and yachts reach St. Barts, Jost Van Dyke and the Grenadines, where big ships can\'t.')],
    },
    'mediterranean': {
        'name': 'Mediterranean', 'hero': 'greek-islands', 'months': [5, 6, 7, 8, 9, 10],
        'guides': ['greek-islands', 'amalfi-coast', 'french-riviera', 'croatia', 'rome', 'barcelona', 'montenegro', 'malta', 'sicily', 'mallorca-andalusia'],
        'intro': ('A Mediterranean cruise packs Rome, the Greek Islands, the Riviera and the Dalmatian coast into one trip and one unpack. '
                  'Western sailings focus on Spain, France and Italy; Eastern sailings on Greece, Croatia, Montenegro and Türkiye. '
                  'The main season runs April to October, with smaller winter programs.'),
        'intro2': ('Luxury and small ships make the biggest difference here: they dock in Portofino, Hvar or Mykonos\'s old port, stay late in '
                   'port and avoid the busiest tender lines.'),
        'tips': [('Add nights before', 'Two or three nights in Rome, Barcelona or Athens before you sail make the trip, and protect against flight delays.'),
                 ('Watch the port times', 'Some itineraries stay late or overnight in places like Santorini or Venice. It is worth paying for.'),
                 ('Book excursions early', 'In summer, small-group and private tours sell out well before sailing.')],
    },
    'northern-europe': {
        'name': 'Northern Europe', 'hero': 'norway-fjords', 'months': [5, 6, 7, 8],
        'guides': ['norway-fjords', 'iceland', 'copenhagen-stockholm', 'scotland', 'ireland', 'london', 'amsterdam'],
        'intro': ('Northern Europe covers the Norwegian fjords, the Baltic capitals, the British Isles and Iceland, with long summer days '
                  'and cool, comfortable sightseeing weather. The season runs May to September, peaking around the midsummer solstice.'),
        'intro2': ('Fjord sailings from Southampton, Amsterdam or Copenhagen spend the day gliding past waterfalls into Geiranger and Flåm. '
                   'Baltic itineraries visit Copenhagen, Stockholm, Helsinki and Tallinn; British Isles sailings circle Scotland and Ireland.'),
        'tips': [('Pack layers', 'Even in July, evenings on deck in the fjords are cool. Bring a warm layer and a light rain jacket.'),
                 ('Choose your view', 'For the fjords, a balcony on the side that faces the cliffs is the best seat on the ship.'),
                 ('Go north for the midnight sun', 'In June, sailings to the North Cape and Lofoten have daylight almost around the clock.')],
    },
    'rhine-danube': {
        'name': 'Rhine & Danube river', 'short': 'Rhine & Danube', 'hero': 'rhine-danube', 'months': [4, 5, 6, 9, 10, 11, 12],
        'guides': ['rhine-danube', 'prague-vienna-budapest', 'amsterdam', 'switzerland', 'munich-bavaria'],
        'intro': ('River cruises on the Rhine and Danube dock right in town, so you step off into Budapest, Vienna, Cologne or Strasbourg. '
                  'Ships carry 100 to 200 guests, excursions are usually included, and you unpack once for a week of castles, vineyards and old towns.'),
        'intro2': ('The Rhine runs from Amsterdam to Basel past castles and vineyards; the Danube from Germany through Vienna and Budapest, '
                   'and on to the Iron Gates and the Black Sea. Spring brings tulips, autumn brings harvest, and late November and December bring the Christmas markets.'),
        'tips': [('Rhine or Danube?', 'The Rhine for castles, the gorge and Switzerland; the Danube for Vienna, Budapest and the Wachau Valley.'),
                 ('Add a city stay', 'A night or two in Amsterdam, Prague or Budapest at either end turns a 7-night cruise into a real trip.'),
                 ('Christmas markets sell out', 'December sailings are the first to fill. Book them a year ahead.')],
    },
    'transatlantic': {
        'name': 'Transatlantic', 'hero': 'azores', 'months': [],
        'guides': ['azores', 'madeira', 'portugal', 'bermuda', 'barcelona', 'london'],
        'intro': ('A transatlantic crossing is the slow, beautiful way between the Americas and Europe: a week or two of sea days, '
                  'spa time, lectures and long dinners, often with stops in Bermuda, the Azores, Madeira or the Canary Islands. '
                  'Most ships cross twice a year as they move between seasons.'),
        'intro2': ('Eastbound crossings, from Florida or New York to Europe, sail in spring (mainly March to May). Westbound crossings sail in autumn '
                   '(October and November). Because the ships are repositioning, these are often the best value per night of any cruise.'),
        'tips': [('Great value per night', 'Repositioning crossings often cost far less per night than the same ship\'s regular itineraries.'),
                 ('One-way flight needed', 'You\'ll fly home from the other side. Ryan books the one-way flight and any hotel nights at the end.'),
                 ('Westbound gains an hour', 'Sailing west, clocks go back most nights. Many guests find it the more relaxing direction.')],
    },
}

SEASON = {
    'alaska': {
        5: ('Quieter ships and lower fares', 'May opens the season. Expect cool days (around 50s°F in Juneau), snow still on the peaks, fewer ships in port and some of the lowest fares of the summer. It is also one of the drier months in Southeast Alaska.'),
        6: ('The longest days of the year', 'June brings the longest days, with around 18 hours of daylight in Juneau near the solstice, and mild weather. Whales are feeding, wildflowers are out and family crowds build later in the month.'),
        7: ('Peak season, warmest weather', 'July is peak season: the warmest weather (60s°F, sometimes 70s), every ship and excursion running, and the highest fares. Book early for balconies and Denali land tours.'),
        8: ('Bears, salmon and whales', 'August is prime wildlife time, with salmon runs drawing bears to the rivers and humpbacks still feeding. It gets wetter toward the end of the month, and late-August sailings often price below July.'),
        9: ('Fall color and the best value', 'September is the value month: fewer crowds, autumn color on the tundra and fares that drop as the season winds down. Days are shorter and rain is more likely; late sailings have an outside chance of northern lights.'),
    },
    'caribbean': {
        1: ('Dry season, after the holidays', 'After New Year\'s, January is one of the best-value windows of the winter, with dry, sunny weather in the high 70s to mid 80s°F and calm seas.'),
        2: ('Peak dry season', 'February is peak dry season, with reliable sun and low humidity. Presidents\' Day week and mid-February school breaks sell first, so book those dates early.'),
        3: ('Warm and dry, spring break', 'March is warm and dry, with spring-break demand on family ships from Florida. Weeks outside the school breaks are better value.'),
        4: ('The end of the dry season', 'April is a sweet spot at the end of the dry season: warm water, fewer crowds after Easter, and repositioning sailings that can be great value.'),
        11: ('Quiet weeks, good fares', 'Hurricane season officially ends on November 30, and November sailings tend to be quieter and well priced, apart from Thanksgiving week. The weather improves through the month.'),
        12: ('Holiday sailings', 'December mixes festive holiday sailings with the start of the dry season. Early December is often good value; Christmas and New Year\'s sailings are in high demand.'),
    },
    'mediterranean': {
        5: ('Spring sightseeing weather', 'May is ideal for sightseeing: warm, sunny days in the 70s°F, wildflowers on the islands and fewer crowds than summer. The sea is still cool for swimming.'),
        6: ('Long days before the crowds', 'June brings long, warm days and beach weather before the July and August crowds. It is a favorite month for the Greek Islands and the Riviera.'),
        7: ('High summer', 'July is high summer: hot (often 85–95°F), lively and busy in ports like Santorini, Dubrovnik and Barcelona. Fares are at their peak, so plan early-morning tours.'),
        8: ('The busiest month', 'August is hot and the busiest month, as much of Europe is on holiday. Choose a ship with good pools and shade, and book shore excursions early.'),
        9: ('Warmest sea, easing crowds', 'September is many travelers\' favorite: the sea is at its warmest, crowds thin after the first week and harvest season begins. Fares ease from summer highs.'),
        10: ('Mild days and lower fares', 'October brings mild, comfortable sightseeing weather, especially in the eastern Mediterranean, with fewer crowds and lower fares. Some island ports wind down late in the month.'),
    },
    'northern-europe': {
        5: ('Crisp, quiet early season', 'May is early season: cool (50s°F), crisp and quiet, with blossoms in Scandinavia and evenings growing longer toward midsummer.'),
        6: ('Midnight sun', 'June is the month of the midnight sun: near-endless daylight in northern Norway, midsummer celebrations around the solstice, and the fjords at their greenest with waterfalls in full flow.'),
        7: ('Warmest month, peak season', 'July is the warmest month (60s to low 70s°F in the Baltic capitals) and peak season, with every port and excursion in full swing.'),
        8: ('Still warm, easing crowds', 'August is still warm with long days, and crowds ease late in the month. A good month for Iceland, the fjords and the Baltic.'),
    },
    'rhine-danube': {
        4: ('Tulip time', 'April is spring and tulip season on the Rhine, with the Netherlands in bloom (Keukenhof usually opens late March to mid-May). Days are mild and fares are lower than summer.'),
        5: ('Blossoms and green vineyards', 'May brings blossoms, green vineyards and comfortable sightseeing weather along both rivers, before the summer peak.'),
        6: ('Long, warm days', 'June offers long days and warm weather for walking tours and biking from the ship, with lively riverside towns.'),
        9: ('Harvest and wine festivals', 'September is harvest season, with wine festivals in the Wachau, the Rhine Gorge and along the Moselle. Still warm, and crowds ease after summer.'),
        10: ('Autumn color', 'October brings autumn color in the vineyards and cooler, crisp days, and is a good-value month.'),
        11: ('Christmas markets begin', 'Late November starts Christmas market season, as cities like Vienna, Nuremberg and Strasbourg open their markets. Early November sailings are among the lowest fares of the year.'),
        12: ('Christmas markets', 'December is the heart of Christmas market season, with mulled wine, lights and markets in nearly every port. Holiday sailings sell out early.'),
    },
}

# Ryan's own first-hand notes per region (shown as "Ryan's Notes" when present). Never invent these.
NOTES = {}
