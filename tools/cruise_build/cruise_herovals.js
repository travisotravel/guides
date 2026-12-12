  heroVals() {
    const st = this.state, idx = st.idx;
    const MN = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
    const MF = ['January','February','March','April','May','June','July','August','September','October','November','December'];
    const fmt = (n) => n.toLocaleString('en-US');
    const total = idx ? idx.months.reduce((a, mm) => a + (mm[1] || 0), 0) : 0;
    const toDates = () => setTimeout(() => { const el = document.getElementById('dates'); if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 40);
    const op = st.hOpen || '';
    const tog = (k) => () => this.setState({ hOpen: op === k ? '' : k });
    const hMonths = idx ? idx.months.slice(0, 12).map((mm) => { const m = mm[0], on = st.m === m; return { l: MF[+m.slice(5) - 1].slice(0, 3) + ' ' + m.slice(0, 4), c: fmt(mm[1]) + ' sailings', cls: 'tvo' + (on ? ' on' : ''), pick: () => { this.setState({ hOpen: '' }); this.pickMonth(m); } }; }) : [];
    const rows = st.rows || [];
    const byKind = (k) => rows.filter((r) => !k || r[9] === k);
    const mName = st.m ? MF[+st.m.slice(5) - 1] + ' ' + st.m.slice(0, 4) : '';
    const KS = [['', 'Any style'], ['ocean', 'Ocean'], ['luxury', 'Luxury & yacht'], ['river', 'River'], ['expedition', 'Expedition']];
    const inLine = (r) => st.sLine === '' || String(r[3]) === st.sLine;
    const hKinds = KS.map(([v, l]) => { const on = st.sKind === v; const c = st.rows === null ? '' : fmt(rows.filter((r) => (!v || r[9] === v) && inLine(r)).length) + ' this month'; return { l, c, cls: 'tvo' + (on ? ' on' : ''), pick: () => this.setState({ sKind: v, show: 20, hOpen: '' }) }; });
    const baseKind = ['ocean', 'luxury', 'river', 'expedition'].includes(st.sKind) ? st.sKind : '';
    const n = st.rows === null || !idx ? null : byKind(baseKind).filter(inLine).length;
    const heroCta = n === null ? 'Loading…' : 'Search ' + fmt(n) + (n === 1 ? ' sailing' : ' sailings');
    const lineCounts = {}; rows.filter((r) => !baseKind || r[9] === baseKind).forEach((r) => { lineCounts[r[3]] = (lineCounts[r[3]] || 0) + 1; });
    const hLines = idx ? [{ l: 'Any cruise line', c: fmt(byKind(baseKind).length) + ' sailings', cls: 'tvo' + (st.sLine === '' ? ' on' : ''), pick: () => this.setState({ sLine: '', show: 20, hOpen: '' }) }].concat(idx.lines.map((l, i) => ({ l, i })).sort((a, b) => ((lineCounts[b.i] ? 1 : 0) - (lineCounts[a.i] ? 1 : 0)) || a.l.localeCompare(b.l)).map(({ l, i }) => ({ l, c: (lineCounts[i] || 0) ? fmt(lineCounts[i]) + ' sailings' : 'No sailings in ' + (st.m ? MN[+st.m.slice(5) - 1] : 'this month'), cls: 'tvo' + (st.sLine === String(i) ? ' on' : ''), pick: () => this.setState({ sLine: String(i), show: 20, hOpen: '' }) }))) : [];
    const kl = KS.find((x) => x[0] === st.sKind);
    const SD = [['luxury', 'Luxury & yacht', 'All-suite ships and yachts: Explora, Silversea, Ritz-Carlton, Seabourn.', '/assets/img/ex-147-1dbf23.webp'],
      ['river', 'River cruises', 'A new town every day on the Rhine, Danube, Douro and Nile.', '/assets/img/aw-amadahlia-0-794392.webp'],
      ['expedition', 'Expedition', 'Antarctica, the Arctic and the Galápagos, with Zodiac landings.', '/assets/img/hx-fridtjof-nansen-0-850f27.webp'],
      ['ocean', 'Big-ship & family', 'Waterparks, Broadway-style shows and private islands.', '/assets/img/rc-icon-030-624d97.webp']];
    const hStyles = SD.map(([k, t, d, img]) => ({ t, d, bg: 'background-image:url(' + img + ')', n: st.rows === null ? 'Loading…' : fmt(byKind(k).length) + ' in ' + (st.m ? MN[+st.m.slice(5) - 1] + ' ' + st.m.slice(0, 4) : '') + ' →', pick: () => { this.setState({ sKind: k, show: 20 }); toDates(); } }));
    const today = new Date().toISOString().slice(0, 10);
    const promos = ((idx && idx.promos) || []).filter((p) => today <= p.until);
    const offersOf = (r) => promos.filter((p) => p.kind === r[9]).map((p) => [p.label, p.detail]).concat(r[15] || []);
    const low = (r) => Math.min.apply(null, r[7].map((x) => x[1]));
    const kk = (r) => r[0] + '|' + r[4] + '|' + r[11] + '|' + r[5];
    const IMG = 'https://contents.odysol.com/content/images/';
    const okR = (r) => r[2] >= 3 && r[7].length && offersOf(r).length;
    const byVal = (a, b) => low(a) / a[2] - low(b) / b[2];
    let perkRows;
    if (baseKind) { const seen = {}; perkRows = byKind(baseKind).filter(okR).sort(byVal).filter((r) => { if (seen[r[3]]) return false; seen[r[3]] = 1; return true; }).slice(0, 4); }
    else { perkRows = ['luxury', 'river', 'expedition', 'ocean'].map((k) => byKind(k).filter(okR).sort(byVal)[0]).filter(Boolean); }
    const perkCards = idx ? perkRows.map((r) => { const md = r[16] || []; return {
      line: idx.lines[r[3]], title: r[5], ship: r[4], span: r[1], offer: offersOf(r)[0][0],
      from: 'From $' + fmt(low(r)), night: '$' + fmt(Math.round(low(r) / r[2])),
      bg: md[0] && md[1] ? 'background-image:url(' + IMG + 'cruise/' + md[0] + '/' + md[1] + '/ship_375.jpg)' : '',
      go: () => { this.setState({ pin: kk(r), open: kk(r), cat: '', guests: 2, show: Math.max(st.show, 20) }); setTimeout(() => { const el = document.getElementById('sail-results'); if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 60); } }; }) : [];
    const WHO = [['couple', 'A couple'], ['family', 'Family with kids'], ['multigen', 'Grandparents too'], ['friends', 'Friends'], ['solo', 'Just me']];
    const hWho = WHO.map(([v, l]) => ({ l, pick: () => { this.setState({ who: v }); setTimeout(() => { const el = document.getElementById('finder'); if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 40); } }));
    const QS = [['River cruises in spring', '2027-04', 'river', ''], ['Alaska 2027', '2027-06', '', 'Alaska'], ['Antarctica', '2027-01', 'expedition', 'Antarctica'], ['Transatlantic', '2027-04', 'ta', '']];
    const hQuick = QS.map(([l, m, k, q]) => ({ l, pick: () => { this.setState({ sKind: k, q, sLine: '', sLen: '', sPrice: '', sOffer: false, show: 20, hOpen: '' }); this.pickMonth(m); } }));
    return { hQuick, hWho, heroTotal: total ? fmt(total) : '50,000+', hMonths, hKinds, hLines, heroCta, hGo: () => this.setState({ show: 20, hOpen: '' }),
      hToggleM: tog('m'), hToggleK: tog('k'), hToggleL: tog('l'), hShowM: op === 'm', hShowK: op === 'k', hShowL: op === 'l',
      hOpenM: op === 'm' ? 'true' : 'false', hOpenK: op === 'k' ? 'true' : 'false', hOpenL: op === 'l' ? 'true' : 'false',
      hMonthLabel: mName || 'Any month', hKindLabel: kl ? kl[1] : 'Any style', hLineLabel: st.sLine === '' || !idx ? 'Any cruise line' : idx.lines[+st.sLine], hStyles, perkCards,
      perkKick: mName ? 'Perks in ' + mName : 'Perks', hOffersOnly: () => this.setState({ sOffer: true, show: 20 }),
      house: (idx && idx.house ? idx.house.replace(/^New to Traviso\? /, '') : 'Book with Ryan and get $250 onboard credit.') };
  }
