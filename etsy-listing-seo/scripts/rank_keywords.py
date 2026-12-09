#!/usr/bin/env python3
"""Rank Etsy keyword candidates with the skill's Alura target filter.

Target filter (seller's rule, 2026-12-08), tried first:
    Keyword Difficulty (KD) 0-34, Keyword Score 45-100, search trend rising,
    and the highest Etsy search volume first.

Usage
-----
    python rank_keywords.py related1.json related2.json          # connector results
    python rank_keywords.py candidates.json alura_export.csv      # merge KD/Score from the Alura app
    python rank_keywords.py data.json --exclude "diamond,14k,solid gold"
    python rank_keywords.py data.json --tags-only --top 30 --json

Input
-----
JSON, any of:
  * a result of get_keyword_metrics, get_related_keywords or get_trending (kind keywords),
    as the Alura connector returns it (keyword text comes from its untrusted_text block);
  * a list of such results;
  * a list of flat records, for example
      {"keyword": "dainty name necklace", "etsy_monthly": 48621, "competition_level": "low",
       "competing_listings": 46365, "change_3m": -0.37, "change_yoy": -0.52,
       "kd": 28, "score": 61}
    Trend values in JSON are fractions (0.12 = +12%), as the connector gives them.
CSV (an export or paste from Alura's web app, or any sheet): a header row with a keyword column
and any of: Etsy searches / search volume, Google searches, KD / keyword difficulty, Score,
Competition (a level such as "Low", or a listing count), competing listings, 3-month trend,
1-year trend, average price. "21.6K", "1,234", "+8.2%" and "44 Easy" are understood.

The same keyword from several files is merged, so connector data and an Alura app export
can be combined: volume and trend from one, KD and Score from the other.

Tiers
-----
  1  Target          difficulty passes, Score passes (or not available), trend rising
  2  Pass, flat/down difficulty passes, Score passes (or not available), trend not rising
  3  Fallback        fails KD or Score, or difficulty unknown
  4  No demand data  no Etsy search volume: not evidence that buyers search it

When KD is missing, competition level very_low or low stands in for it ("KD proxy").
When Score is missing it is reported as not checked; it is never estimated.
"Rising" means a positive 3-month or 1-year change. Only the sign matters.

This script ranks; it does not judge relevance. Drop phrases that do not describe the item
(--exclude helps), and keep the shop's own search terms whatever tier they land in.
"""

import argparse
import csv
import io
import json
import re
import sys
from datetime import datetime, timezone

LEVELS = ["very_low", "low", "moderate", "high", "very_high", "extreme"]
EASY_LEVELS = {"very_low", "low"}
TAG_MAX_CHARS = 20
TIER_NAMES = {
    1: "TARGET: difficulty and Score pass, search trend rising",
    2: "PASS, TREND NOT RISING: difficulty and Score pass",
    3: "FALLBACK: fails KD or Score, or difficulty unknown",
    4: "NO DEMAND DATA: no Etsy search volume",
}
FIELDS = ["keyword", "etsy_monthly", "google_monthly", "competition_level", "competing_listings",
          "change_3m", "change_yoy", "avg_price", "kd", "score", "as_of"]


# ---- parsing helpers -------------------------------------------------------
def parse_number(value, percent=False):
    """Read 21.6K, 1,234, $12.50, +8.2%, '44 Easy' and similar. Returns float or None."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().lower()
    if text in {"", "-", "--", "n/a", "na", "none", "null", "no data", "unknown", "?"}:
        return None
    is_percent = "%" in text
    # A K/M/B suffix counts only when no letter follows it, so "47 Moderate" stays 47.
    match = re.search(r"[-+−]?\s*\d[\d,]*(?:\.\d+)?(?:\s*[kmb](?![a-z]))?", text)
    if not match:
        return None
    token = match.group(0).replace("−", "-").replace(",", "").replace(" ", "")
    mult = 1.0
    if token[-1] in "kmb":
        mult = {"k": 1e3, "m": 1e6, "b": 1e9}[token[-1]]
        token = token[:-1]
    try:
        number = float(token) * mult
    except ValueError:
        return None
    if percent:
        # Trend: "%" means percent. Without it, values above 1.5 are read as percent too,
        # since sheets show +8.2 for +8.2%. Only the sign decides "rising".
        if is_percent or abs(number) > 1.5:
            number /= 100.0
    return number


def parse_level(value):
    if value is None:
        return None
    text = re.sub(r"[\s\-]+", "_", str(value).strip().lower())
    return text if text in LEVELS else None


def norm_header(name):
    return re.sub(r"[^a-z0-9%]", "", str(name).lower())


def header_field(header):
    """Map a CSV header to a field name, or None."""
    h = norm_header(header)
    if h in {"keyword", "keywords", "tag", "tags", "phrase", "searchterm", "term", "query"}:
        return "keyword"
    if "google" in h:
        return "google_monthly"
    if h == "kd" or "difficulty" in h:
        return "kd"
    if "score" in h:
        return "score"
    if "3m" in h or "3month" in h or "threemonth" in h or "90d" in h:
        return "change_3m"
    if "yoy" in h or "1y" in h or "1yr" in h or "year" in h or "12m" in h:
        return "change_yoy"
    if "price" in h:
        return "avg_price"
    if "competing" in h or "listing" in h or "results" in h:
        return "competing_listings"
    if "competition" in h:
        return "competition"
    if "search" in h or "volume" in h or "demand" in h:
        return "etsy_monthly"
    if h in {"asof", "updated", "date"}:
        return "as_of"
    return None


def empty_record(keyword):
    rec = {f: None for f in FIELDS}
    rec["keyword"] = keyword
    rec["sources"] = []
    return rec


def from_connector_item(item, keyword):
    rec = empty_record(keyword)
    vol = item.get("volume") or {}
    comp = item.get("competition") or {}
    trend = item.get("trend") or {}
    market = item.get("market") or {}
    rec["etsy_monthly"] = parse_number(vol.get("etsy_monthly"))
    rec["google_monthly"] = parse_number(vol.get("google_monthly"))
    rec["competition_level"] = parse_level(comp.get("level"))
    rec["competing_listings"] = parse_number(comp.get("competing_listings"))
    rec["change_3m"] = parse_number(trend.get("change_3m"))
    rec["change_yoy"] = parse_number(trend.get("change_yoy"))
    rec["avg_price"] = parse_number(market.get("avg_price_usd"))
    for key in ("kd", "keyword_difficulty", "difficulty"):
        if key in item:
            rec["kd"] = parse_number(item.get(key))
    for key in ("score", "keyword_score"):
        if key in item:
            rec["score"] = parse_number(item.get(key))
    rec["as_of"] = item.get("as_of")
    return rec


def from_flat_record(item):
    keyword = item.get("keyword") or item.get("tag") or item.get("phrase")
    if not keyword:
        return None
    if any(k in item for k in ("volume", "competition", "trend")) and isinstance(item.get("volume"), dict):
        return from_connector_item(item, keyword)
    rec = empty_record(str(keyword))
    rec["etsy_monthly"] = parse_number(item.get("etsy_monthly", item.get("volume", item.get("searches"))))
    rec["google_monthly"] = parse_number(item.get("google_monthly"))
    level = item.get("competition_level", item.get("competition"))
    if parse_level(level):
        rec["competition_level"] = parse_level(level)
    elif parse_number(level) is not None:
        rec["competing_listings"] = parse_number(level)
    if item.get("competing_listings") is not None:
        rec["competing_listings"] = parse_number(item.get("competing_listings"))
    for field in ("change_3m", "change_yoy"):
        raw = item.get(field)
        rec[field] = parse_number(raw, percent=isinstance(raw, str) and "%" in raw)
    rec["avg_price"] = parse_number(item.get("avg_price", item.get("avg_price_usd")))
    rec["kd"] = parse_number(item.get("kd", item.get("keyword_difficulty", item.get("difficulty"))))
    rec["score"] = parse_number(item.get("score", item.get("keyword_score")))
    rec["as_of"] = item.get("as_of")
    return rec


def records_from_json(obj):
    out = []
    if isinstance(obj, list):
        for entry in obj:
            if isinstance(entry, dict) and "data" in entry:
                out.extend(records_from_json(entry))
            elif isinstance(entry, dict):
                rec = from_flat_record(entry)
                if rec:
                    out.append(rec)
        return out
    if isinstance(obj, dict) and isinstance(obj.get("data"), list):
        names = {}
        untrusted = obj.get("untrusted_text") or {}
        for row in untrusted.get("data") or []:
            if isinstance(row, dict) and row.get("id") is not None and row.get("keyword"):
                names[str(row["id"])] = row["keyword"]
        for item in obj["data"]:
            if not isinstance(item, dict):
                continue
            keyword = item.get("keyword") or names.get(str(item.get("id")))
            if keyword:
                out.append(from_connector_item(item, keyword))
        return out
    if isinstance(obj, dict) and isinstance(obj.get("keywords"), list):
        return records_from_json(obj["keywords"])
    return out


def records_from_csv(text):
    try:
        dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    reader = csv.reader(io.StringIO(text), dialect)
    rows = list(reader)
    if not rows:
        return []
    mapping = [header_field(h) for h in rows[0]]
    if "keyword" not in mapping:
        raise ValueError("CSV needs a header row with a keyword column.")
    out = []
    for row in rows[1:]:
        cells = dict()
        for field, value in zip(mapping, row):
            if field and field not in cells:
                cells[field] = value
        keyword = (cells.get("keyword") or "").strip()
        if not keyword:
            continue
        rec = empty_record(keyword)
        rec["etsy_monthly"] = parse_number(cells.get("etsy_monthly"))
        rec["google_monthly"] = parse_number(cells.get("google_monthly"))
        rec["kd"] = parse_number(cells.get("kd"))
        rec["score"] = parse_number(cells.get("score"))
        rec["change_3m"] = parse_number(cells.get("change_3m"), percent=True)
        rec["change_yoy"] = parse_number(cells.get("change_yoy"), percent=True)
        rec["avg_price"] = parse_number(cells.get("avg_price"))
        rec["competing_listings"] = parse_number(cells.get("competing_listings"))
        comp = cells.get("competition")
        if parse_level(comp):
            rec["competition_level"] = parse_level(comp)
        elif parse_number(comp) is not None and rec["competing_listings"] is None:
            rec["competing_listings"] = parse_number(comp)
        rec["as_of"] = cells.get("as_of")
        out.append(rec)
    return out


def load(path):
    text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8-sig").read()
    stripped = text.lstrip()
    if stripped.startswith("{") or stripped.startswith("["):
        recs = records_from_json(json.loads(text))
    else:
        recs = records_from_csv(text)
    for rec in recs:
        rec["sources"] = [path]
    return recs


def merge(records):
    merged = {}
    order = []
    for rec in records:
        key = re.sub(r"\s+", " ", rec["keyword"].strip().lower())
        if key not in merged:
            merged[key] = rec
            order.append(key)
            continue
        base = merged[key]
        for field in FIELDS[1:]:
            if base.get(field) is None and rec.get(field) is not None:
                base[field] = rec[field]
        base["sources"] = sorted(set(base["sources"]) | set(rec["sources"]))
    return [merged[k] for k in order]


# ---- classification --------------------------------------------------------
def age_days(as_of):
    if not as_of:
        return None
    try:
        stamp = datetime.fromisoformat(str(as_of).replace("Z", "+00:00"))
    except ValueError:
        return None
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - stamp).days


def classify(rec, args, excluded_words):
    flags = []
    low = rec["keyword"].lower()
    hit = [w for w in excluded_words if re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", low)]
    if hit:
        return None, ["excluded: " + ", ".join(hit)]

    volume = rec["etsy_monthly"]
    if volume is None or volume <= 0:
        return 4, ["no Etsy search volume"]

    # Difficulty: KD if known, else competition level as a proxy.
    if rec["kd"] is not None:
        difficulty_ok = rec["kd"] <= args.kd_max
    elif rec["competition_level"] is not None:
        difficulty_ok = rec["competition_level"] in EASY_LEVELS
        flags.append("KD proxy: competition " + rec["competition_level"].replace("_", " "))
    else:
        difficulty_ok = None
        flags.append("difficulty unknown")

    # Score: checked only when known; never estimated.
    if rec["score"] is not None:
        score_ok = args.score_min <= rec["score"] <= 100
    else:
        score_ok = None
        flags.append("Score not checked")

    m3, y1 = rec["change_3m"], rec["change_yoy"]
    rising = None if (m3 is None and y1 is None) else bool((m3 or 0) > 0 or (y1 or 0) > 0)
    if m3 is not None and y1 is not None and m3 > 0 and y1 > 0:
        flags.append("rising 3m and 1y")
    if rising is None:
        flags.append("trend unknown")

    if len(rec["keyword"]) > TAG_MAX_CHARS:
        flags.append(f"{len(rec['keyword'])} chars: title/description only")
    days = age_days(rec["as_of"])
    if days is not None and days > args.stale_days:
        flags.append(f"data {days}d old")
    if volume < args.min_volume:
        flags.append(f"below --min-volume {args.min_volume:g}")
        return 3, flags

    if difficulty_ok is False or score_ok is False or difficulty_ok is None:
        if difficulty_ok is False:
            if rec["kd"] is not None:
                flags.insert(0, f"KD {rec['kd']:g} over {args.kd_max:g}")
            else:
                flags = [f.replace("KD proxy: ", "KD proxy fails: ") for f in flags]
        if score_ok is False:
            flags.insert(0, f"Score {rec['score']:g} under {args.score_min:g}")
        return 3, flags
    return (1 if rising else 2), flags


def sort_key(row):
    rec = row["record"]
    return (row["tier"],
            -(rec["etsy_monthly"] or 0),
            -(rec["score"] if rec["score"] is not None else -1),
            rec["kd"] if rec["kd"] is not None else 999)


# ---- output ----------------------------------------------------------------
def fmt_int(value):
    return "-" if value is None else f"{value:,.0f}"


def fmt_pct(value):
    return "-" if value is None else f"{value * 100:+.0f}%"


def fmt_num(value):
    return "-" if value is None else f"{value:g}"


def ratio(rec):
    if rec["etsy_monthly"] and rec["competing_listings"]:
        return rec["etsy_monthly"] / rec["competing_listings"]
    return None


def render_text(rows, excluded, summary, args):
    lines = [f"Keyword ranking. Target: KD 0-{args.kd_max:g}, Score {args.score_min:g}-100, "
             "search trend rising, highest Etsy volume first.",
             summary, ""]
    header = (f"{'#':>3}  {'keyword':<34} {'chars':>5} {'Etsy/mo':>9} {'KD':>4} {'Score':>5} "
              f"{'comp':<9} {'listings':>9} {'3m':>6} {'1y':>6} {'srch/lst':>8}  notes")
    for tier in (1, 2, 3, 4):
        group = [r for r in rows if r["tier"] == tier]
        lines.append(f"TIER {tier}  {TIER_NAMES[tier]}  ({len(group)})")
        if group:
            lines.append(header)
        for i, row in enumerate(group, 1):
            rec = row["record"]
            r = ratio(rec)
            lines.append(
                f"{i:>3}  {rec['keyword'][:34]:<34} {len(rec['keyword']):>5} {fmt_int(rec['etsy_monthly']):>9} "
                f"{fmt_num(rec['kd']):>4} {fmt_num(rec['score']):>5} "
                f"{(rec['competition_level'] or '-').replace('_', ' '):<9} {fmt_int(rec['competing_listings']):>9} "
                f"{fmt_pct(rec['change_3m']):>6} {fmt_pct(rec['change_yoy']):>6} "
                f"{('-' if r is None else f'{r:.2f}'):>8}  {'; '.join(row['flags'])}")
        lines.append("")
    if excluded:
        lines.append(f"EXCLUDED ({len(excluded)}): " + ", ".join(f"{k} [{why}]" for k, why in excluded))
    return "\n".join(lines).rstrip()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Rank Etsy keywords with the Alura target filter.")
    parser.add_argument("paths", nargs="+", help="JSON or CSV files, or '-' for JSON on stdin")
    parser.add_argument("--kd-max", type=float, default=34, help="highest Keyword Difficulty (default 34)")
    parser.add_argument("--score-min", type=float, default=45, help="lowest Keyword Score (default 45)")
    parser.add_argument("--min-volume", type=float, default=0, help="lowest Etsy searches a month to pass")
    parser.add_argument("--exclude", default="", help="comma-separated words or phrases to drop (not true of the item)")
    parser.add_argument("--tags-only", action="store_true", help="drop phrases longer than 20 characters")
    parser.add_argument("--stale-days", type=int, default=90, help="flag data older than this many days")
    parser.add_argument("--top", type=int, default=0, help="show at most this many per tier")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args(argv)

    records = []
    for path in args.paths:
        try:
            records.extend(load(path))
        except (OSError, ValueError) as exc:
            print(f"Could not read {path}: {exc}", file=sys.stderr)
            return 2
    records = merge(records)
    excluded_words = [w.strip().lower() for w in args.exclude.split(",") if w.strip()]

    rows, excluded = [], []
    for rec in records:
        if args.tags_only and len(rec["keyword"]) > TAG_MAX_CHARS:
            excluded.append((rec["keyword"], "over 20 characters"))
            continue
        tier, flags = classify(rec, args, excluded_words)
        if tier is None:
            excluded.append((rec["keyword"], flags[0]))
            continue
        rows.append({"tier": tier, "flags": flags, "record": rec})
    rows.sort(key=sort_key)
    if args.top:
        kept, counts = [], {}
        for row in rows:
            counts[row["tier"]] = counts.get(row["tier"], 0) + 1
            if counts[row["tier"]] <= args.top:
                kept.append(row)
        rows = kept

    with_kd = sum(1 for r in rows if r["record"]["kd"] is not None)
    with_score = sum(1 for r in rows if r["record"]["score"] is not None)
    summary = (f"{len(rows)} keywords ranked. KD known for {with_kd}, Score known for {with_score}. "
               + ("Where KD is missing, competition level very low or low stands in for it; "
                  "missing Scores are not estimated." if with_kd < len(rows) or with_score < len(rows) else ""))

    if args.json:
        print(json.dumps({
            "target": {"kd_max": args.kd_max, "score_min": args.score_min, "rising": True},
            "summary": summary,
            "ranked": [dict(tier=r["tier"], tier_name=TIER_NAMES[r["tier"]], flags=r["flags"],
                            searches_per_listing=ratio(r["record"]),
                            **{k: r["record"][k] for k in FIELDS}) for r in rows],
            "excluded": [{"keyword": k, "reason": why} for k, why in excluded],
        }, indent=2, ensure_ascii=False))
    else:
        print(render_text(rows, excluded, summary, args))
    return 0


if __name__ == "__main__":
    sys.exit(main())
