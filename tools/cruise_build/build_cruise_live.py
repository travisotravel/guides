import re,subprocess
import os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,'..','..'))
subprocess.run(['python3',os.path.join(HERE,'build_cruise.py')],check=True)
s=open(ROOT+'/preview-site/cruises/index.html').read()
s=s.replace('<meta name="robots" content="noindex">\n','',1)
assert 'noindex' not in s
hdr=open(HERE+'/'+'header_live.html').read()
s=re.sub(r'<div class="promo">.*?</header>',lambda m:hdr,s,count=1,flags=re.S)
s=re.sub(r'<footer class="tvf">.*?</footer>',lambda m:open(HERE+'/'+'footer_live.html').read(),s,count=1,flags=re.S)
left=sorted(set(re.findall(r'href="(/preview-site/[^"]*)"',s)))
left=[l for l in left if '/assets/' not in l]
print('preview links left:',left)
open(ROOT+'/cruises/index.html','w').write(s); print('live ok',len(s))
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '..', 'site')); import add_ga; add_ga.run(); import add_social; add_social.run()
