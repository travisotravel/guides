"""Add a cruise quote form (id="plan"), a phone bottom bar and the lead script to every ship and fleet page.
Safe to run again: it replaces its own block."""
import os, re, html
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LINES = {'disney': 'Disney Cruise Line', 'royal-caribbean': 'Royal Caribbean', 'virgin': 'Virgin Voyages', 'explora': 'Explora Journeys',
         'amawaterways': 'AmaWaterways', 'viking': 'Viking', 'norwegian': 'Norwegian Cruise Line', 'silversea': 'Silversea',
         'oceania': 'Oceania Cruises', 'hx': 'HX Expeditions', 'ponant': 'Ponant', 'ritz-carlton': 'The Ritz-Carlton Yacht Collection',
         'seabourn': 'Seabourn', 'celebrity': 'Celebrity Cruises'}
CAL = 'https://calendar.app.google/tvFMJVp1KqiW3yre7'
CSS = ('<style>.tvq{background:#161616;color:#fff;padding:60px 48px}.tvq-g{max-width:1120px;margin:0 auto;display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:start}'
       '.tvq .ey{margin:0 0 8px;font:400 13px "Fjalla One",Arial,sans-serif;letter-spacing:.18em;text-transform:uppercase;color:#E9CF94}'
       '.tvq h2{margin:0 0 14px;font:400 clamp(28px,4vw,40px)/1.05 "Fjalla One",Arial,sans-serif;letter-spacing:.02em;text-transform:uppercase;color:#fff}'
       '.tvq p{margin:0 0 14px;color:#D9D1BF;font-size:16px;line-height:1.6}.tvq ul{margin:0 0 22px;padding:0;list-style:none}.tvq li{padding:6px 0 6px 26px;position:relative;color:#fff;font-size:15px}'
       '.tvq li:before{content:"\\2713";position:absolute;left:0;color:#E9CF94}.tvq .alt{color:#E9CF94;font:400 14px "Fjalla One",Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;text-decoration:none}'
       '.tvq form{display:flex;flex-wrap:wrap;gap:12px;background:#fff;color:#161616;border-radius:16px;padding:24px}'
       '.tvq input:not([type=checkbox]),.tvq textarea{width:100%;box-sizing:border-box;border:1px solid #DDD5C5;border-radius:10px;padding:13px 14px;font:16px Roboto,Arial,sans-serif;background:#fff;color:#161616}'
       '.tvq .half{flex:1 1 calc(50% - 6px)}.tvq button{width:100%;border:0;border-radius:999px;background:#161616;color:#fff;padding:15px 24px;font:400 15px "Fjalla One",Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;cursor:pointer}'
       '.tvq button:hover{background:#000}.tvq form p{color:#3d3a35}.tvmbar{display:none}'
       '@media(max-width:760px){.tvq{padding:44px 20px}.tvq-g{grid-template-columns:1fr;gap:26px}.tvq .half{flex-basis:100%}'
       '.tvmbar{display:flex;gap:10px;position:fixed;left:0;right:0;bottom:0;z-index:48;background:#fff;border-top:1px solid #e8e3da;padding:10px 14px;box-shadow:0 -6px 20px rgba(0,0,0,.08)}'
       '.tvmbar a{flex:1;text-align:center;border-radius:999px;padding:13px 10px;font:400 14px "Fjalla One",Arial,sans-serif;letter-spacing:.08em;text-transform:uppercase;text-decoration:none;border:1.5px solid #161616;color:#161616}'
       '.tvmbar a.s{background:#161616;color:#fff}body{padding-bottom:70px}.cchat,body.scrolled .cchat{top:auto!important;bottom:84px!important}}</style>')

def block(name, kind):
    n = html.escape(name)
    what = 'this ship' if kind == 'Ship' else 'this cruise line'
    return ('<!--tvq-->' + CSS +
     f'<section class="tvq" id="plan"><div class="tvq-g"><div><p class="ey">Plan with Traviso</p><h2>Get a quote on {n}</h2>'
     f'<p>Tell Ryan when you would like to sail and who is coming. He will reply personally with sailings, cabin options and any Traviso perks available on {what}, usually within one business day.</p>'
     '<ul><li>A personal reply from Ryan, not a booking engine</li><li>Traviso perks and amenities where available</li><li>Help choosing the right ship, cabin and dates</li></ul>'
     f'<a class="alt" href="{CAL}">Rather talk? Book a call with Ryan &rarr;</a></div>'
     f'<form class="f" data-kind="cruise request" data-dest="{n}" data-dest-label="{kind}">'
     '<input class="half" placeholder="Name"><input class="half" placeholder="Email*">'
     '<input data-label="When" placeholder="When would you like to sail?">'
     '<textarea rows="3" placeholder="Who is traveling, cabin type, anything else"></textarea>'
     '<button>Send my cruise request</button></form></div></section>'
     f'<div class="tvmbar"><a class="s" href="#plan">Get a quote</a><a href="{CAL}">Book a call</a></div><!--/tvq-->')

def run(root=ROOT, prefix=''):
    done = 0
    for line, lname in LINES.items():
        base = os.path.join(root, line)
        if not os.path.isdir(base): continue
        for d, _, files in os.walk(base):
            if 'index.html' not in files: continue
            p = os.path.join(d, 'index.html'); s = open(p, encoding='utf-8').read()
            if 'ship-header.css' not in s: continue
            s = re.sub(r'<!--tvq-->.*?<!--/tvq-->', '', s, flags=re.S)
            if os.path.abspath(d) == os.path.abspath(base):
                name, kind = lname, 'Cruise line'
            else:
                t = re.search(r'<title>(.*?)</title>', s, re.S)
                name = html.unescape(re.split(r'\s+(?:Deck Plans|Ship Guide)', t.group(1))[0]).strip() if t else line
                kind = 'Ship'
            b = block(name, kind)
            m = s.find('<section style="background:#f5f3ef;padding:56px 48px">')
            at = m if m > 0 else s.find('<footer')
            s = s[:at] + b + '\n' + s[at:]
            if 'assets/leads.js' not in s:
                s = s.replace('</body>', '<script src="/preview-site/assets/leads.js?v=5" defer></script></body>', 1)
            open(p, 'w', encoding='utf-8').write(s); done += 1
    print('quote form on', done, 'ship and fleet pages')

if __name__ == '__main__':
    run()
