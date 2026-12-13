"""Check destination guide specs: python3 tools/site/check_spec.py [slug ...]  (no args = all)"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ATLAS = {g['properties']['name'] for g in json.load(open(os.path.join(ROOT, 'preview-site/assets/map/countries-110m.json')))['objects']['countries']['geometries']}
PID = re.compile(r'^photo-\d{10,13}-[0-9a-f]{6,14}$')
REGIONS = {'Europe', 'Africa & Middle East', 'Asia & Pacific', 'The Americas', 'Polar'}
BANNED = re.compile(r"\b(nestled|hidden gem|breathtaking|paradise|I stayed|Ryan's favorite|we loved)\b", re.I)


def check(path):
    p, errs = json.load(open(path)), []
    need = ['slug', 'name', 'short', 'eyebrow', 'region', 'map', 'title', 'meta_description', 'og_description', 'ld_description',
            'attractions', 'hero', 'lede', 'about', 'tips', 'glance', 'regions', 'when_intro', 'seasons', 'itineraries', 'hotels',
            'ports', 'faq', 'photo_credits']
    errs += [f'missing {k}' for k in need if k not in p]
    if errs:
        return errs
    if os.path.basename(path) != p['slug'] + '.json': errs.append('file name must be <slug>.json')
    if p['region'] not in REGIONS: errs.append('bad region')
    for c in p['map'].get('countries', []):
        if c not in ATLAS: errs.append(f'map country not in atlas: {c}')
    if not (-90 <= p['map']['lat'] <= 90 and -180 <= p['map']['lng'] <= 180): errs.append('bad map lat/lng')
    if len(p['tips']) != 3: errs.append('need 3 tips')
    if len(p['glance']) != 7: errs.append('need 7 glance rows')
    if len(p['regions']) != 6: errs.append('need 6 regions')
    if len(p['seasons']) not in (4, 5): errs.append('need 4 or 5 seasons')
    if len(p['itineraries']) != 3: errs.append('need 3 itineraries')
    if len(p['hotels']) != 3: errs.append('need 3 hotels')
    if len(p['faq']) != 3: errs.append('need 3 faq')
    if not 120 <= len(p['meta_description']) <= 170: errs.append(f'meta_description length {len(p["meta_description"])}')
    photos = [p['hero']] + [r['photo'] for r in p['regions']] + [i['photo'] for i in p['itineraries']]
    for ph in photos:
        if not PID.match(ph): errs.append(f'bad photo id {ph}')
    if len(set(photos)) != len(photos): errs.append('photos must all be different')
    for it in p['itineraries']:
        if not 2 <= len(it['points']) <= 6: errs.append(f'itinerary {it["title"]}: 2-6 points')
        for pt in it['points']:
            if len(pt) != 3 or not (-90 <= pt[0] <= 90 and -180 <= pt[1] <= 180): errs.append(f'bad point {pt}')
    text = json.dumps(p, ensure_ascii=False)
    m = BANNED.search(text)
    if m: errs.append(f'banned phrase: {m.group(0)}')
    if not p['photo_credits']: errs.append('photo_credits empty')
    return errs


if __name__ == '__main__':
    files = [os.path.join(ROOT, 'tools/site/specs', s + '.json') for s in sys.argv[1:]] or sorted(glob.glob(os.path.join(ROOT, 'tools/site/specs/*.json')))
    bad = 0
    for f in files:
        errs = check(f)
        print(('OK   ' if not errs else 'FAIL ') + os.path.basename(f) + ('' if not errs else ': ' + '; '.join(errs)))
        bad += bool(errs)
    sys.exit(1 if bad else 0)
