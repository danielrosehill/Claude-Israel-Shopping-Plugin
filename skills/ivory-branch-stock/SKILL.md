---
name: ivory-branch-stock
description: Ivory stock per branch or whole city, by product id, URL or search. Run before recommending any Ivory pickup; resolve the id first.
---

# Ivory branch stock

Per-branch availability for Ivory products, filtered to the branches the user cares about.

## When to use

- "Is <product> in stock at Ivory King George / Talpiot / <branch>?"
- "Which Ivory branch has it?", "can I pick it up today?"
- Any Ivory search where branch pickup matters. For price comparison across chains, use `/tech-product-search` first, then this for stock.
- **Required, not optional:** whenever a `find-product` shortlist includes an Ivory item and the user may pick up. The same model is in stock at some branches and not others, and a chain-level "in stock" on the website or Zap is not branch-level.

## Resolve the product id first (search is weak on model names)

Ivory search ranks loosely: on 2026-11-23 (observed) `"Lumi"` returned laptops and watches, not the Lumi desk frame. Get the product id (`catalog.php?id=<id>`) from the user's URL, the Ivory vendor row on Zap (`scripts/zap.py model <modelid>`), or Exa / web search with `"<brand> <model>" site:ivory.co.il`, then run the checker by id. Search only as a fallback, with the category noun as Ivory titles use it plus the Latin brand.

## Home branches

Branch filter order: `--branch` flags, then `<plugin-data-dir>/home-branches.json`, then every branch. The plugin data dir is `$CLAUDE_USER_DATA/israel-shopping/`, else `$XDG_DATA_HOME/claude-plugins/israel-shopping/`, else `~/.local/share/claude-plugins/israel-shopping/`.

```json
{ "ksp": ["57"], "ivory": ["24"] }
```

If the file is missing and the user names a usual branch, offer to write it. Branch codes and names: `references/ivory-branches.md`.

## Run

```bash
python3 scripts/ivory_stock.py "בקר משחק"                                        # search, top 8
python3 scripts/ivory_stock.py "https://www.ivory.co.il/catalog.php?id=150475"   # one product
python3 scripts/ivory_stock.py 150475 --branch 24 --branch תלפיות                # explicit branches
python3 scripts/ivory_stock.py 150475 --all                                      # every branch
python3 scripts/ivory_stock.py 150475 --branch ירושלים                           # whole city
```

Stdlib only, no install, no browser: Ivory's endpoints answered plain HTTP on 2026-10-26. `--branch` accepts a branch code (`24`; keep leading zeros, e.g. `02`) or a name substring. Branch names include the city, so a city name checks all its branches: `--branch ירושלים` matched King George, Givat Shaul and Talpiot (confirmed 2026-11-23). Output is JSON: per item `id`, `name`, `price_ils`, `url`, `branches_in_stock` (national count) and `branches[]` with `code`, `name`, `address`, `in_stock`.

### Running it without a local install (gateway catalogue)

If you reached this skill through the gateway catalogue, `scripts/ivory_stock.py` is not on disk. `catalogue__read(["skill:israel-shopping/ivory-branch-stock/scripts/ivory_stock.py"])`, write the body verbatim to an empty scratch dir (e.g. `/tmp/ivory-stock/ivory_stock.py`), and run `python3 -I /tmp/ivory-stock/ivory_stock.py <id> --branch ירושלים`. Stdlib only.

**Search in Hebrew as well** for generic products: Ivory's search ranks accessories that mention the term (a DualSense charging dock before the DualSense). Raise `--limit` or use a model name. Hebrew nouns: `docs/search-strategies.md`.

## Reading the data

- `in_stock: true` is the popup's green tick. `in_stock: false` covers both the orange "i" (not on the shelf, can be ordered to that branch) and the grey cross. Neither means "walk in and buy today".
- Ivory gives no unit count and no last-unit flag.
- **`branches_in_stock: 0` does not mean unavailable.** Branch stock says nothing about online home delivery. (Same pattern observed at KSP on 2026-11-23: items with 0 branches still sold on the site.) Report "not in any branch; online availability unknown" and point the user at the product page's delivery option, or ask the store.
- Prices are VAT-inclusive ILS. Eilat branches show separate VAT-free prices on the site; quote the regular price.

## Output to the user

```
## <query> — Ivory stock, <branch names>
Checked <time>.

| ₪ | Product | <Branch> | Ivory-wide | Link |
|---|---|---|---|---|
| 299 | Sony DualSense, white | Yes | 34 branches | … |
```

Mention nearby branches with stock when the home branch has none.

## Rules

- Never report stock you didn't fetch. If a call failed, say which.
- If search returns nothing or only unrelated products, resolve the product id and retry by id, then with a Hebrew noun or brand + model, before saying Ivory doesn't carry it.
