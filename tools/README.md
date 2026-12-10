# Live cruise fares

Ship pages read `data/fares.json` when they load. To refresh the prices:

1. In Chrome, signed in to Fora, open
   `https://cruises.fora.travel/swift/cruise?searchcruise=1&cruiseline=8807&durations=&destinationtype=All&siid=1451807`
   and run `tools/fetch_fares_in_browser.js` in the page. It downloads `traviso-fora-fares.json`.
2. From the repo root: `python3 tools/update_fares.py ~/Downloads/traviso-fora-fares.json`
3. Commit and push `data/fares.json`. GitHub Pages publishes it within a few minutes.

Fares are per person, double occupancy, including taxes and fees, as shown in the Fora planner.
Each ship shows its next six sailings; sailings where only top suites are left are skipped.
