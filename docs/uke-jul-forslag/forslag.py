"""Forslag til «Uka i Ålesund» med juletema og familietips: mandag 7.–torsdag 10. des. 2026 (1080 × 1350).

Fire varianter, hver en karusell:
  A Julekalender  (luker med dagens dato, «for familien»-bånd)
  B Jul med ungene (kun familie først, voksentips nederst)
  C Fire kvelder  (som dagens Uka-post, med familiekort)
  D Billetten     (kremfarget papir, billett med FAMILIE-stempel)

Alt kommer fra data/events.json og data/kino.json. Familietips = barnefilmer (aldersgrense 0–6 år med sjanger
Barnefilm/Familiefilm) pluss arrangementer som uttrykkelig er juleverksted eller julelastebil (FAM). Ingenting er funnet på.

Kjør: FONT_DIR=<mappe med Bricolage, Figtree, JetBrainsMono> python3 docs/uke-jul-forslag/forslag.py docs/uke-jul-forslag 2026-12-07
"""
import datetime
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import pages
import ukepost as u
from ukepost import B, F, M, PAD, W, H, block, fit, no_emoji, logo, wrap, footer
from PIL import Image, ImageDraw

FAM = re.compile(r"juleverksted|juletrailer|familiedag|barneforestilling|pepperkake", re.I)
WD = ["Mandag", "Tirsdag", "Onsdag", "Torsdag"]
EVENTS, FILMS = u.load()


def hm(t):
    return t.replace(":", ".") if t else ""


def fam_items(day):
    """Familietips for dagen: arrangementer først, så barnefilmer med forestilling mellom kl. 12 og 19."""
    iso = day.isoformat()
    out = []
    for e in pages.occurrences([e for e in EVENTS if u.ok(e)], day, day):
        if FAM.search(e["title"]) or e["cat"] == "barn":
            m = re.search(r"kl\. (\d{1,2})[–-](\d{1,2})", e.get("note") or "")
            time = f"{m.group(1)}–{m.group(2)}" if m else e.get("time")
            out.append({"kind": "event", "title": e["title"], "time": time, "venue": e["venue"], "price": pages.price_text(e), "free": e.get("priceMin") == 0})
    kids = []
    for f in FILMS:
        if (f.get("age") if f.get("age") is not None else 99) <= 6 and {"Barnefilm", "Familiefilm"} & set(f.get("genres", [])):
            ts = sorted(s["start"][11:16] for s in f.get("shows", []) if s["start"].startswith(iso) and "12:00" <= s["start"][11:16] <= "19:00")
            if ts:
                kids.append({"kind": "film", "title": f["title"], "times": ts, "age": f["age"], "venue": "ODEON Ålesund", "premiere": f.get("premiere") or ""})
    kids.sort(key=lambda k: (-len(k["times"]), k["title"]))
    return out + kids


def days():
    mon = datetime.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else u.week_start(datetime.date.today())
    tp = {t["i"]: t for t in u.tips(EVENTS, FILMS, mon)}
    res, shown = [], set()
    for i in range(4):
        day = mon + datetime.timedelta(days=i)
        fam = fam_items(day)
        fam.sort(key=lambda k: k["title"] in shown)  # ikke samme hovedtips to dager på rad
        if fam:
            shown.add(fam[0]["title"])
        res.append({"i": i, "day": day, "tip": tp[i]["tip"], "also": tp[i]["also"], "fam": fam})
    return mon, res


def times_text(k, limit=3):
    return " · ".join(hm(t) for t in k["times"][:limit])


def fam_line(k):
    """Én linje om et familietips."""
    if k["kind"] == "film":
        return f"Barnefilm · kl. {times_text(k)} · ODEON"
    return f"kl. {hm(k['time'])} · {k['venue']} · {k['price']}"


def fam_main(d):
    return d["fam"][0] if d["fam"] else None


# --- Tegning ---

def snow(dr, seed, n=60, fill="#ffffff", top=0, bottom=H, rmax=5):
    r = random.Random(seed)
    for _ in range(n):
        x, y, s = r.randint(0, W), r.randint(top, bottom), r.choice([2, 3, 3, 4, rmax])
        dr.ellipse((x - s, y - s, x + s, y + s), fill=fill)


def star(dr, cx, cy, r, fill, inner=0.46, rot=-90):
    pts = []
    for k in range(10):
        a = math.radians(rot + k * 36)
        rr = r if k % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    dr.polygon(pts, fill=fill)


def mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def gradient(img, top, bottom):
    dr = ImageDraw.Draw(img)
    for y in range(img.height):
        dr.line((0, y, img.width, y), fill=mix(top, bottom, y / img.height))


def canvas(bg, bg2=None):
    img = Image.new("RGB", (W, H), bg)
    if bg2:
        gradient(img, bg, bg2)
    return img, ImageDraw.Draw(img)


def stripes(dr, y, h, c1, c2, step=44):
    dr.rectangle((0, y, W, y + h), fill=c1)
    for x in range(-h, W + h, step * 2):
        dr.polygon([(x, y + h), (x + step, y + h), (x + step + h, y), (x + h, y)], fill=c2)


def lines_block(dr, x, y, items, fnt, fill, step):
    for i, t in enumerate(items):
        dr.text((x, y + i * step), t, font=fnt, fill=fill)
    return y + len(items) * step


def tip_texts(t):
    """Tittel, tid og sted/pris for dagens hovedtips (arrangement eller kino)."""
    if t.get("kino"):
        return "Kinokveld", f"{t['count']} filmer på ODEON", "Ålesund · kaskjerda.no/kino"
    return no_emoji(t["title"]), f"kl. {hm(t['time'])}", f"{t['venue']} · {pages.price_text(t)}"


def meta_fit(dr, venue_price, f, w):
    return fit(dr, venue_price, f, w)


def fam_card_lines(d, limit=2):
    out = []
    for k in d["fam"][:limit]:
        out.append((no_emoji(k["title"]), fam_line(k)))
    return out


# ---------- A Julekalender ----------
A_RED, A_RED2, A_GOLD, A_CREAM = "#7d1530", "#4d0c1e", "#f7c873", "#fff3dc"


def a_door(dr, x, y, w, h, label, sub, family=True, open_=False):
    dr.rounded_rectangle((x, y, x + w, y + h), radius=26, fill="#a31f42", outline=A_GOLD, width=5)
    dr.rounded_rectangle((x + 14, y + 14, x + w - 14, y + h - 14), radius=18, fill="#c22b53")
    dr.text((x + w / 2, y + h * 0.44), label, font=B(96), fill=A_GOLD, anchor="mm")
    dr.text((x + w / 2, y + h * 0.78), sub, font=M(28), fill=A_CREAM, anchor="mm")
    if family:
        star(dr, x + w - 36, y + 38, 20, A_GOLD)


def A_cover(ds, mon, path):
    img, dr = canvas(A_RED, A_RED2)
    snow(dr, 1, 70, "#ffe9c7")
    dr.text((PAD, 74), f"UKE {mon.isocalendar()[1]} · {u.span(mon, mon + datetime.timedelta(days=3)).upper()}", font=M(34), fill=A_GOLD)
    im, mask = logo(76)
    img.paste(im, (W - PAD - 76, 58), mask)
    dr.text((PAD - 6, 170), "Jula i", font=B(170), fill=A_CREAM)
    dr.text((PAD - 6, 170 + 156), "Ålesund", font=B(170), fill=A_GOLD)
    for i, l in enumerate(wrap(dr, "Fire luker: mandag til torsdag", F(46), W - 2 * PAD)):
        dr.text((PAD, 530 + i * 56), l, font=F(46), fill=A_CREAM)
    w, gap = 218, 22
    x0 = (W - 4 * w - 3 * gap) // 2
    for k, d in enumerate(ds):
        a_door(dr, x0 + k * (w + gap), 680, w, 360, str(d["day"].day), pages.WD_SHORT[k].upper(), bool(d["fam"]))
    star(dr, PAD + 18, 1130, 22, A_GOLD)
    dr.text((PAD + 56, 1130), "= noe for hele familien den dagen", font=F(40, 600), fill=A_CREAM, anchor="lm")
    footer(img, dr, H - 56, A_GOLD, "sveip →", A_CREAM)
    img.save(path, optimize=True)


def A_day(d, n, total, path):
    img, dr = canvas(A_RED, A_RED2)
    snow(dr, 10 + n, 50, "#ffe9c7")
    day = d["day"]
    dr.rounded_rectangle((PAD, 64, PAD + 190, 64 + 190), radius=30, fill="#c22b53", outline=A_GOLD, width=5)
    dr.text((PAD + 95, 64 + 95), str(day.day), font=B(120), fill=A_GOLD, anchor="mm")
    dr.text((PAD + 230, 112), WD[d["i"]].upper(), font=B(92), fill=A_CREAM)
    dr.text((PAD + 232, 214), pages.MO[day.month - 1].upper(), font=M(34), fill=A_GOLD)
    y0 = 300
    # hovedtips: kremkort
    t = d["tip"]
    title, when, where = tip_texts(t)
    inner = W - 2 * PAD - 80
    f, s, lines = block(dr, title, B, (88, 78, 68, 60), inner)
    ch = 60 + 36 + len(lines) * round(s * 1.04) + 20 + 52 + 14 + 44 + 56
    dr.rounded_rectangle((PAD, y0, W - PAD, y0 + ch), radius=36, fill=A_CREAM)
    x, y = PAD + 40, y0 + 36
    dr.text((x, y), "DAGENS TIPS" if not t.get("kino") else "I KVELD", font=M(30), fill="#a31f42")
    y += 56
    y = lines_block(dr, x, y, lines, f, "#2a0a12", round(s * 1.04)) + 14
    dr.text((x, y), when, font=M(46), fill="#a31f42")
    dr.text((x, y + 62), fit(dr, where, F(38), inner), font=F(38), fill="#3c1a24")
    # familiekort
    fy = y0 + ch + 28
    fh = H - 56 - 68 - 40 - fy
    dr.rounded_rectangle((PAD, fy, W - PAD, fy + fh), radius=36, fill="#0f5a3a", outline=A_GOLD, width=4)
    star(dr, PAD + 58, fy + 62, 30, A_GOLD)
    dr.text((PAD + 106, fy + 62), "FOR HELE FAMILIEN", font=M(34), fill=A_GOLD, anchor="lm")
    items = fam_card_lines(d, 2)
    yy = fy + 116
    for ti, li in items:
        fs = 52 if len(items) == 1 else 46
        dr.text((PAD + 40, yy), fit(dr, ti, B(fs, 700), inner), font=B(fs, 700), fill="#ffffff")
        dr.text((PAD + 40, yy + fs + 8), fit(dr, li, F(36), inner), font=F(36), fill="#cdeedd")
        yy += fs + 8 + 36 + 34
    if not items:
        dr.text((PAD + 40, yy), "Ingen egne familietips denne dagen", font=F(40), fill="#cdeedd")
    footer(img, dr, H - 56, A_GOLD, f"{n} / {total}", A_CREAM)
    img.save(path, optimize=True)


def A_last(ds, n, total, path):
    img, dr = canvas(A_RED, A_RED2)
    snow(dr, 99, 60, "#ffe9c7")
    star(dr, PAD + 30, 110, 34, A_GOLD)
    dr.text((PAD + 84, 110), "MED BARNA I UKA", font=M(38), fill=A_GOLD, anchor="lm")
    dr.text((PAD - 4, 160), "Familie-", font=B(130), fill=A_CREAM)
    dr.text((PAD - 4, 160 + 120), "luka", font=B(130), fill=A_GOLD)
    y = 440
    for d in ds:
        k = fam_main(d)
        dr.rounded_rectangle((PAD, y, W - PAD, y + 160), radius=26, fill="#0f5a3a")
        dr.text((PAD + 36, y + 80), pages.WD_SHORT[d["i"]].upper(), font=B(64), fill=A_GOLD, anchor="lm")
        if k:
            dr.text((PAD + 210, y + 50), fit(dr, no_emoji(k["title"]), B(44, 700), W - 2 * PAD - 250), font=B(44, 700), fill="#ffffff", anchor="lm")
            dr.text((PAD + 210, y + 110), fit(dr, fam_line(k), F(30), W - 2 * PAD - 250), font=F(30), fill="#cdeedd", anchor="lm")
        y += 176
    dr.text((PAD, y + 24), "Alle tider og priser: kaskjerda.no", font=F(40, 600), fill=A_CREAM)
    footer(img, dr, H - 56, A_GOLD, f"{n} / {total}", A_CREAM)
    img.save(path, optimize=True)


# ---------- B Jul med ungene ----------
B_BG, B_BG2, B_RED, B_WHITE, B_YEL = "#0d2747", "#173f6b", "#e63946", "#ffffff", "#ffd166"


def B_cover(ds, mon, path):
    img, dr = canvas(B_BG, B_BG2)
    snow(dr, 5, 90)
    stripes(dr, 0, 40, B_RED, B_WHITE)
    dr.text((PAD, 96), f"UKE {mon.isocalendar()[1]} · {u.span(mon, mon + datetime.timedelta(days=3)).upper()}", font=M(34), fill=B_YEL)
    im, mask = logo(76)
    img.paste(im, (W - PAD - 76, 80), mask)
    for k, (t, c) in enumerate([("Jul med", B_WHITE), ("ungene", B_YEL)]):
        dr.text((PAD - 6, 200 + k * 190), t, font=B(190), fill=c)
    star(dr, W - 190, 470, 90, B_YEL)
    for i, l in enumerate(wrap(dr, "Det beste for hele familien, mandag til torsdag", F(48), W - 2 * PAD - 80)):
        dr.text((PAD, 590 + i * 60), l, font=F(48), fill=B_WHITE)
    y = 760
    for d in ds:
        k = fam_main(d)
        dr.rounded_rectangle((PAD, y, W - PAD, y + 98), radius=49, fill="#1e4c7e")
        dr.rounded_rectangle((PAD, y, PAD + 190, y + 98), radius=49, fill=B_RED)
        dr.text((PAD + 95, y + 49), pages.WD_SHORT[d["i"]].upper(), font=B(50), fill=B_WHITE, anchor="mm")
        if k:
            dr.text((PAD + 220, y + 49), fit(dr, no_emoji(k["title"]), F(42, 700), W - 2 * PAD - 250), font=F(42, 700), fill=B_WHITE, anchor="lm")
        y += 112
    stripes(dr, H - 40, 40, B_RED, B_WHITE)
    footer(img, dr, H - 70, B_YEL, "sveip →", B_WHITE)
    img.save(path, optimize=True)


def B_day(d, n, total, path):
    img, dr = canvas(B_BG, B_BG2)
    snow(dr, 20 + n, 50)
    stripes(dr, 0, 40, B_RED, B_WHITE)
    day = d["day"]
    dr.rounded_rectangle((PAD, 90, PAD + 330, 90 + 90), radius=45, fill=B_RED)
    dr.text((PAD + 165, 135), f"{WD[d['i']].upper()} {day.day}.", font=B(46), fill=B_WHITE, anchor="mm")
    star(dr, W - PAD - 40, 135, 36, B_YEL)
    fam = d["fam"]
    inner = W - 2 * PAD
    y = 240
    if fam:
        k = fam[0]
        dr.text((PAD, y), "FAMILIETIPS", font=M(34), fill=B_YEL)
        f, s, lines = block(dr, no_emoji(k["title"]), B, (120, 104, 90, 76), inner)
        y = lines_block(dr, PAD - 4, y + 56, lines, f, B_WHITE, round(s * 1.03)) + 14
        if k["kind"] == "film":
            dr.text((PAD, y), f"kl. {times_text(k)}", font=M(54), fill=B_YEL)
            dr.text((PAD, y + 76), f"Barnefilm · alle aldre · {k['venue']}", font=F(40), fill="#cfe0f3")
        else:
            dr.text((PAD, y), f"kl. {hm(k['time'])}", font=M(54), fill=B_YEL)
            dr.text((PAD, y + 76), fit(dr, f"{k['venue']} · {k['price']}", F(40), inner), font=F(40), fill="#cfe0f3")
            if k["free"]:
                dr.rounded_rectangle((PAD, y + 140, PAD + 180, y + 140 + 62), radius=31, fill="#2ea36a")
                dr.text((PAD + 90, y + 171), "GRATIS", font=F(34, 800), fill="#ffffff", anchor="mm")
        y += 215
        rest = fam[1:2]
        if rest:
            dr.text((PAD, y), "OGSÅ FOR BARNA", font=M(30), fill=B_YEL)
            for j, k2 in enumerate(rest):
                dr.text((PAD, y + 50 + j * 96), fit(dr, no_emoji(k2["title"]), F(42, 700), inner), font=F(42, 700), fill=B_WHITE)
                dr.text((PAD, y + 98 + j * 96), fit(dr, fam_line(k2), F(32), inner), font=F(32), fill="#cfe0f3")
    else:
        dr.text((PAD, y), "Ingen egne familietips", font=B(80), fill=B_WHITE)
    # voksentips nederst
    t = d["tip"]
    title, when, where = tip_texts(t)
    by = H - 70 - 68 - 36 - 190
    dr.rounded_rectangle((PAD, by, W - PAD, by + 190), radius=30, fill="#0a1d36", outline="#2b5a8e", width=3)
    dr.text((PAD + 34, by + 30), "OG FOR DE VOKSNE", font=M(28), fill=B_YEL)
    dr.text((PAD + 34, by + 76), fit(dr, title, B(48, 700), inner - 68), font=B(48, 700), fill=B_WHITE)
    dr.text((PAD + 34, by + 138), fit(dr, f"{when} · {where}", F(32), inner - 68), font=F(32), fill="#cfe0f3")
    stripes(dr, H - 40, 40, B_RED, B_WHITE)
    footer(img, dr, H - 70, B_YEL, f"{n} / {total}", B_WHITE)
    img.save(path, optimize=True)


def B_last(ds, n, total, path):
    img, dr = canvas(B_BG, B_BG2)
    snow(dr, 77, 90)
    stripes(dr, 0, 40, B_RED, B_WHITE)
    dr.text((PAD - 4, 130), "Gratis", font=B(190), fill=B_YEL)
    dr.text((PAD - 4, 130 + 170), "for ungene", font=B(130), fill=B_WHITE)
    y = 560
    free = [(d, k) for d in ds for k in d["fam"] if k["kind"] == "event" and k["free"]]
    for d, k in free:
        dr.rounded_rectangle((PAD, y, W - PAD, y + 190), radius=30, fill="#1e4c7e")
        dr.text((PAD + 36, y + 95), pages.WD_SHORT[d["i"]].upper(), font=B(70), fill=B_YEL, anchor="lm")
        dr.text((PAD + 220, y + 66), fit(dr, no_emoji(k["title"]), B(46, 700), W - 2 * PAD - 250), font=B(46, 700), fill=B_WHITE, anchor="lm")
        dr.text((PAD + 220, y + 126), fit(dr, fam_line(k), F(32), W - 2 * PAD - 250), font=F(32), fill="#cfe0f3", anchor="lm")
        y += 214
    dr.text((PAD, y + 20), "Mer for barna: kaskjerda.no", font=F(44, 600), fill=B_WHITE)
    stripes(dr, H - 40, 40, B_RED, B_WHITE)
    footer(img, dr, H - 70, B_YEL, f"{n} / {total}", B_WHITE)
    img.save(path, optimize=True)


# ---------- C Fire kvelder (dagens farger + familiekort) ----------

def C_cover(ds, mon, path):
    img, dr = u.new(u.INK)
    dr.text((PAD, PAD), f"UKE {mon.isocalendar()[1]} · {u.span(mon, mon + datetime.timedelta(days=3)).upper()}", font=M(34), fill=u.GOLD)
    im, mask = logo(76)
    img.paste(im, (W - PAD - 76, PAD - 16), mask)
    snow(dr, 3, 40, "#35505a", 0, 600)
    dr.text((PAD - 6, 150), "Jula i uka", font=B(150), fill=u.LIGHT)
    dr.text((PAD - 6, 150 + 142), "i Ålesund", font=B(150), fill=u.LIGHT)
    for i, l in enumerate(wrap(dr, "Mandag til torsdag, med tips for hele familien →", F(44), W - 2 * PAD)):
        dr.text((PAD, 478 + i * 54), l, font=F(44), fill=u.SOFT)
    row = 172
    y = H - row * 4
    for d in ds:
        dr.rectangle((0, y, W, y + row), fill=u.DAY_COLOR[d["i"]])
        dr.text((PAD, y + row // 2), pages.WD_SHORT[d["i"]], font=B(76), fill=u.INK, anchor="lm")
        t = d["tip"]
        label = "Kinokveld på ODEON" if t.get("kino") else pages.short_name(no_emoji(t["title"]), 40)
        dr.text((PAD + 232, y + row // 2 - 22), fit(dr, label, F(44, 700), W - 2 * PAD - 232 - 70), font=F(44, 700), fill=u.INK, anchor="lm")
        k = fam_main(d)
        sub = ("Familie: " + no_emoji(k["title"])) if k else ""
        dr.text((PAD + 232, y + row // 2 + 32), fit(dr, sub, F(32, 600), W - 2 * PAD - 232 - 70), font=F(32, 600), fill=u.INK, anchor="lm")
        if k:
            star(dr, W - PAD - 24, y + row // 2, 26, u.INK)
        y += row
    img.save(path, optimize=True)


def C_day(d, n, total, path):
    color = u.DAY_COLOR[d["i"]]
    img, dr = u.new(color)
    day = d["day"]
    dr.text((PAD, 64), f"{day.day}. {pages.MO[day.month - 1].upper()}", font=M(34), fill=u.INK)
    dr.text((PAD - 10, 94), pages.WD_SHORT[d["i"]], font=B(240), fill=u.INK)
    footer(img, dr, H - 56, u.INK, f"{n} / {total}")
    inner = W - 2 * PAD - 104
    x = PAD + 52
    t = d["tip"]
    title, when, where = tip_texts(t)
    top = 360
    f, s, lines = block(dr, title, B, (84, 76, 68, 60), inner)
    ch = 36 + 50 + len(lines) * round(s * 1.04) + 16 + 56 + 10 + 44 + 40
    dr.rounded_rectangle((PAD, top, W - PAD, top + ch), radius=36, fill=u.INK)
    dr.text((x, top + 36), "DAGENS TIPS", font=M(30), fill=color)
    yy = lines_block(dr, x, top + 36 + 50, lines, f, u.LIGHT, round(s * 1.04)) + 16
    dr.text((x, yy), when, font=M(46), fill=u.GOLD)
    dr.text((x, yy + 62), fit(dr, where, F(36), inner), font=F(36), fill=u.SOFT)
    fy = top + ch + 26
    fh = H - 56 - 68 - 36 - fy
    dr.rounded_rectangle((PAD, fy, W - PAD, fy + fh), radius=36, fill="#fff7e6", outline=u.INK, width=4)
    star(dr, x + 4, fy + 58, 28, "#e0562f")
    dr.text((x + 56, fy + 58), "MED BARNA", font=M(32), fill="#7a2a12", anchor="lm")
    yy = fy + 112
    items = fam_card_lines(d, 2)
    for ti, li in items:
        dr.text((x, yy), fit(dr, ti, B(46, 700), inner), font=B(46, 700), fill=u.INK)
        dr.text((x, yy + 56), fit(dr, li, F(34), inner), font=F(34), fill="#4a3a2a")
        yy += 56 + 34 + 34
    if not items:
        dr.text((x, yy), "Ingen egne familietips i dag", font=F(38), fill="#4a3a2a")
    img.save(path, optimize=True)


def C_free(ds, n, total, path):
    img, dr = u.new(u.INK)
    snow(dr, 8, 60, "#35505a")
    dr.text((PAD - 6, 100), "Gratis", font=B(200), fill=u.GREEN)
    dr.text((PAD - 6, 100 + 190), "denne uka", font=B(120), fill=u.LIGHT)
    y = 560
    rows = []
    for d in ds:
        for e in pages.occurrences([e for e in EVENTS if u.ok(e)], d["day"], d["day"]):
            if e.get("priceMin") == 0:
                rows.append((d, e))
    for d, e in rows[:5]:
        dr.rounded_rectangle((PAD, y, W - PAD, y + 128), radius=26, fill=u.CARD)
        dr.text((PAD + 30, y + 64), pages.WD_SHORT[d["i"]], font=B(60), fill=u.DAY_COLOR[d["i"]], anchor="lm")
        dr.text((PAD + 190, y + 44), fit(dr, no_emoji(e["title"]), F(40, 700), W - 2 * PAD - 220), font=F(40, 700), fill=u.LIGHT, anchor="lm")
        dr.text((PAD + 190, y + 92), fit(dr, f"kl. {hm(e['time'])} · {e['venue']}", F(30), W - 2 * PAD - 220), font=F(30), fill=u.SOFT, anchor="lm")
        y += 146
    footer(img, dr, H - 56, u.LIGHT, f"{n} / {total}")
    img.save(path, optimize=True)


# ---------- D Billetten ----------
D_PAPER, D_INK, D_RED, D_GOLD, D_GREEN = "#f6ecd9", "#1d1a16", "#c0392b", "#d99a1c", "#1f6f4a"


def ticket(dr, img, x, y, w, h, fill, outline=None):
    dr.rounded_rectangle((x, y, x + w, y + h), radius=30, fill=fill, outline=outline, width=4 if outline else 0)
    for cy in (y + h * 0.0,):
        pass


def perforation(dr, x, y1, y2, bg):
    yy = y1
    while yy < y2:
        dr.ellipse((x - 9, yy, x + 9, yy + 18), fill=bg)
        yy += 34


def stamp(img, text, cx, cy, color=D_GREEN, angle=-9, size=56):
    layer = Image.new("RGBA", (400, 150), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle((6, 6, 393, 143), radius=20, outline=color, width=8)
    ld.text((200, 75), text, font=B(size, 800), fill=color, anchor="mm")
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)), layer)


def D_cover(ds, mon, path):
    img, dr = canvas(D_PAPER)
    dr.rectangle((0, 0, W, 34), fill=D_RED)
    dr.rectangle((0, H - 34, W, H), fill=D_RED)
    dr.text((PAD, 96), f"UKE {mon.isocalendar()[1]} · {u.span(mon, mon + datetime.timedelta(days=3)).upper()}", font=M(34), fill=D_RED)
    im, mask = logo(76)
    img.paste(im, (W - PAD - 76, 80), mask)
    dr.text((PAD - 6, 190), "Billetter", font=B(170), fill=D_INK)
    dr.text((PAD - 6, 190 + 150), "til jula", font=B(170), fill=D_RED)
    for i, l in enumerate(wrap(dr, "Én billett per dag, mandag til torsdag. Stemplet FAMILIE der hele gjengen er velkommen.", F(42), W - 2 * PAD)):
        dr.text((PAD, 560 + i * 54), l, font=F(42), fill="#4a4338")
    y = 680
    for d in ds:
        dr.rounded_rectangle((PAD, y, W - PAD, y + 112), radius=22, fill="#fffaf0", outline=D_INK, width=3)
        dr.text((PAD + 34, y + 56), pages.WD_SHORT[d["i"]].upper(), font=B(60), fill=D_RED, anchor="lm")
        t = d["tip"]
        label = "Kinokveld på ODEON" if t.get("kino") else pages.short_name(no_emoji(t["title"]), 36)
        dr.text((PAD + 190, y + 56), fit(dr, label, F(40, 700), W - 2 * PAD - 240 - (120 if d["fam"] else 0)), font=F(40, 700), fill=D_INK, anchor="lm")
        if d["fam"]:
            star(dr, W - PAD - 50, y + 56, 28, D_GREEN)
        y += 128
    footer(img, dr, H - 70, D_INK, "sveip →", D_RED)
    img.save(path, optimize=True)


def D_day(d, n, total, path):
    img, dr = canvas(D_PAPER)
    dr.rectangle((0, 0, W, 34), fill=D_RED)
    dr.rectangle((0, H - 34, W, H), fill=D_RED)
    day = d["day"]
    tx, ty, tw, th = PAD, 80, W - 2 * PAD, 680
    dr.rounded_rectangle((tx, ty, tx + tw, ty + th), radius=30, fill="#fffaf0", outline=D_INK, width=5)
    stub = tx + 250
    perforation(dr, stub, ty + 18, ty + th - 18, D_PAPER)
    dr.line((stub, ty + 16, stub, ty + th - 16), fill=D_INK, width=2)
    # stub: dato
    dr.text((tx + 125, ty + 120), WD[d["i"]][:3].upper(), font=B(80), fill=D_RED, anchor="mm")
    dr.text((tx + 125, ty + 300), str(day.day), font=B(170), fill=D_INK, anchor="mm")
    dr.text((tx + 125, ty + 440), pages.MO[day.month - 1][:3].upper(), font=M(46), fill=D_INK, anchor="mm")
    dr.text((tx + 125, ty + th - 60), f"NR {n - 1}/4", font=M(28), fill="#7a7060", anchor="mm")
    # hoveddel
    x, inner = stub + 44, tw - 250 - 88
    t = d["tip"]
    title, when, where = tip_texts(t)
    dr.text((x, ty + 44), "ADMIT ONE · KVELDENS TIPS", font=M(26), fill="#7a7060")
    f, s, lines = block(dr, title, B, (80, 72, 64, 56), inner, max_lines=3)
    yy = lines_block(dr, x, ty + 100, lines, f, D_INK, round(s * 1.04)) + 18
    dr.text((x, yy), fit(dr, when, M(46), inner), font=M(46), fill=D_RED)
    for i, l in enumerate(wrap(dr, where, F(36), inner)[:2]):
        dr.text((x, yy + 66 + i * 46), l, font=F(36), fill="#4a4338")
    if d["fam"]:
        stamp(img, "FAMILIE", tx + tw - 190, ty + th - 100)
    # familiebillett under
    by = ty + th + 30
    bh = H - 34 - 68 - 36 - by - 20
    dr.rounded_rectangle((PAD, by, W - PAD, by + bh), radius=26, fill=D_GREEN)
    star(dr, PAD + 50, by + 52, 26, "#ffd98a")
    dr.text((PAD + 94, by + 52), "FAMILIEBILLETT", font=M(30), fill="#ffd98a", anchor="lm")
    yy = by + 100
    items = fam_card_lines(d, 2)
    for ti, li in items:
        dr.text((PAD + 36, yy), fit(dr, ti, B(42, 700), tw - 72), font=B(42, 700), fill="#ffffff")
        dr.text((PAD + 36, yy + 50), fit(dr, li, F(30), tw - 72), font=F(30), fill="#cdeedd")
        yy += 50 + 30 + 28
    if not items:
        dr.text((PAD + 36, yy), "Ingen egne familietips i dag", font=F(36), fill="#cdeedd")
    footer(img, dr, H - 60, D_INK, f"{n} / {total}", D_RED)
    img.save(path, optimize=True)


def D_last(ds, n, total, path):
    img, dr = canvas(D_PAPER)
    dr.rectangle((0, 0, W, 34), fill=D_RED)
    dr.rectangle((0, H - 34, W, H), fill=D_RED)
    dr.text((PAD - 4, 100), "Hele", font=B(150), fill=D_INK)
    dr.text((PAD - 4, 100 + 140), "familien", font=B(150), fill=D_GREEN)
    stamp(img, "FAMILIE", W - 240, 220)
    y = 450
    for d in ds:
        k = fam_main(d)
        dr.rounded_rectangle((PAD, y, W - PAD, y + 150), radius=22, fill="#fffaf0", outline=D_INK, width=3)
        dr.text((PAD + 30, y + 75), pages.WD_SHORT[d["i"]].upper(), font=B(64), fill=D_RED, anchor="lm")
        if k:
            dr.text((PAD + 200, y + 50), fit(dr, no_emoji(k["title"]), B(42, 700), W - 2 * PAD - 230), font=B(42, 700), fill=D_INK, anchor="lm")
            dr.text((PAD + 200, y + 106), fit(dr, fam_line(k), F(30), W - 2 * PAD - 230), font=F(30), fill="#4a4338", anchor="lm")
        y += 164
    dr.text((PAD, y + 20), "Hele programmet: kaskjerda.no", font=F(42, 600), fill=D_INK)
    footer(img, dr, H - 60, D_INK, f"{n} / {total}", D_RED)
    img.save(path, optimize=True)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/uke-jul-forslag")
    out.mkdir(parents=True, exist_ok=True)
    mon, ds = days()
    for d in ds:
        print(d["day"], "|", d["tip"].get("title") or "kino", "| fam:", [k["title"] for k in d["fam"]])
    plan = {
        "A": (A_cover, A_day, A_last), "B": (B_cover, B_day, B_last),
        "C": (C_cover, C_day, C_free), "D": (D_cover, D_day, D_last),
    }
    for v, (cover, day, last) in plan.items():
        total = 6
        cover(ds, mon, out / f"{v}-1.png")
        for d in ds:
            day(d, d["i"] + 2, total, out / f"{v}-{d['i'] + 2}.png")
        last(ds, 6, total, out / f"{v}-6.png")
    # kontaktark per variant
    for v in plan:
        ims = [Image.open(out / f"{v}-{k}.png").resize((360, 450), Image.LANCZOS) for k in range(1, 7)]
        sheet = Image.new("RGB", (3 * 360 + 4 * 16, 2 * 450 + 3 * 16), "#222")
        for k, im in enumerate(ims):
            sheet.paste(im, (16 + (k % 3) * 376, 16 + (k // 3) * 466))
        sheet.save(out / f"oversikt-{v}.png")


if __name__ == "__main__":
    main()
