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
    # AmaWaterways
    'AmaRudi': 'AWRudi', 'AmaMagna': 'AWMagna', 'AmaFiora': 'AWFiora', 'AmaSofia': 'AWSofia', 'AmaLucia': 'AWLucia', 'AmaSiena': 'AWSiena', 'AmaLea': 'AWLea', 'AmaMora': 'AWMora', 'AmaKristina': 'AWKristina', 'AmaStella': 'AWStella', 'AmaViola': 'AWViola', 'AmaSerena': 'AWSerena', 'AmaVenita': 'AWVenita', 'AmaReina': 'AWReina', 'AmaSonata': 'AWSonata', 'AmaPrima': 'AWPrima', 'AmaCerto': 'AWCerto', 'AmaVerde': 'AWVerde', 'AmaBella': 'AWBella', 'AmaDolce': 'AWDolce', 'AmaLyra': 'AWLyra', 'AmaDante': 'AWDante', 'AmaCello': 'AWCello', 'AmaSintra': 'AWSintra', 'AmaDouro': 'AWDouro', 'AmaVida': 'AWVida', 'AmaCleo': 'AWCleo', 'AmaNubia': 'AWNubia', 'AmaLilia': 'AWLilia', 'AmaDahlia': 'AWDahlia', 'AmaMaya': 'AWMaya', 'AmaDara': 'AWDara', 'AmaMelodia': 'AWMelodia', 'AmaMagdalena': 'AWMagdalena',
    # HX Expeditions
    'MS Fridtjof Nansen': 'HXNansen', 'MS Roald Amundsen': 'HXAmundsen', 'MS Spitsbergen': 'HXSpitsbergen', 'MS Fram': 'HXFram', 'MS Santa Cruz II': 'HXSantaCruz',
    # Ponant
    'Le Jacques Cartier': 'PNJacquesCartier', 'Le Bellot': 'PNBellot', 'Le Bougainville': 'PNBougainville', "Le Dumont D'urville": 'PNDumontDUrville', 'Le Champlain': 'PNChamplain', 'Le Laperouse': 'PNLaperouse', 'Le Commandant Charcot': 'PNCharcot', 'Le Lyrial': 'PNLyrial', 'Le Soleal': 'PNSoleal', "L'Austral": 'PNAustral', 'Le Boreal': 'PNBoreal', 'Le Ponant': 'PNLePonant',
    # Oceania
    'Oceania Allura': 'OCAllura', 'Oceania Vista': 'OCVista', 'Oceania Sonata': 'OCSonata', 'Oceania Marina': 'OCMarina', 'Oceania Riviera': 'OCRiviera', 'Oceania Sirena': 'OCSirena', 'Oceania Insignia': 'OCInsignia', 'Oceania Nautica': 'OCNautica',
    # Seabourn
    'Seabourn Ovation': 'SBOvation', 'Seabourn Encore': 'SBEncore', 'Seabourn Quest': 'SBQuest', 'Seabourn Pursuit': 'SBPursuit', 'Seabourn Venture': 'SBVenture',
    # Ritz-Carlton Yacht Collection
    'Evrima': 'RCYEvrima', 'Ilma': 'RCYIlma', 'Luminara': 'RCYLuminara',
    'Disney Wish': 'Ship', 'Disney Treasure': 'Treasure', 'Disney Destiny': 'Destiny', 'Disney Believe': 'Believe',
    'Disney Dream': 'Dream', 'Disney Fantasy': 'Fantasy', 'Disney Magic': 'Magic', 'Disney Wonder': 'Wonder',
    'Disney Adventure': 'Adventure',
    'Scarlet Lady': 'Scarlet', 'Valiant Lady': 'Valiant', 'Resilient Lady': 'Resilient', 'Brilliant Lady': 'Brilliant',
    'Explora I': 'ExploraI', 'Explora II': 'ExploraII', 'Explora III': 'ExploraIII', 'Explora IV': 'ExploraIV',
    'Celebrity Edge': 'Edge', 'Celebrity Apex': 'Apex', 'Celebrity Beyond': 'Beyond', 'Celebrity Ascent': 'Ascent',
    'Celebrity Xcel': 'Xcel',
    # Viking (river classes are grouped onto one page)
    'Viking Star': 'VikingStar',
    'Viking Sea': 'VikingSea',
    'Viking Sky': 'VikingSky',
    'Viking Orion': 'VikingOrion',
    'Viking Jupiter': 'VikingJupiter',
    'Viking Venus': 'VikingVenus',
    'Viking Mars': 'VikingMars',
    'Viking Neptune': 'VikingNeptune',
    'Viking Saturn': 'VikingSaturn',
    'Viking Vesta': 'VikingVesta',
    'Viking Vela': 'VikingVela',
    'Viking Mira': 'VikingMira',
    'Viking Libra': 'VikingLibra',
    'Viking Astrea': 'VikingAstrea',
    'Viking Lyra': 'VikingLyra',
    'Viking Vega': 'VikingVega',
    'Viking Leda': 'VikingLeda',
    'Viking Octantis': 'VikingOctantis',
    'Viking Polaris': 'VikingPolaris',
    'Viking Longships': 'VikingLongships',
    'Seine Longships': 'VikingSeine',
    'Douro Longships': 'VikingDouro',
    'Elbe Longships': 'VikingElbe',
    'Viking Mississippi': 'VikingMississippi',
    'Viking Osiris Class (Nile)': 'VikingNile',
    'Viking Ra': 'VikingRa',
    'MS Antares': 'VikingAntares',
    'Viking Saigon': 'VikingSaigon',
    'Viking Tonle': 'VikingTonle',
    'Viking Brahmaputra & Ganges': 'VikingIndia',
    # Royal Caribbean: Icon and Oasis classes
    'Icon of the Seas': 'RCIcon', 'Star of the Seas': 'RCStar', 'Legend of the Seas': 'RCLegend',
    'Utopia of the Seas': 'RCUtopia', 'Wonder of the Seas': 'RCWonder', 'Symphony of the Seas': 'RCSymphony',
    'Harmony of the Seas': 'RCHarmony', 'Allure of the Seas': 'RCAllure', 'Oasis of the Seas': 'RCOasis',
    # Norwegian Cruise Line: Prima class
    'Norwegian Prima': 'NCLPrima', 'Norwegian Viva': 'NCLViva', 'Norwegian Aqua': 'NCLAqua', 'Norwegian Luna': 'NCLLuna',
    # Silversea: whole fleet
    'Silver Nova': 'SVNova', 'Silver Ray': 'SVRay', 'Silver Dawn': 'SVDawn', 'Silver Moon': 'SVMoon', 'Silver Muse': 'SVMuse',
    'Silver Spirit': 'SVSpirit', 'Silver Shadow': 'SVShadow', 'Silver Whisper': 'SVWhisper', 'Silver Endeavour': 'SVEndeavour',
    'Silver Origin': 'SVOrigin', 'Silver Cloud': 'SVCloud', 'Silver Wind': 'SVWind',
}
CAT = {
    'Virgin Voyages': {'Inside': 'Insider cabin', 'Outside': 'Sea View cabin', 'Balcony': 'Sea Terrace cabin', 'Suite': 'RockStar Suite'},
    'Explora Journeys': {'Inside': 'suite', 'Outside': 'suite', 'Balcony': 'suite', 'Suite': 'suite'},
    'Viking River': {'Inside': 'Standard stateroom', 'Outside': 'Standard or French Balcony stateroom', 'Balcony': 'Veranda stateroom', 'Suite': 'suite'},
    'Viking Ocean': {'Inside': 'Veranda stateroom', 'Outside': 'Veranda stateroom', 'Balcony': 'Veranda stateroom', 'Suite': 'Penthouse or suite'},
    'Viking Expeditions': {'Inside': 'Nordic Balcony', 'Outside': 'Nordic Balcony', 'Balcony': 'Nordic Balcony', 'Suite': 'Nordic Penthouse or suite'},
    'Celebrity Cruises': {'Inside': 'Inside stateroom', 'Outside': 'Ocean View stateroom', 'Balcony': 'Veranda stateroom', 'Suite': 'Retreat suite'},
    'Royal Caribbean': {'Inside': 'Interior stateroom', 'Outside': 'Ocean View stateroom', 'Balcony': 'Balcony stateroom', 'Suite': 'suite'},
    'Norwegian Cruise Line': {'Inside': 'Inside stateroom', 'Outside': 'Oceanview stateroom', 'Balcony': 'Balcony stateroom', 'Suite': 'suite'},
    'The Ritz-Carlton Yacht Collection': {'Inside': 'Terrace Suite', 'Outside': 'Terrace Suite', 'Balcony': 'Terrace Suite', 'Suite': 'Terrace Suite'},
    'AmaWaterways': {'Inside': 'stateroom', 'Outside': 'fixed-window stateroom', 'Balcony': 'balcony stateroom', 'Suite': 'suite'},
    'HX Expeditions': {'Inside': 'Polar Inside cabin', 'Outside': 'Polar Outside cabin', 'Balcony': 'balcony cabin', 'Suite': 'Expedition Suite'},
    'Ponant': {'Inside': 'stateroom', 'Outside': 'stateroom', 'Balcony': 'balcony stateroom', 'Suite': 'suite'},
    'Oceania Cruises': {'Inside': 'inside stateroom', 'Outside': 'ocean view stateroom', 'Balcony': 'veranda stateroom', 'Suite': 'suite'},
    'Seabourn': {'Inside': 'suite', 'Outside': 'suite', 'Balcony': 'Veranda Suite', 'Suite': 'suite'},
    'Silversea': {'Inside': 'Vista Suite', 'Outside': 'Vista or Panorama Suite', 'Balcony': 'Veranda Suite', 'Suite': 'larger suite'},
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
    keep = re.sub(r'\s*\(Day \d+\)$', '', keep)
    keep = {'Drnstein': 'Dürnstein', 'Villny': 'Villány', 'Wrzburg': 'Würzburg', 'Nrnberg': 'Nürnberg', 'Rdesheim': 'Rüdesheim', 'Kln': 'Köln', 'Dsseldorf': 'Düsseldorf', 'Mlk': 'Melk', 'Esztergom': 'Esztergom', 'Mohcs': 'Mohács', 'Bamberg': 'Bamberg', 'Mcon': 'Mâcon', 'Chlon-sur-Sane': 'Chalon-sur-Saône', 'Chalon-sur-Sane': 'Chalon-sur-Saône', 'Chalon-Sur-Sane': 'Chalon-sur-Saône', 'Vega de Terrn': 'Vega de Terrón', 'Barca dAlva': 'Barca d’Alva', 'Tournon-sur-Rhne': 'Tournon-sur-Rhône', 'Vila Nova de Foz Ca': 'Vila Nova de Foz Côa', 'Rgua': 'Régua', 'Pinho': 'Pinhão', 'Ptas': 'Pécs', 'Saint-mile': 'Saint-Émilion', 'St. mile': 'Saint-Émilion'}.get(keep, keep)
    if keep.lower().startswith('the beach club'):
        keep = 'The Beach Club at Bimini'
    return keep


def ports(s):
    out = []
    for p in s.split('|'):
        q = short_port(p)
        if 'Airport' in q or q in ('Bue',):
            continue
        if q and (not out or out[-1] != q):
            out.append(q)
    return ' · '.join(out)


def title(name, n):
    t = re.sub(r'^\s*\d+[- ]Nights?\s*', '', name).strip()
    t = re.sub(r'\s+', ' ', t)
    t = re.sub(r'^\d+[- ]Days?\s+', '', t)
    t = re.sub(r'\s+-\s+Tour\s+\w+$', '', t)
    t = re.sub(r'\s+[Ww]ith\s+\d+[- ]Nights?\s.*$', '', t)
    return f"{n}-Night {t}"


def badge(a, line, ship, name=''):
    if 'sisters at sea' in name.lower():
        return 'SISTERS AT SEA'
    if (a.month == 12 and a.day >= 18) or (a.month == 1 and a.day <= 2):
        return 'HOLIDAY SAILING'
    return 'FORA FARE'


# Fora's Viking results carry no ship names: the first three letters of the sailing code name the ship.
VIKING_CODES = {"ocean": {"OST": "Viking Star", "OSE": "Viking Sea", "OSK": "Viking Sky", "OOR": "Viking Orion", "OJU": "Viking Jupiter", "OVE": "Viking Venus", "OMA": "Viking Mars", "ONE": "Viking Neptune", "OSA": "Viking Saturn", "OVS": "Viking Vesta", "OVL": "Viking Vela", "OMI": "Viking Mira", "OLI": "Viking Libra", "OAS": "Viking Astrea", "OLY": "Viking Lyra", "OVG": "Viking Vega", "OLE": "Viking Leda"}, "exp": {"XOC": "Viking Octantis", "XPO": "Viking Polaris"}, "river": {"KRI": "Viking Kari", "FGN": "Viking Fjorgyn", "HLN": "Viking Hlin", "HMD": "Viking Heimdal", "HRM": "Viking Hermod", "BRI": "Viking Buri", "DLL": "Viking Delling", "TNL": "Viking Tonle", "NER": "Viking Nerthus", "SAI": "Viking Saigon", "GLL": "Viking Gullveig", "MSP": "Viking Mississippi", "VAR": "Viking Var", "EGL": "Viking Egil", "TLF": "Viking Tialfi", "KAR": "Viking Kara", "BEY": "Viking Beyla", "HAL": "Viking Halogi", "AST": "Viking Astrild", "ALR": "Viking Alruna", "TOR": "Viking Tor", "AGR": "Viking Aegir", "EMB": "Viking Embla", "SJO": "Viking Sjofn", "ANR": "Viking Annar", "AMN": "Viking Amun", "SBK": "Viking Sobek", "VLH": "Viking Vilhjalm", "LFN": "Viking Lofn", "ATN": "Viking Aton", "PTA": "Viking Ptah", "THO": "Viking Thoth", "OSR": "Viking Osiris", "HAT": "Viking Hathor", "SEK": "Viking Sekhmet", "NGV": "Viking Ingvi", "ATL": "Viking Atla", "JRL": "Viking Jarl", "HRJ": "Viking Herja", "SKG": "Viking Skaga", "FJO": "Viking Fjolvar", "DAG": "Viking Dagur", "HVR": "Viking Hervor", "HON": "Viking Honir", "HID": "Viking Hild", "GSM": "Viking Gersemi", "ALS": "Viking Alsvin", "HNS": "Viking Hnoss", "RAN": "Viking Ran", "IDI": "Viking Idi", "SIG": "Viking Sigyn", "ELD": "Viking Eldir", "LIF": "Viking Lif", "FRS": "Viking Forseti", "HGR": "Viking Helgrim", "OSF": "Viking Osfrid", "ULR": "Viking Ullur", "HMM": "Viking Hemming", "TRG": "Viking Torgil", "GYD": "Viking Gyda", "SGN": "Viking Sigrun", "EIR": "Viking Eir", "MAN": "Viking Mani", "ROT": "Viking Rota", "MOD": "Viking Modi", "RGD": "Viking Radgrid", "HAK": "Viking Haki", "SKR": "Viking Skirnir", "ANB": "Viking Anubis", "BRM": "Viking Brahmaputra", "EGD": "Viking Egdir", "GFJ": "Viking Gefjon", "RND": "Viking Rinda", "VVE": "Viking Ve", "VAL": "Viking Vali", "LAG": "Viking Laga", "GYM": "Viking Gymir", "KDN": "Viking Kadlin", "FUL": "Viking Fulla", "GEB": "Viking Geb", "VRA": "Viking Ra", "TIR": "Viking Tir", "VIL": "Viking Vili", "MMR": "Viking Mimir", "SOL": "Viking Sol", "ENR": "Viking Einar", "RLF": "Viking Rolf", "BLD": "Viking Baldur", "SKD": "Viking Skadi", "MGN": "Viking Magni", "VDR": "Viking Vidar", "BRA": "Viking Bragi", "GNG": "Viking Ganges", "ANT": "MS Antares", "KVS": "Viking Kvasir"}}
VIKING_GROUP = {"Viking Kari": "Seine Longships", "Viking Fjorgyn": "Seine Longships", "Viking Nerthus": "Seine Longships", "Viking Skaga": "Seine Longships", "Viking Fjolvar": "Seine Longships", "Viking Radgrid": "Seine Longships", "Viking Helgrim": "Douro Longships", "Viking Osfrid": "Douro Longships", "Viking Hemming": "Douro Longships", "Viking Torgil": "Douro Longships", "Viking Gyda": "Douro Longships", "Viking Sol": "Douro Longships", "Viking Astrild": "Elbe Longships", "Viking Beyla": "Elbe Longships", "Viking Amun": "Viking Osiris Class (Nile)", "Viking Sobek": "Viking Osiris Class (Nile)", "Viking Aton": "Viking Osiris Class (Nile)", "Viking Ptah": "Viking Osiris Class (Nile)", "Viking Thoth": "Viking Osiris Class (Nile)", "Viking Osiris": "Viking Osiris Class (Nile)", "Viking Hathor": "Viking Osiris Class (Nile)", "Viking Sekhmet": "Viking Osiris Class (Nile)", "Viking Anubis": "Viking Osiris Class (Nile)", "Viking Geb": "Viking Osiris Class (Nile)", "Viking Mississippi": "Viking Mississippi", "Viking Ra": "Viking Ra", "MS Antares": "MS Antares", "Viking Saigon": "Viking Saigon", "Viking Tonle": "Viking Tonle", "Viking Brahmaputra": "Viking Brahmaputra & Ganges", "Viking Ganges": "Viking Brahmaputra & Ganges", "Viking Hlin": "Viking Longships", "Viking Heimdal": "Viking Longships", "Viking Hermod": "Viking Longships", "Viking Buri": "Viking Longships", "Viking Delling": "Viking Longships", "Viking Gullveig": "Viking Longships", "Viking Var": "Viking Longships", "Viking Egil": "Viking Longships", "Viking Tialfi": "Viking Longships", "Viking Kara": "Viking Longships", "Viking Halogi": "Viking Longships", "Viking Alruna": "Viking Longships", "Viking Tor": "Viking Longships", "Viking Aegir": "Viking Longships", "Viking Embla": "Viking Longships", "Viking Sjofn": "Viking Longships", "Viking Annar": "Viking Longships", "Viking Vilhjalm": "Viking Longships", "Viking Lofn": "Viking Longships", "Viking Ingvi": "Viking Longships", "Viking Atla": "Viking Longships", "Viking Jarl": "Viking Longships", "Viking Herja": "Viking Longships", "Viking Dagur": "Viking Longships", "Viking Hervor": "Viking Longships", "Viking Honir": "Viking Longships", "Viking Hild": "Viking Longships", "Viking Gersemi": "Viking Longships", "Viking Alsvin": "Viking Longships", "Viking Hnoss": "Viking Longships", "Viking Ran": "Viking Longships", "Viking Idi": "Viking Longships", "Viking Sigyn": "Viking Longships", "Viking Eldir": "Viking Longships", "Viking Lif": "Viking Longships", "Viking Forseti": "Viking Longships", "Viking Ullur": "Viking Longships", "Viking Sigrun": "Viking Longships", "Viking Eir": "Viking Longships", "Viking Mani": "Viking Longships", "Viking Rota": "Viking Longships", "Viking Modi": "Viking Longships", "Viking Haki": "Viking Longships", "Viking Skirnir": "Viking Longships", "Viking Egdir": "Viking Longships", "Viking Gefjon": "Viking Longships", "Viking Rinda": "Viking Longships", "Viking Ve": "Viking Longships", "Viking Vali": "Viking Longships", "Viking Laga": "Viking Longships", "Viking Gymir": "Viking Longships", "Viking Kadlin": "Viking Longships", "Viking Fulla": "Viking Longships", "Viking Tir": "Viking Longships", "Viking Vili": "Viking Longships", "Viking Mimir": "Viking Longships", "Viking Einar": "Viking Longships", "Viking Rolf": "Viking Longships", "Viking Baldur": "Viking Longships", "Viking Skadi": "Viking Longships", "Viking Magni": "Viking Longships", "Viking Vidar": "Viking Longships", "Viking Bragi": "Viking Longships", "Viking Kvasir": "Viking Longships"}


def normalize(data):
    for line, sailings in data['lines'].items():
        if not line.startswith('Viking'):
            continue
        table = VIKING_CODES['river' if 'River' in line else 'exp' if 'Exped' in line else 'ocean']
        for s in sailings:
            ship = table.get((s.get('code') or '')[:3])
            s['ship'] = ship or s.get('ship') or ''
            g = VIKING_GROUP.get(ship)
            if g and g != ship:
                s['group'] = g
    return data


def picks_by_ship(data):
    fetched = data.get('fetched', '')[:10]
    asof = dt.date.fromisoformat(fetched) if fetched else dt.date.today()
    asof_s = f"{asof:%b} {asof.day}, {asof.year}"
    out = {}
    normalize(data)
    for line, sailings in data['lines'].items():
        by = {}
        for s in sailings:
            by.setdefault(s.get('group') or s['ship'], []).append(s)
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
                              'ports': ports(s['ports']) + (' · on ' + s['ship'] if s.get('group') else '') + ' · fare for ' + ('an ' if cats[cat][0] in 'AEIOU' else 'a ') + cats[cat],
                              'price': f"${price:,}", 'badge': badge(d(s['start']), line, ship, s['name']),
                              'asof': f'Fora fare as of {asof_s}', 'pkg': s['id']})
                if len(picks) >= PER_SHIP:
                    break
            out[ship] = picks
    return asof_s, out


def main():
    data = json.load(open(SRC))
    asof_s, picks_all = picks_by_ship(data)
    virgin = {s['ship'] for s in data['lines'].get('Virgin Voyages', [])}
    report = {}
    for ship, picks in picks_all.items():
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
        if ship in virgin:
            h2 = h2.replace('<span style="font-size:13px;color:#555">per person</span>', '<span style="font-size:13px;color:#555">per sailor</span>')
        if n:
            open(fn, 'w').write(h2)
        report[ship] = f"{len(picks)} sailings" + ('' if n else ' (SAIL not found)')
    print(json.dumps(report, indent=0))


if __name__ == '__main__':
    main()
