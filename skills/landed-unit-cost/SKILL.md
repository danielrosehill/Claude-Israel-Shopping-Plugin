---
name: landed-unit-cost
description: Compare Israeli shops on landed cost per unit, so singles, 24-packs, minimum orders and different delivery fees are judged on the same basis at the quantity wanted. Use on "best unit price", "is the 24-pack cheaper", "landed unit cost", "cheapest way to buy 24 of these", "how many should I buy to make delivery worth it", or any multi-unit order of one commodity item from domestic shops.
---

# Landed unit cost

`landed = (packs x pack price + VAT if excluded + delivery to the user's city) / units needed`

For a mixed small basket use `small-order-delivery`; for imports use `israel-import-tax`.

1. **Fix the item and quantity.** Exact size or standard, unit weight (delivery tiers need it), target quantity,
   and whether it must match something already owned. Same-numbered products from different makers can differ.
2. **Collect offers in the user's own browser** (Claude in Chrome) when it is connected, not with `curl` or scripts:
   shops rate-limit those (HTTP 429). Search Hebrew for the single and for the pack: `מארז N יחידות`, `אריזה N יחידות`, `קרטון`.
   One shop can sell the single cheaper than its own pack, so record both as separate offers.
3. **Get the delivery fee for that quantity**, not the headline fee: from the product page, the
   shipping policy's weight table or free-delivery threshold. If only the cart shows it, ask before adding anything
   to a signed-in cart. The user's vendor database, if there is one,
   comes first (`vendor_notes` in `<plugin-data-dir>/preferences.json`). Mark a fee you could not read
   `{"unknown": true}`; never guess it.
4. **Run** `python3 <plugin root>/scripts/landed.py offers.json --qty 24 --qty 50 --qty 100` (offer format in its
   docstring). Several quantities show whether buying more pays.
5. **Report** the table, then one line: the pick, and how much it saves over the runner-up. Pickup rows need a trip,
   so rank them beside delivered rows, not above. A shop with unknown delivery gets its break-even fee.
   A gap under about 5% is a tie: decide on compatibility, lead time and trust.

Save new fees to the user's vendor database. Do not contact shops unless asked.

## Gotchas

- A very low unit price can hide pallet delivery: 17 ILS bins with a 450 ILS Jerusalem fee (cart, 2026-12-21).
- A pack is not always a discount: 797 for 24 against 19.90 for a comparable single at the same shop (2026-12-21).
- Bulky light goods can be charged by volume; a weight table does not show that.
