"""Add the Google Analytics 4 tag to every live page (not preview-site/ or tools/). Safe to run again."""
import os, sys
GA = 'G-KPWMVK8EBD'
TAG = ('<!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>'
       '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
       "gtag('js',new Date());gtag('config','%s');</script>") % (GA, GA)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SKIP = {'preview-site', 'tools', '.git', 'node_modules', 'data'}

def run(root=ROOT):
    n = added = 0
    for d, dirs, files in os.walk(root):
        rel = os.path.relpath(d, root)
        if rel.split(os.sep)[0] in SKIP:
            dirs[:] = []; continue
        for f in files:
            if not f.endswith('.html'): continue
            p = os.path.join(d, f); s = open(p, encoding='utf-8').read(); n += 1
            if GA in s or '<head' not in s: continue
            i = s.find('>', s.find('<head')) + 1
            open(p, 'w', encoding='utf-8').write(s[:i] + TAG + s[i:]); added += 1
    print(f'GA tag: {added} pages updated, {n} pages checked')

if __name__ == '__main__':
    run()
