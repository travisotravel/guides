/* "Want in?" Insider List popup (Dec 2026, v2: every page + minimized tab).
   Opens once, after 15 seconds, 40% of the page, or when a desktop visitor heads for the tab bar; never over
   another window or while someone is filling in a form. Closed: it shrinks to a small "Insider deals" tab in the
   corner (tap to reopen), and the big popup stays away 14 days. Joined: popup and tab never show again.
   Preview any time with ?popup=1 */
(function () {
  var KEY = 'tvInsider', DAY = 864e5, q = /[?&]popup=1/.test(location.search), ready = false, shown = false, back = null, box;
  function get() { try { return JSON.parse(localStorage.getItem(KEY) || 'null') || {}; } catch (e) { return {}; } }
  function set(o) { try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {} }
  function ga(n, p) { try { if (typeof gtag === 'function') gtag('event', n, p || {}); } catch (e) {} }
  var css = '.ip{position:fixed;inset:0;z-index:120;display:none;align-items:center;justify-content:center;padding:20px;background:rgba(10,14,16,.66);font:17px/1.5 Roboto,system-ui,sans-serif;color:#161616}.ip.on{display:flex}' +
    '.ip-c{position:relative;width:min(1000px,100%);max-height:94vh;overflow:auto;background:#F5EDDB;border-radius:8px;display:flex}' +
    '.ip-p{flex:0 0 39%;background:#12304a url(/preview-site/home/img/ryan-lake-tall.webp) 45% 50%/cover}' +
    '.ip-b{flex:1 1 0;min-width:0;padding:48px 44px 36px;display:flex;flex-direction:column;gap:20px}' +
    '.ip h2{font:400 54px/1.1 "Fjalla One","Arial Narrow",sans-serif!important;text-transform:uppercase;margin:0;color:#161616;letter-spacing:.01em}.ip p{margin:0}.ip .m{font-weight:500;margin-bottom:10px}' +
    '.ip-i{display:flex;flex-wrap:wrap;gap:8px}.ip-i button{min-height:46px;padding:0 14px;border-radius:999px;border:1px solid #161616;background:transparent;color:#161616;font:400 15px "Fjalla One","Arial Narrow",sans-serif;letter-spacing:.04em;text-transform:uppercase;cursor:pointer}.ip-i button[aria-pressed=true]{background:#161616;color:#F5EDDB}' +
    '.ip label{font-weight:500;display:block}.ip input[type=email]{display:block;width:100%;margin-top:6px;font:17px Roboto,sans-serif;padding:14px;min-height:52px;border:1px solid #8D8679;border-radius:6px;background:#fff;color:#161616;box-sizing:border-box}' +
    '.ip-g{min-height:54px;padding:0 26px;border:0;border-radius:999px;background:#161616;color:#fff;font:400 16px "Fjalla One","Arial Narrow",sans-serif;letter-spacing:.1em;text-transform:uppercase;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;text-decoration:none}.ip-g:hover{background:#8A6D2C}.ip-g.t{background:#115E67}.ip-g:disabled{opacity:.6}' +
    '.ip .f{font-size:14px;color:#5E584F}.ip .e{color:#A3342B;font-size:15px}.ip-x{position:absolute;right:8px;top:8px;width:46px;height:46px;border:0;background:none;font:300 32px/1 Roboto,sans-serif;color:#161616;cursor:pointer}.ip h2:focus{outline:0}.ip :focus-visible{outline:3px solid #C9A24D;outline-offset:2px}' +
    '.ip-tab{position:fixed;left:16px;bottom:16px;z-index:110;display:flex;align-items:center;gap:2px;background:#161616;color:#F5EDDB;border-radius:999px;box-shadow:0 6px 20px rgba(0,0,0,.22);font:400 14px "Fjalla One","Arial Narrow",sans-serif;letter-spacing:.08em;text-transform:uppercase;animation:ipIn .35s ease-out}' +
    '.ip-tab button{border:0;background:none;color:inherit;font:inherit;letter-spacing:inherit;text-transform:inherit;cursor:pointer;min-height:44px}.ip-tab .o{padding:0 6px 0 18px}.ip-tab .o b{color:#C9A24D;font-weight:400;margin-right:6px}.ip-tab .c{width:40px;font:300 20px/1 Roboto,sans-serif;opacity:.7}.ip-tab .c:hover{opacity:1}' +
    '@keyframes ipIn{from{transform:translateY(12px);opacity:0}to{transform:none;opacity:1}}' +
    '@media(max-width:760px){.ip-tab{left:12px;bottom:12px;font-size:13px}.ip{align-items:flex-end;padding:0}.ip-c{border-radius:16px 16px 0 0;max-height:88vh}.ip-p{display:none}.ip-b{padding:30px 20px 24px;gap:18px}.ip h2{font-size:40px!important}}';
  var built = false, tab = null;
  function fonts() { if (document.querySelector('link[href*="Fjalla+One"]')) return; var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=Fjalla+One&family=Roboto:wght@300;400;500&display=swap'; document.head.appendChild(l); }
  function leads(cb) { if (window.TravisoLeads) return cb(); var x = document.querySelector('script[src*="assets/leads.js"]'); if (!x) { x = document.createElement('script'); x.src = '/preview-site/assets/leads.js?v=6'; document.head.appendChild(x); } x.addEventListener('load', cb); x.addEventListener('error', cb); setTimeout(cb, 4000); }
  function build() {
    if (built) return; built = true; fonts();
    var s = document.createElement('style'); s.textContent = css; document.head.appendChild(s);
    box = document.createElement('div'); box.className = 'ip'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-labelledby', 'ipT');
    box.innerHTML = '<div class="ip-c" tabindex="-1" style="outline:0"><div class="ip-p" role="img" aria-label="Ryan Ali on a classic wooden boat"></div><form class="ip-b" novalidate>' +
      '<div><h2 id="ipT">Want in?</h2><p style="margin-top:10px">Insider hotel deals and cruise specials, hand-picked by me and sent straight to you.</p></div>' +
      '<div><p class="m">What are you into? Pick as many as you like.</p><div class="ip-i" role="group" aria-label="Interests"><button type="button" aria-pressed="false">Hotels &amp; resorts</button><button type="button" aria-pressed="false">Cruises</button><button type="button" aria-pressed="false">Family trips</button><button type="button" aria-pressed="false">Custom trips</button></div></div>' +
      '<label>Email<input type="email" autocomplete="email" placeholder="you@email.com"></label>' +
      '<p class="e" role="alert" hidden></p><button class="ip-g" type="submit">I’m in</button><p class="f">You’re joining the Traviso Insider List. Unsubscribe anytime.</p></form>' +
      '<button type="button" class="ip-x" aria-label="Close">×</button></div>';
    document.body.appendChild(box);
    box.addEventListener('click', function (e) {
      var i = e.target.closest('.ip-i button');
      if (i) { i.setAttribute('aria-pressed', i.getAttribute('aria-pressed') !== 'true'); return; }
      if (e.target === box || e.target.closest('.ip-x')) close();
      var c = e.target.closest('[data-cruise]'); if (c && document.getElementById('cruises')) { e.preventDefault(); back = null; close(); location.hash = '#cruises'; }
    });
    box.querySelector('form').addEventListener('submit', submit);
    document.addEventListener('keydown', function (e) {
      if (!box.classList.contains('on')) return;
      if (e.key === 'Escape') { close(); return; }
      if (e.key !== 'Tab') return;
      var f = [].filter.call(box.querySelectorAll('button,input,a[href]'), function (x) { return x.offsetParent; }), a = f[0], z = f[f.length - 1];
      if (e.shiftKey && (document.activeElement === a || !/^(BUTTON|INPUT|A)$/.test(document.activeElement.tagName))) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
    });
  }
  function busy() { var a = document.activeElement; return document.querySelector('.ov.on') || (a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)); }
  function show(how) {
    build(); hideTab(); back = document.activeElement; box.classList.add('on'); document.body.style.overflow = 'hidden';
    box.querySelector('.ip-c').focus({ preventScroll: true }); ga('insider_popup_view', { trigger: how, page_path: location.pathname });
  }
  function open(how) {
    if (shown || !ready) return;
    if (busy()) { setTimeout(function () { open(how); }, 8000); return; }
    shown = true; show(typeof how === 'string' ? how : 'timer');
  }
  function close() {
    box.classList.remove('on'); document.body.style.overflow = '';
    var s = get(); if (!s.joined) { s.closed = Date.now(); set(s); showTab(); }
    if (back && back.focus) back.focus({ preventScroll: true });
  }
  function hideTab() { if (tab) { tab.remove(); tab = null; } }
  function showTab() {
    var s = get(); if (tab || s.joined || s.tabOff && Date.now() - s.tabOff < 3 * DAY) return;
    build(); tab = document.createElement('div'); tab.className = 'ip-tab';
    tab.innerHTML = '<button type="button" class="o" aria-label="Open the Traviso Insider List signup"><b>✦</b>Insider deals</button><button type="button" class="c" aria-label="Hide">×</button>';
    tab.querySelector('.o').addEventListener('click', function () { ga('insider_tab_click'); show('tab'); });
    tab.querySelector('.c').addEventListener('click', function () { var t = get(); t.tabOff = Date.now(); set(t); hideTab(); });
    document.body.appendChild(tab); lift();
  }
  function lift() {
    if (!tab) return; var off = 0;
    [8, innerWidth / 2, innerWidth - 8].forEach(function (x) {
      document.elementsFromPoint(x, innerHeight - 3).forEach(function (el) {
        if (tab.contains(el)) return;
        for (var n = el; n && n !== document.body; n = n.parentElement) {
          var cs = getComputedStyle(n); if (cs.position === 'fixed' || cs.position === 'sticky') { var r = n.getBoundingClientRect(); if (r.bottom >= innerHeight - 4 && r.height < innerHeight / 3) off = Math.max(off, innerHeight - r.top); break; }
        }
      });
    });
    tab.style.bottom = (off ? off + 10 : (innerWidth <= 760 ? 12 : 16)) + 'px';
  }
  addEventListener('resize', function () { lift(); });
  function submit(e) {
    e.preventDefault();
    var f = e.target, em = f.querySelector('input').value.trim(), er = f.querySelector('.e'), b = f.querySelector('.ip-g');
    var likes = [].map.call(f.querySelectorAll('.ip-i [aria-pressed=true]'), function (x) { return x.textContent; });
    function bad(t) { er.textContent = t; er.hidden = false; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(em)) { bad('Please check your email address.'); f.querySelector('input').focus(); return; }
    er.hidden = true; b.disabled = true; b.textContent = 'One second…';
    leads(function go() { if (go.d) return; go.d = 1;
    var L = window.TravisoLeads;
    if (!L) { b.disabled = false; b.textContent = 'I’m in'; bad('Sorry, that didn’t go through. Please try again.'); return; }
    L.mailchimp(em, '');
    L.send('Insider List signup', '', em, [['Email', em], ['Interested in', likes.join(', ') || 'No preference picked'], ['Signed up from', 'Want in? popup on ' + location.pathname]], { optIn: true }).then(done, function () { b.disabled = false; b.textContent = 'I’m in'; bad('Sorry, that didn’t go through. Please try again.'); });
    });
    function done() {
      set({ joined: Date.now() }); hideTab(); ga('insider_signup', { page_path: location.pathname });
      f.innerHTML = '<h2 id="ipT" tabindex="-1">You’re in.</h2><p>I’ll send you the good ones. Want a head start?</p><p style="display:flex;flex-wrap:wrap;gap:12px"><a class="ip-g" href="/insider-offers/">See this week’s offers</a><a class="ip-g t" href="/cruises/" data-cruise>Find my cruise</a></p>';
      f.querySelector('h2').focus();
    }
  }
  function arm() {
    var s = get();
    if (/^\/(dashboard|tools|portal)\b/.test(location.pathname)) return;
    if (!q && s.joined) return;
    ready = true;
    if (q) { setTimeout(function () { open('preview'); }, 400); return; }
    if (s.closed && Date.now() - s.closed < 14 * DAY) { setTimeout(showTab, 1500); return; }
    setTimeout(function () { open('timer'); }, 15000);
    addEventListener('scroll', function part() { if (scrollY + innerHeight > document.documentElement.scrollHeight * 0.4) { removeEventListener('scroll', part); open('scroll'); } }, { passive: true });
    if (matchMedia('(pointer:fine)').matches) document.addEventListener('mouseout', function exit(e) { if (!e.relatedTarget && e.clientY <= 0) { document.removeEventListener('mouseout', exit); open('exit'); } });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', arm); else arm();
})();
