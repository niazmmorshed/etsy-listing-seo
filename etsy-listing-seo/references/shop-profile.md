# Shop profile

Defaults for the shop this skill works on. Fill in the blanks once and keep the file up to date. Where
a line is blank, find the answer from the shop's own data (`list_my_shops`, `get_my_shop`, the listing
itself) and ask the seller only for what cannot be read.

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

## Shop-specific notes

Record anything learned about this shop that should shape future runs: recurring listing problems,
claims the seller has confirmed or ruled out, terms that reliably bring orders, seasonal products.

-

## Output preferences

- Deliver **listing copy only**: title, tags, description (plus attributes and alt text when they
  change). A product image or spec sheet is supplied for reading, not as a request to make images.
- **Tags comma-separated** on one line.
- Keep explanations short. Lead with the copy.
- **Translation languages and order, if translations are wanted:**

## Apply mode

`ask-first`

Show the result, then ask once before writing anything to Etsy. Change this line to `auto-apply` to
have routine text edits (title, tags, description, attributes) written straight after they are shown.
Price, stock, shipping, images, publishing and deleting always need an explicit yes in either mode.

## Research budget

About 20 connector credits per listing unless told otherwise.
