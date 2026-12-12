# Cruise page build

`cruise_source.html` is the original generated cruise hub (the DC template the date search lives in).
`build_cruise.py` turns it into the preview page (`preview-site/cruises/`, noindex);
`build_cruise_live.py` runs that, then swaps in the live header/footer and writes the live `cruises/index.html`.

Edit the parts here (cruise.css, cruise_intro.html, finder_section.html, finder_vals.js, cruise_herovals.js,
hdr.html, header_live.html, footer_live.html), then run `python3 tools/cruise_build/build_cruise_live.py`.
Never edit `cruises/index.html` by hand: it is overwritten by the build.

Design B styling for every page lives in `preview-site/assets/theme-b.css` + `theme-b.js`;
live ship guides use `preview-site/assets/ship-header.css` (keep `preview-site/assets/` deployed).
