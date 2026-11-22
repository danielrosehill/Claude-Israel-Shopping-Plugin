---
name: ask-store
description: Ask Israeli stores for their recommendation on a purchase with a short Hebrew message, ideally on WhatsApp, and use the replies to screen the stores for customer service as much as for product advice. Finds each store's WhatsApp/phone, drafts one short Hebrew message per store, sends only after the user approves the text, then logs reply time and quality and grades the store. Use for "ask the stores", "message X for their recommendation", "WhatsApp the shops", "see what the store recommends", or before choosing between Israeli vendors for a considered purchase.
---

# Ask stores for their recommendation (and screen their service)

Israeli retail returns are hard and delivery can be unreliable (`docs/israeli-retail-culture.md`), so how a store answers a pre-sale question is a cheap preview of how it treats you after the sale. This skill asks for a recommendation and records how the store responds.

## 1. Pick stores and find the channel
- Use the stores already found (e.g. from `find-product`) or the ones the user names. To find more local suppliers fast, Google `<brand model> site:il מחיר`.
- Find the store's WhatsApp, in this order:
  1. a `wa.me/<number>` or `api.whatsapp.com/send?phone=<number>` link on the product or contact page (extract only the digits, not the prefilled text);
  2. a mobile number (05x) on the contact page, which is usually WhatsApp;
  3. a WhatsApp Business landline (some stores run WhatsApp on 02/03/09 numbers; the site's WhatsApp button shows it).
- No WhatsApp: fall back to the site's chat, then email, then a phone call script. Note which channel was used.

## 2. Draft the message
Rules:
- **Hebrew, short: 2–4 lines.** Informal-polite (שלום / היי, תודה). No long specs, no English paragraphs; model names stay in Latin script.
- **Ask for their recommendation first**, with the use case in one line and a rough budget, then name the candidate you're considering. Open questions show whether they know the product category; the named model checks stock and price honesty.
- Ask about stock ("יש במלאי?") so the reply is checkable.
- No personal details beyond what's needed. Don't mention competitors' prices unless the user wants to negotiate.
- One message per store, same wording across stores, so replies are comparable.

Template:
```
שלום, אני מחפש/ת <מוצר> ל<שימוש בשורה אחת>, תקציב בערך <₪>.
מה הייתם ממליצים? שוקל/ת את <דגם>, יש אצלכם במלאי?
תודה!
```

## 3. Send
- **Show the user every draft and the destination number, and send only after they approve** (the text is drafted by the agent, not written by the user).
- Send through the user's WhatsApp tool if one is available (their own account, so replies come back to them); otherwise give a `wa.me/<number>?text=<urlencoded>` link per store for the user to tap.
- Record the send time.

## 4. Log and grade
Append to the purchase workspace (e.g. `stores-contacted.md`), one row per store:

| Store | Channel / number | Sent | First reply | Time to reply | Recommendation | Knowledge (1–5) | Stock/price answer | Tone | Verdict |
|---|---|---|---|---|---|---|---|---|---|

Grading:
- **Responsiveness**: same business day = good; next day = OK; no reply in 2 business days = fail.
- **Knowledge**: did they engage with the use case, or just paste a link / push the most expensive item?
- **Straightness**: clear stock answer and price, matching the website?
- Verdict: prefer / OK / avoid. Feed "avoid" into the purchase decision even when the store is cheapest.

Re-check replies later in the day; don't chase more than once.
