"""Facebook-forslag for kommende uke: tre typer bilder med ekte arrangementer fra data/events.json.
Kjør: python3 docs/uke-49/facebook/fb_forslag.py [mandag, standard 2026-11-30]"""
import datetime, re, sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "docs/uke-49"))
from PIL import Image, ImageDraw
import pages, ukepost as U
from ukepost import B, F, M, block, footer
from helgepost import fit
import julekonsert_guide as J

W, H, PAD = 1080, 1350, 72
INK, CREAM = "#0f1a1f", "#f6ecd6"
mon = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.date(2026, 11, 30)
sun = mon + datetime.timedelta(days=6)
ev = json.load(open(ROOT / "data/events.json")); ev = ev.get("events", ev)
occ = [o for o in pages.occurrences(ev, mon, sun) if U.ok(o)]
dd = lambda o: datetime.date.fromisoformat(o["date"])
tm = lambda o: (o.get("time") or "")[:5]
pr = J.pr
SKIP = re.compile(r"DJ hver|hver lørdag|hver helg", re.I)
DAYC = ["#5ab7bf", "#f7c873", "#ec78ab", "#f08a4b", "#7fd49a", "#a995ff", "#ff8a6b"]


def uniq(evs):
    seen, out = set(), []
    for o in evs:
        if o["title"] in seen: continue
        seen.add(o["title"]); out.append(o)
    return out

def canvas(bg):
    im = Image.new("RGB", (W, H), bg); return im, ImageDraw.Draw(im)

def ranked(evs, used=()):
    return sorted(evs, key=lambda o: (o["title"] in used, U.CAT_RANK.get(o["cat"], 3), o.get("priceMin") is None, o.get("time") or "99"))

def short(o, n=30):
    return pages.short_name(o["title"], n)


# 1. Ukeprogrammet (ett bilde) --------------------------------------------------------------------------
def ukeprogram():
    im, d = canvas(INK)
    d.text((PAD, 70), f"UKE {mon.isocalendar()[1]} · {mon.day}. NOV–{sun.day}. DES".upper() if mon.month == 11 else f"UKE {mon.isocalendar()[1]}", font=M(34), fill="#ffcf70")
    d.text((PAD - 4, 112), "Uka i Ålesund", font=B(104, 800), fill=CREAM)
    used, y, bh = set(), 250, 138
    for i in range(7):
        day = mon + datetime.timedelta(days=i)
        today = uniq([o for o in occ if dd(o) == day and not SKIP.search(o["title"])])
        pick = ranked(today, used)[:2]
        used.update(o["title"] for o in pick)
        d.rectangle((0, y, W, y + bh - 6), fill=DAYC[i])
        d.text((PAD, y + (bh - 6) // 2), pages.WD_SHORT[i], font=B(64, 800), fill=INK, anchor="lm")
        for k, o in enumerate(pick):
            f = B(33, 700)
            line = f"{tm(o) + ' ' if tm(o) else ''}{short(o, 28)}"
            d.text((250, y + 22 + k * 46), fit(d, line, f, 520), font=f, fill=INK)
            p = pr(o).replace("pris hos arrangør", "")
            if p: d.text((W - 170, y + 22 + k * 46 + 2), p, font=F(27, 800), fill=INK, anchor="ra")
        more = len(today) - len(pick)
        if more > 0: d.text((W - PAD, y + (bh - 6) // 2), f"+{more}", font=B(46, 800), fill=INK, anchor="rm")
        y += bh
    footer(im, d, H - 28, CREAM, "alle med pris: kaskjerda.no", "#ffcf70")
    im.save(HERE / "forslag-1-ukeprogram.png", optimize=True)


# 2. Etter humør (ett bilde) ----------------------------------------------------------------------------
def humor():
    cats = [
        ("Julekonserter", "#ff8a6b", [o for o in occ if o in J.load(mon, sun)[0] or any(o["id"] == c["id"] for c in J.load(mon, sun)[0])]),
        ("Show og humor", "#f7c873", [o for o in occ if o["cat"] in ("show", "standup")]),
        ("For barna", "#7fd49a", [o for o in occ if o["cat"] == "barn" or re.search(r"kids|putti|familie|barn", o["title"], re.I)]),
        ("Gratis", "#5ab7bf", [o for o in occ if o.get("priceMin") == 0]),
        ("Ut på byen", "#ec78ab", [o for o in occ if (o["cat"] in ("klubb", "quiz") or re.search(r"karaoke|kamelen", o["title"], re.I)) and not SKIP.search(o["title"])]),
        ("Sport", "#a995ff", [o for o in occ if o["cat"] == "sport"]),
    ]
    im, d = canvas("#14272f")
    d.text((PAD, 70), "UKE 49 · ETTER HUMØR", font=M(34), fill="#ffcf70")
    d.text((PAD - 4, 112), "Hva er du i humør til?", font=B(70, 800), fill=CREAM)
    tw, th, gx, gy, y0 = 456, 300, 24, 22, 250
    for i, (name, col, evs) in enumerate(cats):
        x = PAD + (i % 2) * (tw + gx); y = y0 + (i // 2) * (th + gy)
        d.rounded_rectangle((x, y, x + tw, y + th), 30, fill=col)
        d.text((x + 28, y + 26), name, font=B(48, 800), fill=INK)
        evs = uniq(sorted(evs, key=lambda o: (o["date"], o.get("time") or "")))
        for k, o in enumerate(evs[:4]):
            line = f"{pages.WD_SHORT[dd(o).weekday()]} · {o['title']}"
            d.text((x + 28, y + 100 + k * 44), fit(d, line, F(29, 700), tw - 56), font=F(29, 700), fill=INK)
        if len(evs) > 4: d.text((x + tw - 28, y + th - 20), f"+{len(evs) - 4} til", font=F(28, 800), fill=INK, anchor="rs")
        if not evs: d.text((x + 28, y + 110), "ingenting denne uka", font=F(29, 600), fill=INK)
    footer(im, d, H - 28, CREAM, "alle med pris: kaskjerda.no", "#ffcf70")
    im.save(HERE / "forslag-2-humor.png", optimize=True)


# 3. Dag for dag (album: fredag, lørdag, søndag) ---------------------------------------------------------
def dagen(day, name, bg):
    evs = uniq([o for o in occ if dd(o) == day and not SKIP.search(o["title"])])
    timed = [o for o in evs if tm(o)]
    top = sorted(ranked(timed)[:8], key=tm)
    im, d = canvas(bg)
    d.text((PAD, 80), f"{day.day}. DESEMBER" if day.month == 12 else f"{day.day}. NOVEMBER", font=M(40), fill="#7fd1ff")
    d.text((PAD - 6, 125), name, font=B(190, 800), fill="#ffffff")
    d.text((PAD, 345), f"{len(evs)} arrangementer i Ålesund", font=F(44, 600), fill="#9bb7d9")
    y, step = 450, 94
    d.line((236, y - 10, 236, y + step * len(top) - 50), fill="#2c4a7a", width=6)
    for o in top:
        d.text((PAD, y + 26), tm(o), font=M(36, 800), fill="#ffffff", anchor="lm")
        d.ellipse((222, y + 14, 250, y + 42), fill="#ffd23c", outline=bg, width=5)
        d.text((296, y + 4), fit(d, short(o, 30), B(36, 800), W - 296 - PAD), font=B(36, 800), fill="#ffffff")
        d.text((296, y + 48), fit(d, f"{o['venue']} · {pr(o)}", F(26, 600), W - 296 - PAD), font=F(27, 600), fill="#9bb7d9")
        y += step
    rest = len(evs) - len(top)
    if rest > 0: d.text((296, y + 4), f"+ {rest} til: kaskjerda.no", font=F(34, 800), fill="#ffd23c")
    footer(im, d, H - 28, "#ffffff", "", "#9bb7d9")
    im.save(HERE / f"forslag-3-{name.lower().replace('ø', 'o')}.png", optimize=True)


def sheet(files, out, tw=360):
    th = round(tw * 1.25)
    s = Image.new("RGB", (len(files) * tw + (len(files) + 1) * 16, th + 32), "#222")
    for i, f in enumerate(files): s.paste(Image.open(HERE / f).convert("RGB").resize((tw, th)), (16 + i * (tw + 16), 16))
    s.save(HERE / out)


if __name__ == "__main__":
    ukeprogram(); humor()
    fri = mon + datetime.timedelta(days=4)
    for i, n, bg in ((0, "Fredag", "#0b1730"), (1, "Lørdag", "#1b0f33"), (2, "Søndag", "#0f2a2a")):
        dagen(fri + datetime.timedelta(days=i), n, bg)
    sheet(["forslag-1-ukeprogram.png", "forslag-2-humor.png", "forslag-3-fredag.png", "forslag-3-lordag.png", "forslag-3-sondag.png"], "oversikt.png", 300)
    print("ok")
