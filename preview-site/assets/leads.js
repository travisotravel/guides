/* Traviso lead forms: sends every website form to Ryan through EmailJS (same account as the cruise quotes)
   and, when someone opts in, adds them to the Traviso Insider List in Mailchimp. */
(function () {
  var EJ = { serviceId: 'service_ihqi2ik', template: 'template_udmhqif', publicKey: 'AZ4sfiymzNW7lABn6' };
  var MC = 'https://fora.us6.list-manage.com/subscribe/post?u=8cb3670fca93c5d9921ad3644&id=0fb28e7544&f_id=00eb19e0f0'; // Traviso Travel audience
  var esc = function (t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\n/g, '<br>'); };
  var now = function () { return new Date().toLocaleString('en-US', { timeZone: 'America/New_York', dateStyle: 'medium', timeStyle: 'short' }) + ' ET'; };

  function mailchimp(email, name) {
    if (!MC || !email) return;
    var cb = 'mc' + Date.now(), s = document.createElement('script'), parts = String(name || '').trim().split(/\s+/);
    window[cb] = function () { delete window[cb]; s.remove(); };
    s.src = MC.replace('/post?', '/post-json?') + '&EMAIL=' + encodeURIComponent(email) + '&FNAME=' + encodeURIComponent(parts[0] || '') +
      '&LNAME=' + encodeURIComponent(parts.slice(1).join(' ')) + '&c=' + cb;
    document.body.appendChild(s);
  }

  // kind: short label ("Trip request"); fields: [[label, value], …]
  function sendLead(kind, name, email, fields, extra) {
    var page = document.title.replace(/\s*[|·–-].*$/, '') || location.pathname;
    var rows = fields.filter(function (f) { return f[1] && String(f[1]).trim(); }).map(function (f) {
      return '<tr><td style="padding:8px 14px 8px 0;vertical-align:top;color:#8a6d2c;font-family:Arial,sans-serif;font-size:12px;letter-spacing:.08em;text-transform:uppercase;white-space:nowrap">' + esc(f[0]) +
        '</td><td style="padding:8px 0;font-family:Arial,sans-serif;font-size:15px;line-height:1.5;color:#1d1d1b">' + esc(f[1]) + '</td></tr>';
    }).join('');
    var details = '<table style="border-collapse:collapse;width:100%">' + rows +
      '<tr><td style="padding:8px 14px 8px 0;color:#8a6d2c;font-family:Arial,sans-serif;font-size:12px;letter-spacing:.08em;text-transform:uppercase">Page</td><td style="padding:8px 0;font-family:Arial,sans-serif;font-size:15px"><a href="' + esc(location.href) + '">' + esc(page) + '</a></td></tr></table>';
    var who = name || email;
    var p = Object.assign({
      subject_line: 'New ' + kind + ': ' + (name ? name + ' (' + email + ')' : email),
      lead_label: kind.toUpperCase(),
      headline: kind === 'Insider List signup' ? who + ' joined the Insider List' : who + ' sent a ' + kind.toLowerCase(),
      lead_name: name || '(no name)', lead_email: email, requested_at: now(),
      details_html: details,
      footer_note: 'Sent from ' + page + ' on travisotravel.com.'
    }, extra || {});
    return fetch('https://api.emailjs.com/api/v1.0/email/send', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ service_id: EJ.serviceId, template_id: EJ.template, user_id: EJ.publicKey, template_params: p })
    }).then(function (r) { if (!r.ok) throw new Error('send'); track(kind, extra && extra.lead_type); });
  }

  // Google Analytics: every lead that reaches Ryan is counted (generate_lead / sign_up).
  function track(kind, type) {
    if (typeof window.gtag !== 'function') return;
    if (kind === 'Insider List signup') window.gtag('event', 'sign_up', { method: 'Insider List' });
    else window.gtag('event', 'generate_lead', { lead_type: type || kind, page_title: document.title.replace(/\s*[|·–-].*$/, '') });
  }

  // Wires a form: collect() returns {kind, name, email, fields, optIn}; done() shows the thank-you.
  function wire(form, collect, done) {
    if (!form || form.__tv) return; form.__tv = 1;
    var hp = document.createElement('input'); hp.name = 'company_website'; hp.tabIndex = -1; hp.autocomplete = 'off';
    hp.setAttribute('aria-hidden', 'true'); hp.style.cssText = 'position:absolute;left:-9999px;width:1px;height:1px;opacity:0';
    form.appendChild(hp);
    form.addEventListener('submit', function (e) {
      e.preventDefault(); e.stopImmediatePropagation();
      if (hp.value) { done(form); return; } // a bot filled the hidden field
      var d = collect(form), btn = form.querySelector('button[type=submit],button:not([type])'), err = form.querySelector('.tv-err');
      if (!d.email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(d.email)) { show('Please add a valid email so Ryan can reply.'); return; }
      if (btn) { btn.disabled = true; btn.dataset.t = btn.textContent; btn.textContent = 'Sending…'; }
      if (d.optIn) mailchimp(d.email, d.name);
      sendLead(d.kind, d.name, d.email, d.fields || []).then(function () { done(form); }).catch(function () {
        if (btn) { btn.disabled = false; btn.textContent = btn.dataset.t; }
        show('Sorry, that didn’t send. Please try again, or email Ryan.Ali@fora.travel.');
      });
      function show(m) {
        if (!err) { err = document.createElement('p'); err.className = 'tv-err'; err.style.cssText = 'color:#A3342B;font-size:14px;margin:10px 0 0;width:100%'; form.appendChild(err); }
        err.textContent = m;
      }
    }, true);
  }
  var val = function (f, sel) { var el = f.querySelector(sel); return el ? el.value.trim() : ''; };
  var byId = function (id) { var el = document.getElementById(id); return el ? el.value.trim() : ''; };

  function init() {
    // Home: trip request
    wire(document.getElementById('planForm'), function (f) {
      var chk = f.querySelector('.chk input[type=checkbox]');
      return { kind: 'trip request', name: byId('fName'), email: byId('fEmail'), optIn: chk && chk.checked,
        fields: [['Name', byId('fName')], ['Email', byId('fEmail')], ['Phone', byId('fPhone')], ['Budget pp', byId('fBudget')], ['Their trip', byId('fTrip')], ['Insider List', chk && chk.checked ? 'Yes, opted in' : 'No']] };
    }, function (f) { f.style.display = 'none'; var t = document.getElementById('thanks'); if (t) t.style.display = 'block'; });
    // Home: Insider List
    wire(document.getElementById('ilForm'), function () {
      return { kind: 'Insider List signup', name: '', email: byId('ilE'), optIn: true, fields: [['Email', byId('ilE')]] };
    }, function (f) { f.style.display = 'none'; var t = document.getElementById('ilOk'); if (t) t.style.display = 'block'; });
    // Destination guides: trip request
    [].forEach.call(document.querySelectorAll('form.f'), function (form) {
      form.removeAttribute('onsubmit');
      var b = form.querySelector('button'); if (b && !b.type) b.type = 'submit'; if (b) b.setAttribute('type', 'submit');
      var ins = form.querySelectorAll('input:not([name=company_website]):not([data-label]):not(.tv-opt)');
      if (ins[0]) { ins[0].autocomplete = 'name'; ins[0].setAttribute('aria-label', 'Name'); }
      if (ins[1]) { ins[1].type = 'email'; ins[1].required = true; ins[1].autocomplete = 'email'; ins[1].setAttribute('aria-label', 'Email'); }
      if (!form.querySelector('input.tv-opt') && b) {
        var lab = document.createElement('label'); lab.className = 'tv-optl';
        lab.style.cssText = 'font-weight:400;text-transform:none;letter-spacing:0;display:flex;gap:8px;align-items:flex-start;font-size:13px;line-height:1.45;color:inherit;opacity:.85;margin:2px 0 4px;cursor:pointer;width:100%';
        lab.innerHTML = '<input type="checkbox" class="tv-opt" style="width:auto;margin:3px 0 0;flex:none"> <span>Also send me the Traviso Insider List: hotel perks and travel offers. Unsubscribe anytime.</span>';
        form.insertBefore(lab, b);
      }
      var h1 = document.querySelector('h1');
      wire(form, function (f) {
        var i = f.querySelectorAll('input:not([name=company_website]):not([data-label]):not(.tv-opt)'), name = i[0] ? i[0].value.trim() : '', email = i[1] ? i[1].value.trim() : '';
        var dest = f.getAttribute('data-dest') || (h1 ? h1.textContent.trim() : ''), opt = f.querySelector('input.tv-opt');
        var more = [].map.call(f.querySelectorAll('[data-label]'), function (el) { return [el.getAttribute('data-label'), el.value.trim()]; });
        return { kind: f.getAttribute('data-kind') || 'trip request', name: name, email: email, optIn: !!(opt && opt.checked),
          fields: [['Name', name], ['Email', email], [f.getAttribute('data-dest-label') || 'Destination', dest]].concat(more).concat([['Their trip', val(f, 'textarea')], ['Insider List', opt && opt.checked ? 'Yes, opted in' : 'No']]) };
      }, function (f) {
        f.innerHTML = '<div style="padding:22px;border-radius:10px;background:#F9F3E3;border:1px solid #E8D5A8"><b style="font:400 20px \'Fjalla One\',Arial,sans-serif;text-transform:uppercase;letter-spacing:.04em">Thank you!</b><p style="margin:8px 0 0">Your request is on its way to Ryan. He’ll reply personally, usually within one business day.</p></div>';
      });
    });
  }
  window.TravisoLeads = { send: sendLead, wire: wire, mailchimp: mailchimp };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
