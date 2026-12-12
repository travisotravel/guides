// Media pull: per sailing, the planner's destination id and itinerary map, for photos on guides.travisotravel.com.
(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const LINES = { 4: 'Disney Cruise Line', 8807: 'Virgin Voyages', 9204: 'Explora Journeys', 2: 'Celebrity Cruises', 8112: 'Viking River', 8175: 'Viking Ocean', 9072: 'Viking Expeditions', 8: 'Royal Caribbean', 6: 'Norwegian Cruise Line', 8115: 'Silversea', 8829: 'The Ritz-Carlton Yacht Collection', 14: 'Oceania Cruises', 8116: 'Regent Seven Seas Cruises', 11: 'Seabourn', 982: 'MSC Cruises', 9275: 'Four Seasons Yachts', 8156: 'Ponant', 9191: 'HX Expeditions', 8138: 'AmaWaterways', 7: 'Princess Cruises', 5: 'Holland America Line', 12: 'Cunard', 3: 'Crystal', 9: 'Windstar Cruises', 8149: 'Uniworld', 8148: 'Scenic', 8192: 'Lindblad Expeditions' };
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
  window.__media = { done: false, log: [] };
  const M = {};
  for (const [id, name] of Object.entries(LINES)) {
    let n = 0;
    for (let page = 1; page <= 400; page++) {
      let j; try { j = await q(id, page); } catch (e) { await sleep(2000); j = await q(id, page); }
      if (!j.isSucceed || !j.data) { window.__media.log.push(name + ' error p' + page); break; }
      for (const s of j.data.list) {
        const it = s.itinerary || {};
        M[s.id] = [s.ship && s.ship.cruiseline ? s.ship.cruiseline.id : +id, s.destination ? s.destination.id : 0,
          (it.mapPath || '').replace('/content/images/Itineraries/', ''), (it.fallbackMapPath || '').replace('/content/images/Itineraries/', '')];
        n++;
      }
      window.__media.prog = name + ' ' + n + '/' + j.data.total;
      if (page * 50 >= j.data.total || !j.data.list.length) break;
    }
    window.__media.log.push(name + ' ' + n);
  }
  const blob = new Blob([JSON.stringify({ fetched: new Date().toISOString(), media: M })], { type: 'application/json' });
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'traviso-fora-media.json'; document.body.appendChild(a); a.click();
  window.__media.done = true;
})();
'started';
