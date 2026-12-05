# redotpayreferral.com

Unofficial RedotPay referral code site (code `j0h7f`, link `https://url.hk/i/en/j0h7f`).

- `facts.py` reads RedotPay's four country restriction lists from its help center on every build (citizenship,
  location, card issuance, card delivery) and hashes the other help center articles the site's text is based on
  (fees, card rules, referral rules, KYC...). `data/facts.json` is the snapshot and the fallback if the help center
  can't be reached.
- `countries.py` is the country list (names, aliases, RedotPay's spellings). `build.py` (Python stdlib; Pillow optional
  for share images in `og.py`) writes the site to `dist/`: home, fees, sign-up, cards, referral program, a country
  checker and one page per country, plus sitemap (per-page `lastmod` from `data/lastmod.json`), robots.txt, llms.txt,
  manifest, icons and 404.
- GitHub Actions builds and deploys to GitHub Pages on push, daily, and on manual dispatch. If a watched article
  changed, the run opens an issue: check the matching page text then. IndexNow gets the changed URLs.

Overrides not on RedotPay's lists live in `build.py`: `CLOSED_TO_NEW` (Japan: new sign-ups stopped) and `NO_CTA`
(United Kingdom: no referral code shown, crypto promotion rules).

Local build: `python3 build.py`, then serve `dist/` (`python3 -m http.server -d dist`).
