import re
import os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,'..','..'))
SRC=HERE+'/'+'cruise_source.html'
OUT=ROOT+'/preview-site/cruises/index.html'
s=open(SRC).read()

# ---- head
s=s.replace('<meta name="viewport" content="width=device-width, initial-scale=1">','<meta name="viewport" content="width=device-width, initial-scale=1">\n<meta name="robots" content="noindex">\n<link rel="icon" href="/preview-site/assets/img/icon.png">',1)

# ---- fonts and css in helmet
F='/preview-site/assets/fonts/'
faces=[('Lora',500,'normal','lora-latin-500-normal'),('Lora',600,'normal','lora-latin-600-normal'),('Lora',500,'italic','lora-latin-500-italic'),('Oswald',400,'normal','oswald-latin-400-normal'),('Oswald',500,'normal','oswald-latin-500-normal'),('Poppins',400,'normal','poppins-latin-400-normal'),('Poppins',500,'normal','poppins-latin-500-normal'),('Poppins',600,'normal','poppins-latin-600-normal')]
ff=''.join(f"@font-face{{font-family:'{a}';font-weight:{w};font-style:{st};font-display:swap;src:url({F}{f}.woff2) format('woff2')}}\n" for a,w,st,f in faces)
css=open(HERE+'/'+'cruise.css').read()
s=s.replace('<link href="https://fonts.googleapis.com/css2?family=Fjalla+One&amp;family=Roboto:wght@400;500;700&amp;display=swap" rel="stylesheet">\n<style>\n','<style>\n'+ff+css,1)
s=s.replace("body{margin:0;font-family:Roboto,Arial,sans-serif;color:#1b1b1b}","body{margin:0;font-family:'Poppins',Arial,sans-serif;color:#1C1A17;background:#FDFBF6}")

# ---- global type and palette swap for the rest of the page
s=s.replace("'Fjalla One',Arial,sans-serif","'Oswald','Arial Narrow',sans-serif")
s=s.replace("Roboto,Arial,sans-serif","'Poppins',Arial,sans-serif")
s=s.replace("background:#f5f3ef","background:#F9F3E3")
s=re.sub(r'(<section[^>]*?)background:#ffffff',r'\1background:#FDFBF6',s)

# ---- header
hdr=open(HERE+'/hdr.html').read()
hdr=hdr.replace('href="../','href="/preview-site/').replace('src="../','src="/preview-site/')
hdr=hdr.replace('href="#plan"','href="/preview-site/home/#plan"')
hdr=hdr.replace('href="https://guides.travisotravel.com/cruises/"','href="#top"')
promo='<div class="promo"><a href="/preview-site/home/#offers"><b>New Insider Offers:</b> up to two free nights at Rosewood Little Dix Bay, plus yacht and cruise perks →</a></div>\n'
s=re.sub(r'<div style="background:#302c2c;[^"]*">.*?</div>\n<header style=.*?</header>',lambda m:promo+hdr,s,count=1,flags=re.S)

# ---- hero + new intro sections
intro=open(HERE+'/'+'cruise_intro.html').read()
s=re.sub(r'<section class="hero".*?</section>',lambda m:intro,s,count=1,flags=re.S)

# ---- footer
foot=open(HERE+'/'+'cruise_footer.html').read()
s=re.sub(r'<footer style=.*?</footer>',lambda m:foot,s,count=1,flags=re.S)

# ---- component: hero values
hv=open(HERE+'/'+'cruise_herovals.js').read()
s=s.replace('  renderVals() {\n    const st = this.state;\n    const Q = [',hv+'  renderVals() {\n    const st = this.state;\n    const Q = [',1)
s=s.replace("return { ...this.sailVals(), questions, results,","return { ...this.sailVals(), ...this.heroVals(), questions, results,",1)
s=s.replace("fill: on ? '#161616' : '#ffffff', ink: on ? '#ffffff' : '#1b1b1b', border: on ? '#161616' : '#cfc9bd'","fill: on ? '#B18E56' : '#FFFDF8', ink: '#1C1A17', border: on ? '#B18E56' : '#D8D1C3'")
s=s.replace("fill: st.sOffer ? '#161616' : '#ffffff', ink: st.sOffer ? '#c9a24d' : '#1b1b1b'","fill: st.sOffer ? '#B18E56' : '#FFFDF8', ink: '#1C1A17'")
i=s.index('<template id="dc-tpl">'); j=s.index('</template>')
t=s[i:j].replace('background:#161616;color:#ffffff','background:#B18E56;color:#1C1A17').replace('border:1.5px solid #161616','border:1.5px solid #1C1A17')
s=s[:i]+t+s[j:]

s=re.sub(r'background:#B18E56;color:#1C1A17;border-radius:(14|18|22)px',r'background:#F9F3E3;color:#1C1A17;border:1px solid #EADFC6;border-radius:\1px',s)
for a,c in [('color:#c9a24d','color:#8A6420'),('color:#e8cf95','color:#8A6420'),('color:#e9e5dc','color:#5E584F'),('color:#d9d4ca','color:#5E584F'),
 ('background:#c9a24d;color:#161616','background:#B18E56;color:#1C1A17'),('background:#161616;color:#8A6420','background:#F2EADC;color:#1C1A17'),
 ("{ bg: '#161616', ink: '#c9a24d', weight: 500 }","{ bg: '#F2EADC', ink: '#1C1A17', weight: 600 }"),
 ("fill: on ? '#161616' : '#ffffff', ink: on ? '#ffffff' : (v ? '#1b1b1b' : '#999'), border: on ? '#161616' : '#e4e0d8'","fill: on ? '#B18E56' : '#FFFDF8', ink: v ? '#1C1A17' : '#999', border: on ? '#B18E56' : '#EADFC6'"),
 ("btnFill: open ? '#ffffff' : '#161616', btnInk: open ? '#161616' : '#ffffff'","btnFill: open ? '#FFFDF8' : '#161616', btnInk: open ? '#161616' : '#ffffff'"),
 ("cmpBox: inCmp(key) ? '#161616' : '#ffffff'","cmpBox: inCmp(key) ? '#B18E56' : '#ffffff'"),
 ('color:#161616;border:0;border-radius:999px','color:#1C1A17;border:0;border-radius:999px')]:
    s=s.replace(a,c)

k=s.index('>BROWSE BY CRUISE LINE<'); a=s.rindex('<section style="',0,k); s=s[:a]+'<section id="guides" style="'+s[a+len('<section style="'):]
s=s.replace('>THE PERFECT CRUISE FINDER<','>THE TRAVISO CRUISE FINDER<')

fs=open(HERE+'/'+'finder_section.html').read()
fi=s.index('<section id="finder"'); fj=s.index('</section>',fi)+len('</section>')
s=s[:fi]+fs+s[fj:]
fv=open(HERE+'/'+'finder_vals.js').read()
s=s.replace('  heroVals() {',fv+'  heroVals() {',1)
s=s.replace("return { ...this.sailVals(), ...this.heroVals(), questions, results,","return { ...this.sailVals(), ...this.heroVals(), ...this.finderVals(results), questions, results,",1)
assert 'finderVals(results)' in s
assert 'heroVals()' in s and 'class="tvh"' in s and 'class="top"' in s and 'tvf' in s

s=s.replace('<link rel="stylesheet" href="/assets/mobile.css?v=1">','<link rel="stylesheet" href="/assets/mobile.css?v=1">\n<link rel="stylesheet" href="/preview-site/assets/theme-b.css?v=6">',1)
s=s.replace('</body>','<script src="/preview-site/assets/theme-b.js?v=6"></script>\n</body>',1)

s=s.replace('<div style="display:flex;flex-wrap:wrap;gap:14px 24px;align-items:center;border:1px solid #e4e0d8;border-radius:12px;padding:16px 18px;background:#ffffff">','<div class="sailrow" style="display:flex;flex-wrap:wrap;gap:14px 24px;align-items:center;border:1px solid #e4e0d8;border-radius:12px;padding:16px 18px;background:#ffffff">',1)
s=s.replace('<div style="flex:1 1 100%;border-top:1px solid #e4e0d8;padding-top:18px;margin-top:4px;display:flex;flex-wrap:wrap;gap:24px 40px">','<div class="sailopen" style="flex:1 1 100%;border-top:1px solid #e4e0d8;padding-top:18px;margin-top:4px;display:flex;flex-wrap:wrap;gap:24px 40px">',1)
assert 'class="sailrow"' in s and 'class="sailopen"' in s

# ---- Design B type + chips across the whole page
s=s.replace("--serif:'Lora',Georgia,serif","--serif:'Fjalla One','Arial Narrow',sans-serif").replace("--cond:'Oswald','Arial Narrow',sans-serif","--cond:'Fjalla One','Arial Narrow',sans-serif")
s=s.replace("'Poppins'","'Roboto'").replace("'Oswald'","'Fjalla One'").replace("'Lora'","'Fjalla One'")
s=s.replace("fill: on ? '#B18E56' : '#FFFDF8', ink: '#1C1A17'","fill: on ? '#161616' : '#FFFDF8', ink: on ? '#ffffff' : '#1C1A17'")
s=s.replace("fill: on ? '#B18E56' : '#FFFDF8', ink: v ? '#1C1A17' : '#999'","fill: on ? '#161616' : '#FFFDF8', ink: on ? '#ffffff' : (v ? '#1C1A17' : '#999')")
s=s.replace("border: on ? '#B18E56'","border: on ? '#161616'")
s=s.replace("background:#B18E56;color:#1C1A17;border:0;border-radius:999px","background:#161616;color:#ffffff;border:0;border-radius:999px").replace("background:#B18E56;color:#1C1A17;text-decoration:none;border-radius:999px","background:#161616;color:#ffffff;text-decoration:none;border-radius:999px")
import os; os.makedirs(os.path.dirname(OUT),exist_ok=True)
open(OUT,'w').write(s); print('ok',len(s))
