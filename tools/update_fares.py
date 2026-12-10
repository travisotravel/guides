"""Turn a Fora fares export into data/fares.json for the live cruise guide.

Usage (from the repo root): python3 tools/update_fares.py traviso-fora-fares.json
The ship pages read data/fares.json when they load, so committing the new file
is all it takes to update the prices on the site.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fora_fares as F

src = sys.argv[1]
asof, picks = F.picks_by_ship(json.load(open(src)))
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(root, 'data'), exist_ok=True)
json.dump({'asof': asof, 'ships': picks}, open(os.path.join(root, 'data', 'fares.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('fares as of', asof, {k: len(v) for k, v in picks.items()})
