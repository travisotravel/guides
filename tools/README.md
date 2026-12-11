# Live cruise fares

Ship pages read `data/fares.json` when they load. To refresh the prices:

1. In Chrome, signed in to Fora, open
   `https://cruises.fora.travel/swift/cruise?searchcruise=1&cruiseline=8807&durations=&destinationtype=All&siid=1451807`
   and run `tools/fetch_fares_in_browser.js` in the page. It returns at once and takes a few minutes;
   when `window.__foraFaresLog` is set it has downloaded `traviso-fora-fares.json`.
   If Chrome blocks the automatic download, click the download prompt in the address bar to allow it.
2. From the repo root: `python3 tools/update_fares.py ~/Downloads/traviso-fora-fares.json`
3. Commit and push `data/fares.json`. GitHub Pages publishes it within a few minutes.

Fares are per person, double occupancy, including taxes and fees, as shown in the Fora planner.
Viking results carry no ship names, so `fora_fares.py` names ships from the sailing code; Viking river ships that share a design (for example the Longships) share one page.

Royal Caribbean (Icon and Oasis Class), NCL (Prima Class) and the whole Silversea, Ritz-Carlton Yacht Collection, Oceania, Regent, Seabourn, MSC, Four Seasons, Ponant, HX and AmaWaterways fleets are pulled too: Fora line IDs 8, 6 and 8115, ship IDs listed in `fetch_fares_in_browser.js`.
Each ship shows its next six sailings; sailings where only top suites are left are skipped.
