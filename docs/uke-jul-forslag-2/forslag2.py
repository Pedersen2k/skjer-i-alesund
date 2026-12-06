"""Runde 2: fire dristigere julekarusell-varianter for uka 7.–10. des. 2026 (1080 × 1350), med tegnede figurer.
Familietips på hver dag, og alt som er gratis samlet på siste bilde. Data fra events.json og kino.json via ../uke-jul-forslag/forslag.py.

  E Pepperkaka   (brun, glasur, pepperkakemenn)
  F Pop          (heldekkende farger, svarte kanter, klistremerker)
  G Juletreet    (natt, tre med kuler, lysslynger)
  H Snømannen    (lyse pastellfarger, snø, snømann)

Kjør: FONT_DIR=<fontmappe> python3 docs/uke-jul-forslag-2/forslag2.py docs/uke-jul-forslag-2 2026-12-07
"""
import datetime
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "docs" / "uke-jul-forslag"))
sys.path.insert(0, str(ROOT / "scripts"))
import forslag as f1
import pages
import ukepost as u
from ukepost import B, F, M, PAD, W, H, block, fit, no_emoji, logo, wrap, footer
from forslag import days, fam_card_lines, fam_line, fam_main, hm, tip_texts, star, mix, gradient, canvas, snow, WD, EVENTS
from PIL import Image, ImageDraw

S = 3  # supersampling for figurer


class Layer:
    """Tegn med koordinater i vanlig størrelse; lagres i S ganger oppløsning og skaleres ned (glatte kanter)."""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts, fill, outline=None, width=0):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=outline, width=width * S)

    def ell(self, x0, y0, x1, y1, fill=None, outline=None, width=0):
        self.d.ellipse((x0 * S, y0 * S, x1 * S, y1 * S), fill=fill, outline=outline, width=width * S)

    def rr(self, x0, y0, x1, y1, r, fill=None, outline=None, width=0):
        self.d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), radius=r * S, fill=fill, outline=outline, width=width * S)

    def line(self, pts, fill, width):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=width * S, joint="curve")

    def text(self, xy, t, fnt_fn, size, fill, anchor="mm", **kw):
        self.d.text((xy[0] * S, xy[1] * S), t, font=fnt_fn(size * S), fill=fill, anchor=anchor, **kw)

    def paste(self, img, x, y, angle=0):
        im = self.im.rotate(angle, expand=True, resample=Image.BICUBIC) if angle else self.im
        w, h = im.width // S, im.height // S
        im = im.resize((w, h), Image.LANCZOS)
        img.paste(im, (int(x - w / 2), int(y - h / 2)), im)


# ---------- figurer ----------

def gingerbread(cx, cy, size, buttons=("#e63946", "#2ec4b6", "#ffd23f"), mood=0):
    L = Layer(size, size)
    k = size / 100
    dough, ice = "#d58a4a", "#fff8ee"
    L.line([(22 * k, 44 * k), (78 * k, 44 * k)], dough, int(17 * k))   # armer
    L.line([(36 * k, 66 * k), (28 * k, 92 * k)], dough, int(18 * k))   # bein
    L.line([(64 * k, 66 * k), (72 * k, 92 * k)], dough, int(18 * k))
    L.rr(33 * k, 34 * k, 67 * k, 76 * k, 14 * k, dough)
    L.ell(30 * k, 6 * k, 70 * k, 46 * k, dough)
    L.ell(41 * k, 22 * k, 46 * k, 28 * k, "#3b1b0e")
    L.ell(54 * k, 22 * k, 59 * k, 28 * k, "#3b1b0e")
    L.d.arc((41 * k * S, 24 * k * S, 59 * k * S, 38 * k * S), 20, 160, fill="#3b1b0e", width=int(2.4 * k * S))
    for i, c in enumerate(buttons):
        L.ell(46 * k, (50 + i * 9) * k, 54 * k, (58 + i * 9) * k, c)
    for p in [((14, 44), (18, 44)), ((82, 44), (86, 44)), ((25, 92), (28, 92)), ((72, 92), (75, 92))]:
        L.line([(p[0][0] * k, p[0][1] * k), (p[1][0] * k, p[1][1] * k)], ice, int(4 * k))
    L.line([(34 * k, 39 * k), (40 * k, 36 * k), (46 * k, 39 * k), (54 * k, 36 * k), (60 * k, 39 * k), (66 * k, 36 * k)], ice, int(3 * k))
    return L, cx, cy


def tree(cx, base, h, star_c="#ffd23f", bauble=("#ff4f81", "#ffd23f", "#4cc9f0", "#ff9f1c"), seed=1, lights=True):
    w = int(h * 0.78)
    L = Layer(w + 40, h + 40)
    ox, oy = (w + 40) / 2, 20
    greens = ["#1f8f4a", "#17783c", "#0f6030"]
    for i in range(3):
        top = oy + h * (0.08 + i * 0.25)
        bot = oy + h * (0.42 + i * 0.27)
        half = w * (0.30 + i * 0.10)
        L.poly([(ox, top), (ox - half, bot), (ox + half, bot)], greens[i])
    L.rr(ox - w * 0.06, oy + h * 0.94, ox + w * 0.06, oy + h + 8, 6, "#7a4a22")
    star(ImageDraw.Draw(Image.new("RGB", (1, 1))), 0, 0, 1, "#000")  # no-op, holder importen i bruk
    pts = []
    for k in range(10):
        a = math.radians(-90 + k * 36)
        r = h * 0.1 if k % 2 == 0 else h * 0.045
        pts.append((ox + r * math.cos(a), oy + h * 0.04 + r * math.sin(a)))
    L.poly(pts, star_c)
    r = random.Random(seed)
    for _ in range(11):
        y = r.uniform(0.28, 0.9)
        half = w * (0.12 + 0.36 * (y - 0.1))
        x = ox + r.uniform(-half, half) * 0.8
        c = r.choice(bauble)
        L.ell(x - 9, oy + h * y - 9, x + 9, oy + h * y + 9, c)
    return L, cx, base - h / 2 - 10


def snowman(cx, cy, size, scarf="#e63946"):
    L = Layer(size, size)
    k = size / 100
    L.ell(22 * k, 52 * k, 78 * k, 100 * k, "#ffffff", "#bcd7ee", int(2 * k))
    L.ell(30 * k, 26 * k, 70 * k, 66 * k, "#ffffff", "#bcd7ee", int(2 * k))
    L.rr(34 * k, 6 * k, 66 * k, 24 * k, 3 * k, "#2b2d42")
    L.rr(28 * k, 22 * k, 72 * k, 28 * k, 3 * k, "#2b2d42")
    L.rr(34 * k, 17 * k, 66 * k, 22 * k, 1, scarf)
    L.ell(41 * k, 38 * k, 46 * k, 43 * k, "#2b2d42")
    L.ell(55 * k, 38 * k, 60 * k, 43 * k, "#2b2d42")
    L.poly([(50 * k, 46 * k), (72 * k, 50 * k), (50 * k, 53 * k)], "#ff8c42")
    L.rr(30 * k, 60 * k, 70 * k, 70 * k, 5 * k, scarf)
    L.rr(60 * k, 62 * k, 70 * k, 88 * k, 4 * k, scarf)
    for y in (74, 84, 94):
        L.ell(47 * k, y * k - 3 * k, 53 * k, y * k + 3 * k, "#2b2d42")
    L.line([(24 * k, 66 * k), (4 * k, 52 * k)], "#7a4a22", int(3 * k))
    L.line([(76 * k, 66 * k), (96 * k, 52 * k)], "#7a4a22", int(3 * k))
    return L, cx, cy


def gift(cx, cy, size, box="#e63946", ribbon="#ffd23f"):
    L = Layer(size, size)
    k = size / 100
    L.rr(10 * k, 38 * k, 90 * k, 94 * k, 6 * k, box)
    L.rr(6 * k, 28 * k, 94 * k, 44 * k, 5 * k, box)
    L.rr(44 * k, 28 * k, 56 * k, 94 * k, 1, ribbon)
    L.ell(26 * k, 8 * k, 50 * k, 30 * k, None, ribbon, int(7 * k))
    L.ell(50 * k, 8 * k, 74 * k, 30 * k, None, ribbon, int(7 * k))
    return L, cx, cy


def burst(text, cx, cy, size, fill, ink, angle=-10, outline=None, fsize=None, n=14):
    L = Layer(size, size)
    c = size / 2
    pts = []
    for i in range(n * 2):
        a = math.radians(i * 180 / n)
        r = c * 0.98 if i % 2 == 0 else c * 0.80
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    L.poly(pts, fill, outline, 6 if outline else 0)
    L.text((c, c), text, lambda s: B(s, 800), fsize or size * 0.2, ink)
    return L, cx, cy


def chip(text, cx, cy, fill, ink, angle=-6, size=54, outline=None, pad=36):
    f = B(size * S, 800)
    tw = ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f) / S
    w, h = int(tw + pad * 2), int(size * 1.6)
    L = Layer(w + 12, h + 12)
    L.rr(6, 6, 6 + w, 6 + h, h // 2, fill, outline, 5 if outline else 0)
    L.text((6 + w / 2, 6 + h / 2 + 1), text, lambda s: B(s, 800), size, ink)
    return L, cx, cy


def put(img, item, angle=0):
    L, x, y = item
    L.paste(img, x, y, angle)


# ---------- data ----------

def free_items(ds):
    rows = []
    for d in ds:
        for e in pages.occurrences([e for e in EVENTS if u.ok(e)], d["day"], d["day"]):
            if e.get("priceMin") == 0:
                m = re.search(r"kl\. (\d{1,2})[–-](\d{1,2})", e.get("note") or "")
                t = f"{m.group(1)}–{m.group(2)}" if m else hm(e.get("time"))
                fam = bool(f1.FAM.search(e["title"]))
                rows.append({"d": d, "title": no_emoji(e["title"]), "time": t, "venue": e["venue"], "fam": fam})
    return rows


def is_free(d):
    return d["tip"].get("priceMin") == 0


def tip_h(dr, inner, d, sizes=(84, 76, 68, 60), dry=True, x=0, y=0, c=None, label=None):
    """Tegner dagens tips (tittel, tid, sted/pris) og gir høyden."""
    title, when, where = tip_texts(d["tip"])
    fn, s, lines = block(dr, title, B, sizes, inner)
    step = round(s * 1.04)
    h = (50 if label else 0) + len(lines) * step + 14 + 56 + 48
    if not dry:
        yy = y
        if label:
            dr.text((x, yy), label, font=M(30), fill=c["label"])
            yy += 50
        for i, l in enumerate(lines):
            dr.text((x, yy + i * step), l, font=fn, fill=c["title"])
        yy += len(lines) * step + 14
        dr.text((x, yy), fit(dr, when, M(46), inner), font=M(46), fill=c["when"])
        dr.text((x, yy + 58), fit(dr, where, F(36), inner), font=F(36), fill=c["where"])
    return h


def fam_h(dr, x, y, inner, d, c, limit=2, dry=False):
    items = fam_card_lines(d, limit)
    h = 0
    for ti, li in items:
        if not dry:
            dr.text((x, y + h), fit(dr, ti, B(48, 700), inner), font=B(48, 700), fill=c["title"])
            dr.text((x, y + h + 58), fit(dr, li, F(34), inner), font=F(34), fill=c["line"])
        h += 58 + 44 + 22
    if not items:
        if not dry:
            dr.text((x, y), "Ingen egne familietips i dag", font=F(38), fill=c["line"])
        h = 60
    return h


# ====================================================== E Pepperkaka
E_BG, E_BG2, E_ICE, E_DOUGH, E_BROWN = "#5b2f1b", "#3b1b0e", "#fff8ee", "#e9b97f", "#3b1b0e"
E_COL = ["#e63946", "#2ec4b6", "#ffd23f", "#ff7eb6"]


def e_icing(img, dr, seed):
    r = random.Random(seed)
    dr.rectangle((0, 0, W, 34), fill=E_ICE)
    x = 20
    while x < W:
        w = r.choice([34, 40, 46])
        ln = r.choice([30, 60, 90, 45])
        dr.rounded_rectangle((x, 20, x + w, 34 + ln), radius=w // 2, fill=E_ICE)
        x += w + r.choice([14, 26, 40])


def e_bg(seed):
    img, dr = canvas(E_BG, E_BG2)
    snow(dr, seed, 40, "#f3d9bf", 150, H)
    e_icing(img, dr, seed)
    return img, dr


def E_cover(ds, mon, path):
    img, dr = e_bg(1)
    dr.text((PAD, 150), f"UKE {mon.isocalendar()[1]} · {u.span(mon, mon + datetime.timedelta(days=3)).upper()}", font=M(34), fill="#ffd23f")
    im, mask = logo(76)
    img.paste(im, (W - PAD - 76, 128), mask)
    dr.text((PAD - 6, 230), "Jula for", font=B(170), fill=E_ICE)
    dr.text((PAD - 6, 230 + 150), "alle i Ålesund", font=B(104), fill="#ffd23f")
    for i, l in enumerate(wrap(dr, "Barna, familien og lommeboka: mandag til torsdag", F(46), W - 2 * PAD)):
        dr.text((PAD, 540 + i * 58), l, font=F(46), fill=E_ICE)
    for k, d in enumerate(ds):
        cx = 150 + k * 260
        put(img, gingerbread(cx, 880, 300, buttons=(E_COL[k], E_COL[(k + 1) % 4], E_COL[(k + 2) % 4])), angle=[6, -5, 5, -6][k])
        dr.text((cx, 1060), pages.WD_SHORT[k].upper(), font=B(62), fill=E_ICE, anchor="mm")
        dr.text((cx, 1112), f"{d['day'].day}. des", font=M(30), fill="#ffd23f", anchor="mm")
    footer(img, dr, H - 56, "#ffd23f", "sveip →", E_ICE)
    img.save(path, optimize=True)


def E_day(d, n, total, path):
    img, dr = e_bg(10 + n)
    k = d["i"]
    dr.text((PAD, 160), WD[k].upper(), font=B(112), fill=E_ICE)
    dr.text((PAD + 4, 280), f"{d['day'].day}. desember", font=M(40), fill=E_COL[k])
    put(img, gingerbread(W - 170, 235, 250, buttons=(E_COL[k], E_COL[(k + 1) % 4], E_COL[(k + 2) % 4])), angle=8)
    inner = W - 2 * PAD - 80
    top = 350
    c = dict(label="#a3361f", title=E_BROWN, when="#a3361f", where="#4a2a18")
    h = tip_h(dr, inner, d, dry=True, label="DAGENS TIPS") + 80
    dr.rounded_rectangle((PAD, top, W - PAD, top + h), radius=40, fill=E_DOUGH, outline=E_ICE, width=6)
    tip_h(dr, inner, d, dry=False, x=PAD + 40, y=top + 40, c=c, label="DAGENS TIPS")
    if is_free(d):
        put(img, burst("GRATIS", W - 150, top + 40, 190, "#2ec4b6", E_BROWN, fsize=34), angle=10)
    fy = top + h + 30
    fh = H - 56 - 68 - 30 - fy
    dr.rounded_rectangle((PAD, fy, W - PAD, fy + fh), radius=40, fill="#d7263d", outline=E_ICE, width=6)
    for i in range(0, fh - 20, 40):
        dr.rounded_rectangle((PAD + 10, fy + 20 + i, PAD + 24, fy + 40 + i), radius=7, fill=E_ICE)
    put(img, chip("FOR BARNA OG FAMILIEN", PAD + 330, fy + 60, "#ffd23f", E_BROWN, size=30, pad=26))
    fam_h(dr, PAD + 50, fy + 120, inner - 20, d, dict(title="#ffffff", line="#ffe1d6"))
    footer(img, dr, H - 56, "#ffd23f", f"{n} / {total}", E_ICE)
    img.save(path, optimize=True)


def E_free(ds, n, total, path):
    img, dr = e_bg(77)
    dr.text((PAD - 4, 150), "Gratis!", font=B(220), fill="#ffd23f")
    dr.text((PAD, 370), "Dette koster ingenting denne uka", font=F(42), fill=E_ICE)
    put(img, gingerbread(W - 150, 270, 230, buttons=("#2ec4b6", "#ffd23f", "#e63946")), angle=10)
    y, rows = 470, free_items(ds)
    for r in rows[:5]:
        dr.rounded_rectangle((PAD, y, W - PAD, y + 150), radius=30, fill=E_DOUGH, outline=E_ICE, width=5)
        dr.text((PAD + 36, y + 75), pages.WD_SHORT[r["d"]["i"]].upper(), font=B(64), fill="#a3361f", anchor="lm")
        dr.text((PAD + 220, y + 52), fit(dr, r["title"], B(42, 700), W - 2 * PAD - 250), font=B(42, 700), fill=E_BROWN, anchor="lm")
        dr.text((PAD + 220, y + 108), fit(dr, f"kl. {r['time']} · {r['venue']}", F(32), W - 2 * PAD - 230 - (200 if r["fam"] else 0)), font=F(32), fill="#4a2a18", anchor="lm")
        if r["fam"]:
            put(img, chip("FAMILIE", W - PAD - 120, y + 104, "#d7263d", "#ffffff", size=28, pad=22))
        y += 168
    footer(img, dr, H - 56, "#ffd23f", f"{n} / {total}", E_ICE)
    img.save(path, optimize=True)


# ====================================================== F Pop
F_COL = ["#ff4f81", "#2f6bff", "#ffd400", "#19c37d"]
F_INK = "#111111"


def f_conf(dr, seed, avoid_top=0):
    r = random.Random(seed)
    cols = ["#ffffff", "#111111", "#ffd400", "#ff4f81", "#2f6bff", "#19c37d"]
    for _ in range(26):
        x, y, s = r.randint(10, W - 10), r.randint(10, H - 10), r.randint(10, 22)
        c = r.choice(cols)
        if r.random() < .5:
            dr.ellipse((x, y, x + s, y + s), fill=c)
        else:
            dr.rectangle((x, y, x + s, y + s // 2), fill=c)


def f_card(dr, x0, y0, x1, y1, fill, off=12):
    dr.rounded_rectangle((x0 + off, y0 + off, x1 + off, y1 + off), radius=34, fill=F_INK)
    dr.rounded_rectangle((x0, y0, x1, y1), radius=34, fill=fill, outline=F_INK, width=6)


def F_cover(ds, mon, path):
    img, dr = canvas("#ff8a00")
    f_conf(dr, 4)
    dr.text((PAD, 70), f"UKE {mon.isocalendar()[1]} · {u.span(mon, mon + datetime.timedelta(days=3)).upper()}", font=M(36), fill=F_INK)
    im, mask = logo(80)
    img.paste(im, (W - PAD - 80, 56), mask)
    dr.text((PAD - 6, 150), "JULA I", font=B(200), fill="#ffffff", stroke_width=9, stroke_fill=F_INK)
    dr.text((PAD - 6, 330), "ÅLESUND", font=B(200), fill="#ffd400", stroke_width=9, stroke_fill=F_INK)
    y = 545
    for d in ds:
        k = d["i"]
        f_card(dr, PAD, y, W - PAD, y + 112, F_COL[k], 10)
        dr.text((PAD + 34, y + 56), pages.WD_SHORT[k].upper(), font=B(70), fill=F_INK if k in (2, 3) else "#ffffff", anchor="lm", stroke_width=0)
        t = d["tip"]
        lab = "Kinokveld på ODEON" if t.get("kino") else pages.short_name(no_emoji(t["title"]), 34)
        dr.text((PAD + 230, y + 56), fit(dr, lab, B(40, 700), W - 2 * PAD - 260), font=B(40, 700), fill=F_INK, anchor="lm")
        y += 132
    put(img, burst("MED BARNA!", 300, 1135, 230, "#ffffff", F_INK, outline=F_INK, fsize=38, n=12), angle=-10)
    put(img, burst("GRATIS", 640, 1140, 200, "#19c37d", F_INK, outline=F_INK, fsize=40, n=12), angle=10)
    footer(img, dr, H - 40, F_INK, "sveip →", F_INK)
    img.save(path, optimize=True)


def F_day(d, n, total, path):
    k = d["i"]
    bg = F_COL[k]
    ink_on = F_INK if k in (2, 3) else "#ffffff"
    img, dr = canvas(bg)
    f_conf(dr, 20 + n)
    dr.text((PAD - 8, 40), WD[k][:3].upper(), font=B(230), fill="#ffffff", stroke_width=10, stroke_fill=F_INK)
    dr.text((PAD + 4, 270), f"{d['day'].day}. DESEMBER", font=M(40), fill=F_INK)
    inner = W - 2 * PAD - 80
    c = dict(label="#555555", title=F_INK, when="#d6246e", where="#333333")
    top = 340
    h = tip_h(dr, inner, d, dry=True, label="DAGENS TIPS") + 80
    f_card(dr, PAD, top, W - PAD, top + h, "#ffffff")
    tip_h(dr, inner, d, dry=False, x=PAD + 40, y=top + 40, c=c, label="DAGENS TIPS")
    if is_free(d):
        put(img, burst("GRATIS", W - 150, top + 20, 200, "#19c37d", F_INK, outline=F_INK, fsize=38, n=12), angle=12)
    fy = top + h + 40
    fh = H - 50 - 68 - 30 - fy
    f_card(dr, PAD, fy, W - PAD, fy + fh, "#fff1a8" if k != 2 else "#ffffff")
    put(img, chip("FAMILIE & BARN", PAD + 270, fy, F_INK, "#ffd400", size=34, pad=28), angle=-3)
    fam_h(dr, PAD + 44, fy + 70, inner, d, dict(title=F_INK, line="#333333"))
    footer(img, dr, H - 50, F_INK, f"{n} / {total}", F_INK)
    img.save(path, optimize=True)


def F_free(ds, n, total, path):
    img, dr = canvas("#6a2cf0")
    f_conf(dr, 91)
    dr.text((PAD - 6, 60), "GRATIS", font=B(260), fill="#c6ff3d", stroke_width=10, stroke_fill=F_INK)
    dr.text((PAD, 330), "Null kroner, masse jul", font=B(60, 700), fill="#ffffff")
    y = 440
    for r in free_items(ds)[:5]:
        f_card(dr, PAD, y, W - PAD, y + 140, "#ffffff", 10)
        dr.rounded_rectangle((PAD + 6, y + 6, PAD + 176, y + 134), radius=28, fill=F_COL[r["d"]["i"]])
        dr.text((PAD + 91, y + 70), pages.WD_SHORT[r["d"]["i"]].upper(), font=B(62), fill=F_INK if r["d"]["i"] in (2, 3) else "#ffffff", anchor="mm")
        dr.text((PAD + 204, y + 48), fit(dr, r["title"], B(40, 700), W - 2 * PAD - 230), font=B(40, 700), fill=F_INK, anchor="lm")
        dr.text((PAD + 204, y + 102), fit(dr, f"kl. {r['time']} · {r['venue']}", F(30), W - 2 * PAD - 230 - (200 if r["fam"] else 0)), font=F(30), fill="#333333", anchor="lm")
        if r["fam"]:
            put(img, chip("FAMILIE", W - PAD - 110, y + 98, "#ffd400", F_INK, size=26, pad=20, outline=F_INK), angle=-4)
        y += 164
    footer(img, dr, H - 50, "#ffffff", f"{n} / {total}", "#c6ff3d")
    img.save(path, optimize=True)


# ====================================================== G Juletreet
G_COL = ["#ff5d73", "#ffc233", "#3fd8b5", "#6fa8ff"]
G_BG, G_BG2 = "#1b0f3d", "#4a1f7e"


def g_bg(seed, lights=True):
    img, dr = canvas(G_BG, G_BG2)
    snow(dr, seed, 70, "#ffffff", 0, H, 4)
    if lights:
        pts = [(x, 40 + 26 * math.sin(x / 90)) for x in range(-10, W + 40, 10)]
        dr.line(pts, fill="#2d2d2d", width=4)
        for i, (x, y) in enumerate(pts[::6]):
            c = G_COL[i % 4]
            dr.ellipse((x - 17, y - 3, x + 17, y + 38), fill=mix(c, "#ffffff", .0))
            dr.ellipse((x - 8, y + 4, x + 2, y + 16), fill=mix(c, "#ffffff", .6))
    return img, dr


def G_cover(ds, mon, path):
    img, dr = g_bg(1)
    dr.text((PAD, 110), f"UKE {mon.isocalendar()[1]} · {u.span(mon, mon + datetime.timedelta(days=3)).upper()}", font=M(34), fill="#ffc233")
    im, mask = logo(76)
    img.paste(im, (W - PAD - 76, 92), mask)
    dr.text((PAD - 6, 190), "Jula i", font=B(150), fill="#ffffff")
    dr.text((PAD - 6, 190 + 138), "Ålesund", font=B(150), fill="#ffc233")
    dr.text((PAD, 530), "for barna, familien og lommeboka", font=F(44), fill="#e5d9ff")
    put(img, tree(W // 2, 1250, 660, seed=3))
    pos = [(400, 800), (640, 760), (470, 960), (700, 940)]
    for k, (x, y) in enumerate(pos):
        dr.ellipse((x - 62, y - 62, x + 62, y + 62), fill=G_COL[k], outline="#ffffff", width=4)
        dr.ellipse((x - 40, y - 46, x - 22, y - 28), fill=mix(G_COL[k], "#ffffff", .6))
        dr.text((x, y + 4), pages.WD_SHORT[k].upper(), font=B(40, 800), fill="#1b0f3d", anchor="mm")
    put(img, gingerbread(150, 1120, 230, buttons=("#ff5d73", "#3fd8b5", "#ffc233")), angle=-8)
    put(img, gift(920, 1150, 200, "#3fd8b5", "#ffc233"), angle=6)
    footer(img, dr, H - 40, "#ffc233", "", "#ffffff")
    img.save(path, optimize=True)


def G_day(d, n, total, path):
    k = d["i"]
    img, dr = g_bg(10 + n)
    col = G_COL[k]
    dr.text((PAD, 110), WD[k].upper(), font=B(120), fill="#ffffff")
    dr.text((PAD + 4, 240), f"{d['day'].day}. desember", font=M(40), fill=col)
    inner = W - 2 * PAD - 80
    top = 320
    c = dict(label=col, title="#1b0f3d", when="#b0224a" if k == 0 else "#7a3df0", where="#3a2a5e")
    h = tip_h(dr, inner, d, dry=True, label="DAGENS TIPS") + 80
    dr.rounded_rectangle((PAD, top, W - PAD, top + h), radius=40, fill="#ffffff", outline=col, width=8)
    c["label"] = "#7a3df0"
    tip_h(dr, inner, d, dry=False, x=PAD + 40, y=top + 40, c=c, label="DAGENS TIPS")
    if is_free(d):
        put(img, burst("GRATIS", W - 150, top + 10, 190, "#3fd8b5", "#1b0f3d", fsize=36), angle=12)
    fy = top + h + 30
    fh = H - 60 - 68 - 30 - fy
    dr.rounded_rectangle((PAD, fy, W - PAD, fy + fh), radius=40, fill=col)
    put(img, tree(W - 130, fy + fh + 10, 190, seed=k), angle=0)
    star(dr, PAD + 56, fy + 62, 32, "#1b0f3d")
    dr.text((PAD + 110, fy + 62), "FOR BARNA OG FAMILIEN", font=M(32), fill="#1b0f3d", anchor="lm")
    fam_h(dr, PAD + 44, fy + 120, inner - 150, d, dict(title="#1b0f3d", line="#2b1850"))
    footer(img, dr, H - 56, "#ffc233", f"{n} / {total}", "#ffffff")
    img.save(path, optimize=True)


def G_free(ds, n, total, path):
    img, dr = g_bg(55)
    dr.text((PAD - 6, 110), "Gratis", font=B(210), fill="#ffc233")
    dr.text((PAD, 330), "Under juletreet: ingenting å betale", font=F(42), fill="#e5d9ff")
    put(img, gift(W - 160, 230, 230, "#ff5d73", "#ffc233"), angle=8)
    y = 450
    for r in free_items(ds)[:5]:
        col = G_COL[r["d"]["i"]]
        dr.rounded_rectangle((PAD, y, W - PAD, y + 150), radius=30, fill="#ffffff")
        dr.rounded_rectangle((PAD, y, PAD + 150, y + 150), radius=30, fill=col)
        dr.text((PAD + 75, y + 75), pages.WD_SHORT[r["d"]["i"]].upper(), font=B(58), fill="#1b0f3d", anchor="mm")
        dr.text((PAD + 180, y + 52), fit(dr, r["title"], B(42, 700), W - 2 * PAD - 210), font=B(42, 700), fill="#1b0f3d", anchor="lm")
        dr.text((PAD + 180, y + 110), fit(dr, f"kl. {r['time']} · {r['venue']}", F(32), W - 2 * PAD - 210 - (200 if r["fam"] else 0)), font=F(32), fill="#3a2a5e", anchor="lm")
        if r["fam"]:
            put(img, chip("FAMILIE", W - PAD - 110, y + 104, "#ffc233", "#1b0f3d", size=26, pad=20))
        y += 168
    footer(img, dr, H - 56, "#ffc233", f"{n} / {total}", "#ffffff")
    img.save(path, optimize=True)


# ====================================================== H Snømannen
H_COL = ["#ff8fb1", "#ffd45c", "#7fe0a6", "#a99bff"]
H_NAVY = "#14325c"


def h_bg(seed):
    img, dr = canvas("#bfe6ff", "#f2fbff")
    snow(dr, seed, 50, "#ffffff", 0, H - 200, 6)
    for cx, cy, r in [(100, H + 80, 330), (560, H + 150, 360), (1000, H + 60, 340)]:
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill="#ffffff")
    return img, dr


def H_cover(ds, mon, path):
    img, dr = h_bg(1)
    dr.text((PAD, 74), f"UKE {mon.isocalendar()[1]} · {u.span(mon, mon + datetime.timedelta(days=3)).upper()}", font=M(34), fill="#e0457b")
    im, mask = logo(76)
    img.paste(im, (W - PAD - 76, 58), mask)
    dr.text((PAD - 6, 150), "Vinter-", font=B(170), fill=H_NAVY)
    dr.text((PAD - 6, 150 + 150), "jula", font=B(170), fill="#e0457b")
    dr.text((PAD, 510), "i Ålesund, for barna og hele familien", font=F(44), fill=H_NAVY)
    put(img, snowman(780, 820, 560, "#e0457b"))
    y = 640
    for d in ds:
        k = d["i"]
        dr.rounded_rectangle((PAD, y, PAD + 440, y + 112), radius=56, fill=H_COL[k], outline=H_NAVY, width=5)
        dr.text((PAD + 36, y + 56), pages.WD_SHORT[k].upper(), font=B(56), fill=H_NAVY, anchor="lm")
        dr.text((PAD + 250, y + 56), f"{d['day'].day}. des", font=M(36), fill=H_NAVY, anchor="lm")
        y += 130
    put(img, chip("Gratis-tips på siste bilde", 400, 1195, "#e0457b", "#ffffff", size=34, pad=30), angle=-3)
    footer(img, dr, H - 40, H_NAVY, "sveip →", "#e0457b")
    img.save(path, optimize=True)


def H_day(d, n, total, path):
    k = d["i"]
    img, dr = h_bg(10 + n)
    col = H_COL[k]
    dr.rounded_rectangle((PAD, 64, PAD + 520, 64 + 140), radius=70, fill=col, outline=H_NAVY, width=6)
    dr.text((PAD + 40, 134), WD[k].upper(), font=B(78), fill=H_NAVY, anchor="lm")
    dr.text((PAD + 580, 134), f"{d['day'].day}. des", font=B(70), fill=H_NAVY, anchor="lm")
    inner = W - 2 * PAD - 80
    top = 250
    c = dict(label="#e0457b", title=H_NAVY, when="#e0457b", where="#3a557d")
    h = tip_h(dr, inner, d, dry=True, label="DAGENS TIPS") + 80
    dr.rounded_rectangle((PAD, top, W - PAD, top + h), radius=40, fill="#ffffff", outline=H_NAVY, width=6)
    tip_h(dr, inner, d, dry=False, x=PAD + 40, y=top + 40, c=c, label="DAGENS TIPS")
    if is_free(d):
        put(img, burst("GRATIS", W - 150, top + 10, 190, "#7fe0a6", H_NAVY, outline=H_NAVY, fsize=34, n=12), angle=12)
    fy = top + h + 34
    fh = H - 120 - fy
    dr.rounded_rectangle((PAD, fy, W - PAD, fy + fh), radius=40, fill=col, outline=H_NAVY, width=6)
    put(img, chip("FOR BARNA OG FAMILIEN", PAD + 320, fy + 4, H_NAVY, "#ffffff", size=30, pad=26), angle=-2)
    fam_h(dr, PAD + 44, fy + 80, inner - 120, d, dict(title=H_NAVY, line="#26456f"))
    put(img, snowman(W - 140, fy + fh - 80, 200, "#e0457b"))
    footer(img, dr, H - 36, H_NAVY, f"{n} / {total}", "#e0457b")
    img.save(path, optimize=True)


def H_free(ds, n, total, path):
    img, dr = h_bg(66)
    dr.text((PAD - 6, 70), "Gratis", font=B(230), fill="#e0457b")
    dr.text((PAD, 310), "Det beste koster ingenting", font=F(46), fill=H_NAVY)
    put(img, snowman(W - 180, 230, 300, "#e0457b"))
    y = 430
    for r in free_items(ds)[:5]:
        col = H_COL[r["d"]["i"]]
        dr.rounded_rectangle((PAD, y, W - PAD, y + 150), radius=36, fill="#ffffff", outline=H_NAVY, width=5)
        dr.rounded_rectangle((PAD + 8, y + 8, PAD + 170, y + 142), radius=30, fill=col)
        dr.text((PAD + 89, y + 75), pages.WD_SHORT[r["d"]["i"]].upper(), font=B(58), fill=H_NAVY, anchor="mm")
        dr.text((PAD + 200, y + 52), fit(dr, r["title"], B(42, 700), W - 2 * PAD - 230), font=B(42, 700), fill=H_NAVY, anchor="lm")
        dr.text((PAD + 200, y + 110), fit(dr, f"kl. {r['time']} · {r['venue']}", F(32), W - 2 * PAD - 230 - (200 if r["fam"] else 0)), font=F(32), fill="#3a557d", anchor="lm")
        if r["fam"]:
            put(img, chip("FAMILIE", W - PAD - 110, y + 104, "#e0457b", "#ffffff", size=26, pad=20))
        y += 168
    footer(img, dr, H - 36, H_NAVY, f"{n} / {total}", "#e0457b")
    img.save(path, optimize=True)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/uke-jul-forslag-2")
    out.mkdir(parents=True, exist_ok=True)
    mon, ds = days()
    plan = {"E": (E_cover, E_day, E_free), "F": (F_cover, F_day, F_free), "G": (G_cover, G_day, G_free), "H": (H_cover, H_day, H_free)}
    for v, (cover, day, last) in plan.items():
        cover(ds, mon, out / f"{v}-1.png")
        for d in ds:
            day(d, d["i"] + 2, 6, out / f"{v}-{d['i'] + 2}.png")
        last(ds, 6, 6, out / f"{v}-6.png")
        ims = [Image.open(out / f"{v}-{k}.png").resize((360, 450), Image.LANCZOS) for k in range(1, 7)]
        sheet = Image.new("RGB", (3 * 360 + 4 * 16, 2 * 450 + 3 * 16), "#222")
        for k, im in enumerate(ims):
            sheet.paste(im, (16 + (k % 3) * 376, 16 + (k // 3) * 466))
        sheet.save(out / f"oversikt-{v}.png")


if __name__ == "__main__":
    main()
