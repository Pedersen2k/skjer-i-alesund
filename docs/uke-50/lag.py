"""Uke 50: tre karuseller for tirsdag 8. – torsdag 10. des. Bruker malen til scripts/ukepost.py.
Kjør: python3 docs/uke-50/lag.py"""
import datetime, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
import ukepost as u
import pages
from ukepost import *
from helgepost import no_emoji, fit

A, B_END = datetime.date(2026, 12, 8), datetime.date(2026, 12, 10)
events, films = load()
u.DAYS = 3

# ---- A: Uka i Ålesund, tir–tors ----
days = tips(events, films, A, set())
for d in days:
    d["i"] = d["day"].weekday()          # farge og ukedag etter ekte ukedag
ukefolder = HERE / "karusell-uka"; ukefolder.mkdir(exist_ok=True)
for f in ukefolder.glob("*.png"): f.unlink()

def cover(days, path):
    img, dr = new(INK)
    dr.text((PAD, PAD), f"UKE 50 · {span(A, B_END).upper()}", font=M(34), fill=GOLD)
    im, mask = logo(76); img.paste(im, (W - PAD - 76, PAD - 16), mask)
    f = B(150)
    dr.text((PAD - 6, 150), "Uka i", font=f, fill=LIGHT)
    dr.text((PAD - 6, 292), "Ålesund", font=f, fill=LIGHT)
    dr.text((PAD, 478), "Tirsdag til torsdag: ett tips for hver dag →", font=F(44), fill=SOFT)
    row = 214; y = H - row * len(days)
    for d in days:
        dr.rectangle((0, y, W, y + row), fill=DAY_COLOR[d["i"] % 4 if d["i"] < 4 else 0])
        dr.text((PAD, y + row // 2), pages.WD_SHORT[d["i"]], font=B(84), fill=INK, anchor="lm")
        t = d["tip"]
        label = "Kinokveld på ODEON" if t.get("kino") else pages.short_name(no_emoji(t["title"]), 40)
        ft = F(46, 700)
        dr.text((PAD + 232, y + row // 2), fit(dr, label, ft, W - 2 * PAD - 232), font=ft, fill=INK, anchor="lm")
        y += row
    img.save(path, optimize=True)

cover(days, ukefolder / "uka-1.png")
for n, d in enumerate(days, 2):
    uka_day(d, n, len(days) + 1, ukefolder / f"uka-{n}.png")
    uka_day(d, n, len(days) + 1, HERE / "historier" / f"{d['day']}-tips.png", STORY) if (HERE / "historier").mkdir(exist_ok=True) is None else None
tipset = [(d["day"], d["tip"]) for d in days]

# ---- B: Under hundrelappen, tir–tors ----
cheap = [e for e in pages.occurrences([e for e in events if ok(e) and e.get("priceMin") is not None and e["priceMin"] <= BILLIG_MAX], A, B_END)]
cheap.sort(key=lambda o: (o["priceMin"], o["date"], o.get("time") or ""))
for o in cheap: o["days"] = [o["date"]]
main = sorted(cheap[:5], key=lambda o: (o["date"], o.get("time") or ""))
rest = sorted(cheap[5:], key=lambda o: (o["date"], o.get("time") or ""))
bf = HERE / "karusell-billig"; bf.mkdir(exist_ok=True)
for f in bf.glob("*.png"): f.unlink()
def bcover(path):
    img, dr = new(GOLD)
    dr.text((PAD, PAD), f"ÅLESUND · {span(A, B_END).upper()}", font=M(34), fill=INK)
    allv = main + rest; n = len(allv); g = sum(1 for e in allv if e["priceMin"] == 0)
    sub = f"{n} ting å finne på tirsdag–torsdag. {g} er gratis."
    foot = footer(img, dr, H - 56, INK, "Sveip →", right_font=F(34, 700))
    f, s, lines = block(dr, "Under hundrelappen", B, (104,), W - 2 * PAD)
    sl = wrap(dr, sub, F(44), W - 2 * PAD); y = foot - 64 - 54 * len(sl)
    for i, l in enumerate(sl): dr.text((PAD, y + i * 54), l, font=F(44), fill=INK)
    y -= 24 + round(s) * len(lines)
    for i, l in enumerate(lines): dr.text((PAD - 4, y + i * s), l, font=f, fill=INK)
    dr.text((PAD - 14, y - 356), "100,-", font=B(330), fill=INK)
    img.save(path, optimize=True)
total = len(main) + 1 + bool(rest)
bcover(bf / "billig-1.png")
for i, e in enumerate(main):
    billig_slide(e, i + 2, total, not rest and i == len(main) - 1, bf / f"billig-{i + 2}.png")
if rest: billig_rest(rest, total, total, bf / f"billig-{total}.png")

# ---- C: Hele programmet: tir+ons på ett bilde, tors på et ----
pf = HERE / "karusell-program"; pf.mkdir(exist_ok=True)
for f in pf.glob("*.png"): f.unlink()
daylist = []
for i in range(3):
    day = A + datetime.timedelta(days=i)
    evs = sorted(pages.occurrences([e for e in events if ok(e)], day, day), key=lambda e: (e.get("time") or "99", e["title"]))
    daylist.append((day, evs))
img, dr = new(INK)
dr.text((PAD, PAD), f"UKE 50 · {span(A, B_END).upper()}", font=M(34), fill=GOLD)
im, mask = logo(76); img.paste(im, (W - PAD - 76, PAD - 16), mask)
dr.text((PAD - 6, 170), "Hele programmet", font=B(98), fill=LIGHT)
dr.text((PAD - 6, 290), "tirsdag–torsdag", font=B(98), fill=GOLD)
dr.text((PAD, 450), "Alt som skjer, med tid og pris →", font=F(44), fill=SOFT)
row = 214; y = H - row * 3
for day, evs in daylist:
    dr.rectangle((0, y, W, y + row), fill=DAY_COLOR[day.weekday()])
    dr.text((PAD, y + row // 2), pages.WD_SHORT[day.weekday()], font=B(84), fill=INK, anchor="lm")
    dr.text((PAD + 232, y + row // 2), f"{len(evs)} arrangementer", font=F(46, 700), fill=INK, anchor="lm")
    y += row
img.save(pf / "program-1.png", optimize=True)

def rows(dr, evs, y, color, rh, x0=PAD):
    for e in evs:
        t = (e.get("time") or "").replace(" og ", "/")
        dr.text((x0, y + 4), t[:5], font=M(40), fill=color)
        dr.text((x0 + 170, y), fit(dr, no_emoji(e["title"]), B(42), W - x0 - PAD - 170), font=B(42), fill=LIGHT)
        price = pages.price_text(e); price = "" if price == "Pris hos arrangør" else price
        if len(set((e.get("time") or "").split(" og "))) > 1 or " og " in (e.get("time") or ""):
            price = (price + " · " if price else "") + "kl. " + e["time"].replace(" og ", " og ")
        sub = " · ".join(p for p in [e["venue"].split(",")[0], price] if p)
        dr.text((x0 + 170, y + 52), fit(dr, sub, F(30), W - x0 - PAD - 170), font=F(30), fill=GREEN if price == "Gratis" else SOFT)
        y += rh
    return y

# tir + ons
img, dr = new(INK)
foot = footer(img, dr, H - 56, LIGHT, "2 / 4", MUTED)
y = 50
for day, evs in daylist[:2]:
    c = DAY_COLOR[day.weekday()]
    dr.rounded_rectangle((PAD // 2, y, W - PAD // 2, y + 86), radius=24, fill=c)
    dr.text((PAD, y + 43), f"{pages.WD[day.weekday()].capitalize()} {day.day}. {pages.MO[day.month - 1]}", font=B(46), fill=INK, anchor="lm")
    y = rows(dr, evs, y + 114, c, 112) + 24
img.save(pf / "program-2.png", optimize=True)
# tors
day, evs = daylist[2]
c = DAY_COLOR[day.weekday()]
img, dr = new(c)
dr.text((PAD, 60), f"{day.day}. {pages.MO[day.month - 1].upper()}", font=M(34), fill=INK)
dr.text((PAD - 6, 96), "Torsdag", font=B(150), fill=INK)
foot = footer(img, dr, H - 56, INK, "3 / 4")
dr.rounded_rectangle((PAD // 2, 300, W - PAD // 2, foot - 30), radius=36, fill=INK)
rows(dr, evs, 330, c, min(146, (foot - 30 - 300 - 50) // len(evs)))
img.save(pf / "program-3.png", optimize=True)
# slutt
img, dr = new(INK)
dr.text((PAD, PAD), "ALT MED PRIS", font=M(34), fill=GOLD)
dr.text((PAD - 4, 420), "Hele programmet", font=B(92), fill=LIGHT)
dr.text((PAD - 4, 530), "på kaskjerda.no", font=B(92), fill=GOLD)
dr.text((PAD, 680), "Billettlenker, priser og kart.", font=F(44), fill=SOFT)
dr.text((PAD, 740), "Lagre innlegget og send det til en venn!", font=F(44), fill=SOFT)
footer(img, dr, H - 56, LIGHT, "4 / 4")
img.save(pf / "program-4.png", optimize=True)

import json
print(json.dumps({"tips": [(str(d), t.get("title", "kino"), t.get("time"), t.get("venue"), t.get("price")) for d, t in tipset],
                  "billig": [(o["date"], o["title"], o.get("time"), o["venue"], o.get("price")) for o in main + rest]}, ensure_ascii=False, indent=1))
