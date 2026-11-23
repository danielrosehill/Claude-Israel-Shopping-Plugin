---
name: ksp-branch-stock
description: KSP stock per branch or whole city, by item id, URL, מק"ט or search. Run before recommending any KSP pickup; resolve the id first.
---

# KSP branch stock

Per-branch availability for KSP items, filtered to the branches the user cares about.

## When to use

- "Is <product> in stock at KSP King George / Talpiot / <branch>?"
- "Which KSP branch has it?", "can I pick it up today?"
- Any KSP search where branch pickup matters. For price comparison across chains, use `/tech-product-search` first, then this for stock.
- **Required, not optional:** whenever a `find-product` shortlist includes a KSP item and the user may pick up. The same model is in stock at some branches and not others, and a chain-level "in stock" on the website or Zap is not branch-level.

## Resolve the item id first (search is weak on model codes)

KSP search is title-based. On 2026-11-23 (observed) it did badly on model codes: `"M07-23"`, `"Brateck M07"` and `"רגליים חשמליות"` returned baby bottles, mice and foot massagers. The Brateck desk frames only surfaced by item id (272655, 342225, 387754) or by the exact Hebrew title noun `שלדת שולחן`.

1. Get the item id (the number in `https://ksp.co.il/web/item/<id>`) from the product URL the user gave, from the KSP vendor row on Zap (`scripts/zap.py model <modelid>`), or from Exa / web search with `"<brand> <model>" site:ksp.co.il`.
2. Run the checker by id: `python3 scripts/ksp_stock.py <id> --branch <city>`.
3. Only if no id turns up, search with the category noun as it appears in KSP product titles (`שלדת שולחן`, not a generic `רגליים`), plus the Latin brand.

## Home branches

Branch filter order: `--branch` flags, then `<plugin-data-dir>/home-branches.json`, then every branch. The plugin data dir is `$CLAUDE_USER_DATA/israel-shopping/`, else `$XDG_DATA_HOME/claude-plugins/israel-shopping/`, else `~/.local/share/claude-plugins/israel-shopping/`.

```json
{ "ksp": ["57"], "ivory": ["24"] }
```

If the file is missing and the user names a usual branch, offer to write it. Branch ids, keys and names: `references/ksp-branches.md`.

## Run

```bash
python3 scripts/ksp_stock.py "logitech f310"                       # search, top 8
python3 scripts/ksp_stock.py https://ksp.co.il/web/item/11239       # one item
python3 scripts/ksp_stock.py 11239 --branch talpiot --branch 57     # explicit branches
python3 scripts/ksp_stock.py 272655 --branch ירושלים                # whole city (all 3 Jerusalem branches)
python3 scripts/ksp_stock.py --sku 20767 --all                      # by מק"ט, every branch
```

Stdlib only, no install. `--branch` accepts an id (`57`), key (`jeruscenter`) or a name substring (`קינג`, `talpiot`). Branch names start with the city, so a city name checks every branch in it: `--branch ירושלים` returned Har Hotzvim (27), King George (57) and Talpiot (68) (confirmed 2026-11-23). Repeat `--branch` for several cities. Output is JSON: per item `id`, `sku`, `name`, `price_ils`, `eilat_price_ils`, `url`, `branches_in_stock` (national count) and `branches[]` with `in_stock` and `last_unit`.

**Search in Hebrew as well** for generic products (`בקר משחק`, not just `gamepad`): KSP's search is title-based. Hebrew nouns: `docs/search-strategies.md`.

### Running it without a local install (gateway catalogue)

If you reached this skill through the gateway catalogue rather than an installed plugin, `scripts/ksp_stock.py` is not on disk. Fetch it and run it from a scratch dir:

1. `catalogue__read(["skill:israel-shopping/ksp-branch-stock/scripts/ksp_stock.py"])`.
2. Write the body verbatim to e.g. `/tmp/ksp-stock/ksp_stock.py` (an empty dir of its own).
3. `python3 -I /tmp/ksp-stock/ksp_stock.py 272655 --branch ירושלים`. Stdlib only; `-I` keeps the scratch dir out of the import path.

## If KSP blocks it (exit code 2)

KSP's bot filter passes these API calls only with browser-style `Sec-Fetch-*` headers, which the script sends. After roughly 100 rapid calls it starts returning 403 for search and item lookups for a while (the stock endpoint kept answering). On exit 2:

1. Open any `ksp.co.il` page in a real browser: the agent browser if one exists, else claude-in-chrome, else Playwright.
2. Take `scripts/ksp_stock_browser.js`, replace `__TARGET__` (query, URL or id) and `__BRANCHES__` (JSON array, `[]` = all), and pass it as the `function` of a browser evaluate call. It returns the same JSON.

## Reading the data

- `in_stock` comes from `qnt` in KSP's stock feed, which is a 0/1 flag, not a unit count.
- `last_unit` (KSP's `isLastItem`) is **unreliable; do not report "last unit" on its own.** In one run on 2026-11-23 it came back true for almost every in-stock branch across unrelated items (a monitor arm, a phone, a laundry shelf), so it may not mean "one unit left" (observed, unverified). Mention it only with a second signal (the site's popup says so, or the branch confirms), and then as "may be the last unit; phone ahead".
- **`branches_in_stock: 0` does not mean unavailable.** It covers branches only, not KSP's warehouse or online home delivery. On 2026-11-23 three Brateck desk frames (272655, 342225, 387754) showed 0 branches nationally while the site still sold them, with correct ids (observed). Report "not in any branch; online availability unknown" and point the user at the item page's delivery option, or ask the store.
- `branches_in_stock` equals the length of `pickupDeliveryBranches` in KSP's search results (checked across 10 items).
- Prices are VAT-inclusive ILS. Quote the regular price, not Eilat (`docs/search-strategies.md`).

## Output to the user

```
## <query> — KSP stock, <branch names>
Checked <time>.

| ₪ | Product | <Branch> | KSP-wide | Link |
|---|---|---|---|---|
| 105 | Logitech F310 | Yes | 73 branches | … |
| 1,489 | Brateck M07-23D frame | No | 0 branches (online availability unknown) | … |
```

List items not at the home branch but in stock nearby (same `region`) in a short note.

## Rules

- Never report stock you didn't fetch. If a call failed, say which.
- An item whose every branch is `in_stock: false` while the website shows "add to cart" has two causes. (1) The wrong id reached the stock endpoint (the `sku` trap in `docs/search-strategies.md`): the script avoids it, but check the `sku` field differs from `id`. (2) The ids are right and the item is sold online or from a warehouse only (see "Reading the data"). Never report "out of stock everywhere" or "unavailable"; say "not in any branch".
- An irrelevant search result (baby bottles for a desk frame) means the search missed, not that KSP lacks the item. Resolve the id and retry by id.
- Keep searches to what's needed (`--limit`): every result costs one stock call.
