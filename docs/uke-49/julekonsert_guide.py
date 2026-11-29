"""Julekonsert-guiden: tre karuseller (adventskalender, billigste først, bingo) av julekonsertene i en uke.
Alt kommer fra data/events.json. Kjør: python3 docs/uke-49/julekonsert_guide.py [ut-mappe] [fra] [til]
(standard: 2026-12-01 til 2026-12-06, mappe docs/uke-49/julekonsert-guide)."""
import datetime, json, math, random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from PIL import Image, ImageDraw, ImageFilter
import pages
from ukepost import B, F, M, block, logo, footer, wrap
from helgepost import fit

W, H, PAD = 1080, 1350, 72
CREAM, GOLD, CORAL, INK, SOFT = "#f6ecd6", "#ffcf70", "#ff8a6b", "#2a1243", "#d9cdee"
BULBS = ["#ff7a5a", "#ffcf70", "#8ddcff", "#ffa9dc"]
DAYC = ["#5ab7bf", "#f7c873", "#ec78ab", "#f08a4b", "#7fd49a", "#a995ff", "#ff8a6b"]
SKIP_TITLES = ("Trygve Seim",)          # jazz på Sobra, ikke en julekonsert


def load(fra, til):
    e = json.load(open(ROOT / "data" / "events.json")); e = e.get("events", e)
    cfg = pages.jul_config()
    occ = pages.occurrences(e, fra, til)
    con = [o for o in occ if o["cat"] == "konsert" and pages.is_jul(o, cfg) and not o["soldOut"] and not o["uncertain"]
           and not any(s in o["title"] for s in SKIP_TITLES)]
    shows = [o for o in occ if o["cat"] in ("show", "standup") and pages.is_jul(o, cfg) and not o["soldOut"] and not o["uncertain"]]
    key = lambda o: (o["date"], o.get("time") or "")
    return sorted(con, key=key), sorted(shows, key=key)


def dt(o): return datetime.date.fromisoformat(o["date"])
def wd(o): return pages.WD[dt(o).weekday()].capitalize()
def tm(o): return (o.get("time") or "")[:5]
def pr(o):
    t = pages.price_text(o)
    return {"Gratis": "gratis", "Pris hos arrangør": "pris hos arrangør"}.get(t, t)


def base(h=H, a="#150a30", b="#4d1f57", seed=3):
    img = Image.new("RGB", (W, h))
    d = ImageDraw.Draw(img)
    ca = tuple(int(a[i:i + 2], 16) for i in (1, 3, 5)); cb = tuple(int(b[i:i + 2], 16) for i in (1, 3, 5))
    for y in range(h):
        k = y / h; d.line((0, y, W, y), fill=tuple(int(ca[i] + (cb[i] - ca[i]) * k) for i in range(3)))
    ov = Image.new("RGBA", (W, h), (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
    r = random.Random(seed)
    for _ in range(110):
        x, y, s = r.random() * W, r.random() * h, r.uniform(1.5, 4.5)
        o.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, r.randint(70, 200)))
    pts = [(W * i / 24, 62 + 58 * math.sin(math.pi * ((W * i / 24) % (W / 2)) / (W / 2))) for i in range(25)]
    o.line(pts, fill=(20, 12, 36, 255), width=4)
    for i, (x, y) in enumerate(pts):
        c = tuple(int(BULBS[i % 4][j:j + 2], 16) for j in (1, 3, 5))
        for rr, al in ((46, 28), (30, 60)): o.ellipse((x - rr, y + 14 - rr, x + rr, y + 14 + rr), fill=c + (al,))
        o.ellipse((x - 10, y + 2, x + 10, y + 26), fill=c + (255,))
    ov = ov.filter(ImageFilter.GaussianBlur(.6))
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    return img, ImageDraw.Draw(img)


def foot(img, d, n, total, h=H):
    footer(img, d, h - 56, CREAM, f"{n} / {total}", SOFT)


def title(d, text, y, sizes=(120, 108, 96, 86), lines=2, fill=CREAM, x=PAD):
    f, s, ls = block(d, text, B, sizes, W - 2 * PAD, lines)
    for i, l in enumerate(ls): d.text((x, y + i * round(s * 1.02)), l, font=f, fill=fill)
    return y + round(s * 1.02) * len(ls)


def arch(d, x, y, w, h, fill, outline=None):
    d.ellipse((x, y, x + w, y + w), fill=fill, outline=outline, width=4)
    d.rectangle((x, y + w // 2, x + w, y + h), fill=fill)
    if outline:
        d.line((x, y + w // 2, x, y + h), fill=outline, width=4); d.line((x + w, y + w // 2, x + w, y + h), fill=outline, width=4)


def card(d, x, y, w, h, o, big=True):
    d.rounded_rectangle((x, y, x + w, y + h), 34, fill=CREAM)
    d.text((x + 36, y + 24), f"KL. {tm(o)}" if tm(o) else "", font=M(30), fill="#d9552f")
    f, s, ls = block(d, o["title"], B, (50, 44, 40, 36), w - 72, 2)
    ty = y + 64
    for i, l in enumerate(ls): d.text((x + 36, ty + i * round(s * 1.04)), l, font=f, fill=INK)
    d.text((x + 36, y + h - 24), fit(d, f"{o['venue']} · {pr(o)}", F(31, 600), w - 72), font=F(31, 600), fill="#5a4670", anchor="ls")


def cta_slide(path, head, n, total, shows, sub):
    img, d = base(seed=9)
    y = title(d, head, 190, (110, 100, 92), 3)
    f = F(40, 500)
    for i, l in enumerate(wrap(d, sub, f, W - 2 * PAD)): d.text((PAD, y + 30 + i * 52), l, font=f, fill=SOFT)
    y = y + 30 + 52 * len(wrap(d, sub, f, W - 2 * PAD)) + 50
    if shows:
        d.text((PAD, y), "OGSÅ I JULEUKA", font=M(30), fill=GOLD); y += 54
        seen = {}
        for o in shows: seen.setdefault(o["title"], []).append(dt(o))
        for t, ds in list(seen.items())[:4]:
            span = f"{ds[0].day}." if ds[0] == ds[-1] else f"{ds[0].day}.–{ds[-1].day}."
            lab = f"{pages.short_name(t, 28)} · {span} des."
            w = d.textlength(lab, font=F(34, 700)) + 48
            d.rounded_rectangle((PAD, y, PAD + w, y + 64), 32, fill="#3a1f58", outline="#6b4c9a", width=2)
            d.text((PAD + 24, y + 32), lab, font=F(34, 700), fill=CREAM, anchor="lm"); y += 82
    d.rounded_rectangle((PAD, 1020, W - PAD, 1150), 28, fill="#2a1450", outline="#6b4c9a", width=2)
    d.text((PAD + 36, 1085), "Alle julearrangementer:", font=F(38, 600), fill=CREAM, anchor="lm")
    d.text((PAD + 36 + d.textlength("Alle julearrangementer: ", font=F(38, 600)), 1085), "kaskjerda.no", font=F(38, 800), fill=GOLD, anchor="lm")
    foot(img, d, n, total); img.save(path, optimize=True)


# 1. Adventskalender ---------------------------------------------------------------------------------------
def kalender(con, shows, days, out):
    by = {d: [o for o in con if dt(o) == d] for d in days}
    live = [d for d in days if by[d]]
    total = 2 + len(live)
    img, d = base(seed=1)
    d.text((PAD, 150), "UKE 49 · JULEKONSERTER", font=M(34), fill=GOLD)
    title(d, "Julekonsert-\nkalenderen".replace("\n", " "), 205, (136, 124, 112), 2)
    dw, dh, gx, gy = 276, 262, 54, 34
    y0 = 520
    for i, day in enumerate(days[:6]):
        x = PAD + (i % 3) * (dw + gx); y = y0 + (i // 3) * (dh + gy)
        on = bool(by[day])
        arch(d, x, y, dw, dh, GOLD if on else "#2a1648", None if on else "#5a3a86")
        d.text((x + dw // 2, y + 140), str(day.day), font=B(140), fill=INK if on else "#7a5ca6", anchor="mm")
        n = len(by[day])
        d.text((x + dw // 2, y + dh - 30), (f"{n} konsert" + ("er" if n > 1 else "")) if on else "ingen konsert",
               font=F(30, 700), fill=INK if on else "#9d86c4", anchor="mm")
    d.text((PAD, 1150), "Én luke per dag. Sveip →", font=F(38, 600), fill=SOFT, anchor="ls")
    foot(img, d, 1, total); img.save(out / "kalender-1.png", optimize=True)
    for k, day in enumerate(live, 2):
        img, d = base(seed=k)
        cs = by[day]
        arch(d, PAD, 150, 190, 250, GOLD)
        d.text((PAD + 95, 300), str(day.day), font=B(150), fill=INK, anchor="mm")
        d.text((PAD + 240, 190), f"{pages.WD[day.weekday()].upper()}", font=M(40), fill=GOLD)
        d.text((PAD + 240, 245), f"{day.day}. {pages.MO[day.month - 1].upper()}", font=B(62), fill=CREAM)
        d.text((PAD + 240, 330), f"{len(cs)} julekonsert" + ("er" if len(cs) > 1 else ""), font=F(40, 600), fill=SOFT)
        ch = 236
        y = 440
        for o in cs:
            card(d, PAD, y, W - 2 * PAD, ch, o); y += ch + 20
        foot(img, d, k, total); img.save(out / f"kalender-{k}.png", optimize=True)
    cta_slide(out / f"kalender-{total}.png", "Sveip, lagre og ta med noen", total, total, shows,
              "Alle julekonsertene, med pris og billettlenke, ligger samlet på kaskjerda.no.")
    return total


# 2. Billigste først ---------------------------------------------------------------------------------------
def ticket(d, x, y, w, h, o):
    d.rounded_rectangle((x, y, x + w, y + h), 30, fill=CREAM)
    sx = x + 290
    d.line((sx, y + 18, sx, y + h - 18), fill="#cdbf9f", width=3)
    for cy in (y, y + h): d.ellipse((sx - 14, cy - 14, sx + 14, cy + 14), fill="#2b1346")
    p = o.get("priceMin")
    t = pr(o)
    if p == 0: big, small = "GRATIS", ""
    elif p is not None: big, small = f"{p},-", "fra" if t.startswith("fra") else ""
    else: big, small = "?", "pris ukjent"
    fb = B(78 if p is not None and p != 0 else 70, 800)
    if big == "GRATIS": fb = B(60, 800)
    d.text((x + 145, y + h // 2 - (14 if small else 0)), big, font=fb, fill="#d9552f" if p != 0 else "#2f9b5b", anchor="mm")
    if small:
        for i, l in enumerate(small.split("\n")): d.text((x + 145, y + h // 2 + 50 + i * 28 - (6 if "\n" in small else 0)), l, font=F(26, 700), fill="#5a4670", anchor="mm")
    f, s, ls = block(d, o["title"], B, (42, 38, 34), w - 290 - 60, 2)
    ty = y + 22
    for i, l in enumerate(ls): d.text((sx + 30, ty + i * round(s * 1.04)), l, font=f, fill=INK)
    meta = f"{wd(o)[:3]} {dt(o).day}. des · {tm(o)} · {o['venue']}"
    d.text((sx + 30, y + h - 24), fit(d, meta, F(27, 700), w - 290 - 60), font=F(27, 700), fill="#d9552f", anchor="ls")


def pris(con, shows, out):
    tiers = [("Gratis", "Gratis julekonserter", [o for o in con if o.get("priceMin") == 0]),
             ("Under 300", "Under 300 kr", [o for o in con if o.get("priceMin") not in (None, 0) and o["priceMin"] < 300]),
             ("300 og opp", "300 kr og opp", [o for o in con if o.get("priceMin") is not None and o["priceMin"] >= 300])]
    unk = [o for o in con if o.get("priceMin") is None]
    tiers = [t for t in tiers if t[2]]
    cnt = [len(t[2]) for t in tiers]
    if unk and tiers: tiers[-1][2].extend(unk)
    total = 2 + len(tiers)
    img, d = base(seed=21)
    d.text((PAD, 150), "UKE 49 · JULEKONSERTER", font=M(34), fill=GOLD)
    y = title(d, "Hva koster julekonserten?", 205, (136, 124, 112, 100), 2)
    for i, ((_, lab, evs), c) in enumerate(zip(tiers, cnt)):
        yy = 640 + i * 150
        d.rounded_rectangle((PAD, yy, W - PAD, yy + 118), 30, fill="#2a1450", outline="#6b4c9a", width=2)
        d.text((PAD + 36, yy + 59), lab, font=B(48), fill=CREAM, anchor="lm")
        d.text((W - PAD - 36, yy + 59), f"{c} stk", font=M(38), fill=GOLD, anchor="rm")
    d.text((PAD, 1150), f"{len(con)} julekonserter denne uka, sortert etter pris →", font=F(38, 600), fill=SOFT, anchor="ls")
    foot(img, d, 1, total); img.save(out / "pris-1.png", optimize=True)
    for k, (_, lab, evs) in enumerate(tiers, 2):
        img, d = base(seed=30 + k)
        d.text((PAD, 150), "JULEKONSERTER · UKE 49", font=M(34), fill=GOLD)
        title(d, lab, 205, (124, 112, 100, 90), 1)
        ch = 216 if len(evs) <= 3 else 196
        y = 390
        for o in sorted(evs, key=lambda o: (o.get("priceMin") is None, o.get("priceMin") or 0, o["date"])):
            ticket(d, PAD, y, W - 2 * PAD, ch, o); y += ch + (20 if len(evs) <= 3 else 16)
        foot(img, d, k, total); img.save(out / f"pris-{k}.png", optimize=True)
    cta_slide(out / f"pris-{total}.png", "Lagre den. Spar til billetten.", total, total, shows,
              "Priser og billettlenker for alle julekonsertene står på kaskjerda.no.")
    return total


# 3. Bingo -------------------------------------------------------------------------------------------------
def bingo_card(con, path, h=H):
    story = h != H
    img, d = base(h, seed=41)
    top = 250 if story else 130
    d.text((PAD, top), "KRYSS AV DEM DU REKKER", font=M(34), fill=GOLD)
    d.text((PAD - 4, top + 50), "Julekonsert-bingo", font=B(88), fill=CREAM)
    cw, ch, gap = 296, (300 if story else 268), 24
    y0 = top + 215
    for i, o in enumerate(con[:9]):
        x = PAD + (i % 3) * (cw + gap); y = y0 + (i // 3) * (ch + gap)
        d.rounded_rectangle((x, y, x + cw, y + ch), 28, fill=CREAM)
        d.rounded_rectangle((x, y, x + cw, y + 14), 7, fill=DAYC[dt(o).weekday()])
        d.text((x + 22, y + 40), f"{wd(o)[:3].upper()} {dt(o).day}. DES", font=M(24), fill="#d9552f")
        d.rounded_rectangle((x + cw - 62, y + 28, x + cw - 22, y + 68), 10, outline="#bfae8c", width=4)
        f, s, ls = block(d, o["title"].replace(" – ", ": "), B, (38, 34, 31, 28, 26), cw - 44, 3)
        for j, l in enumerate(ls[:3]): d.text((x + 22, y + 90 + j * round(s * 1.06)), l, font=f, fill=INK)
        d.text((x + 22, y + ch - 24), fit(d, f"{tm(o)} · " + pr(o).replace("pris hos arrangør", "pris ukjent"), F(25, 700), cw - 44), font=F(25, 700), fill="#5a4670", anchor="ls")
    d.text((PAD, top + 160), "Ta skjermbilde, kryss av og tagg den du går med.", font=F(32, 600), fill=SOFT, anchor="lt")
    footer(img, d, h - (270 if story else 56), CREAM, "" if story else "2 / 3", SOFT)
    img.save(path, optimize=True)


def bingo(con, shows, out):
    img, d = base(seed=40)
    d.text((PAD, 150), "UKE 49 · JULEKONSERTER", font=M(34), fill=GOLD)
    title(d, "Julekonsert- bingo", 205, (140, 128, 116), 2)
    n = len(con)
    f = F(44, 500)
    for i, l in enumerate(wrap(d, f"{n} julekonserter på seks dager. Hvor mange rekker du?", f, W - 2 * PAD)): d.text((PAD, 520 + i * 58), l, font=f, fill=SOFT)
    for i in range(9):
        x = (W - 428) // 2 + (i % 3) * 150; y = 720 + (i // 3) * 150
        d.rounded_rectangle((x, y, x + 128, y + 128), 24, fill=GOLD if i in (0, 4, 8) else "#2a1450", outline="#6b4c9a", width=3)
        if i in (0, 4, 8): d.line((x + 36, y + 66, x + 58, y + 90, x + 96, y + 38), fill=INK, width=12, joint="curve")
    foot(img, d, 1, 3); img.save(out / "bingo-1.png", optimize=True)
    bingo_card(con, out / "bingo-2.png")
    bingo_card(con, out / "bingo-historie.png", 1920)
    cta_slide(out / "bingo-3.png", "Hvor mange fikk du?", 3, 3, shows, "Skriv det i kommentarfeltet. Alle julekonsertene med pris og billettlenke: kaskjerda.no.")
    return 3


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/uke-49/julekonsert-guide"
    fra = datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else datetime.date(2026, 12, 1)
    til = datetime.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else datetime.date(2026, 12, 6)
    out.mkdir(parents=True, exist_ok=True)
    con, shows = load(fra, til)
    days = [fra + datetime.timedelta(days=i) for i in range((til - fra).days + 1)]
    print(len(con), "julekonserter:", [(o["date"][5:], o["title"][:24]) for o in con])
    print("kalender", kalender(con, shows, days, out), "pris", pris(con, shows, out), "bingo", bingo(con, shows, out))


if __name__ == "__main__":
    main()
