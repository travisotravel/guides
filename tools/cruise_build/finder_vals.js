  finderVals(results) {
    const st = this.state, step = st.fStep || 0;
    const IMG = (f) => 'background-image:url(/assets/img/' + f + ')';
    const QQ = [
      ['who', 'Hi! Four quick questions and I’ll match you with the right ship. First, who’s coming along?', 'Who', false, [['couple', 'A couple'], ['family', 'Family with kids'], ['multigen', 'Grandparents too'], ['friends', 'Friends'], ['solo', 'Just me']]],
      ['style', 'Lovely. What feels most like you?', 'Style', true, [['luxury', 'Relaxed luxury', 'All-suite and calm', 'ex-016-8a5247.webp'], ['river', 'Rivers & culture', 'A new town each day', 'aw-amadahlia-0-794392.webp'], ['wild', 'Wild & remote', 'Polar and Galápagos', 'hx-fridtjof-nansen-0-850f27.webp'], ['resort', 'Resort-ship fun', 'Big ships, big fun', 'rc-icon-030-624d97.webp'], ['magic', 'Family magic', 'Disney and more', 'ship-46b4ef.webp']]],
      ['where', 'Where would you love to sail?', 'Where', false, [['caribbean', 'Caribbean & Bahamas'], ['europe', 'Europe'], ['alaska', 'Alaska'], ['far', 'Somewhere far-flung']]],
      ['len', 'And how long can you get away?', 'How long', false, [['short', 'A long weekend'], ['week', 'About a week'], ['long', '10 nights or more']]]];
    const lab = (k) => { const q = QQ.find((x) => x[0] === k); const o = q[4].find((x) => x[0] === st[k]); return o ? o[1] : ''; };
    const fProg = QQ.map((q, i) => ({ l: (i < step ? '✓ ' : '') + q[2], cls: 'tvc-p' + (i < step ? ' done' : i === step ? ' cur' : '') }));
    const fLog = [];
    QQ.forEach((q, i) => { if (i < step) { fLog.push({ t: q[1], cls: 'tvc-r' }); fLog.push({ t: lab(q[0]), cls: 'tvc-u' }); } else if (i === step) fLog.push({ t: q[1], cls: 'tvc-r big' }); });
    const done = step >= 4;
    if (done) fLog.push({ t: 'Here are your best matches:', cls: 'tvc-r big' });
    const cur = QQ[Math.min(step, 3)];
    const fOpts = done ? [] : cur[4].map(([v, l, s, img]) => ({ l, s: s || '', bg: img ? IMG(img) : '', pick: () => this.setState({ [cur[0]]: v, fStep: step + 1 }) }));
    const fRes = (results || []).slice(0, 3).map((r, i) => ({ tag: (i === 0 ? 'Best match · ' : '') + r.line, title: r.title, why: r.why, href: r.href, cta: r.cta, bg: r.bg && r.bg !== 'none' ? 'background-image:' + r.bg : 'background:' + (r.tint || '#E9DDC2') }));
    const body = 'Hi Ryan,\n\nI used the Traviso Cruise Finder.\nWho: ' + lab('who') + '\nStyle: ' + lab('style') + '\nWhere: ' + lab('where') + '\nHow long: ' + lab('len') + '\n\nMy matches:\n' + fRes.map((r) => '- ' + r.title + ' (' + r.tag.replace('Best match · ', '') + ')').join('\n') + '\n\nCould you check fares and the perks you can add?\n';
    return { fProg, fLog, fOpts, fPhotos: !done && cur[3], fChips: !done && !cur[3], fDone: done, fRes,
      fMail: 'mailto:Ryan.Ali@fora.travel?subject=' + encodeURIComponent('Cruise Finder matches') + '&body=' + encodeURIComponent(body),
      fRestart: () => this.setState({ fStep: 0 }) };
  }
