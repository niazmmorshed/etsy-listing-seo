# Diagnostics: shop audits, traffic drops, Etsy Ads and reviews of results

Use this when the question is "what is wrong" or "what should I work on" instead of "rewrite this listing".

## Contents

1. Reading listing data
2. Symptom to fix
3. Shop audit
4. Traffic or sales drop
5. Etsy Ads and Offsite Ads
6. The 30-day review
7. Sources

## 1. Reading listing data

| Number | Where | What it means |
|---|---|---|
| Visits, views, orders, revenue, conversion, traffic sources | `get_my_traffic` (live from Etsy) | How the listing performs and where visitors come from |
| Search terms with visits | `get_my_search_terms` | Which searches the listing already wins |
| Views, favourites, period sales, listing score | `search_my_listings`, `get_my_listing` | Synced summary for many listings at once |
| Shop revenue, orders, fees, profit | `get_my_shop_stats` | Whether a change is shop-wide |
| Ad impressions, clicks, orders, spend | `get_my_ads`, `get_my_ad_search_terms` | Paid performance per listing and query |

Cautions:

- Etsy's stats pages report visits, not search impressions. Etsy's own Search Visibility page and
  listing stats in Shop Manager show more; ask the seller to paste them when the question needs
  impressions or click rate.
- The connector's **listing score rates content only**, never views or sales. Use it to find gaps, not
  to predict rank.
- A `null` is unknown, not zero. A failed live read is not zero either.
- Days in synced data are UTC; Etsy's own days are US Eastern. Single days can differ.
- Compare like with like: the same length of period, and the same season last year when the item is seasonal.
- Public conversion benchmarks vary widely by category and price. Benchmark against the shop's own
  best listings and the listing's own history.

## 2. Symptom to fix

| Symptom | Likely cause | Check | Fix |
|---|---|---|---|
| Almost no visits, no search terms | Not matching searches | Category, attributes, tag count and variety, title clarity | Full keyword pass |
| Visits from odd or irrelevant terms | Wrong keywords | Search-term list against what the item is | Replace misleading tags, tighten title |
| Visits from search, few favourites or orders | Thumbnail, price or page | First photo, total price against top results, photo count, reviews, options | Photo and offer changes first, copy second |
| Good conversion, few visits | Too narrow | Tags are reworded copies of one phrase, or have no evidence of demand | Add phrases with demand for other buyer intents, fill attributes, add related listings |
| Visits mostly from ads or social, little from search | Organic matching weak | Search terms list | Keyword pass; keep the ad running only if profitable |
| Orders fell while visits held | Conversion change | Price, shipping, processing time, a new bad review, stock or variation changes | Reverse the change or address the review |
| Visits fell across the whole shop | Shop-level or seasonal | Shop stats year on year, service metrics, policy notices, Etsy updates | See section 4 |
| One listing fell | Listing-level | Edits in `list_my_changes`, expiry, sold-out variations, competitors | See section 4 |

## 3. Shop audit

Goal: tell the seller where effort pays, without spending credits on every listing.

1. **Shop level.** `list_my_shops`, then `get_my_shop` (profile, About, policies, sections),
   `get_my_shop_settings` (shipping, processing and return profiles) and `get_my_customer_service`.
   Check against the shop-level table in `listing-fields.md`.
2. **Listings.** Page through `search_my_listings` (50 per page): once sorted by `-views` over 90 days,
   and once with `listing_score_max` around 60 to surface content gaps. Use `no_sales_since` to find
   listings that have stopped selling.
3. **Sort into buckets.**

| Bucket | Test | Action |
|---|---|---|
| Compliance risk | Trademark terms, wrong who-made, misleading images, banned claims | Fix first |
| Not found | Very few visits | Full keyword pass (Steps 1-8 of the skill) |
| Found, not bought | Visits without favourites or orders | Photos, price with shipping, description, options |
| Selling | Regular orders | Protect: fill attribute and tag gaps only; consider variations or sibling listings |
| Dormant | No visits or sales for a long period | Rework, merge into a stronger listing, or let it expire at the seller's choice |

4. **Report.** A short table (listing, visits, orders, bucket, single most valuable fix), the shop-level
   gaps, and a recommended order of work. Then ask which listings to optimize in full.
5. Work the "Not found" bucket in batches of three to five so results can be measured.

Tags shared between listings are not a defect and are not something to report or "fix"; Etsy's guidance
does not ask similar listings to use different tags. A tag with no evidence of demand is the thing to
flag, whether or not another listing uses it.

Never deactivate, delete or let listings expire on the seller's behalf.

## 4. Traffic or sales drop

Work down the list and stop at the first step that explains the drop.

1. **Is it real and how wide?** Compare the same period length before and after, and the same weeks
   last year (`get_my_shop_stats` with `compare: "previous_period"`; `get_my_traffic` per listing with
   two ranges). Shop-wide and seasonal drops need a different answer from a single-listing drop.
2. **Did the listing change state?** Expired, sold out, deactivated, a variation out of stock, or
   removed for policy. Search with `state` set to inactive, sold_out and expired.
3. **Did something get edited?** `list_my_changes` shows writes made through the connector. Ask about
   edits made in Etsy: title, tags, category, price, shipping profile, photos, processing time.
4. **Did matching fall?** Fewer search terms or fewer visits from Etsy search points to keywords,
   attributes, category, or US shipping over $6 on a non-exempt listing. Run the keyword pass.
5. **Did clicks or conversion fall while search visits held?** Look at the first photo, total price
   against current top results (`get_keyword_top_results`), and recent reviews (`search_my_reviews`).
6. **Are service metrics slipping?** Review average, message response rate and case rate over the last
   three months feed ranking for the whole shop.
7. **Did Etsy change something?** `get_etsy_updates` for `search`, `listing_rules`, `policies`. Etsy
   also runs tests; avoid sweeping edits during a known change.
8. **Is demand down?** `get_keyword_history` for the main phrase, and `get_trending`.

Then: change one thing per listing or per group of similar listings, record the baseline, and judge
after two to four weeks. Do not judge position by searching Etsy from the seller's own account; results
are personalised.

## 5. Etsy Ads and Offsite Ads

**What Etsy says:** ads appear only in ad placements and do not influence organic ranking. Sales that
arrive through ads still count as sales in the listing's history.

**Decide whether to advertise a listing**

1. Advertise only listings that already convert without ads. Ads cannot fix a listing that does not sell.
2. Work out break-even return on ad spend: `1 / profit margin after all fees and costs`. A 40% margin
   needs a return above 2.5 to make money.
3. Run 14 to 30 days before judging. Pause listings that spend with no orders; give winners their own
   ad group.
4. Use `get_my_ad_search_terms` to find queries that convert and feed them back into tags, and queries
   that waste spend, which signal a relevance problem in the listing.

Tools: `get_my_ads`, `search_my_ad_listings`, `get_my_ad_search_terms`, `list_my_ad_orders`,
`get_my_ads_optimizations` and `preview_my_ads_optimization`. Read each tool's description before use.
Budget and bid changes spend the seller's money: show the change and get an explicit yes first.

**Offsite Ads.** Etsy advertises listings on Google, Bing, Meta, Pinterest and partner sites and charges
a fee on attributed orders (15% for shops that have never reached $10,000 in a 365-day period, which
can opt out; 12% for shops that have, which cannot; capped at $100 per order; 30-day attribution).
Check the seller's actual rate with `get_etsy_fees`. It is also one of the routes by which listings
reach Google Shopping.

## 6. The 30-day review

When changes are applied, record in the reply:

- date, the fields changed, and the old values (the connector also keeps them in `list_my_changes`);
- baseline for the previous 30 days: visits, orders, conversion, and the top search terms.

At 30 days (offer to schedule the check if a scheduling tool is available):

1. Read the same numbers for the 30 days since the change.
2. Compare with the baseline and, for seasonal items, with the same weeks last year.
3. Look at which new search terms appeared and which old ones disappeared.
4. Check ranking for the target keywords if the seller can (Alura's Search Rankings in its app, or a
   signed-out Etsy search, since results are personalised). Alura's benchmark after 30 days: 6-8 of the
   target keywords on pages 1-2, with long-tail phrases ranking better than broad ones.
5. Decide:
   - visits and orders up: keep; apply the same pattern to similar listings;
   - visits up, orders flat: matching improved, so work on photos and offer next;
   - visits down and protected terms lost: restore those terms, or `revert_my_change`;
   - a tag not on pages 1-2 after about 30 days: keep it if Shop Manager shows it brings traffic or
     sales; otherwise replace it with the next phrase from the keyword ranking;
   - no clear change: leave it; small samples need longer.

Alura's adjustment rules, which match this skill's: change 2-3 tags at a time, wait at least 30 days
before the next change, check the listing's search terms before removing any tag, and leave listings
that already sell well alone. Do not stack new edits on the same fields during the 30 days.

## 7. Sources

- Checklist, Optimize Your Shop for Etsy Search: https://www.etsy.com/seller-handbook/article/366470356778
- How Etsy Search Works: https://www.etsy.com/seller-handbook/article/375461474487
- How Etsy's Offsite Ads Work: https://help.etsy.com/hc/en-us/articles/360000338367
- Optimize a listing (Alura guide): https://docs.alura.io/guides/optimize-a-listing
- The Ultimate Guide to Etsy Keyword Research with Alura (tracking and adjustment): https://help.alura.io/en/articles/8651396-the-ultimate-guide-to-etsy-keyword-research-with-alura
