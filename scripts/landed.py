#!/usr/bin/env python3
"""Landed unit cost: compare shops selling the same item in singles, packs and minimum orders.

  landed.py offers.json --qty 24 [--qty 50 ...] [--vat 0.18] [--json]

offers.json: {"unit_kg": 0.28, "offers": [{
  "shop": "...", "item": "...", "url": "...",
  "price": 545, "pack": 24,          # price of one pack; pack defaults to 1
  "min_units": 10,                   # optional minimum order
  "vat": "incl" | "excl" | "unknown",
  "delivery": {"fee": 47} | {"tiers": [[25, 65], [70, 185]]}   # [max kg, fee]
            | {"fee": 30, "free_over": 300, "free_max_kg": 20} | {"unknown": true},
  "pickup": "Beit Shemesh"           # optional, free pickup point: adds a second row
}]}
Units are rounded up to whole packs. The unit cost divides by the units NEEDED, so surplus is not
credited (surplus is shown). Unknown delivery ranks last, with its break-even fee.
"""
import argparse, json, math


def fee(d, goods, kg):
    if not d:
        return None
    if "free_over" in d and goods >= d["free_over"] and (kg is None or kg <= d.get("free_max_kg", 1e9)):
        return 0
    if "tiers" in d:
        if kg is None:
            return None
        return next((f for limit, f in d["tiers"] if kg <= limit), None)
    return d.get("fee")  # None when unknown


def rows(data, qty, vat):
    out, unit_kg = [], data.get("unit_kg")
    for o in data["offers"]:
        pack = o.get("pack", 1)
        units = math.ceil(max(qty, o.get("min_units", 0)) / pack) * pack
        goods = units / pack * o["price"] * (1 + vat if o.get("vat") == "excl" else 1)
        kg = units * unit_kg if unit_kg else None
        base = {"shop": o["shop"], "item": o.get("item", ""), "units": units, "surplus": units - qty,
                "goods": round(goods, 2), "vat": o.get("vat", "unknown"), "url": o.get("url")}
        f = fee(o.get("delivery"), goods, kg)
        out.append({**base, "how": "delivered", "fee": f,
                    "total": None if f is None else round(goods + f, 2),
                    "unit": None if f is None else round((goods + f) / qty, 2)})
        if o.get("pickup"):
            out.append({**base, "how": f"pickup {o['pickup']}", "fee": 0,
                        "total": round(goods, 2), "unit": round(goods / qty, 2)})
    best = min((r["total"] for r in out if r["total"] is not None and r["how"] == "delivered"), default=None)
    for r in out:
        if r["total"] is None and best is not None:
            r["break_even_fee"] = round(best - r["goods"], 2)
    return sorted(out, key=lambda r: (r["unit"] is None, r["unit"] or r["goods"]))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("offers")
    p.add_argument("--qty", type=int, action="append", required=True)
    p.add_argument("--vat", type=float, default=0.18)
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    data = json.load(open(a.offers, encoding="utf-8"))
    result = {q: rows(data, q, a.vat) for q in a.qty}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=1))
        return
    for q, rs in result.items():
        print(f"\n## {q} units\n\n| Shop | Item | Buy | Goods | Delivery | Total | Landed/unit |\n|---|---|--:|--:|---|--:|--:|")
        for r in rs:
            if r["total"] is None:
                be = r.get("break_even_fee")
                how = "unknown" + ("" if be is None else f"; wins under {be:g}" if be > 0 else "; cannot win")
            else:
                how = f"{r['fee']:g}" if r["how"] == "delivered" else r["how"]
            tot, unit = ("?", "?") if r["total"] is None else (f"{r['total']:g}", f"{r['unit']:.2f}")
            print(f"| {r['shop']} | {r['item']} | {r['units']} | {r['goods']:g} | {how} | {tot} | {unit} |")


if __name__ == "__main__":
    main()
