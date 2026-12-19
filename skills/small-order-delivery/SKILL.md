---
name: small-order-delivery
description: Cheapest delivered total for a small Israeli order where delivery fees (35-50 NIS) dwarf the goods: pickup, one vendor, AliExpress.
---

# Small order, big delivery fee

For low-value baskets (roughly under 300 NIS) of commodity items: signs, stickers, labels, small hardware, stationery.
Israeli online shops typically charge 35-50 NIS delivery and set free-delivery thresholds at 300 NIS or more, so the
fee can be a third or half of the order. The job is the lowest **delivered total**, not the lowest fee.

Use on "the shipping is 50 NIS", "find one that doesn't charge so much for delivery", "small order", "is it worth
ordering from AliExpress instead". For one exact branded model use `find-product`.

## Load first

Read `<plugin-data-dir>/preferences.json` if present (`<plugin-data-dir>` is defined in `docs/search-strategies.md`):

- `home_city` (Hebrew and English): where delivery and pickup are judged. Without it, ask once.
- `vendor_notes`: path or repo URL of the user's vendor delivery-terms file (free threshold, fee, pickup per domain).
  Read it before searching and add every fee or threshold you read to it afterwards, if the user keeps one.

Also read the `delivery` objects in `data/trusted-vendors.json` (free threshold, fee, lead time, date checked).

## 1. Fix the basket

List every line with quantity, size and material, and whether the text is stock or custom. The whole basket goes to
one vendor where possible: one fee, not one per item.

## 2. Search Israeli vendors in Hebrew (parallel)

Use the category noun, not the English word (signs: שלטים, שלט מספר, שלט PVC, שלט פורקס, שילוט, מדבקות מספרים,
plus the item text, e.g. מחסן). Look at small print shops, safety-sign shops and engravers as well as the chains.
A subagent (model sonnet) works well for this sweep. For each vendor record, from the page:

- unit price **for the size wanted**. The headline "from" price is usually the smallest size (2026-12-14: an
  engraved sign was "from 20 NIS", but 34 NIS at 15x15 cm). Read the size grid or the vendor's PDF catalogue.
- delivery fee, free threshold, and whether it reaches `home_city`;
- free pickup, especially in or near `home_city`;
- parcel locker or Israel Post option (rare for sign shops; say so when absent);
- whether custom text is possible, confirmed on the page or not.

## 3. Rank by delivered total

`delivered = sum(unit price x qty) + delivery fee` (or 0 with pickup, noting the trip). Then check:

- **Threshold padding:** if the gap to free delivery is smaller than the fee and there are things the user would
  buy anyway, say so. Never pad with filler.
- **Cheap unit, unknown fee:** a vendor with a much lower unit price and no published fee still ranks; give the
  break-even fee ("cheaper unless delivery is over X NIS") and the question to ask them.
- **Pickup:** a free-pickup shop in `home_city` is often the real winner; one phone call settles it.

## 4. AliExpress as the import comparison

Run `aliexpress-shopper/il-search-aliexpress` (Choice first) for the same basket. Choice ships free over US$12;
items under the US$75 de-minimis land without VAT (`israel-import-tax`). Custom-print listings (aluminium signs,
vinyl decals) are usually non-Choice with a separate shipping fee and 3-4 weeks delivery: read the fee on the
listing, and check whether a multi-pack can carry different text per piece (ask the seller if unstated).

## 5. Report

One table, cheapest delivered total first: vendor, product and size, unit price, quantity, delivery (fee / pickup),
delivered total, custom text, source URL, and confirmed vs inferred. Then one line: the recommendation and the
single question (call or WhatsApp) that would settle it. Nothing is ordered or messaged without the user's yes.

## Gotchas

- A low delivery fee can sit on a high unit price: 35 NIS delivery with 34 NIS signs came to ~273 NIS for seven,
  against 12 NIS signs elsewhere at ~84 NIS plus delivery (2026-12-14).
- Sign shops' floor-number signs often print a word above the digit (e.g. קומה); a bare digit needs a custom order.
- Embedded JSON prices on AliExpress search pages have been wrong; read the rendered listing price.
