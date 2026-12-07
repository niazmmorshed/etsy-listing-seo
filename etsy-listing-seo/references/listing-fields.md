# Listing fields: rules, formulas and examples

How to write and check every part of an Etsy listing. Limits verified 2026-12-06 against Etsy's Help
Center and Open API; re-check any exact number with `get_listing_rules` (free).

## Contents

1. Hard limits at a glance
2. Title
3. Tags
4. Category and attributes
5. Description
6. Photos and video
7. Alt text
8. Price, shipping, processing and returns
9. Variations and custom options
10. Shop-level fields
11. Worked example

## 1. Hard limits at a glance

| Field | Limit |
|---|---|
| Title | 140 characters; fewer than 15 words recommended; `%` `:` `&` `+` at most once each; letters, numbers, punctuation, maths symbols, spaces, and the marks TM, (C), (R) only |
| Tags | 13 tags, 20 characters each; letters, numbers, spaces, `-`, `'` and the marks TM, (C), (R); cannot start with `-` or `'` |
| Description | No published maximum |
| Photos | 20; first photo at least 635 px each side; 2000 px recommended; files over 1 MB may fail to upload; no animated GIFs or transparent PNGs |
| Alt text | 500 characters per photo |
| Video | 2 per listing; 3-15 seconds (one Etsy page says 5, so use 5-15); sound is removed; 100 MB |
| Variations | 3 types |
| Custom options | 5 fields; question 45 characters; list option 20 characters; one upload field; paid add-on $0.20-$500 |
| Styles | 2 |
| Listing life | 4 months per $0.20 fee |
| Shop title | 55 characters |
| Shop sections | 20, names up to 24 characters; one section per listing |
| About | 5,000 characters, 5 photos, 1 video |
| Shop name | 4-20 characters |

## 2. Title

**What Etsy asks for** (title guidance, revised April 2026):

- Clearly state the item for sale, and use that noun once.
- Add the top descriptors for the category, usually colour, material and size, plus what makes this
  item different.
- Consider using fewer than 15 words.
- Include a holiday, occasion or recipient only if it is essential to what the item is.
- Move subjective words ("perfect", "beautiful") to the description or tags.
- Try not to repeat words.
- Leave out price, shipping and sale information; Etsy badges those itself.
- Write for buyers. Search reads the whole listing, so details moved to tags, attributes and the
  description still count.

**Why short titles are safe:** word position does not affect Etsy ranking, and matching uses tags,
attributes and the description as well. What the title controls is whether a shopper understands the
item at a glance, which drives clicks, and clicks and purchases drive ranking.

**What the first words are for:** shoppers see only the first few words in search results, and Google
shows the first 50-60 characters of the title as the page title. Put the item and its most telling
traits there.

**Formula**

```
[Key differentiator or personalisation] [colour/material] [item noun], [second trait], [size or option range]
```

**Etsy's own before and after examples**

| Before | After |
|---|---|
| Moonstone Ring Mini Ring Solid Gold Perfect For Women's Wedding... | Celestial Blue Moonstone Ring, 9k Solid Gold Band |
| Dad T-Shirt, Father Shirt, Personalized Father's Day Gift... | Personalized 100% Cotton Dad T-Shirt: Custom Kids' Names S-XL |
| ON SALE ! Birthday Bandana - Happy Birthday, Birthday Dog Bandana... | Birthday Bones Cotton Dog Bandana - Easy Slip Over the Collar |

**Checklist**

- [ ] Item noun present, once
- [ ] Fewer than 15 words, 140 characters or fewer
- [ ] First 50-60 characters make sense alone
- [ ] No repeated words, no subjective words, no price, shipping or sale words
- [ ] No more than one each of `%` `:` `&` `+`; no emoji, currency signs or decorative symbols
- [ ] Not written in capitals
- [ ] Every claim (material, size, technique) is true
- [ ] Protected terms still covered here or in tags

**When to keep a longer title:** if the listing sells and its title carries terms that bring orders,
trim only the clutter (repeats, subjective words, sale terms) and move the rest to tags before removing
anything.

## 3. Tags

**Etsy's rules of thumb**

- Use all 13.
- Use multi-word phrases in natural language. "If you can't imagine someone typing a phrase into Google,
  it shouldn't be in your tags."
- Vary them to cover what the product is, how it is made, and who it is for.
- It is better to use several phrases than to load tags with single words.
- Do not repeat a category or attribute as its own tag. An attribute word inside a longer phrase is fine
  ("faux fur accent rug").
- Avoid near-duplicates: "octopus art print" plus "animal wall decor" reaches more buyers than
  "octopus art" plus "octopus print".
- Do not add plurals or deliberate misspellings.
- Add regional phrases that differ in wording, not spelling.
- Use the shop language only.
- Prefer specific long-tail phrases ("canvas tote bag") to broad ones ("tote bag"); they often convert better.

**A 13-slot plan** (adjust the split to the item)

| Slots | Purpose | Example for a name necklace |
|---|---|---|
| 3-4 | What it is, in the ways buyers say it | name necklace, custom name jewelry, script name pendant |
| 2-3 | Style or aesthetic | dainty necklace, minimalist jewelry |
| 2-3 | Who it is for | gift for mom, new mom keepsake |
| 2 | Occasion | bridesmaid proposal, birthday present her |
| 1-2 | Use, material or technique not already in attributes | gold nameplate, everyday layering |
| 1 | Seasonal, rotated through the year | christmas for wife |

**Fitting 20 characters.** When a strong phrase is too long, split it into two overlapping tags
("personalized name necklace" becomes "personalized name" and "name necklace"). The listing can still
match the full search; the exact phrase in a single field may do slightly better, so keep the best
phrases whole where they fit.

**Selection order.** Relevance first, then evidence from the shop's own search terms, then estimated
demand against competition. A phrase that does not describe the item brings visits that do not buy,
which lowers conversion and with it ranking.

**Checklist**

- [ ] 13 tags, each 20 characters or fewer, allowed characters only
- [ ] No exact duplicates, no plural or reordered copies
- [ ] At most a couple of single-word tags, ideally none
- [ ] No tag that only repeats a category or attribute value
- [ ] No one word carrying more than four or five tags
- [ ] No brand, character, celebrity or "dupe" terms
- [ ] Protected terms kept
- [ ] One seasonal slot planned ahead of the season

## 4. Category and attributes

- Choose the **most specific category that is true**. The category path itself matches searches.
- Fill **every attribute that applies**, even broad ones (Etsy's example: add "pink" for magenta yarn).
  Common ones: primary and secondary colour, material, occasion, holiday, style, size or dimensions,
  plus category-specific ones (for necklaces, chain style and length; for rings, size and gemstone).
- Attributes act like tags and feed filters, so an empty attribute is a lost search and a lost filter.
- Use `browse_categories` to find the category ID and `get_etsy_reference` with
  `kind: "category_properties"` to list its attributes and allowed values, then read the listing's
  current values with `get_my_listing` `include: ["attributes"]`.
- The separate material tags field was removed from the listing form in March 2026; state materials
  through attributes and the description.
- Never set an attribute that is not true to gain a search.

## 5. Description

**What Etsy asks for**

- Work relevant keywords into the first few sentences.
- Do not copy the title or list keywords. Write a sentence or two in the shop's voice.
- Put the essential details at the top: sizes, dimensions, colours, how to order.
- Include dimensions, materials, care instructions and customisation options.
- Tell a little of the item's story. Use short paragraphs or bullets.

**Why the opening matters three times:** Etsy uses it for matching, buyers decide from it, and search
engines read the full page with the opening most likely to be shown as the snippet (commonly about the
first 160 characters; that figure is practitioner consensus, not an Etsy statement).

**Template**

```
[One or two sentences: what it is, who or what it is for, the main benefit. Main phrases used naturally.]

DETAILS
- Material: ...
- Size / length: ...
- Colour / finish options: ...
- What is included: ...

HOW TO ORDER / PERSONALISE
1. ...
2. ...
(Character limits, what happens with capitals, accents and symbols.)

CARE
...

PROCESSING AND DELIVERY
Made to order in X-Y business days. Delivery times are shown at checkout.

GOOD TO KNOW
[Returns for personalised items, colour variation between screens, production partner or AI disclosure where it applies.]
```

**Checklist**

- [ ] Opening says plainly what the item is, in different words from the title
- [ ] No keyword lists, no phrase repeated over and over
- [ ] Every measurement and material stated and true
- [ ] Personalisation steps are unambiguous
- [ ] Required disclosures present (see `compliance.md`)
- [ ] No links or contact details that take buyers off Etsy
- [ ] No health or medical claims
- [ ] When updating through a tool, the whole description was read first so nothing is lost

## 6. Photos and video

This skill reviews and advises; it does not create images.

**What Etsy asks for**

- The first photo is the search thumbnail. For search, avoid text overlays, collages and multi-image
  grids on it. Put the best photo first.
- At least 635 px on each side for the first photo, 2000 px recommended.
- Use the photo slots: several angles, close-ups of detail and texture, lifestyle shots (jewelry on a
  model, art in a room).
- Natural light, no flash, simple neutral backgrounds.
- More images may raise conversion.
- Video: up to 2, 5-15 seconds, no sound. Etsy says videos could increase visibility in Google.

**Shot list to compare a listing against**

1. Hero: the item alone, clear at thumbnail size
2. Scale: worn, held, or beside a familiar object
3. Detail: texture, clasp, engraving, stitching
4. Each variation or finish
5. Personalisation examples
6. Size or dimension chart
7. Packaging or what arrives
8. Lifestyle or gifting context
9. A real photo of the finished item (see the image rules by item type in `compliance.md`)
10. Short video showing movement, scale or the making

**Report as gaps:** fewer than about 7 photos, no scale shot, no video, first photo with text or a
collage, small images, images that could mislead about colour or size.

## 7. Alt text

- One accurate sentence per image, up to 500 characters; shorter is usually better.
- Say what is in the picture: item, colour, material, texture, what is being shown.
- Etsy: accurate alt text helps Google understand the image. It also serves screen-reader users.
- Vary it by image; do not paste the title or a keyword list into every photo.
- Skip "image of" and "photo of".

Example: `Gold plated stainless steel necklace with the name Olivia in script lettering on a fine cable chain, laid on white linen.`

Alt text is an image change: it needs the seller's yes and may not be revertible through the tool.

## 8. Price, shipping, processing and returns

Report these; change them only when the seller asks.

- **US domestic shipping** under $6 or free is prioritised in search. Exceptions include digital items,
  international and non-US shipments, calculated shipping, listings whose shipping is updated by a
  third-party app such as print-on-demand, and $35+ listings in shops with a free shipping guarantee.
- Etsy's shipping price tool can move shipping cost into the item price while keeping the total. The
  transaction fee applies to item plus shipping, so the fee is the same either way.
- **Price** is judged with shipping as a total. Etsy says buyers name expensive shipping as a top
  purchase barrier, and Etsy's search is adding value signals. Compare with the top results for the main
  phrase before advising.
- **Processing time** must be realistic; late dispatch damages service metrics.
- **Return policy** on the listing counts toward listing quality.
- **Shop policies** filled in with Etsy's template give an extra search boost.

## 9. Variations and custom options

- Use variations for real choices (size, colour, length) instead of duplicate listings; up to 3 types.
- Link a photo to each variation value where the look changes.
- Custom options: up to 5 fields; keep each question short and exact; state character limits.
- Extra charges for customisation must go through Etsy's paid options or Custom Orders, never off Etsy.
- Clear options reduce messages and cases, which protects service metrics.

## 10. Shop-level fields

These affect every listing's ranking or its Google visibility.

| Field | What to check |
|---|---|
| Shop icon | Present (Etsy names it as a shop quality signal) |
| Shop title (tagline) | Up to 55 characters, says what the shop sells |
| About | Story, who makes or designs, photos of process; "Google likes to see your expertise and trustworthiness as a seller" |
| Policies | Shipping, payment, returns filled in, ideally with Etsy's template |
| Sections | Named in buyers' words, up to 20 |
| Shop language and translations | Titles and tags in the shop language; add own translations for key markets |
| Customer service | Reply fast, ship on time, resolve issues before they become cases |

Read them with `get_my_shop`, `get_my_shop_settings` and `get_my_customer_service`; the Search
Visibility page in Shop Manager shows Etsy's own view.

## 11. Worked example

Item: a personalised name necklace, 18k gold plated stainless steel, chain 16 to 20 inches.

**Before**

- Title: `Name Necklace Gold Name Necklace Personalized Necklace Custom Name Necklace Gift for Her Gift for Mom Perfect Christmas Gift FREE SHIPPING`
- Tags: `necklace, necklaces, gold, name necklace, name necklaces, gift, gifts for her, jewelry, custom`

Problems: the noun repeated five times, subjective and shipping words, 20 words, only 9 tags, single-word
tags, plurals, a tag that repeats the category.

**After**

- Title: `Custom Name Necklace, 18k Gold Plated Stainless Steel, 16 to 20 Inch Chain`
- Tags: `name necklace, custom name jewelry, personalized gift, gold nameplate, dainty necklace, minimalist jewelry, gift for mom, bridesmaid proposal, birthday present her, everyday layering, script name pendant, new mom keepsake, christmas for wife`
- Description opening: `A dainty personalised necklace with the name of your choice in flowing script, made to order in 18k gold plated stainless steel. A keepsake for a new mom, a bridesmaid or yourself.`
- Attributes: primary colour gold, material stainless steel, chain style and length, occasion, recipient.

The "after" passes `scripts/check_listing.py` with no errors.
