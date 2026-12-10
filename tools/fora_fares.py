"""Inject live Fora fares into ship pages.

Reads the fares export from the Fora cruise planner and replaces each ship page's
`const SAIL = [...]` with the next upcoming sailings and their lowest fare.
Usage: python3 fares.py /path/to/traviso-fora-fares.json
"""
import json, re, sys, datetime as dt

SRC = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/Downloads/traviso-fora-fares.json'
PROJ = '/home/claude/mock/project'
PER_SHIP = 6

FILES = {
    'Disney Wish': 'Ship', 'Disney Treasure': 'Treasure', 'Disney Destiny': 'Destiny', 'Disney Believe': 'Believe',
    'Disney Dream': 'Dream', 'Disney Fantasy': 'Fantasy', 'Disney Magic': 'Magic', 'Disney Wonder': 'Wonder',
    'Disney Adventure': 'Adventure',
    'Scarlet Lady': 'Scarlet', 'Valiant Lady': 'Valiant', 'Resilient Lady': 'Resilient', 'Brilliant Lady': 'Brilliant',
    'Explora I': 'ExploraI', 'Explora II': 'ExploraII', 'Explora III': 'ExploraIII', 'Explora IV': 'ExploraIV',
    'Celebrity Edge': 'Edge', 'Celebrity Apex': 'Apex', 'Celebrity Beyond': 'Beyond', 'Celebrity Ascent': 'Ascent',
    'Celebrity Xcel': 'Xcel',
}
CAT = {
    'Virgin Voyages': {'Inside': 'Insider cabin', 'Outside': 'Sea View cabin', 'Balcony': 'Sea Terrace cabin', 'Suite': 'RockStar Suite'},
    'Explora Journeys': {'Inside': 'suite', 'Outside': 'suite', 'Balcony': 'suite', 'Suite': 'suite'},
    'Celebrity Cruises': {'Inside': 'Inside stateroom', 'Outside': 'Ocean View stateroom', 'Balcony': 'Veranda stateroom', 'Suite': 'Retreat suite'},
}
DEFCAT = {'Inside': 'Inside stateroom', 'Outside': 'Oceanview stateroom', 'Balcony': 'Verandah stateroom', 'Suite': 'Suite'}


def d(s):
    return dt.datetime.strptime(s, '%d-%b-%Y').date()


def span(a, b):
    if a.year == b.year and a.month == b.month:
        return f"{a:%b} {a.day}–{b.day}, {a.year}"
    if a.year == b.year:
        return f"{a:%b} {a.day}–{b:%b} {b.day}, {a.year}"
    return f"{a:%b} {a.day}, {a.year}–{b:%b} {b.day}, {b.year}"


def short_port(p):
    p = p.strip()
    p = re.sub(r'\s*\((Cruising|Scenic Cruising)\)', ' (cruising)', p)
    keep = p.split(',')[0].strip()
    if keep.lower().startswith('the beach club'):
        keep = 'The Beach Club at Bimini'
    return keep


def ports(s):
    out = []
    for p in s.split('|'):
        q = short_port(p)
        if q and (not out or out[-1] != q):
            out.append(q)
    return ' · '.join(out)


def title(name, n):
    t = re.sub(r'^\s*\d+[- ]Nights?\s*', '', name).strip()
    t = re.sub(r'\s+', ' ', t)
    return f"{n}-Night {t}"


def badge(a, line, ship, name=''):
    if 'sisters at sea' in name.lower():
        return 'SISTERS AT SEA'
    if (a.month == 12 and a.day >= 18) or (a.month == 1 and a.day <= 2):
        return 'HOLIDAY SAILING'
    return 'FORA FARE'


def picks_by_ship(data):
    fetched = data.get('fetched', '')[:10]
    asof = dt.date.fromisoformat(fetched) if fetched else dt.date.today()
    asof_s = f"{asof:%b} {asof.day}, {asof.year}"
    out = {}
    for line, sailings in data['lines'].items():
        by = {}
        for s in sailings:
            by.setdefault(s['ship'], []).append(s)
        for ship, ss in by.items():
            if ship not in FILES:
                continue
            ss = [s for s in ss if d(s['start']) > asof and s.get('pr')]
            ss.sort(key=lambda s: d(s['start']))
            mins = sorted(min(s['pr'].values()) for s in ss)
            med = mins[len(mins) // 2] if mins else 0
            picks, seen = [], set()
            for s in ss:
                if med and min(s['pr'].values()) > 2.5 * med:
                    continue
                key = (s['name'], s['start'])
                if key in seen:
                    continue
                seen.add(key)
                cat, price = min(s['pr'].items(), key=lambda kv: kv[1])
                cats = CAT.get(line, DEFCAT)
                picks.append({'date': span(d(s['start']), d(s['end'])), 'name': title(s['name'], s['n']),
                              'ports': ports(s['ports']) + ' · fare for ' + ('an ' if cats[cat][0] in 'AEIOU' else 'a ') + cats[cat],
                              'price': f"${price:,}", 'badge': badge(d(s['start']), line, ship, s['name']),
                              'asof': f'Fora fare as of {asof_s}', 'pkg': s['id']})
                if len(picks) >= PER_SHIP:
                    break
            out[ship] = picks
    return asof_s, out


def main():
    data = json.load(open(SRC))
    fetched = data.get('fetched', '')[:10]
    asof = dt.date.fromisoformat(fetched) if fetched else dt.date.today()
    asof_s = f"{asof:%b} {asof.day}, {asof.year}"
    today = asof
    report = {}
    for line, sailings in data['lines'].items():
        by = {}
        for s in sailings:
            by.setdefault(s['ship'], []).append(s)
        for ship, ss in by.items():
            if ship not in FILES:
                continue
            ss = [s for s in ss if d(s['start']) > today and s.get('pr')]
            ss.sort(key=lambda s: d(s['start']))
            mins = sorted(min(s['pr'].values()) for s in ss)
            med = mins[len(mins) // 2] if mins else 0
            picks, seen = [], set()
            for s in ss:
                if med and min(s['pr'].values()) > 2.5 * med:
                    continue  # only top suites left: not a useful 'from' fare
                key = (s['name'], s['start'])
                if key in seen:
                    continue
                seen.add(key)
                cat, price = min(s['pr'].items(), key=lambda kv: kv[1])
                cats = CAT.get(line, DEFCAT)
                picks.append({
                    'date': span(d(s['start']), d(s['end'])),
                    'name': title(s['name'], s['n']),
                    'ports': ports(s['ports']) + ' · fare for ' + ('an ' if cats[cat][0] in 'AEIOU' else 'a ') + cats[cat],
                    'price': f"${price:,}",
                    'badge': badge(d(s['start']), line, ship, s['name']),
                    'asof': f'Fora fare as of {asof_s}',
                    'pkg': s['id'],
                })
                if len(picks) >= PER_SHIP:
                    break
            fn = f"{PROJ}/{FILES[ship]}.dc.html"
            try:
                h = open(fn).read()
            except FileNotFoundError:
                report[ship] = 'no page yet'
                continue
            js = json.dumps(picks, ensure_ascii=False)
            h2, n = re.subn(r"const SAIL = \[.*?\];", lambda m: 'const SAIL = ' + js + ';', h, count=1, flags=re.S)
            note = f'Fora fares as of {asof_s}: per person, double occupancy, including taxes and fees. Fares change often; Ryan confirms the live price and perks.'
            h2 = re.sub(r'Sample sailings and prices for this mockup|Prices as of [A-Z][a-z]{2} \d{1,2}, \d{4} and change daily|Fora fares as of [^<]*?Ryan confirms the live price and perks\.', note, h2)
            if line == 'Virgin Voyages':
                h2 = h2.replace('<span style="font-size:13px;color:#555">per person</span>', '<span style="font-size:13px;color:#555">per sailor</span>')
            if n:
                open(fn, 'w').write(h2)
            report[ship] = f"{len(picks)} sailings" + ('' if n else ' (SAIL not found)')
    print(json.dumps(report, indent=0))


if __name__ == '__main__':
    main()
