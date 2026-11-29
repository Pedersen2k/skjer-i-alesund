"""Facebook-forsidebilde i stil med kaskjerda.no (fire forslag). 1640 × 624 (2x av 820 × 312).
Trenger de ekte skriftene fra siden: FONT_DIR=<mappe med BricolageGrotesque.ttf, Figtree.ttf, JetBrainsMono.ttf,
CormorantGaramond-Italic.ttf> python3 docs/uke-49/facebook/fb_forside_v2.py"""
import datetime, json, math, os, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from PIL import Image, ImageDraw, ImageFont
import pages
from ukepost import B, F, M, logo

W, H = 1640, 624
FOG, INK, MUTED, LINE, RED, SEA = "#eef3f2", "#10282f", "#5a7177", "#d3dfdd", "#c8432b", "#1f6f78"
DBG, DSURF, DFG, DMUTED, DLINE, DACC, DSEA = "#0b171b", "#12232a", "#e3eeec", "#8fa6a9", "#22383f", "#ec6a4f", "#5ab7bf"
CAT = {"konsert": "#5ab7bf", "standup": "#f08a4b", "show": "#ab93e6", "barn": "#6cc98a", "klubb": "#ec78ab", "quiz": "#b497e0", "happening": "#d9b84a"}
CATL = {"konsert": "#1f6f78", "standup": "#b5531c", "show": "#6a4fa3", "barn": "#2f8a4c", "klubb": "#a83167", "quiz": "#7a4fb0", "happening": "#8a6d12"}
CATNAME = {"konsert": "Konsert", "standup": "Standup", "show": "Show", "barn": "Barn og familie", "klubb": "Klubb", "quiz": "Quiz"}


def serif(size, w=700):
    f = ImageFont.truetype(str(Path(os.environ["FONT_DIR"]) / "CormorantGaramond-Italic.ttf"), size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f


def mark(d, x, y, s, red=RED, teal=SEA, hole=FOG):
    """Logoen (kirke med kuppel og bølge), s = bredde."""
    k = s / 100
    d.ellipse((x + 38 * k, y + 0, x + 62 * k, y + 24 * k), outline=red, width=max(3, round(5 * k)))
    d.pieslice((x + 21 * k, y + 20 * k, x + 79 * k, y + 78 * k), 180, 360, fill=red)
    d.rectangle((x + 10 * k, y + 49 * k, x + 90 * k, y + 94 * k), fill=red)
    d.rectangle((x + 38 * k, y + 66 * k, x + 62 * k, y + 94 * k), fill=hole)
    d.pieslice((x + 38 * k, y + 54 * k, x + 62 * k, y + 78 * k), 180, 360, fill=hole)
    for cx in (28, 72): d.ellipse((x + (cx - 4.5) * k, y + 58 * k, x + (cx + 4.5) * k, y + 67 * k), fill=hole)
    pts = [(x + i * s / 60, y + 108 * k + 4 * k * math.sin(i / 60 * math.pi * 3)) for i in range(61)]
    d.line(pts, fill=teal, width=max(4, round(6 * k)), joint="curve")


def chips(d, cy, items, font, bg, line, fg, pad=26, gap=16, h=64, dot_r=8, cx=W // 2):
    ws = [d.textlength(t, font=font) + pad * 2 + dot_r * 2 + 12 for t, _ in items]
    x = cx - (sum(ws) + gap * (len(ws) - 1)) / 2
    for (t, c), w in zip(items, ws):
        d.rounded_rectangle((x, cy - h / 2, x + w, cy + h / 2), radius=h / 2, fill=bg, outline=line, width=2)
        d.ellipse((x + pad, cy - dot_r, x + pad + dot_r * 2, cy + dot_r), fill=c)
        d.text((x + pad + dot_r * 2 + 12, cy), t, font=font, fill=fg, anchor="lm")
        x += w + gap


def spaced(d, xy, text, font, fill, track=3, anchor="m"):
    w = sum(d.textlength(c, font=font) + track for c in text) - track
    x = xy[0] - (w / 2 if anchor == "m" else 0)
    for c in text:
        d.text((x, xy[1]), c, font=font, fill=fill, anchor="lm"); x += d.textlength(c, font=font) + track


# V1: Tåke (lys, som delingsbildet) ---------------------------------------------------------------------
def v1():
    im = Image.new("RGB", (W, H), FOG); d = ImageDraw.Draw(im)
    spaced(d, (W // 2, 62), "62,47° N · 6,15° Ø · ÅLESUND", M(26, 500), SEA, 4)
    f = B(160, 800)
    w = max(d.textlength("Skjer i", font=f), d.textlength("Ålesund", font=f))
    mw = 150; gap = 56; x0 = W / 2 - (mw + gap + w) / 2
    mark(d, x0, 140, mw)
    d.text((x0 + mw + gap - 6, 112), "Skjer i", font=f, fill=INK)
    d.text((x0 + mw + gap - 6, 262), "Ålesund", font=f, fill=RED)
    chips(d, 470, [("Konsert", CATL["konsert"]), ("Standup", CATL["standup"]), ("Show", CATL["show"]), ("Barn og familie", CATL["barn"]), ("Klubb", CATL["klubb"]), ("Quiz", CATL["quiz"])],
          F(26, 600), "#ffffff", LINE, INK, 24, 14, 56, 8)
    spaced(d, (W // 2, 548), "ALT SOM SKJER, MED PRISER · KASKJERDA.NO", M(24, 500), MUTED, 3)
    d.rectangle((0, H - 16, W, H), fill=SEA)
    return im


# V2: Fjord (mørk, graticule) ---------------------------------------------------------------------------
def v2():
    im = Image.new("RGB", (W, H), DBG); d = ImageDraw.Draw(im)
    for i in range(0, W + 1, 164): d.line((i, 0, i, H), fill="#10222a", width=2)
    for j in range(0, H + 1, 104): d.line((0, j, W, j), fill="#10222a", width=2)
    for i, c in enumerate(range(164, W, 164)):
        pass
    for x, y in ((164, 104), (1476, 104), (164, 520), (1476, 520)):
        d.line((x - 14, y, x + 14, y), fill=DSEA, width=3); d.line((x, y - 14, x, y + 14), fill=DSEA, width=3)
    spaced(d, (W // 2, 74), "62,47° N · 6,15° Ø", M(26, 500), DSEA, 5)
    f = B(150, 800)
    d.text((W // 2, 246), "Alt som skjer", font=f, fill=DFG, anchor="mm")
    d.text((W // 2, 392), "i Ålesund", font=f, fill=DACC, anchor="mm")
    cx = W // 2
    dots = [CAT[k] for k in ("konsert", "standup", "show", "barn", "klubb", "quiz")]
    for i, c in enumerate(dots): d.ellipse((cx - 150 + i * 60 - 10, 490, cx - 150 + i * 60 + 10, 510), fill=c)
    spaced(d, (W // 2, 556), "KONSERTER · STANDUP · SHOW · BARN · KLUBB", M(24, 500), DMUTED, 3)
    return im


# V3: Kort (som programlista) ---------------------------------------------------------------------------
def v3():
    ev = json.load(open(ROOT / "data/events.json")); ev = ev.get("events", ev)
    want = [("SKRUK", "2026-12-04"), ("Kamelen", "2026-12-05"), ("Adventskonsert med AaUM", "2026-12-06")]
    cards = []
    for t, dte in want:
        e = next(e for e in ev if t in e["title"] and e["date"] == dte); cards.append(e)
    im = Image.new("RGB", (W, H), FOG); d = ImageDraw.Draw(im)
    spaced(d, (W // 2, 50), "62,47° N · 6,15° Ø · ÅLESUND", M(24, 500), SEA, 4)
    d.text((W // 2, 146), "Skjer i ", font=B(110, 800), fill=INK, anchor="rm") if False else None
    f = B(112, 800); a, b = "Skjer i ", "Ålesund"
    tw = d.textlength(a, font=f) + d.textlength(b, font=f); x = W / 2 - tw / 2
    d.text((x, 132), a, font=f, fill=INK, anchor="lm"); d.text((x + d.textlength(a, font=f), 132), b, font=f, fill=RED, anchor="lm")
    cw, ch, gap, y0 = 360, 262, 28, 214
    x0 = W / 2 - (3 * cw + 2 * gap) / 2
    for i, e in enumerate(cards):
        x = x0 + i * (cw + gap)
        d.rounded_rectangle((x + 3, y0 + 6, x + cw + 3, y0 + ch + 6), 24, fill="#dbe6e4")
        d.rounded_rectangle((x, y0, x + cw, y0 + ch), 24, fill="#ffffff", outline=LINE, width=2)
        dt = datetime.date.fromisoformat(e["date"])
        d.text((x + 28, y0 + 30), pages.WD_SHORT[dt.weekday()].upper(), font=M(22, 600), fill=MUTED)
        d.text((x + 28, y0 + 54), str(dt.day), font=B(64, 800), fill=INK)
        d.text((x + 28, y0 + 128), "DES", font=M(22, 600), fill=MUTED)
        d.line((x + 100, y0 + 28, x + 100, y0 + ch - 28), fill=LINE, width=2)
        from helgepost import fit
        col = CATL.get(e["cat"], SEA)
        d.text((x + 122, y0 + 30), CATNAME.get(e["cat"], e["cat"]).upper(), font=M(20, 600), fill=col)
        avail = cw - 122 - 20
        title = e["title"].split(" – ")[0]
        for sz in (34, 32, 30, 28, 26):
            fb = B(sz, 800)
            if all(d.textlength(w_, font=fb) <= avail for w_ in title.split()): break
        ls = []; cur = ""
        for wd in title.split():
            t = (cur + " " + wd).strip()
            if cur and d.textlength(t, font=fb) > avail: ls.append(cur); cur = wd
            else: cur = t
        ls.append(cur)
        for k, l in enumerate(ls[:2]): d.text((x + 122, y0 + 62 + k * (sz + 6)), l, font=fb, fill=INK)
        d.text((x + 122, y0 + 150), fit(d, f"{(e.get('time') or '')[:5]} {e['venue']}", F(22, 500), avail), font=F(22, 500), fill=MUTED)
        p = pages.price_text(e)
        pw = d.textlength(p, font=F(24, 700)) + 36
        d.rounded_rectangle((x + 122, y0 + ch - 66, x + 122 + pw, y0 + ch - 22), 22, fill=INK)
        d.text((x + 122 + pw / 2, y0 + ch - 44), p, font=F(24, 700), fill="#ffffff", anchor="mm")
    spaced(d, (W // 2, 556), "ALT SOM SKJER, MED PRISER · KASKJERDA.NO", M(24, 500), MUTED, 3)
    d.rectangle((0, H - 16, W, H), fill=SEA)
    return im


# V4: Jul (som forsiden fra 1. nov) ---------------------------------------------------------------------
def v4():
    im = Image.new("RGB", (W, H), "#4b0f19"); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H; d.line((0, y, W, y), fill=(int(88 - 28 * k), int(16 - 5 * k), int(26 - 8 * k)))
    r = random.Random(3)
    for _ in range(40):
        x, y, s = r.random() * W, r.random() * H, r.uniform(2, 4)
        if (90 < y < 400 and 250 < x < 1400) or (480 < y < 600 and 300 < x < 1340): continue
        d.ellipse((x - s, y - s, x + s, y + s), fill=(245, 233, 211))
    GOLD, CREAM = "#e9c06a", "#f5e9d3"
    spaced(d, (W // 2, 72), "62,47° N · 6,15° Ø · JULEN 2026", M(26, 500), GOLD, 5)
    f = serif(190, 700); a, b = "Skjer i ", "Ålesund"
    tw = d.textlength(a, font=f) + d.textlength(b, font=f); x = W / 2 - tw / 2
    d.text((x, 245), a, font=f, fill=CREAM, anchor="ls" if False else "lm"); d.text((x + d.textlength(a, font=f), 245), b, font=f, fill=GOLD, anchor="lm")
    d.line((W / 2 - 300, 350, W / 2 - 24, 350), fill=GOLD, width=2); d.line((W / 2 + 24, 350, W / 2 + 300, 350), fill=GOLD, width=2)
    d.polygon([(W / 2, 336), (W / 2 + 12, 350), (W / 2, 364), (W / 2 - 12, 350)], fill=GOLD)
    items = ["Julekonserter", "Juleshow", "Julemarked", "Julebord"]
    ft = F(30, 600); pad, gap, h = 30, 16, 62
    ws = [d.textlength(t, font=ft) + pad * 2 for t in items]; x = W / 2 - (sum(ws) + gap * 3) / 2
    for t, w in zip(items, ws):
        d.rounded_rectangle((x, 430, x + w, 430 + h), radius=h / 2, outline=GOLD, width=2, fill="#5a1520")
        d.text((x + w / 2, 430 + h / 2), t, font=ft, fill=CREAM, anchor="mm"); x += w + gap
    spaced(d, (W // 2, 556), "ALT SOM SKJER, MED PRISER · KASKJERDA.NO", M(24, 500), GOLD, 3)
    return im


def mock(cover, name):
    sm = cover.resize((820, 312), Image.LANCZOS)
    m = Image.new("RGB", (820, 462), "#18191a"); m.paste(sm, (0, 0))
    lg, mask = logo(150); d = ImageDraw.Draw(m)
    d.ellipse((26, 242, 184, 400), fill="#18191a"); m.paste(lg, (30, 246), mask)
    d.text((210, 335), "Skjer i Ålesund", font=B(34, 800), fill="#e4e6eb"); d.text((210, 380), "kaskjerda.no · Lokal nettside", font=F(20, 500), fill="#b0b3b8")
    return m


if __name__ == "__main__":
    out = []
    for n, fn in (("v1-take", v1), ("v2-fjord", v2), ("v3-kort", v3), ("v4-jul", v4)):
        im = fn(); im.save(HERE / f"fb-forside-{n}.png", optimize=True); out.append(mock(im, n))
    sh = Image.new("RGB", (1680, 944), "#000")
    for i, m in enumerate(out): sh.paste(m, (10 + (i % 2) * 830, 10 + (i // 2) * 470))
    sh.save(HERE / "fb-forside-oversikt.png"); print("ok")
