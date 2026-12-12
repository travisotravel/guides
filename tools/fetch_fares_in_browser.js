// Run in Ryan's Chrome on the Fora cruise planner, signed in, e.g.
//   https://cruises.fora.travel/swift/cruise?searchcruise=1&cruiseline=8807&durations=&destinationtype=All&siid=1451807
// Paste the whole file into the page (javascript tool). It captures the planner's own
// search request, pages through every sailing for the lines below, and downloads
// traviso-fora-fares.json (per person, double occupancy, incl. taxes & fees).
(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const LINES = { 4: 'Disney Cruise Line', 8807: 'Virgin Voyages', 9204: 'Explora Journeys', 2: 'Celebrity Cruises', 8112: 'Viking River', 8175: 'Viking Ocean', 9072: 'Viking Expeditions', 8: 'Royal Caribbean', 6: 'Norwegian Cruise Line', 8115: 'Silversea', 8829: 'The Ritz-Carlton Yacht Collection', 14: 'Oceania Cruises', 8116: 'Regent Seven Seas Cruises', 11: 'Seabourn', 982: 'MSC Cruises', 9275: 'Four Seasons Yachts', 8156: 'Ponant', 9191: 'HX Expeditions', 8138: 'AmaWaterways', 7: 'Princess Cruises', 5: 'Holland America Line', 12: 'Cunard', 3: 'Crystal', 9: 'Windstar Cruises', 8149: 'Uniworld', 8148: 'Scenic', 8192: 'Lindblad Expeditions' };
  // Viking results carry no ship names; tools/fora_fares.py names each ship from its sailing code.
  const SHIPS = {
    32: 'Disney Magic', 33: 'Disney Wonder', 13259: 'Disney Dream', 13372: 'Disney Fantasy', 15090: 'Disney Wish',
    15311: 'Disney Treasure', 15406: 'Disney Adventure', 15407: 'Disney Destiny', 15650: 'Disney Believe',
    14477: 'Scarlet Lady', 14803: 'Valiant Lady', 15065: 'Resilient Lady', 15182: 'Brilliant Lady',
    15110: 'Explora I', 15241: 'Explora II', 15447: 'Explora III', 15539: 'Explora IV', 15581: 'Explora V', 15651: 'Explora VI',
    13858: 'Celebrity Edge', 14393: 'Celebrity Apex', 14948: 'Celebrity Beyond', 15141: 'Celebrity Ascent', 15336: 'Celebrity Xcel', 14014: 'Celebrity Flora',
    1191: 'Oasis of the Seas', 13233: 'Allure of the Seas', 13716: 'Harmony of the Seas', 13825: 'Symphony of the Seas', 14719: 'Wonder of the Seas',
    15128: 'Icon of the Seas', 15215: 'Utopia of the Seas', 15330: 'Star of the Seas', 15469: 'Legend of the Seas',
    13286: 'Silver Wind', 13287: 'Silver Shadow', 13288: 'Silver Whisper', 13289: 'Silver Spirit', 13758: 'Silver Cloud', 13761: 'Silver Muse',
    14328: 'Silver Moon', 14504: 'Silver Origin', 14717: 'Silver Dawn', 15112: 'Silver Nova', 15219: 'Silver Ray', 15220: 'Silver Endeavour',
    15089: 'Norwegian Prima', 15159: 'Norwegian Viva', 15329: 'Norwegian Aqua', 15413: 'Norwegian Luna',
    14492: 'Evrima', 15262: 'Ilma', 15342: 'Luminara',
    120: 'Oceania Insignia', 121: 'Oceania Nautica', 122: 'Oceania Regatta', 13485: 'Oceania Riviera', 13715: 'Oceania Sirena', 15257: 'Oceania Allura', 15621: 'Oceania Sonata', 13241: 'Oceania Marina', 15084: 'Oceania Vista',
    13294: 'Seven Seas Voyager', 13295: 'Seven Seas Mariner', 13296: 'Seven Seas Navigator', 13713: 'Seven Seas Explorer', 14106: 'Seven Seas Splendor', 15109: 'Seven Seas Grandeur', 15386: 'Seven Seas Prestige',
    13237: 'Seabourn Sojourn', 13255: 'Seabourn Quest', 13714: 'Seabourn Encore', 13824: 'Seabourn Ovation', 14514: 'Seabourn Venture', 15126: 'Seabourn Pursuit',
    1104: 'MSC Armonia', 1105: 'MSC Lirica', 1108: 'MSC Musica', 1109: 'MSC Opera', 1110: 'MSC Orchestra', 1112: 'MSC Sinfonia', 1181: 'MSC Poesia', 1183: 'MSC Fantasia', 13239: 'MSC Splendida', 13240: 'MSC Magnifica',
    13496: 'MSC Divina', 13510: 'MSC Preziosa', 13725: 'MSC Meraviglia', 13757: 'MSC Seaside', 13788: 'MSC Seaview', 13983: 'MSC Bellissima', 14091: 'MSC Grandiosa', 14390: 'MSC Virtuosa', 14538: 'MSC Seashore',
    14964: 'MSC World Europa', 15127: 'MSC Seascape', 15174: 'MSC Euribia', 15240: 'MSC World America', 15460: 'MSC World Asia', 15608: 'MSC World Atlantic',
    15376: 'Four Seasons I', 15639: 'Four Seasons II',
    13573: 'Le Ponant', 13575: 'Le Boreal', 13576: "L'Austral", 13577: 'Le Soleal', 13793: 'Le Lyrial', 13822: 'Le Champlain', 13823: 'Le Laperouse', 14040: "Le Dumont D'urville", 14043: 'Le Bougainville', 14275: 'Le Bellot', 14435: 'Le Jacques Cartier', 14528: 'Le Commandant Charcot',
    13449: 'MS Fram', 14109: 'MS Roald Amundsen', 14110: 'MS Fridtjof Nansen', 15087: 'MS Spitsbergen', 15108: 'MS Santa Cruz II',
    13380: 'AmaDolce', 13383: 'AmaLyra', 13385: 'AmaCello', 13386: 'AmaDante', 13387: 'AmaDouro', 13392: 'AmaVerde', 13393: 'AmaBella', 13500: 'AmaCerto', 13522: 'AmaPrima', 13523: 'AmaVida', 13524: 'Zambezi Queen', 13627: 'AmaSonata', 13628: 'AmaReina', 13695: 'AmaSerena', 13696: 'AmaDara', 13733: 'AmaStella', 13734: 'AmaViola', 13771: 'AmaVenita', 13772: 'AmaKristina', 13796: 'AmaLea', 14045: 'AmaMora', 14047: 'AmaMagna', 14472: 'AmaSiena', 14712: 'AmaLucia', 14829: 'AmaDahlia', 15225: 'AmaLilia', 15260: 'AmaMagdalena', 15261: 'AmaMelodia', 15305: 'AmaSintra', 15397: 'AmaSofia', 15398: 'AmaMaya', 15563: 'AmaRudi', 15571: 'AmaFiora', 15641: 'AmaNubia', 15664: 'AmaCleo', 15670: 'AmaMaria', 15671: 'AmaGaia', 15682: 'AmaLusa',
  };
  // 1. capture the planner's own search request (headers carry the session)
  let cap = null;
  const O = XMLHttpRequest.prototype.open, S = XMLHttpRequest.prototype.send, H = XMLHttpRequest.prototype.setRequestHeader;
  XMLHttpRequest.prototype.open = function (m, u) { this.__u = u; this.__h = {}; return O.apply(this, arguments); };
  XMLHttpRequest.prototype.setRequestHeader = function (k, v) { this.__h[k] = v; return H.apply(this, arguments); };
  XMLHttpRequest.prototype.send = function (b) { if (/nitroapi\/v2\/cruise/.test(this.__u) && !cap) cap = { u: this.__u, h: this.__h, b }; return S.apply(this, arguments); };
  for (let i = 0; i < 20 && !cap; i++) {
    const vm = [...document.querySelectorAll('button.btn-view-more')];
    if (vm.length) vm[vm.length - 1].click(); else window.scrollTo(0, document.body.scrollHeight);
    await sleep(1500);
  }
  if (!cap) throw new Error('Could not capture the planner search request: is this the cruise planner, signed in?');
  const from = new Date().toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' }).replace(/ /g, '-');
  const q = async (line, page) => {
    const u = new URL(cap.u, location.href);
    u.searchParams.set('pageSize', '50'); u.searchParams.set('pageStart', String(page)); u.searchParams.set('groupByItineraryId', 'false');
    const body = JSON.stringify({ filters: [{ key: 'destinationType', value: 'All' }, { key: 'departureDateTime', ranges: [{ from }] }, { key: 'cruiselineId', values: [String(line)] }] });
    const r = await fetch(u.toString(), { method: 'POST', headers: cap.h, body, credentials: 'include' });
    return r.json();
  };
  // ship names for every line come from the planner's own ship list
  const sj = await (await fetch(new URL(cap.u, location.href).origin + '/nitroapi/v2/master/all/Ship', { headers: cap.h, credentials: 'include' })).json();
  ((sj.data && (sj.data.list || sj.data)) || []).forEach(x => { if (!SHIPS[x.id]) SHIPS[x.id] = x.name; });
  // 2. page through every sailing for each line
  const lines = {}; const log = [];
  for (const [id, name] of Object.entries(LINES)) {
    const got = []; let total = 0;
    for (let page = 1; page <= 400; page++) {
      const j = await q(id, page);
      if (!j.isSucceed || !j.data) { log.push(name + ' error on page ' + page); break; }
      total = j.data.total;
      for (const s of j.data.list) {
        const viking = name.startsWith('Viking');
        
        const it = {}; (s.prices && s.prices[0] ? s.prices[0].items : []).forEach(p => { if (p.name) it[p.name] = p.value; if (p.code) it[p.code] = p.value; });
        const pr = {}; ['Inside', 'Outside', 'Balcony', 'Suite'].forEach(c => { if (it[c] != null) pr[c] = Math.round(it[c] + (it[c + 'CruiseTax'] ?? it.CruiseTax ?? 0)); });
        got.push({ id: s.id, code: s.code, name: s.name, start: s.startDateTime, end: s.endDateTime, n: s.itinerary && s.itinerary.duration,
          ports: s.itinerary && s.itinerary.portsOfCalls, ship: viking ? '' : SHIPS[s.ship.id], shipId: s.ship && s.ship.id, pr });
      }
      if (page * 50 >= total || !j.data.list.length) break;
    }
    lines[name] = got; log.push(name + ': ' + got.length + ' sailings');
  }
  // 3. download one file
  const blob = new Blob([JSON.stringify({ fetched: new Date().toISOString(), source: 'Fora cruise planner, per person, double occupancy, incl. taxes & fees', lines })], { type: 'application/json' });
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'traviso-fora-fares.json'; document.body.appendChild(a); a.click();
  window.__foraFaresLog = log.join(' | ');
  return window.__foraFaresLog;
})();
// The pull takes a few minutes (Viking River alone has ~7,000 sailings): this returns at once.
// When window.__foraFaresLog is set, the download has been triggered.
'started: check window.__foraFaresLog in a few minutes';
