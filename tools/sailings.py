"""Build the date-search data (data/sailings/) from a Fora fares export.

Every upcoming sailing goes in, one file per month, so the search page loads only
the month a client picks. Ship pages are linked through data/shippages.json,
which build_site.py writes.
"""
import json, os, re, collections
import fora_fares as F

LINES = {  # Fora line name -> (label on the page, kind)
    'Disney Cruise Line': ('Disney', 'ocean'), 'Royal Caribbean': ('Royal Caribbean', 'ocean'),
    'Norwegian Cruise Line': ('Norwegian', 'ocean'), 'Celebrity Cruises': ('Celebrity', 'ocean'),
    'MSC Cruises': ('MSC', 'ocean'), 'Virgin Voyages': ('Virgin Voyages', 'ocean'),
    'Oceania Cruises': ('Oceania', 'ocean'), 'Viking Ocean': ('Viking Ocean', 'ocean'),
    'Explora Journeys': ('Explora Journeys', 'luxury'), 'Regent Seven Seas Cruises': ('Regent Seven Seas', 'luxury'),
    'Seabourn': ('Seabourn', 'luxury'), 'Silversea': ('Silversea', 'luxury'),
    'The Ritz-Carlton Yacht Collection': ('Ritz-Carlton Yachts', 'luxury'), 'Four Seasons Yachts': ('Four Seasons Yachts', 'luxury'),
    'Viking River': ('Viking River', 'river'), 'AmaWaterways': ('AmaWaterways', 'river'),
    'Ponant': ('Ponant', 'expedition'), 'HX Expeditions': ('HX Expeditions', 'expedition'),
    'Viking Expeditions': ('Viking Expeditions', 'expedition'),
    'Princess Cruises': ('Princess', 'ocean'), 'Holland America Line': ('Holland America', 'ocean'), 'Cunard': ('Cunard', 'ocean'),
    'Crystal': ('Crystal', 'luxury'), 'Windstar Cruises': ('Windstar', 'luxury'),
    'Uniworld': ('Uniworld', 'river'), 'Scenic': ('Scenic', 'river'), 'Lindblad Expeditions': ('Lindblad–National Geographic', 'expedition'),
}
EXPED_SHIPS = {'Scenic Eclipse', 'Scenic Eclipse II', 'Silver Endeavour', 'Silver Origin', 'Silver Cloud', 'Silver Wind', 'Seabourn Pursuit', 'Seabourn Venture'}
ORDER = ['Inside', 'Outside', 'Balcony', 'Suite']
# Ocean crossings: named in the title, or a one-way sailing between these regions
AM_E = r'miami|lauderdale|everglades|canaveral|orlando|tampa|new york|bayonne|cape liberty|brooklyn|boston|baltimore|fort lauderdale|san juan|bridgetown|barbados|galveston|new orleans|quebec|montreal|halifax|charleston|jacksonville|bermuda|philipsburg|st\.? maarten|rio de janeiro|buenos aires|santos'
EU = r'southampton|barcelona|civitavecchia|rome|lisbon|copenhagen|amsterdam|rotterdam|hamburg|le havre|dover|london|tilbury|harwich|portsmouth|valencia|malaga|marseille|genoa|venice|trieste|piraeus|athens|kiel|warnem|oslo|bergen|reykjavik|dublin|cork|funchal|madeira|tenerife|las palmas|cadiz|seville|palma|monte carlo|monaco|nice|savona|naples|ravenna|istanbul|cape town|dubai|abu dhabi'
PAC_A = r'seattle|vancouver|seward|anchorage|whittier|los angeles|san pedro|long beach|san diego|san francisco|honolulu|hawaii|lahaina|kona|hilo'
PAC_B = r'tokyo|yokohama|osaka|kobe|shanghai|hong kong|singapore|sydney|melbourne|brisbane|auckland|papeete|tahiti|bali|benoa|manila|keelung|taipei|busan|seoul|incheon|beijing|tianjin|bangkok|laem chabang|ho chi minh|phu my'


DYN = {  # the line's own public offers (eligibility-only rates like seniors or military are left out)
    'Onboard Credit': 'Onboard credit offer', 'Reduced Deposit': 'Reduced deposit', 'Buy One Get One Offer': 'Buy one, get one',
    'Kids Free': 'Kids sail free', 'Free internet': 'Free Wi-Fi', 'Drink Specials': 'Drinks offer', 'Dining Specials': 'Dining offer',
    'Free at Sea Plus': 'Free at Sea', 'Have It All': 'Have It All package', 'All Included': 'All-included fare',
    'Gratuities may be included': 'Gratuities may be included', 'Gratuities/Service Charges may be Included': 'Gratuities may be included',
    'Full Payment Upfront Discount': 'Pay-in-full discount', 'Shore Excursion Credit': 'Shore excursion credit',
    'Single occupancy promotion available': 'Solo traveler offer', 'Walt Disney World Ticket Offer': 'Walt Disney World ticket offer',
}


def money_txt(t):
    return re.sub(r'(\d+)\s*EUR', r'€\1', re.sub(r'\bOBC\b', 'onboard credit', t))


def value_add(name):
    n = name.strip()
    if 'virtuoso voyages' in n.lower():
        return ('Virtuoso hosted voyage', 'Virtuoso hosted voyage: a welcome reception, an onboard host and an exclusive perk such as a curated shore experience or onboard credit.')
    rest = re.split(r'Exclusive Benefit\s*-\s*|Partner Exclusive:\s*', n, maxsplit=1)
    rest = (rest[1] if len(rest) > 1 else n).strip()
    detail = money_txt(rest)
    detail = detail[:1].upper() + detail[1:]
    low = rest.lower()
    m = re.search(r'(up to\s+)?(\$[\d,]+|\d+\s*EUR)\s*OBC', rest, re.I)
    if m and 'save' not in low:
        badge = ('Up to ' if m.group(1) else '') + money_txt(m.group(2) + ' OBC')
        if 'dinner' in low: badge += ' + dinner'
        q = re.search(r'for (\w+) staterooms', rest, re.I)
        if q: badge += ' · ' + q.group(1).lower()
    elif 'specialty dining' in low:
        badge = 'Dining for two + spa treatment' if 'spa' in low else 'Free specialty dining for two'
    else:
        badge = re.sub(r'^Season of More:\s*', '', detail).replace('Complimentary Stateroom Upgrade', 'free upgrade')
    return (badge, detail)


def offers(s, rules):
    va, dy = [], []
    for i in s.get('rules') or []:
        r = rules.get(str(i))
        if not r: continue
        if r['type'] == 'ValueAddOffer':
            b = value_add(r['name'])
            if b not in va: va.append(b)
        elif r['type'] == 'DynamicRules' and r['name'] in DYN:
            b = (DYN[r['name']], '')
            if b not in dy: dy.append(b)
    def amt(b):
        m = re.search(r'[\$€]([\d,]+)', b[0]); return -int(m.group(1).replace(',', '')) if m else 0
    va.sort(key=lambda b: (b[0] == 'Virtuoso hosted voyage', amt(b)))
    if any('onboard credit' in b[0] for b in va):
        dy = [b for b in dy if b[0] != 'Onboard credit offer']
    return [list(b) for b in va + dy]


def crossing(title, stops):
    t = title.lower()
    if re.search(r'trans-?pacific', t): return 'tp'
    if re.search(r'trans-?atlantic|atlantic crossing|transatlantic', t): return 'ta'
    if len(stops) < 2: return ''
    a, b = stops[0].lower(), stops[-1].lower()
    m = lambda rx, x: re.search(rx, x)
    if (m(AM_E, a) and m(EU, b)) or (m(EU, a) and m(AM_E, b)): return 'ta'
    if (m(PAC_A, a) and m(PAC_B, b)) or (m(PAC_B, a) and m(PAC_A, b)): return 'tp'
    return ''


def label(line, cat):
    c = F.CAT.get(line, F.DEFCAT)[cat]
    c = c.replace(' stateroom', '').replace(' cabin', '')
    return c[:1].upper() + c[1:]


def build(data, root):
    F.normalize(data)
    fetched = data.get('fetched', '')[:10]
    asof = F.dt.date.fromisoformat(fetched) if fetched else F.dt.date.today()
    pages = {}
    try:
        pages = json.load(open(os.path.join(root, 'data', 'shippages.json')))
    except Exception:
        pass
    rules = data.get('rules') or {}
    media = {}
    try:  # per sailing: [Fora line id, destination id, itinerary map, fallback map] from tools/fetch_media_in_browser.js
        media = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'fora-media.json')))['media']
    except Exception:
        pass
    lines = [k for k in LINES if k in data['lines']] + [k for k in data['lines'] if k not in LINES]
    rows = collections.defaultdict(list)
    for li, line in enumerate(lines):
        lab, kind = LINES.get(line, (line, 'ocean'))
        by = collections.defaultdict(list)
        for s in data['lines'][line]:
            if s.get('pr') and F.d(s['start']) > asof:
                by[s['ship']].append(s)
        for ship, ss in by.items():
            mins = sorted(min(s['pr'].values()) for s in ss)
            med = mins[len(mins) // 2]
            seen = set()
            for s in ss:
                if min(s['pr'].values()) > 2.5 * med or (s['name'], s['start']) in seen:
                    continue
                seen.add((s['name'], s['start']))
                a, b = F.d(s['start']), F.d(s['end'])
                raw_pr = dict(s['pr'])
                for i, cat in enumerate(ORDER):  # a fare far below a cheaper stateroom type is a data error
                    lower = [raw_pr[c] for c in ORDER[:i] if c in raw_pr]
                    if cat in raw_pr and lower and raw_pr[cat] < 0.5 * min(lower):
                        del raw_pr[cat]
                if not raw_pr:
                    continue
                s = dict(s, pr=raw_pr)
                pr, bk = {}, {}
                for bi, cat in enumerate(ORDER):
                    if cat in s['pr']:
                        L = label(line, cat)
                        if L not in pr or s['pr'][cat] < pr[L]:
                            pr[L] = s['pr'][cat]
                            bk.setdefault(L, bi)
                raw = s.get('ports') or ''
                pts = F.ports(raw)
                days = [q for q in (F.short_port(x) for x in raw.split('|')) if q and 'Airport' not in q and q != 'Bue'] if raw else []
                dated = 1 if len(days) == s['n'] + 1 else 0
                if not dated:  # group repeats: "Budapest (3 days)"
                    g = []
                    for q in days:
                        if g and g[-1][0] == q: g[-1][1] += 1
                        else: g.append([q, 1])
                    days = [q + (f' ({c} days)' if c > 1 else '') for q, c in g]
                full = re.sub(r'\s+', ' ', s['name']).strip()
                tt = F.title(s['name'], s['n'])
                page = pages.get(s.get('group') or ship) or pages.get(ship) or ''
                k = 'expedition' if ship in EXPED_SHIPS else kind
                rows[f'{a:%Y-%m}'].append([a.isoformat(), F.span(a, b), s['n'], li, ship, tt,
                                           pts, [[L, p, bk[L]] for L, p in pr.items()], page, k, days, s.get('code') or '',
                                           full if re.search(r'(?i)\bwith\s+\d', full) else '', dated,
                                           '' if kind == 'river' else crossing(s['name'], pts.split(' · ')), offers(s, rules),
                                           (lambda m: [m[0], s.get('shipId') or 0, m[1], m[2], m[3]] if m else [])(media.get(str(s.get('id'))))])
    out = os.path.join(root, 'data', 'sailings')
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    months = []
    for m in sorted(rows):
        rs = sorted(rows[m], key=lambda r: (r[0], r[4]))
        json.dump(rs, open(os.path.join(out, m + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
        months.append([m, len(rs), sum(1 for r in rs if r[14] == 'ta'), sum(1 for r in rs if r[14] == 'tp')])
    cats = [list(dict.fromkeys(label(l, c) for c in ORDER)) for l in lines]
    promos = [{'kind': 'river', 'label': '+$250 onboard credit with Ryan', 'until': '2026-12-31',
               'detail': 'December river cruise offer: book any river cruise with Ryan by December 31 and get an extra $250 onboard credit.'}]
    house = ('New to Traviso? Book with Ryan and you also get $250 onboard credit, free excursion and flight coordination, '
             'a free itinerary review, and free repricing if the fare drops.')
    idx = {'promos': promos, 'house': house, 'asof': f"{asof:%b} {asof.day}, {asof.year}", 'lines': [LINES.get(l, (l, 'ocean'))[0] for l in lines], 'cats': cats, 'months': months}
    json.dump(idx, open(os.path.join(out, 'index.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    return idx
