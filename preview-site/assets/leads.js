/* Traviso lead forms: sends every website form to Ryan through EmailJS (same account as the cruise quotes)
   and, when someone opts in, adds them to the Traviso Insider List in Mailchimp. */
(function () {
  var EJ = { serviceId: 'service_ihqi2ik', template: 'template_udmhqif', reply: 'template_zp5kmuk', publicKey: 'AZ4sfiymzNW7lABn6' };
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


  // ---- Branded email to the visitor (EmailJS template "Website reply to visitor": To {{to_email}}, subject {{subject_line}}, body {{{email_html}}})
  var GOLD = '#8a6d2c', INK = '#1d1d1b', LINE = '#e6dfcf', F = 'Arial,Helvetica,sans-serif', SERIF = 'Georgia,serif';
  var UTM = 'utm_source=traviso&utm_medium=email&utm_campaign=auto_reply';
  var u = function (path) { return 'https://travisotravel.com' + path + (path.indexOf('?') < 0 ? '?' : '&') + UTM; };
  var CAL = 'https://calendar.app.google/tvFMJVp1KqiW3yre7', INTAKE = 'https://go.travisotravel.com/intake/YvxUV78ZBy', BOOK = 'https://go.travisotravel.com/book';
  function sec(label, inner) {
    return '<tr><td style="padding:22px 32px 0"><div style="font-family:' + F + ';font-size:11px;letter-spacing:.16em;color:' + GOLD + ';text-transform:uppercase;margin:0 0 8px">' + label + '</div>' + inner + '</td></tr>';
  }
  function btn(href, text) {
    return '<a href="' + href + '" style="display:inline-block;background:' + INK + ';color:#ffffff;text-decoration:none;font-family:' + F + ';font-size:13px;letter-spacing:.12em;text-transform:uppercase;padding:13px 24px;border-radius:30px">' + text + '</a>';
  }
  var P = function (t) { return '<p style="margin:0 0 12px;font-family:' + F + ';font-size:15px;line-height:1.6;color:' + INK + '">' + t + '</p>'; };
  var OFFER_CRUISE = 'Book with me and you also get $250 onboard credit, free excursion and flight coordination, a free itinerary review, and free repricing if the fare drops.';
  var OFFER_TRIP = 'New clients never pay a planning fee, and at partner hotels I add perks like daily breakfast, a property credit and upgrades when available. On your first cruise with me: $250 onboard credit.';
  // o: {label, first, intro (html), recap [[k,v]], recapTitle, block (html), offer, next (bool), links [[text, href]], optIn, fine}
  function emailHtml(o) {
    var d = new Date(), MN = ['January','February','March','April','May','June','July','August','September','October','November','December'];
    var rows = (o.recap || []).filter(function (r) { return r[1] && String(r[1]).trim(); }).map(function (r) {
      return '<tr><td style="padding:8px 12px 8px 0;border-top:1px solid ' + LINE + ';vertical-align:top;font-family:' + F + ';font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:' + GOLD + ';white-space:nowrap">' + esc(r[0]) + '</td><td style="padding:8px 0;border-top:1px solid ' + LINE + ';font-family:' + F + ';font-size:14px;line-height:1.5;color:' + INK + '">' + esc(r[1]) + '</td></tr>';
    }).join('');
    var h = '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f4f1ea"><tr><td align="center" style="padding:20px 10px">' +
      '<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#ffffff;border-radius:8px;overflow:hidden">' +
      '<tr><td style="background:' + INK + ';padding:22px 32px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>' +
      '<td style="font-family:' + SERIF + ';color:#d8bd8a;font-size:24px;letter-spacing:.22em">TRAVISO<div style="font-family:' + F + ';font-size:10px;letter-spacing:.42em;color:#d8bd8a">TRAVEL</div></td>' +
      '<td align="right" style="font-family:' + F + ';font-size:11px;letter-spacing:.14em;color:#d8bd8a;text-transform:uppercase">' + esc(o.label) + '<br><span style="letter-spacing:.04em;text-transform:none;color:#bdb6aa">' + MN[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear() + '</span></td></tr></table></td></tr>' +
      '<tr><td style="padding:28px 32px 0"><p style="margin:0 0 14px;font-family:' + SERIF + ';font-size:24px;color:' + INK + '">Hi ' + esc(o.first || 'there') + ',</p>' + o.intro + '</td></tr>';
    if (o.block) h += '<tr><td style="padding:6px 32px 0">' + o.block + '</td></tr>';
    if (rows) h += sec(o.recapTitle || 'What you sent me', '<table role="presentation" width="100%" cellpadding="0" cellspacing="0">' + rows + '</table>');
    if (o.next !== false) h += sec('What happens next',
      '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="font-family:' + F + ';font-size:14px;line-height:1.55;color:' + INK + '">' +
      [['I review your request', 'and come back with ideas, options and honest advice.'], ['I design it and secure the perks', 'hotels, cruises, flights, transfers and private touring, with partner perks wherever they are available.'], ['You travel, I handle the details', 'one itinerary, one point of contact, and help before, during and after your trip.']].map(function (s, i) {
        return '<tr><td valign="top" style="width:28px;padding:0 0 10px;font-family:' + SERIF + ';font-size:18px;color:#b8925a">' + (i + 1) + '</td><td style="padding:0 0 10px"><b>' + s[0] + '</b>, ' + s[1] + '</td></tr>';
      }).join('') + '</table>');
    if (o.offerBox !== false) h += '<tr><td style="padding:22px 32px 0"><div style="background:#faf6ec;border:1px solid ' + LINE + ';border-radius:8px;padding:16px 18px"><div style="font-family:' + F + ';font-size:11px;letter-spacing:.16em;color:' + GOLD + ';text-transform:uppercase;margin:0 0 6px">Traviso new client offer</div>' +
      '<div style="font-family:' + F + ';font-size:14px;line-height:1.55;color:' + INK + '">' + (o.offer || OFFER_TRIP) + '</div></div></td></tr>';
    if (o.cta !== false) h += '<tr><td style="padding:22px 32px 0">' + P('Want to talk it through sooner? Grab a time on my calendar, or just reply to this email.') + btn(CAL, 'Book a call with Ryan') + '</td></tr>';
    var links = o.linksOnly ? o.links : (o.links || []).concat([['This week\u2019s Insider Offers', u('/insider-offers/')], ['Become a client and get your own booking portal', INTAKE]]);
    h += sec('While you wait', links.map(function (l) { return '<div style="margin:0 0 8px;font-family:' + F + ';font-size:14px"><a href="' + l[1] + '" style="color:' + GOLD + ';font-weight:bold;text-decoration:none">' + l[0] + ' &rarr;</a></div>'; }).join(''));
    if (o.optIn) h += '<tr><td style="padding:10px 32px 0">' + P('You\u2019re also on the Traviso Insider List, so the best hotel and cruise offers will land in your inbox.') + '</td></tr>';
    h += '<tr><td style="padding:22px 32px 26px;font-family:' + F + ';font-size:14px;line-height:1.55;color:' + INK + '">Best,<br><b>Ryan Ali</b><br>Chief Vacation Officer, Traviso Travel<br><a href="mailto:Ryan.Ali@fora.travel" style="color:' + GOLD + '">Ryan.Ali@fora.travel</a> &middot; <a href="' + BOOK + '" style="color:' + GOLD + '">go.travisotravel.com/book</a> &middot; <a href="https://www.instagram.com/travisotravel/" style="color:' + GOLD + '">@travisotravel</a></td></tr>' +
      '<tr><td style="background:' + INK + ';padding:16px 32px;font-family:' + F + ';font-size:11px;line-height:1.6;color:#bdb6aa">Traviso Travel LLC &middot; Affiliated with Fora Travel &middot; IATA #33520476 &middot; Jacksonville, Florida.' + (o.fine ? ' ' + o.fine : '') + ' You are receiving this because you sent ' + (o.why || 'a request') + ' on travisotravel.com.</td></tr>' +
      '</table></td></tr></table>';
    return h;
  }

  // Picks the right auto-reply for each kind of request
  function replyFor(kind, name, fields, optIn) {
    var get = function (k) { var f = fields.filter(function (x) { return x[0] === k; })[0]; return f ? String(f[1]).replace(/\s*[:|\u2013-]?\s*(the )?(luxury )?(travel )?guide$/i, '').trim() : ''; };
    var first = String(name || '').trim().split(/\s+/)[0];
    var REN = { 'Their trip': 'Your trip', 'Budget pp': 'Budget per person', 'Notes': 'Your notes' };
    var recap = fields.filter(function (f) { return ['Name', 'Email', 'Insider List'].indexOf(f[0]) < 0; })
      .map(function (f) { return [REN[f[0]] || f[0], f[0] === 'Destination' ? get('Destination') : f[1]]; });
    var k = String(kind).toLowerCase();
    if (k.indexOf('partner offer') >= 0) {
      var who = get('Property or ship') || get('Company') || 'your offer';
      return { subject: 'We received your offer: ' + who, html: emailHtml({ label: 'Partner offer', first: first, recap: recap, recapTitle: 'The offer you submitted', next: false, offerBox: false, cta: false, why: 'an offer',
        intro: P('Thank you for sharing an offer for ' + esc(who) + ' with Traviso! I review every partner offer before it goes live, and I\u2019ll let you know as soon as it\u2019s on the Insider Offers page.') +
          P('If anything changes before then (dates, terms or availability), just reply to this email.'),
        linksOnly: true, links: [['See the Insider Offers page', u('/insider-offers/')], ['Submit another offer', 'https://travisotravel.com/partner-offers/']] }) };
    }
    if (k.indexOf('cruise') >= 0) {
      var ship = get('Ship') || get('Cruise line') || 'your cruise';
      return { subject: 'Your cruise request with Traviso: ' + ship, html: emailHtml({ label: 'Cruise request', first: first, optIn: optIn, offer: OFFER_CRUISE, recap: recap,
        intro: P('Thanks for asking about ' + esc(ship) + '! I\u2019ll check live fares, cabins and current offers, and reply personally, usually within one business day.'),
        links: [['Compare 51,000+ sailings with live fares', u('/cruises/')]] }) };
    }
    if (k.indexOf('safari') >= 0) {
      return { subject: 'Your safari request with Traviso', html: emailHtml({ label: 'Safari request', first: first, optIn: optIn, recap: recap, recapTitle: 'Your safari wish list',
        intro: P('Thanks for sharing your safari wish list! I\u2019ll look at the right camps, timing and availability for you, and reply personally, usually within one business day.'),
        links: [['Explore the Safari Finder', u('/safari/')]] }) };
    }
    var dest = get('Destination') || get('Trip style') || get('Itinerary') || 'your trip';
    return { subject: 'Your trip request with Traviso' + (get('Destination') ? ': ' + get('Destination') : ''), html: emailHtml({ label: 'Trip request', first: first, optIn: optIn, recap: recap,
      intro: P('Thanks for reaching out about ' + esc(dest) + '! Your request is with me, and I\u2019ll reply personally, usually within one business day.'),
      links: [['Browse 130+ destination guides', u('/destinations/')]] }) };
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
      subject_line: 'Website lead \u00b7 ' + kind + ': ' + (name ? name + ' (' + email + ')' : email),
      lead_label: kind.toUpperCase(),
      headline: kind === 'Insider List signup' ? who + ' joined the Insider List' : who + ' sent a ' + kind.toLowerCase(),
      lead_name: name || '(no name)', lead_email: email, requested_at: now(),
      details_html: details,
      footer_note: 'Sent from ' + page + ' on travisotravel.com.'
    }, extra || {});
    var ejs = function (tpl, params) {
      return fetch('https://api.emailjs.com/api/v1.0/email/send', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ service_id: EJ.serviceId, template_id: tpl, user_id: EJ.publicKey, template_params: params })
      }).then(function (r) { if (!r.ok) throw new Error('send'); });
    };
    if (extra && extra.partner_json) p.details_html += '<div style="margin:14px 0 0;padding:10px 12px;background:#f4f1ea;border-radius:6px;font-family:Menlo,Consolas,monospace;font-size:11px;color:#55524c;word-break:break-all">PARTNER_OFFER_JSON ' + esc(extra.partner_json) + ' END_PARTNER_OFFER_JSON</div><p style="font-family:Arial,sans-serif;font-size:12px;color:#8a6d2c;margin:8px 0 0">Claude adds this to your Insider Offers sheet as a Preview row and sends you the preview link.</p>';
    var isSignup = kind === 'Insider List signup';
    var reply = isSignup ? null : replyFor(kind, name, fields, extra && extra.optIn);
    if (reply) p.details_html += '<p style="font-family:Arial,sans-serif;font-size:12px;color:#8a6d2c;margin:10px 0 0">An automatic confirmation with next steps and your Insider Offers was sent to ' + esc(email) + '.</p>';
    return ejs(EJ.template, p).then(function () {
      track(kind, extra && extra.lead_type);
      if (reply) return ejs(EJ.reply, { to_email: email, to_name: name || '', first_name: (String(name || '').trim().split(/\s+/)[0]) || 'there', subject_line: reply.subject, email_html: reply.html }).catch(function () {});
    });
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
      sendLead(d.kind, d.name, d.email, d.fields || [], { optIn: !!d.optIn }).then(function () { done(form); }).catch(function () {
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
        fields: [['Name', byId('fName')], ['Email', byId('fEmail')], ['Phone', byId('fPhone')], ['Where', byId('qWhere')], ['When', byId('qWhen')], ['Budget pp', byId('fBudget')], ['Their trip', byId('fTrip')], ['Insider List', chk && chk.checked ? 'Yes, opted in' : 'No']] };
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
  window.TravisoLeads = { send: sendLead, wire: wire, mailchimp: mailchimp, emailHtml: emailHtml, OFFER_CRUISE: OFFER_CRUISE };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
