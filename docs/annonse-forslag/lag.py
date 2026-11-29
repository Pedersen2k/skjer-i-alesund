"""Forslag: annonsebilder for Facebook/Instagram (feed 1080x1350, story 1080x1920) i sidens egen stil.
Alt innhold (arrangementer, priser, tall) leses fra data/events.json, så bildene kan lages på nytt når som helst.
Kjør: python3 lag.py [mappe]   (trenger Pillow; skrifter: Bricolage Grotesque + Inter)"""
import datetime, json, os, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
os.environ.setdefault("FONT_DIR", "/mnt/skills/examples/canvas-design/canvas-fonts")
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import delingsbilde as D
from helgepost import fit

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
FD = Path(os.environ["FONT_DIR"])
INTER = "/usr/share/fonts/opentype/inter/Inter-%s.otf"


def B(s):  # display
    return ImageFont.truetype(str(FD / "BricolageGrotesque-Bold.ttf"), s)


def I(s, w="Bold"):  # body
    return ImageFont.truetype(INTER % w, s)


GOLD, CORAL, SEA, CREAM, INK = "#f7c873", "#ec6a4f", "#5ab7bf", "#fff4e6", "#10282f"
CAT = D.CAT_COLOR
CATL = {"konsert": "#1f6f78", "standup": "#b5531c", "show": "#6a4fa3", "barn": "#2f8a4c", "klubb": "#a83167",
        "happening": "#8a6d12", "quiz": "#7a4fb0", "julebord": "#b3262d", "sport": "#2b5fa8"}
DAYS = ["man.", "tirs.", "ons.", "tors.", "fre.", "lør.", "søn."]
MON = ["jan.", "feb.", "mars", "apr.", "mai", "juni", "juli", "aug.", "sep.", "okt.", "nov.", "des."]
NOW = datetime.datetime.now() + datetime.timedelta(hours=1)  # norsk tid, grovt
TODAY = NOW.date()

EV = json.load(open(ROOT / "data" / "events.json"))["events"]


def dt(e):
    return datetime.datetime.fromisoformat(e["date"] + "T" + (e["time"] or "00:00"))


UP = sorted([e for e in EV if dt(e) >= NOW - datetime.timedelta(hours=1)], key=dt)
OK = [e for e in UP if e["cat"] != "julebord" and not e.get("uncertain") and not e.get("soldOut")]


def daylabel(e):
    d = datetime.date.fromisoformat(e["date"])
    if d == TODAY: return "I dag"
    if d == TODAY + datetime.timedelta(1): return "I morgen"
    return f"{DAYS[d.weekday()]} {d.day}. {MON[d.month - 1]}"


def hexrgb(h, a=255):
    return D.hexrgb(h, a)


def sky(w, h, top, mid, bot, city=210, moon="#f4f1e6", flakes=70, seed=5):
    S = D.S
    img = Image.new("RGBA", (w * S, h * S))
    dr = ImageDraw.Draw(img)
    a0, a1, a2 = hexrgb(top), hexrgb(mid), hexrgb(bot)
    for y in range(h * S):
        t = y / (h * S)
        a, b, k = (a0, a1, t / .65) if t < .65 else (a1, a2, (t - .65) / .35)
        dr.line([(0, y), (w * S, y)], fill=tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3)))
    r = random.Random(seed)
    for _ in range(140):
        x, y = r.random() * w, r.random() * h * .6
        s = r.choice((1, 1, 1.6)); o = int(60 + r.random() * 120)
        dr.ellipse(((x - s) * S, (y - s) * S, (x + s) * S, (y + s) * S), fill=(255, 255, 255, o))
    glow = Image.new("RGBA", img.size); gd = ImageDraw.Draw(glow)
    cx, cy, rad = (w - 150) * S, 190 * S, 44 * S
    gd.ellipse((cx - rad * 1.7, cy - rad * 1.7, cx + rad * 1.7, cy + rad * 1.7), fill=hexrgb(moon, 80))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(45 * S)))
    dr.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=moon)
    if city:
        oy = h - city
        lights = Image.new("RGBA", img.size)
        caps = D.skyline(dr, lights, oy, h=city, w=w)
        img.alpha_composite(lights)
        dr = ImageDraw.Draw(img)
        for c in caps:
            dr.line([(x * S, (y + oy) * S) for x, y in c], fill=D.SNOW, width=7 * S, joint="curve")
        wave = [(0, h - 14)]
        for i in range(0, w, 120):
            wave += D.bez((i, h - 14), (i + 40, h - 26), (i + 80, h - 26), (i + 120, h - 14), n=16)
        dr.line([(x * S, y * S) for x, y in wave], fill=SEA, width=6 * S, joint="curve")
    sn = Image.new("RGBA", img.size); sd = ImageDraw.Draw(sn)
    for _ in range(flakes):
        x, y, s, o = r.random() * w, r.random() * h, 1.5 + r.random() * 3, .25 + r.random() * .45
        sd.ellipse(((x - s) * S, (y - s) * S, (x + s) * S, (y + s) * S), fill=(255, 255, 255, round(o * 255)))
    img.alpha_composite(sn)
    return img.resize((w, h), Image.LANCZOS)


def rr(img, box, r, fill, outline=None, ow=0):
    """Avrundet rektangel med myke kanter (tegnes i dobbel størrelse)."""
    x0, y0, x1, y1 = [round(v) for v in box]
    w, h = x1 - x0, y1 - y0
    if outline:
        rr(img, box, r, outline); box = (x0 + ow, y0 + ow, x1 - ow, y1 - ow); r = max(r - ow, 1)
        x0, y0, x1, y1 = [round(v) for v in box]; w, h = x1 - x0, y1 - y0
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    c = hexrgb(fill) if isinstance(fill, str) else fill
    if len(c) == 4 and c[3] < 255:
        m = m.point(lambda v: v * c[3] // 255)
    img.paste(Image.new("RGBA", (w, h), c[:3] + (255,)), (x0, y0), m)


def shadow(img, box, r, blur=30, off=18, a=120):
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", img.size)
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + off, x1, y1 + off), r, fill=(0, 0, 0, a))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))


def T(img, xy, text, f, fill, anchor="la"):
    ImageDraw.Draw(img).text(xy, text, font=f, fill=fill, anchor=anchor)


def tw(text, f):
    return ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f)


def logo(img, x, y, size=64):
    l = Image.open(D.LOGO).convert("RGBA")
    l = l.resize((round(l.width * size / l.height), size), Image.LANCZOS)
    img.alpha_composite(l, (x, y))
    return l.width


def cta(img, cx, y, text, sub=None, fill=CORAL, ink="#1a0b07", size=44):
    f = I(size, "ExtraBold")
    w = tw(text, f) + 100
    box = (cx - w / 2, y, cx + w / 2, y + size + 56)
    shadow(img, box, 60, 24, 14, 150)
    rr(img, box, 60, fill)
    T(img, (cx, y + (size + 56) / 2 + 1), text, f, ink, "mm")
    if sub:
        T(img, (cx, y + size + 56 + 26), sub, I(26, "SemiBold"), "#ffffffcc", "mt")


def price_text(e):
    p = e.get("price") or ""
    return "Gratis" if e.get("priceMin") == 0 else ("" if p.startswith("Pris hos") else p)


def pick(events, n, distinct_venue=True, cats=None):
    out, seen = [], set()
    for e in events:
        if distinct_venue and e["venue"] in seen: continue
        out.append(e); seen.add(e["venue"])
        if len(out) == n: break
    return out


# ---------------------------------------------------------------- 1. Telefonen
def feed_phone():
    W, H = 1080, 1350
    img = sky(W, H, "#14303f", "#0b1a24", "#0a171b")
    T(img, (72, 74), "Hva skjer i", B(112), D.FG)
    T(img, (72, 186), "Ålesund?", B(138), GOLD)
    T(img, (76, 346), "Konserter, standup og show – samlet, med billettpris.", I(33, "Medium"), "#b9cfd0")
    px0, px1, py = 250, 830, 440
    shadow(img, (px0, py, px1, H + 80), 70, 40, 24, 170)
    rr(img, (px0, py, px1, H + 80), 70, "#050c0e")
    rr(img, (px0 + 14, py + 14, px1 - 14, H + 80), 58, "#eef3f2")
    sx0, sx1 = px0 + 14, px1 - 14
    rr(img, ((px0 + px1) / 2 - 70, py + 28, (px0 + px1) / 2 + 70, py + 56), 14, "#050c0e")
    lw = logo(img, sx0 + 26, py + 86, 54)
    T(img, (sx0 + 26 + lw + 14, py + 113), "Skjer i Ålesund", B(32), INK, "lm")
    x = sx0 + 26
    for name, cat in (("Alle", None), ("Konsert", "konsert"), ("Standup", "standup"), ("Show", "show")):
        f = I(21, "Bold"); w = tw(name, f) + 34
        if cat is None: rr(img, (x, py + 164, x + w, py + 204), 20, INK); T(img, (x + w / 2, py + 184), name, f, "#fff", "mm")
        else: rr(img, (x, py + 164, x + w, py + 204), 20, "#ffffff", "#d3dfdd", 2); T(img, (x + w / 2, py + 184), name, f, CATL[cat], "mm")
        x += w + 10
    y = py + 226
    rows = pick([e for e in OK if e["cat"] in ("konsert", "standup", "show", "barn", "klubb", "quiz", "happening") and e["time"]], 6)
    for e in rows:
        rr(img, (sx0 + 18, y, sx1 - 18, y + 134), 20, "#ffffff", "#d3dfdd", 2)
        rr(img, (sx0 + 18, y + 14, sx0 + 26, y + 120), 4, CATL[e["cat"]])
        T(img, (sx0 + 44, y + 22), f"{daylabel(e)} · {e['time']}", I(21, "Bold"), CATL[e["cat"]])
        T(img, (sx0 + 44, y + 52), fit(ImageDraw.Draw(img), e["title"], B(31), 360), B(31), INK)
        T(img, (sx0 + 44, y + 98), fit(ImageDraw.Draw(img), e["venue"], I(22, "Medium"), 300), I(22, "Medium"), "#5a7177")
        p = price_text(e)
        if p:
            f = I(23, "ExtraBold"); w = tw(p, f) + 28
            rr(img, (sx1 - 36 - w, y + 88, sx1 - 36, y + 124), 18, "#e3f4e8" if p == "Gratis" else "#eef3f2")
            T(img, (sx1 - 36 - w / 2, y + 106), p, f, "#1d7a43" if p == "Gratis" else INK, "mm")
        y += 148
    fade = Image.new("RGBA", (W, 420))
    fd = ImageDraw.Draw(fade)
    for i in range(420):
        fd.line([(0, i), (W, i)], fill=(10, 23, 27, min(255, int(255 * (i / 260) ** 1.4))))
    img.alpha_composite(fade, (0, H - 420))
    cta(img, W // 2, 1170, "Se hele programmet", None)
    T(img, (W // 2, 1300), "kaskjerda.no", I(34, "Bold"), D.FG, "mm")
    return img


# ---------------------------------------------------------------- 2. Under hundrelappen
def feed_cheap():
    W, H = 1080, 1350
    img = sky(W, H, "#2a1230", "#8c2e33", "#e0703c", moon="#ffe3b3", flakes=50, seed=9)
    week_end = TODAY + datetime.timedelta(7)
    cheap = [e for e in OK if e.get("priceMin") is not None and e["priceMin"] <= 100 and dt(e).date() <= week_end]
    n = len(cheap)
    T(img, (72, 72), "NESTE 7 DAGER", I(30, "ExtraBold"), GOLD)
    T(img, (64, 96), str(n), B(330), CREAM)
    nw = tw(str(n), B(330))
    T(img, (nw + 100, 214), "arrangementer", B(60), CREAM)
    T(img, (nw + 100, 282), "til under", B(60), CREAM)
    T(img, (nw + 100, 350), "hundrelappen", B(60), GOLD)
    cheap.sort(key=lambda e: (e["priceMin"], dt(e)))
    pool = [e for e in cheap if e["cat"] != "klubb"]
    rows = pick([e for e in pool if e["priceMin"] == 0], 2) + pick([e for e in pool if e["priceMin"] > 0], 2)
    rows.sort(key=lambda e: (e["priceMin"] > 0, dt(e)))
    y = 500
    for e in rows:
        rr(img, (60, y, W - 60, y + 128), 26, (16, 6, 22, 170))
        p = price_text(e)
        f = B(46); bw = 220
        rr(img, (80, y + 16, 80 + bw, y + 112), 20, "#7ee0a1" if p == "Gratis" else CREAM)
        T(img, (80 + bw / 2, y + 64), p.replace(" kr", ",-") if p != "Gratis" else "GRATIS", f, "#0b2a17" if p == "Gratis" else INK, "mm")
        T(img, (330, y + 24), fit(ImageDraw.Draw(img), e["title"], B(37), W - 60 - 330 - 24), B(37), "#ffffff")
        T(img, (330, y + 78), fit(ImageDraw.Draw(img), f"{daylabel(e)} · {e['venue']}", I(26, "Medium"), W - 60 - 330 - 24), I(26, "Medium"), "#ffd9b0")
        y += 142
    cta(img, W // 2, 1090, "Se alle på kaskjerda.no", None, fill=CREAM, ink=INK, size=40)
    return img


# ---------------------------------------------------------------- 3. Alt på ett sted
def feed_all():
    W, H = 1080, 1350
    img = sky(W, H, "#0e2a33", "#0b1a24", "#0a171b", seed=3)
    venues = {}
    for e in UP: venues.setdefault(e["venue"], []).append(e)
    T(img, (72, 70), "Alt som skjer", B(104), D.FG)
    T(img, (72, 176), "i Ålesund.", B(104), D.FG)
    T(img, (72, 292), "På én side.", B(104), GOLD)
    stats = [(f"{len(UP)}", "arrangementer"), (f"{len(venues)}", "scener og steder"), ("2 t", "mellom hver oppdatering")]
    x = 72
    for big, small in stats:
        T(img, (x, 440), big, B(78), SEA)
        T(img, (x, 534), small, I(24, "SemiBold"), "#b9cfd0")
        x += 330 if big != str(len(UP)) else 300
    # chips med scener
    top = sorted(venues.items(), key=lambda kv: -len(kv[1]))[:10]
    x, y = 72, 612
    f = I(30, "Bold")
    for name, evs in top:
        label = name.split(",")[0]
        c = CAT[max(set(e["cat"] for e in evs), key=lambda c: sum(1 for e in evs if e["cat"] == c))]
        w = tw(label, f) + 64
        if x + w > W - 72: x, y = 72, y + 76
        rr(img, (x, y, x + w, y + 58), 29, (255, 255, 255, 18), c, 3)
        rr(img, (x + 20, y + 24, x + 30, y + 34), 5, c)
        T(img, (x + 42, y + 29), label, f, D.FG, "lm")
        x += w + 14
    T(img, (72, y + 84), "…og mange flere. Gratis å bruke, ingen innlogging.", I(28, "Medium"), "#8fa6a9")
    cta(img, W // 2, 1070, "Åpne kaskjerda.no", None)
    return img


# ---------------------------------------------------------------- 4. Story: helga
def story():
    W, H = 1080, 1920
    img = sky(W, H, "#1a1240", "#3a1c5e", "#a8432f", moon="#ffe3b3", city=300, flakes=110, seed=11)
    start = TODAY if TODAY.weekday() in (4, 5) else TODAY + datetime.timedelta((4 - TODAY.weekday()) % 7 or 5)
    if TODAY.weekday() == 6: start = TODAY + datetime.timedelta(5)
    end = start + datetime.timedelta(6 - start.weekday())
    wk = [e for e in OK if start <= dt(e).date() <= end and e["time"]]
    T(img, (W // 2, 270), "HELGA I ÅLESUND", I(36, "ExtraBold"), GOLD, "mm")
    T(img, (W // 2, 390), f"{len(wk)} ting å gjøre", B(104), CREAM, "mm")
    T(img, (W // 2, 480), f"{DAYS[start.weekday()]} {start.day}. – søn. {end.day}. {MON[end.month - 1]}", I(36, "Medium"), "#ffd9b0", "mm")
    rows = []
    for d in range((end - start).days + 1):
        day = [e for e in wk if dt(e).date() == start + datetime.timedelta(d) and e["cat"] in ("konsert", "standup", "show", "barn", "happening")]
        rows += pick(day, (1, 2, 1)[d])
    y = 580
    for e in rows[:4]:
        rr(img, (60, y, W - 60, y + 176), 30, (14, 8, 30, 185))
        rr(img, (60, y + 22, 72, y + 154), 6, CAT[e["cat"]])
        T(img, (104, y + 26), f"{daylabel(e).upper()} · {e['time']}", I(28, "ExtraBold"), CAT[e["cat"]])
        T(img, (104, y + 68), fit(ImageDraw.Draw(img), e["title"], B(50), 700), B(50), "#fff")
        T(img, (104, y + 128), fit(ImageDraw.Draw(img), e["venue"], I(29, "Medium"), 560), I(29, "Medium"), "#c9bfe0")
        p = price_text(e)
        if p:
            f = I(31, "ExtraBold"); w = tw(p, f) + 36
            rr(img, (W - 60 - 22 - w, y + 112, W - 82, y + 160), 24, "#7ee0a1" if p == "Gratis" else CREAM)
            T(img, (W - 82 - w / 2, y + 136), p, f, "#0b2a17" if p == "Gratis" else INK, "mm")
        y += 192
    T(img, (W // 2, 1388), f"+ {len(wk) - 4} til denne helga", I(36, "Bold"), CREAM, "mm")
    cta(img, W // 2, 1440, "Sveip opp for hele lista", None, size=46)
    T(img, (W // 2, 1590), "kaskjerda.no", I(40, "Bold"), D.FG, "mm")
    return img


if __name__ == "__main__":
    for name, fn in (("feed-1-telefon", feed_phone), ("feed-2-hundrelappen", feed_cheap), ("feed-3-alt-pa-ett-sted", feed_all), ("story-helga", story)):
        im = fn().convert("RGB"); im.save(OUT / f"{name}.png"); print(name, im.size)
