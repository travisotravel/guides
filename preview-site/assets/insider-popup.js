/* "Want in?" Insider List popup (Dec 2026).
   Shows once, after 25 seconds or half the page, never over another window or while someone is filling in a form.
   Closed: stays away 30 days. Joined: never again. Preview any time with ?popup=1 */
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
    '@media(max-width:760px){.ip{align-items:flex-end;padding:0}.ip-c{border-radius:16px 16px 0 0;max-height:88vh}.ip-p{display:none}.ip-b{padding:30px 20px 24px;gap:18px}.ip h2{font-size:40px!important}}';
  function build() {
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
      var c = e.target.closest('[data-cruise]'); if (c) { e.preventDefault(); back = null; close(); location.hash = '#cruises'; }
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
  function open() {
    if (shown || !ready) return;
    if (busy()) { setTimeout(open, 8000); return; }
    shown = true; build(); back = document.activeElement; box.classList.add('on'); document.body.style.overflow = 'hidden';
    box.querySelector('.ip-c').focus({ preventScroll: true }); ga('insider_popup_view');
  }
  function close() {
    box.classList.remove('on'); document.body.style.overflow = '';
    var s = get(); if (!s.joined) set({ closed: Date.now() });
    if (back && back.focus) back.focus({ preventScroll: true });
  }
  function submit(e) {
    e.preventDefault();
    var f = e.target, em = f.querySelector('input').value.trim(), er = f.querySelector('.e'), b = f.querySelector('.ip-g');
    var likes = [].map.call(f.querySelectorAll('.ip-i [aria-pressed=true]'), function (x) { return x.textContent; });
    function bad(t) { er.textContent = t; er.hidden = false; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(em)) { bad('Please check your email address.'); f.querySelector('input').focus(); return; }
    er.hidden = true; b.disabled = true; b.textContent = 'One second…';
    var L = window.TravisoLeads;
    if (!L) { b.disabled = false; b.textContent = 'I’m in'; bad('Sorry, that didn’t go through. Please try again.'); return; }
    L.mailchimp(em, '');
    L.send('Insider List signup', '', em, [['Email', em], ['Interested in', likes.join(', ') || 'No preference picked'], ['Signed up from', 'Want in? popup']], { optIn: true }).then(done, function () { b.disabled = false; b.textContent = 'I’m in'; bad('Sorry, that didn’t go through. Please try again.'); });
    function done() {
      set({ joined: Date.now() });
      f.innerHTML = '<h2 id="ipT" tabindex="-1">You’re in.</h2><p>I’ll send you the good ones. Want a head start?</p><p style="display:flex;flex-wrap:wrap;gap:12px"><a class="ip-g" href="/insider-offers/">See this week’s offers</a><a class="ip-g t" href="/cruises/" data-cruise>Find my cruise</a></p>';
      f.querySelector('h2').focus();
    }
  }
  function arm() {
    var s = get();
    if (!q && (s.joined || (s.closed && Date.now() - s.closed < 30 * DAY))) return;
    ready = true;
    if (q) { setTimeout(open, 400); return; }
    setTimeout(open, 25000);
    addEventListener('scroll', function half() { if (scrollY + innerHeight > document.documentElement.scrollHeight * 0.5) { removeEventListener('scroll', half); open(); } }, { passive: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', arm); else arm();
})();
