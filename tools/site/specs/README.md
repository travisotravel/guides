# Destination guide spec format

One JSON file per guide: `tools/site/specs/<slug>.json`. `tools/site/build_guides.py` turns it into the page.
Read `preview-site/madeira/index.html` first: match its tone, length and level of detail section by section.

## Voice and rules
- Written for Traviso Travel (Ryan Ali, luxury travel advisor, Fora Travel affiliate) for affluent US travelers.
- Plain, specific, confident English. US spelling. No hype words ("hidden gem", "nestled", "breathtaking", "paradise").
- **Never invent first-hand experience.** Do not write "I stayed", "Ryan's favorite", "we loved". Write expert advice instead.
- Facts must be right and durable: long-standing places, real distances, real seasons. If unsure, leave it out.
- No prices except in the cruise section (generated automatically).

## Photos (Unsplash only)
Every photo is a real Unsplash photo ID that you have seen on unsplash.com, e.g. `photo-1628413283166-a7666966d26b`.
Find them with WebFetch on `https://unsplash.com/s/photos/<search-terms>` and ask for image URLs that start with
`https://images.unsplash.com/photo-` plus the photographer's username. Never guess or alter an ID. Skip `plus.unsplash.com`
(paid) images. Pick photos that clearly show the place named (landscape orientation, no people's faces close up).
Add each photographer's username (or name if no username) to `photo_credits`. Use a different photo for every slot.

## Fields
```json
{
  "slug": "lake-como",                       // URL slug, lowercase-hyphen
  "name": "Lake Como & Milan",               // page name (h1 = name + " travel guide")
  "short": "Lake Como",                      // short name for headings and buttons
  "eyebrow": "Italy",                        // small line above the h1 (country/region)
  "country": "Italy",                        // for structured data; "" if multi-country
  "region": "Europe",                        // one of: Europe | Africa & Middle East | Asia & Pacific | The Americas | Polar
  "map": {"countries": ["Italy"], "lat": 45.98, "lng": 9.26},  // world-atlas country names (see list below); lat/lng of the guide pin
  "title": "Lake Como & Milan Travel Guide: When to Go, Itineraries & Hotels | Traviso",  // <= 70 chars if possible
  "meta_description": "...",                 // 140-160 chars, specific
  "og_description": "...",                   // one short sentence
  "ld_description": "...",                   // one factual sentence describing the place
  "attractions": ["Villa del Balbianello", "Bellagio", "..."],   // 3-5 real attractions
  "hero": "photo-XXXXXXXX-XXXXXXXXXXXX",     // the best wide shot of the place
  "lede": "One or two sentences that sell the place.",   // the page adds " Where to go, when to go, and how Ryan plans it."
  "about": ["Paragraph 1 (3-4 sentences: what it is, where, why go)", "Paragraph 2 (who it suits, what it pairs with)"],
  "tips": ["Tip 1", "Tip 2", "Tip 3"],       // specific expert tips (the room to book, the timing, the table, the walk). One sentence each.
  "glance": [["Country","Italy"],["Main town","Bellagio"],["Airport","Milan Malpensa (MXP)"],["From Milan","About 1 hour by car"],["Best for","Couples, villas & gardens"],["Ideal stay","4–6 nights"],["Pair with","Milan, Venice, Switzerland"]],  // exactly 7 rows
  "regions": [{"name": "Bellagio & the central lake", "text": "2-3 sentences", "photo": "photo-..."}],   // exactly 6
  "when_intro": "One or two sentences on timing.",
  "seasons": [{"months": "Apr – May", "title": "Spring gardens", "text": "1-2 sentences"}],   // 4 or 5 cards covering the year
  "itineraries": [                           // exactly 3: short, medium, longer/combined
    {"nights": "5 nights", "title": "Lake Como essentials", "photo": "photo-...",
     "days": [["Day 1", "Arrive ..."], ["Day 2", "..."]],     // 3-5 lines; use ["", "Option: ..."] for a line without a label
     "points": [[45.98, 9.26, "Bellagio"], [46.0, 9.2, "Varenna"]]}   // 2-6 real stops in route order, accurate lat/lng (4 decimals)
  ],
  "hotels": [{"name": "Grand Hotel Villa Serbelloni", "text": "One sentence on why it's special."}],  // exactly 3 top luxury hotels likely in Fora Reserve (Four Seasons, Rosewood, Aman, Belmond, Mandarin Oriental, Peninsula, Auberge, One&Only, Six Senses, Relais & Châteaux grande dames...). Use exact official hotel names.
  "ports": ["Lake Como"],                    // cruise port names to match in sailing itineraries (case-insensitive substring), e.g. ["Reykjavik"], ["Bridgetown"]. [] if no cruises call.
  "cruise_name": "Lake Como",                // optional name for "Cruises that call at ..."
  "cruise_intro": "One sentence on cruising there.",   // only if ports is not empty
  "faq": [["When is the best time to visit Lake Como?", "Answer 2-3 sentences."], ["How do I get to ...?", "..."], ["Can I combine ... with ...?", "..."]],   // exactly 3
  "photo_credits": ["username1", "username2"]
}
```

## Validate
`python3 tools/site/check_spec.py <slug>` checks the fields. Then `python3 tools/site/build_guides.py <slug>` renders the page.

## World-atlas country names (use exactly)
Use the names in `preview-site/assets/map/countries-110m.json` (e.g. "United States of America", "United Kingdom",
"Czechia", "Dominican Rep.", "Bosnia and Herz."). Small islands not in that file (e.g. Seychelles, Mauritius, Malta,
Turks and Caicos, St. Lucia, Cook Islands, Zanzibar) use "countries": [] and rely on the pin.
