"""Add the Google Analytics 4 tag to every live page (not preview-site/ or tools/). Safe to run again."""
import os, sys
GA = 'G-KPWMVK8EBD'
OLD_TAG = ('<!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>'
       '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
       "gtag('js',new Date());gtag('config','%s');</script>") % (GA, GA)
# Lead clicks: Book a call, Book direct, intake form, email, phone, travel insurance
CLICKS = ("<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a||typeof gtag!=='function')return;"
          "var h=a.href,n=/calendar\\.app\\.google/.test(h)?'book_call_click':/go\\.travisotravel\\.com\\/book/.test(h)?'book_direct_click':"
          "/go\\.travisotravel\\.com\\/intake/.test(h)?'intake_click':/^mailto:/.test(h)?'email_click':/^tel:/.test(h)?'phone_click':/withfaye\\.com/.test(h)?'insurance_click':'';"
          "if(n)gtag('event',n,{link_text:(a.textContent||'').trim().slice(0,80),link_url:h.split('?')[0]});},true);</script>")
TAG = '<!--tvga-->' + OLD_TAG + CLICKS + '<!--/tvga-->'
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
            import re as _re
            t = _re.sub(r'<!--tvga-->.*?<!--/tvga-->', '', s, flags=_re.S)
            # also clear a block whose closing marker went missing, so the click tracker is never added twice
            t = t.replace('<!--tvga-->', '').replace('<!--/tvga-->', '').replace(OLD_TAG, '').replace(CLICKS, '')
            if '<head' not in t: continue
            i = t.find('>', t.find('<head')) + 1
            t = t[:i] + TAG + t[i:]
            if t != s:
                open(p, 'w', encoding='utf-8').write(t); added += 1
    print(f'GA tag: {added} pages updated, {n} pages checked')

if __name__ == '__main__':
    run()
