# Etsy Listing SEO skill

A Claude skill that runs a complete SEO pass on Etsy listings: it reads how a listing performs,
researches keywords with Alura's method and a KD/Score/trend filter, rewrites the title, tags,
attributes, description and photo alt text to Etsy's current guidance, checks policy compliance,
validates the draft with a bundled checker, and applies the change once the seller approves.

Rules and limits in the skill were verified against Etsy's Seller Handbook, Help Center and policy
pages on 2026-12-06; the keyword method follows Alura's keyword research guide (checked 2026-12-08).
Etsy changes its rules several times a year; the skill's first step checks for anything newer.

## Contents

```
etsy-listing-seo/
  SKILL.md                         workflow: gather evidence, diagnose, research, write, check, apply, review
  references/
    shop-profile.md                template: shop details, output preferences, apply mode
    ranking-factors.md             what affects Etsy ranking, with evidence labels and sources
    listing-fields.md              limits, formulas and examples for every listing field
    keyword-research.md            target filter, Alura's metrics, four-step workflow, 4-6-3 tags, seasonality
    compliance.md                  Creativity Standards, image and AI rules, IP, claims
    diagnostics.md                 shop audits, traffic drops, Etsy Ads, the 30-day review
    google-ai-visibility.md        how listings appear in Google, Bing and AI shopping
  scripts/
    rank_keywords.py               ranks keyword data into tiers with the KD/Score/trend filter
    check_listing.py               validates a draft against Etsy's limits and common ranking mistakes
```

## Using it

- **As a Claude skill:** zip the `etsy-listing-seo` folder, give the archive a `.skill` extension, and
  add it to Claude as a skill. Then ask Claude to "run SEO on my Etsy listing".
- **Data:** the workflow uses the Alura connector for Etsy data when it is connected, and falls back
  to pasted listing text and stats when it is not.
- **The checker on its own** (Python 3, no dependencies):

  ```bash
  python etsy-listing-seo/scripts/check_listing.py draft.json
  python etsy-listing-seo/scripts/check_listing.py --title "..." --tags "a, b, c" --description "..."
  ```

  The draft format is documented at the top of the script. Exit code 1 means at least one error.

- **The keyword ranker on its own** (Python 3, no dependencies). It reads Alura connector results
  (JSON) and Alura app exports or pastes (CSV), merges them by keyword, and sorts candidates into
  tiers. By default it first targets Keyword Difficulty 0-34, Keyword Score 45-100, a rising search
  trend and the highest Etsy volume; change the thresholds with flags:

  ```bash
  python etsy-listing-seo/scripts/rank_keywords.py results.json alura_export.csv --exclude "diamond,14k"
  python etsy-listing-seo/scripts/rank_keywords.py results.json --kd-max 40 --score-min 60 --tags-only --json
  ```

  Alura's connector does not return KD or Score; without an app export the ranker uses competition
  level as a stand-in for KD and reports Score as not checked.

## Set it up for your shop

`references/shop-profile.md` is a template. Fill in your shop's name, product type, production
partners, output preferences and apply mode before the first run.

## Notes

- Not affiliated with or endorsed by Etsy or Alura.
- Search volumes, KD and Score are Alura's estimates. The compliance file is a checklist, not legal advice.
- The brand watch-list in the checker is a prompt to look, not a clearance.
