# TBC Twin website

Source for https://tbctwin.com. Static site served by GitHub Pages.

- `index.html` is the hand-made home page.
- Every other page is built from `_build/content/*.json` by `python3 _build/build.py`
  (services, 21 industries, 9 regions, FAQ, hubs, sitemap.xml, llms.txt, home footer and structured data).
- `python3 _build/images.py` redraws the icons and the link-preview image from the logo glyphs.
