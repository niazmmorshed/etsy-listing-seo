# Shop profile

Facts about the shop this skill works on, and choices the seller has stated. This file holds no SEO
rules: those live in the other reference files and come from research. Where a line is blank, read the
answer from the shop's own data (`list_my_shops`, `get_my_shop`, the listing itself) and ask the seller
only for what cannot be read.

## The shop

- **Etsy shop name:**
- **Shop ID in the data connector:** (confirm with `list_my_shops`; connected shops can change)
- **What it sells:**
- **How items are made:** (made by the seller / designed by the seller and produced by a production
  partner / vintage or curated / craft supplies / digital downloads)
- **Production partners or print-on-demand apps, if any:**
- **Ships from:**
- **Main buyer markets and languages:**

## What the product type means for every listing

Use the lines that match how the shop's items are made. Details and sources are in `compliance.md` and
`listing-fields.md`.

**Made by the seller**

- Each listing of a physical item needs at least one unedited photo of the actual item.
- Describe the making truthfully; "handmade" and "by hand" only where true.

**Designed by the seller, made by a production partner (print-on-demand)**

- The design must be the seller's own original design, and the production partner must be disclosed on
  the listing. A bought template or the supplier's stock design sold unchanged does not qualify.
- Etsy's image rules treat print-on-demand separately: authorised supplier mockups are allowed for
  original designs on standard base products, and they must show the product accurately. A real photo
  of an ordered sample is not stated as required, but it is a strong trust and conversion asset, so
  recommend it when a listing has only mockups.
- Use the supplier's exact material specification and never upgrade the wording.
- Etsy lists "listings using a third-party app that updates shipping prices, such as Print-on-Demand"
  among the exceptions to its under-$6 US shipping priority. Check the Search Visibility page in Shop
  Manager before changing shipping.
- Processing time must cover the partner's real production time.

**Personalised or made to order**

- Show photos of real finished pieces made before.
- State exactly what the buyer must enter, character limits, and that the item is made to order.
  Unclear instructions cause cases, and case rate feeds search ranking.

**Digital downloads**

- Show a preview or excerpt of what the buyer receives. Patterns, recipes and guides need a real photo
  of a finished result and cannot be created solely with AI.

**Vintage and supplies**

- Vintage means at least 20 years old. Supplies must be for making or celebrating, not finished goods
  resold unchanged.

## The seller's stated choices

Only what the seller has said directly, in their own words, with the date. A choice recorded here is
applied exactly as written and no further. It is a business decision, not an SEO rule, and when it
costs search visibility say so once so the seller can decide knowingly.

-

Do not add entries from memory of other conversations, from logs, or from inference. If something
remembered seems relevant, ask the seller in the current conversation first.

## Output format

Default: the listing copy first (title, tags comma-separated on one line, description), then the tag
evidence line and the short notes described in Step 7 of `SKILL.md`. This skill reviews photos and
advises on them; it does not create images. The seller's request in the current conversation overrides
this default.

## Apply mode

`ask-first`

Show the result, then ask once before writing anything to Etsy. Change this line to `auto-apply` to
have routine text edits (title, tags, description, attributes) written straight after they are shown.
Price, stock, shipping, images, publishing and deleting always need an explicit yes in either mode.

## Research budget

About 20 connector credits per listing unless told otherwise.
