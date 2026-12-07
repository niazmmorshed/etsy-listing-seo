#!/usr/bin/env python3
"""Check an Etsy listing draft against Etsy's limits and common ranking mistakes.

Usage
-----
    python check_listing.py draft.json            # human-readable report
    python check_listing.py draft.json --json     # machine-readable report
    cat draft.json | python check_listing.py -    # read JSON from stdin
    python check_listing.py --title "..." --tags "a, b, c" --description-file desc.txt

Draft JSON
----------
    {
      "title": "Custom Name Necklace, 18k Gold Plated Stainless Steel",   (required)
      "tags": ["name necklace", "gift for mom"],                          (required; list or comma string)
      "description": "...",                                               (required)
      "alt_texts": ["...", "..."],            optional, one per photo
      "attributes": ["Gold", "Birthday"],     optional, category/attribute values already set
      "protected_terms": ["name necklace"],   optional, search terms that already bring visits
      "tag_demand": {"name necklace": 122654, "gift for mom": "shop search term"},
                                              optional but expected: the evidence that buyers search
                                              each tag (estimated monthly searches, or the source in
                                              words such as "shop search term" or "etsy suggestion")
      "previous": {"title": "...", "tags": ["..."], "description": "..."},
                                              optional: the listing as it was, so the checker can
                                              catch occasion, holiday or gift wording that vanished
      "ai_edited_images": false,              optional
      "extra_watchlist": ["some brand"]       optional, extra terms to flag
    }

Exit code is 1 when there is at least one ERROR, otherwise 0.

ERROR  = Etsy will reject it, or it is a clear rule break. Fix it.
WARN   = likely to cost ranking, clicks or compliance. Fix it or keep it for a stated reason.
INFO   = something to look at or confirm.

Two checks guard against common wrong turns. A tag with no evidence of demand is flagged,
because a tag can only match a search someone types. Occasion, holiday or gift wording that
was in the listing and is missing from the draft is flagged, because Etsy's guidance takes
such wording out of titles only and recommends it in tags and descriptions.

Limits verified against Etsy's Help Center and Open API on 2026-12-06. If Etsy changes a
limit, update the constants below. The brand watch-list is a prompt to look, not a legal
clearance: no warning does not mean a term is safe to use.
"""

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter

# ---- Etsy limits -----------------------------------------------------------
TITLE_MAX_CHARS = 140
TITLE_RECOMMENDED_MAX_WORDS = 14          # Etsy: "fewer than 15 words"
TITLE_SINGLE_USE_CHARS = "%:&+"
TITLE_ALLOWED_SYMBOLS = "™©®"   # TM, (C), (R)
TAG_MAX_COUNT = 13
TAG_MAX_CHARS = 20
TAG_ALLOWED_EXTRA = "-'™©®"
ALT_TEXT_MAX_CHARS = 500
GOOGLE_TITLE_PREVIEW = 60
SNIPPET_PREVIEW = 160
DESCRIPTION_THIN_CHARS = 300
MAX_ALL_CAPS_WORDS = 3
TAG_WORD_REUSE_NOTE = 5                   # one word in this many tags or more: worth a look

# Occasion, holiday and gift wording. Used to notice when it disappears from a listing.
OCCASION_TERMS = {
    "christmas": r"christmas|xmas|stocking (?:stuffer|filler)s?",
    "hanukkah": r"hanukkah|chanukah",
    "valentine's day": r"valentine'?s?(?: day)?",
    "mother's day": r"mother'?s day",
    "father's day": r"father'?s day",
    "easter": r"easter",
    "halloween": r"halloween",
    "thanksgiving": r"thanksgiving",
    "eid": r"eid",
    "ramadan": r"ramadan",
    "diwali": r"diwali",
    "new year": r"new year'?s?",
    "anniversary": r"anniversar(?:y|ies)",
    "birthday": r"birthdays?",
    "wedding": r"weddings?|bridal|brides?|bridesmaids?",
    "graduation": r"graduations?",
    "baby shower": r"baby shower",
    "gift wording": r"gifts?",
}
NO_EVIDENCE_WORDS = {"", "0", "none", "null", "unknown", "no data", "n/a", "na", "no", "?"}

# Function words only. Recipient words such as "her", "him" or "mom" stay meaningful.
STOPWORDS = {
    "a", "an", "the", "for", "and", "with", "of", "in", "to", "or", "on", "by",
    "at", "from", "is", "it", "this",
}

SUBJECTIVE_WORDS = [
    "perfect", "beautiful", "gorgeous", "stunning", "amazing", "awesome",
    "lovely", "high quality", "top quality", "must have", "must-have",
]
# "best friend necklace" and "great grandma gift" are product phrases, not praise.
SUBJECTIVE_PATTERNS = {
    "best": r"\bbest\b(?!\s+(friends?|man|men|mom|mum|dad|teacher|sister|brother|aunt|uncle|"
            r"grandma|grandpa|boss|buds?|day|wishes|seller))",
    "great": r"\bgreat\b(?!\s+(grand\w*|aunt|uncle|dane|lakes?|britain))",
}

PROMO_TERMS = [
    "sale", "on sale", "free shipping", "free delivery", "discount", "clearance",
    "cheap", "% off", "percent off", "deal", "best seller", "bestseller", "limited time",
]

RISKY_WORDS = [
    "dupe", "dupes", "replica", "knockoff", "knock off", "knock-off", "lookalike",
    "look alike", "look-alike", "inspired by", "designer inspired", "style of",
]

BRAND_WATCHLIST = [
    "disney", "pixar", "marvel", "star wars", "harry potter", "pokemon", "pokémon",
    "barbie", "hello kitty", "sanrio", "mickey", "minnie", "bluey", "peppa pig",
    "paw patrol", "cocomelon", "nintendo", "zelda", "super mario", "minecraft",
    "fortnite", "lego", "taylor swift", "swiftie", "beyonce", "nike", "adidas",
    "lululemon", "chanel", "gucci", "louis vuitton", "hermes", "hermès", "cartier",
    "tiffany & co", "tiffany and co", "tiffany blue", "tiffany style", "van cleef",
    "bvlgari", "bulgari", "pandora", "swarovski", "rolex", "kendra scott",
    "david yurman", "tory burch", "dior", "prada", "versace", "kate spade",
    "michael kors", "vivienne westwood", "juicy couture", "harley davidson",
    "nfl", "nba", "mlb", "nhl", "fifa",
]

COMPATIBILITY_BRANDS = ["apple watch", "airpods", "iphone", "ipad", "kindle", "fitbit"]

HEALTH_CLAIMS = [
    "cure", "cures", "heals", "healing", "relieves", "pain relief", "anxiety relief",
    "therapeutic", "detox",
]

CLAIMS_TO_CONFIRM = [
    "hypoallergenic", "waterproof", "water resistant", "tarnish free", "tarnish-free",
    "nickel free", "nickel-free", "solid gold", "gold filled", "gold-filled", "vermeil",
    "sterling silver", "925", "tarnish resistant", "tarnish-resistant", "handmade",
    "hand made", "handcrafted", "hand crafted", "by hand", "hand engraved", "hand stamped",
    "eco-friendly", "eco friendly", "sustainable",
]


# ---- helpers ---------------------------------------------------------------
def words_of(text):
    """Lower-case word tokens (letters and digits only)."""
    return re.findall(r"[^\W_]+", text.lower(), flags=re.UNICODE)


def stem(word):
    """Very small plural stripper, enough to compare 'necklaces' with 'necklace'."""
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith("es") and (word[-3] in "sxz" or word[-4:-2] in ("ch", "sh")):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def stems_of(text, drop_stopwords=True):
    out = [stem(w) for w in words_of(text)]
    if drop_stopwords:
        out = [s for s in out if s not in STOPWORDS]
    return out


def contains_phrase(text, phrase):
    """Whole-word, case-insensitive phrase search."""
    pattern = r"(?<![^\W_])" + re.escape(phrase.lower()) + r"(?![^\W_])"
    return re.search(pattern, text.lower(), flags=re.UNICODE) is not None


def count_phrase(text, phrase):
    pattern = r"(?<![^\W_])" + re.escape(phrase.lower()) + r"(?![^\W_])"
    return len(re.findall(pattern, text.lower(), flags=re.UNICODE))


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def parse_tags(value):
    if value is None:
        return []
    if isinstance(value, str):
        parts = value.split(",")
    else:
        parts = list(value)
    return [squash(str(p)) for p in parts if squash(str(p))]


class Report:
    def __init__(self):
        self.items = []     # (level, field, message)
        self.facts = {}

    def add(self, level, field, message):
        self.items.append((level, field, message))

    def error(self, field, message):
        self.add("ERROR", field, message)

    def warn(self, field, message):
        self.add("WARN", field, message)

    def info(self, field, message):
        self.add("INFO", field, message)

    def count(self, level):
        return sum(1 for item in self.items if item[0] == level)


# ---- checks ----------------------------------------------------------------
def check_title(title, rep):
    title = title or ""
    stripped = title.strip()
    if not stripped:
        rep.error("title", "Title is empty.")
        return
    if title != stripped or "  " in title:
        rep.warn("title", "Title has leading, trailing or doubled spaces.")

    n_chars = len(stripped)
    word_tokens = [w for w in stripped.split() if re.search(r"[^\W_]", w, flags=re.UNICODE)]
    n_words = len(word_tokens)
    rep.facts["title_chars"] = n_chars
    rep.facts["title_words"] = n_words
    rep.facts["title_preview"] = stripped[:GOOGLE_TITLE_PREVIEW]

    if n_chars > TITLE_MAX_CHARS:
        rep.error("title", f"Title is {n_chars} characters; Etsy's limit is {TITLE_MAX_CHARS}.")
    if n_words > TITLE_RECOMMENDED_MAX_WORDS:
        rep.warn("title", f"Title has {n_words} words; Etsy recommends fewer than 15.")

    bad_chars = []
    for ch in stripped:
        cat = unicodedata.category(ch)
        if cat[0] in "LMNPZ" or cat == "Sm" or ch in TITLE_ALLOWED_SYMBOLS:
            continue
        bad_chars.append(ch)
    if bad_chars:
        shown = " ".join(sorted(set(bad_chars)))
        rep.error("title", f"Title contains characters Etsy does not allow (emoji, currency or "
                           f"decorative symbols): {shown}")

    for ch in TITLE_SINGLE_USE_CHARS:
        if stripped.count(ch) > 1:
            rep.error("title", f"'{ch}' appears {stripped.count(ch)} times; Etsy allows it once.")

    caps = [w for w in word_tokens
            if len(re.sub(r"[^A-Za-z]", "", w)) >= 3 and w.upper() == w and not re.search(r"\d", w)]
    if len(caps) > MAX_ALL_CAPS_WORDS:
        rep.warn("title", f"{len(caps)} words are in capitals ({', '.join(caps[:6])}). "
                          "Use normal capitalisation.")

    counts = Counter(s for s in stems_of(stripped) if not s.isdigit())
    repeated = sorted(w for w, c in counts.items() if c > 1)
    if repeated:
        rep.warn("title", "Repeated words: " + ", ".join(repeated)
                 + ". Etsy: name the item once and try not to repeat words.")

    found_subjective = [w for w in SUBJECTIVE_WORDS if contains_phrase(stripped, w)]
    found_subjective += [w for w, pattern in SUBJECTIVE_PATTERNS.items()
                         if re.search(pattern, stripped, flags=re.IGNORECASE)]
    if found_subjective:
        rep.warn("title", "Subjective words (" + ", ".join(found_subjective)
                 + "): move them to the description or tags.")

    found_promo = [w for w in PROMO_TERMS if contains_phrase(stripped, w)]
    if re.search(r"%\s*off\b", stripped, flags=re.IGNORECASE) and "% off" not in found_promo:
        found_promo.append("% off")
    if re.search(r"[$\u00a3\u20ac]\s*\d|\b\d+(\.\d+)?\s*(usd|dollars?|eur|euros?|gbp)\b",
                 stripped, flags=re.IGNORECASE):
        found_promo.append("a price")
    if found_promo:
        rep.warn("title", "Price, shipping or sale wording (" + ", ".join(found_promo)
                 + "): leave it out; Etsy shows badges for these.")

    gift_phrases = len(re.findall(r"\bgifts?\s+for\b", stripped.lower()))
    if gift_phrases > 1:
        rep.warn("title", f"{gift_phrases} 'gift for ...' phrases. Keep a recipient or occasion in the "
                          "title only if it is essential to the item; move the rest to the tags, "
                          "do not drop them from the listing.")
    elif gift_phrases == 1:
        rep.info("title", "Contains a 'gift for ...' phrase. Keep it only if it is essential to what "
                          "the item is. If it comes out of the title, keep it in the tags.")

    if stripped.count("|") >= 2:
        rep.info("title", "Several '|' separators make the title read like a keyword list.")


def check_tags(tags, attributes, rep):
    rep.facts["tag_count"] = len(tags)
    if not tags:
        rep.error("tags", "No tags. Use all 13.")
        return
    if len(tags) > TAG_MAX_COUNT:
        rep.error("tags", f"{len(tags)} tags; Etsy allows {TAG_MAX_COUNT}.")
    elif len(tags) < TAG_MAX_COUNT:
        rep.warn("tags", f"Only {len(tags)} tags; use all {TAG_MAX_COUNT}.")

    seen = {}
    single_word = []
    stem_sets = {}
    for tag in tags:
        low = tag.lower()
        if len(tag) > TAG_MAX_CHARS:
            rep.error("tags", f"'{tag}' is {len(tag)} characters; the limit is {TAG_MAX_CHARS}.")
        bad = sorted({ch for ch in tag
                      if not (ch.isalnum() or ch.isspace() or ch in TAG_ALLOWED_EXTRA
                              or unicodedata.category(ch)[0] == "M")})
        if bad:
            hint = " Use a straight apostrophe (')." if "’" in bad else ""
            rep.error("tags", f"'{tag}' contains characters Etsy does not allow in tags: "
                              f"{' '.join(bad)}.{hint}")
        if tag[0] in "-'":
            rep.error("tags", f"'{tag}' starts with '{tag[0]}', which Etsy does not allow.")
        if low in seen:
            rep.error("tags", f"Duplicate tag: '{tag}'.")
        seen[low] = True
        if len(words_of(tag)) <= 1:
            single_word.append(tag)
        stem_sets[tag] = frozenset(stems_of(tag))

    if single_word:
        rep.warn("tags", "Single-word tags (" + ", ".join(single_word)
                 + "): multi-word phrases match more specific searches.")

    names = []
    for tag in stem_sets:
        if tag.lower() not in {n.lower() for n in names}:
            names.append(tag)
    for i, first in enumerate(names):
        for second in names[i + 1:]:
            if stem_sets[first] and stem_sets[first] == stem_sets[second]:
                rep.warn("tags", f"'{first}' and '{second}' are the same words (plural or reordered). "
                                 "Etsy already matches these; use the slot for a different phrase.")

    usage = Counter()
    for tag in names:
        for s in stem_sets[tag]:
            usage[s] += 1
    overused = sorted(((c, w) for w, c in usage.items() if c >= TAG_WORD_REUSE_NOTE), reverse=True)
    for c, w in overused:
        rep.info("tags", f"'{w}' appears in {c} tags. That is fine when each phrase is a separate "
                         "search with its own demand. Replace only reworded copies of one phrase, "
                         "and never with a phrase nobody searches.")

    attr_sets = {squash(str(a)): frozenset(stems_of(str(a))) for a in (attributes or []) if squash(str(a))}
    for tag in names:
        for attr, attr_set in attr_sets.items():
            if attr_set and stem_sets[tag] == attr_set:
                rep.warn("tags", f"'{tag}' repeats the attribute or category '{attr}', which already "
                                 "acts like a tag. Use it inside a longer phrase or replace it.")


def check_description(description, title, tags, protected_terms, ai_edited_images, rep):
    description = description or ""
    flat = squash(description)
    if not flat:
        rep.error("description", "Description is empty.")
        return
    rep.facts["description_chars"] = len(flat)
    rep.facts["description_opening"] = flat[:SNIPPET_PREVIEW]

    if len(flat) < DESCRIPTION_THIN_CHARS:
        rep.warn("description", f"Description is only {len(flat)} characters. Add the details a buyer "
                                "needs: size, materials, how to order, care, delivery.")

    title_flat = squash(title or "").lower()
    if title_flat and flat.lower().startswith(title_flat[:40]) and len(title_flat) >= 20:
        rep.warn("description", "The description opens by copying the title. Etsy: do not copy the "
                                "title; write a sentence or two in your own voice.")

    opening_stems = set(stems_of(flat[:SNIPPET_PREVIEW]))
    title_stems = [s for s in stems_of(title or "") if not s.isdigit()]
    if title_stems and not (opening_stems & set(title_stems)):
        rep.warn("description", "The opening lines do not say what the item is. Put the main phrase in "
                                "the first sentence; Etsy and Google both read it.")

    for line in description.splitlines():
        parts = [p.strip() for p in line.split(",") if p.strip()]
        if sum(1 for p in parts if len(p.split()) <= 3) >= 7:
            rep.warn("description", "A line reads like a keyword list: '" + squash(line)[:70] + "...'. "
                                    "Etsy: do not list keywords in the description.")
            break

    phrases = {p.lower() for p in list(tags) + list(protected_terms or []) if len(words_of(p)) >= 2}
    for phrase in sorted(phrases):
        n = count_phrase(flat, phrase)
        if n > 3:
            rep.warn("description", f"'{phrase}' appears {n} times. Repeating a phrase does not help "
                                    "ranking and reads badly.")

    if re.search(r"https?://|www\.|\b[\w.-]+@[\w-]+\.\w+|\b\w+\.(com|net|org|shop|store|co)\b",
                 flat, flags=re.IGNORECASE):
        rep.warn("description", "Contains a link, web address or email. Do not send buyers off Etsy "
                                "to pay or order.")

    if ai_edited_images and not re.search(r"\bAI\b|digitally (generated|edited|rendered|created)|mock-?ups?",
                                           flat, flags=re.IGNORECASE):
        rep.warn("description", "Images are marked as AI-edited but the description does not say so. "
                                "Add a short disclosure line.")


def check_alt_texts(alt_texts, rep):
    if alt_texts is None:
        return
    alts = [squash(str(a)) for a in alt_texts]
    rep.facts["alt_text_count"] = len(alts)
    empty = sum(1 for a in alts if not a)
    if empty:
        rep.warn("alt_text", f"{empty} photo(s) have no alt text.")
    for i, alt in enumerate(alts, 1):
        if len(alt) > ALT_TEXT_MAX_CHARS:
            rep.error("alt_text", f"Alt text {i} is {len(alt)} characters; the limit is {ALT_TEXT_MAX_CHARS}.")
        if re.match(r"(image|photo|picture) of\b", alt, flags=re.IGNORECASE):
            rep.info("alt_text", f"Alt text {i} starts with '{alt.split()[0]} of'; describe the content directly.")
        if alt and len(alt) < 20:
            rep.info("alt_text", f"Alt text {i} is very short; name colour, material and what is shown.")
    filled = [a.lower() for a in alts if a]
    if len(filled) > 1 and len(set(filled)) < len(filled):
        rep.warn("alt_text", "Some photos share identical alt text. Describe each image.")


def check_protected_terms(protected_terms, title, tags, attributes, rep):
    if not protected_terms:
        return
    pool = set(stems_of(title or ""))
    for tag in tags:
        pool |= set(stems_of(tag))
    for attr in attributes or []:
        pool |= set(stems_of(str(attr)))
    for term in protected_terms:
        needed = set(stems_of(str(term)))
        missing = sorted(needed - pool)
        if needed and missing:
            rep.warn("protected", f"'{term}' already brings visits, but the draft no longer covers: "
                                  + ", ".join(missing) + ". Keep it in the title, tags or attributes.")


def occasion_keys(text):
    """Which occasion, holiday or gift wording a piece of text contains."""
    low = (text or "").lower().replace("\u2019", "'")
    low = re.sub(r"\bmothers day\b", "mother's day", low)
    low = re.sub(r"\bfathers day\b", "father's day", low)
    return {key for key, pattern in OCCASION_TERMS.items()
            if re.search(r"(?<![a-z])(?:" + pattern + r")(?![a-z])", low)}


def check_tag_demand(tags, tag_demand, rep):
    """Every tag should come with evidence that buyers search it."""
    if not tags:
        return
    if tag_demand is None:
        rep.info("tags", "No tag_demand given, so evidence of search demand was not checked. Give each "
                         "tag's estimated searches or its source (shop search term, Etsy suggestion).")
        return
    if not isinstance(tag_demand, dict):
        rep.warn("tags", "tag_demand should map each tag to its evidence of demand.")
        return
    evidence = {squash(str(k)).lower(): v for k, v in tag_demand.items()}
    missing = []
    for tag in tags:
        value = evidence.get(tag.lower())
        if value is None or value is False:
            missing.append(tag)
        elif isinstance(value, (int, float)) and value <= 0:
            missing.append(tag)
        elif isinstance(value, str) and value.strip().lower() in NO_EVIDENCE_WORDS:
            missing.append(tag)
    rep.facts["tags_with_evidence"] = len(tags) - len(missing)
    if missing:
        rep.warn("tags", "No evidence that buyers search: " + ", ".join(missing) + ". A tag can only "
                         "match a search someone types. Replace each with an accurate phrase that has "
                         "evidence (sharing a phrase with another listing is fine), or leave the slot "
                         "open and tell the seller. Do not keep a phrase just because it is unique.")


def check_occasion_wording(title, tags, description, attributes, previous, rep):
    """Occasion, holiday and gift wording belongs in tags and descriptions; titles only if essential."""
    in_title = sorted(occasion_keys(title) - {"gift wording"})
    if in_title:
        rep.info("title", "Title names an occasion or holiday (" + ", ".join(in_title) + "). Etsy: keep "
                          "it in the title only if it is essential to what the item is. If it comes "
                          "out, move it to the tags or the description; do not drop it from the listing.")
    if not isinstance(previous, dict):
        return
    prev_tags = ", ".join(parse_tags(previous.get("tags")))
    prev_desc = previous.get("description") or ""
    prev_all = " . ".join([previous.get("title") or "", prev_tags, prev_desc])
    new_tags = ", ".join(tags)
    new_all = " . ".join([title or "", new_tags, description or "",
                          ", ".join(str(a) for a in (attributes or []))])

    gone_everywhere = occasion_keys(prev_all) - occasion_keys(new_all)
    if gone_everywhere:
        rep.warn("occasion", "Was in the listing before and is gone from the draft: "
                 + ", ".join(sorted(gone_everywhere)) + ". Etsy's guidance takes occasion and gift "
                 "wording out of titles only, and recommends it in tags and descriptions for items "
                 "people buy as gifts. Restore it unless it is inaccurate for the item or the seller "
                 "asked for the removal in this conversation.")
    gone_from_tags = (occasion_keys(prev_tags) - occasion_keys(new_tags)) - gone_everywhere
    if gone_from_tags:
        rep.warn("occasion", "Dropped from the tags: " + ", ".join(sorted(gone_from_tags)) + ". Tags are "
                 "the main match for occasion and gift searches. Keep an occasion tag unless one with "
                 "better evidence took its place.")
    gone_from_desc = (occasion_keys(prev_desc) - occasion_keys(description or "")) - gone_everywhere
    if gone_from_desc:
        rep.info("occasion", "No longer mentioned in the description: " + ", ".join(sorted(gone_from_desc))
                 + ". Etsy advises saying why an item makes a good gift and for whom.")


def check_watchlists(fields, extra_watchlist, rep):
    brands = BRAND_WATCHLIST + [str(t).lower() for t in (extra_watchlist or [])]
    for name, text in fields.items():
        if not text:
            continue
        hits = sorted({b for b in brands if contains_phrase(text, b)})
        if hits:
            rep.warn(name, "Possible brand or character terms (" + ", ".join(hits)
                     + "). Remove them unless the seller holds a licence.")
        risky = sorted({w for w in RISKY_WORDS if contains_phrase(text, w)})
        if risky:
            rep.warn(name, "Risky wording (" + ", ".join(risky) + "). Wording that leans on another "
                           "brand or design can get a listing removed.")
        compat = sorted({b for b in COMPATIBILITY_BRANDS if contains_phrase(text, b)})
        if compat:
            rep.info(name, "Names another company's product (" + ", ".join(compat)
                     + "). Word it as compatibility only, for example 'fits ...'.")
        health = sorted({w for w in HEALTH_CLAIMS if contains_phrase(text, w)})
        if health:
            rep.warn(name, "Possible health claim (" + ", ".join(health) + "). Etsy does not allow "
                           "medical or healing claims.")
        confirm = sorted({w for w in CLAIMS_TO_CONFIRM if contains_phrase(text, w)})
        if confirm:
            rep.info(name, "Confirm with the maker or supplier that these are true: " + ", ".join(confirm) + ".")


def run_checks(draft):
    rep = Report()
    title = draft.get("title") or ""
    tags = parse_tags(draft.get("tags"))
    description = draft.get("description") or ""
    attributes = draft.get("attributes") or []
    protected = draft.get("protected_terms") or []
    alt_texts = draft.get("alt_texts")

    check_title(title, rep)
    check_tags(tags, attributes, rep)
    check_tag_demand(tags, draft.get("tag_demand"), rep)
    check_occasion_wording(title, tags, description, attributes, draft.get("previous"), rep)
    check_description(description, title, tags, protected, bool(draft.get("ai_edited_images")), rep)
    check_alt_texts(alt_texts, rep)
    check_protected_terms(protected, title, tags, attributes, rep)

    fields = {"title": title, "tags": ", ".join(tags), "description": description}
    if alt_texts:
        fields["alt_text"] = " ".join(str(a) for a in alt_texts)
    check_watchlists(fields, draft.get("extra_watchlist"), rep)

    distinct = set(stems_of(title))
    for tag in tags:
        distinct |= set(stems_of(tag))
    rep.facts["distinct_search_words"] = len(distinct)
    return rep


# ---- output ----------------------------------------------------------------
def render_text(rep):
    f = rep.facts
    lines = ["Etsy listing check", "=================="]
    if "title_chars" in f:
        lines.append(f"Title: {f['title_chars']}/{TITLE_MAX_CHARS} characters, {f['title_words']} words")
        lines.append(f"  First {GOOGLE_TITLE_PREVIEW} characters (what shoppers and Google see): {f['title_preview']}")
    lines.append(f"Tags: {f.get('tag_count', 0)}/{TAG_MAX_COUNT}")
    if "tags_with_evidence" in f:
        lines.append(f"  Tags with evidence of demand: {f['tags_with_evidence']}/{f.get('tag_count', 0)}")
    if "description_chars" in f:
        lines.append(f"Description: {f['description_chars']} characters")
        lines.append(f"  Opening {SNIPPET_PREVIEW} characters: {f['description_opening']}")
    if "alt_text_count" in f:
        lines.append(f"Alt texts: {f['alt_text_count']}")
    lines.append(f"Distinct search words across title and tags: {f.get('distinct_search_words', 0)}")
    lines.append("")
    for level, heading in (("ERROR", "ERRORS"), ("WARN", "WARNINGS"), ("INFO", "INFO")):
        group = [item for item in rep.items if item[0] == level]
        lines.append(f"{heading} ({len(group)})")
        for _, field, message in group:
            lines.append(f"  [{field}] {message}")
        lines.append("")
    errors, warns = rep.count("ERROR"), rep.count("WARN")
    verdict = "FAIL" if errors else ("PASS WITH WARNINGS" if warns else "PASS")
    lines.append(f"Result: {verdict} ({errors} errors, {warns} warnings)")
    return "\n".join(lines)


def render_json(rep):
    return json.dumps({
        "facts": rep.facts,
        "errors": [{"field": fl, "message": m} for lv, fl, m in rep.items if lv == "ERROR"],
        "warnings": [{"field": fl, "message": m} for lv, fl, m in rep.items if lv == "WARN"],
        "info": [{"field": fl, "message": m} for lv, fl, m in rep.items if lv == "INFO"],
    }, indent=2, ensure_ascii=False)


def load_draft(args):
    draft = {}
    if args.path:
        raw = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
        draft = json.loads(raw)
        if not isinstance(draft, dict):
            raise ValueError("The draft must be a JSON object.")
    if args.title is not None:
        draft["title"] = args.title
    if args.tags is not None:
        draft["tags"] = args.tags
    if args.description is not None:
        draft["description"] = args.description
    if args.description_file:
        draft["description"] = open(args.description_file, encoding="utf-8").read()
    return draft


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check an Etsy listing draft.")
    parser.add_argument("path", nargs="?", help="Draft JSON file, or '-' for stdin")
    parser.add_argument("--title")
    parser.add_argument("--tags", help="Comma-separated tags")
    parser.add_argument("--description")
    parser.add_argument("--description-file")
    parser.add_argument("--json", action="store_true", help="Print the report as JSON")
    args = parser.parse_args(argv)

    if not args.path and args.title is None and args.tags is None:
        parser.print_help()
        return 2
    try:
        draft = load_draft(args)
    except (OSError, ValueError) as exc:
        print(f"Could not read the draft: {exc}", file=sys.stderr)
        return 2

    rep = run_checks(draft)
    print(render_json(rep) if args.json else render_text(rep))
    return 1 if rep.count("ERROR") else 0


if __name__ == "__main__":
    sys.exit(main())
