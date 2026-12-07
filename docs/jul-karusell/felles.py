"""Felles for forslag til ukentlig «Jul i Ålesund»-karusell. Data: julearrangementer 8.–13. des. fra data/events.json."""
import datetime, json, math, random, re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import pages  # noqa

FD = "/mnt/skills/examples/canvas-design/canvas-fonts/"
W, H = 1080, 1350
_c = {}


def F(name, size):
    k = (name, size)
    if k not in _c:
        _c[k] = ImageFont.truetype(FD + name + ".ttf", size)
    return _c[k]


def hx(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def clean(t):
    return re.sub(r"[\U0001F000-\U0001FFFF☀-➿️‍]", "", t).strip()


def load(s=datetime.date(2026, 12, 8), e=datetime.date(2026, 12, 13)):
    ev = json.loads((ROOT / "data" / "events.json").read_text())["events"]
    cfg = pages.jul_config()
    occ = pages.occurrences([x for x in ev if x["cat"] not in pages.SEPARATE and not x.get("soldOut") and not x.get("uncertain")], s, e)
    return sorted([o for o in occ if pages.is_jul(o, cfg)], key=lambda o: (o["date"], o.get("time") or "99"))


EVS = load()
FRI = [o for o in EVS if o["date"] == "2026-12-11"]
FEAT = next(o for o in EVS if o["title"].startswith("Gjermund"))
DAYS = [datetime.date(2026, 12, d) for d in range(8, 14)]
CNT = {d: sum(1 for o in EVS if o["date"] == d.isoformat()) for d in DAYS}
FREE = sum(1 for o in EVS if o.get("priceMin") == 0)


def first(e):
    return (e.get("time") or "").split(" og ")[0]


def extra(e):
    t = (e.get("time") or "").split(" og ")
    return "+ " + " + ".join(t[1:]) if len(t) > 1 else ""


def price(e):
    p = pages.price_text(e)
    return "" if p == "Pris hos arrangør" else p


def fit(dr, t, f, w):
    if dr.textlength(t, font=f) <= w:
        return t
    while t and dr.textlength(t + "…", font=f) > w:
        t = t[:-1]
    return t.rstrip(" ,–-") + "…"


def wrap(dr, t, f, w, maxl=3):
    words, lines, cur = t.split(), [], ""
    for wd in words:
        if dr.textlength((cur + " " + wd).strip(), font=f) <= w:
            cur = (cur + " " + wd).strip()
        else:
            lines.append(cur); cur = wd
    lines.append(cur)
    if len(lines) > maxl:
        lines = lines[:maxl]; lines[-1] = fit(dr, lines[-1] + " …", f, w)
    return lines


def vgrad(top, bot, size=(W, H)):
    g = Image.new("RGB", (1, size[1]))
    a, b = hx(top)[:3], hx(bot)[:3]
    for y in range(size[1]):
        k = y / max(1, size[1] - 1)
        g.putpixel((0, y), tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)))
    return g.resize(size).convert("RGBA")


def deco(img, fn, blur=0):
    """Tegn pene former i dobbel oppløsning (fn(d, s) med s=2) og legg dem oppå."""
    lay = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay), 2)
    lay = lay.resize((W, H), Image.LANCZOS)
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(lay)


def snow(img, n=70, seed=1, col=(255, 255, 255), rmax=5, alpha=200):
    r = random.Random(seed)
    def f(d, s):
        for _ in range(n):
            x, y, rad = r.randrange(W), r.randrange(H), r.uniform(1.5, rmax)
            d.ellipse(((x - rad) * s, (y - rad) * s, (x + rad) * s, (y + rad) * s), fill=col + (r.randrange(90, alpha),))
    deco(img, f)


def arrow(dr, x, y, col, w=44, t=5):
    dr.line((x, y, x + w, y), fill=col, width=t)
    dr.line((x + w - 14, y - 14, x + w, y, x + w - 14, y + 14), fill=col, width=t, joint="curve")


def check(dr, x, y, s, col, w=7):
    dr.line((x, y + s * .5, x + s * .35, y + s * .9, x + s, y), fill=col, width=w, joint="curve")


def star(d, cx, cy, r, fill, s=1, pts=5, inner=.45, rot=-90):
    p = []
    for i in range(pts * 2):
        a = math.radians(rot + i * 180 / pts)
        rr = r if i % 2 == 0 else r * inner
        p.append(((cx + rr * math.cos(a)) * s, (cy + rr * math.sin(a)) * s))
    d.polygon(p, fill=fill)


def pill(dr, x1, y1, x2, y2, fill=None, outline=None, w=3):
    dr.rounded_rectangle((x1, y1, x2, y2), radius=(y2 - y1) // 2, fill=fill, outline=outline, width=w)


def paper_noise(img, amt=14, seed=5):
    n = Image.effect_noise((W, H), amt).convert("L").point(lambda v: abs(v - 128) // 2)
    ov = Image.new("RGBA", (W, H), (70, 40, 10, 0))
    ov.putalpha(n)
    img.alpha_composite(ov)


def dayname(d):
    return pages.WD[d.weekday()]


def moname(d):
    return pages.MO[d.month - 1]


def _slides(groups=((8, 9), (10,), (11,), (12,), (13,)), cap=6):
    """Dagsbilder for uka: små dager slås sammen, store deles i to."""
    out = []
    for g in groups:
        ds = [datetime.date(2026, 12, x) for x in g]
        items = [o for o in EVS if o["date"] in {d.isoformat() for d in ds}]
        k = math.ceil(len(items) / cap); size = math.ceil(len(items) / k)
        parts = [items[i:i + size] for i in range(0, len(items), size)]
        for pi, it in enumerate(parts, 1):
            multi = len(ds) > 1
            d0 = ds[0]
            part = f" · {pi} av {len(parts)}" if len(parts) > 1 else ""
            out.append({
                "items": it, "multi": multi, "d": d0,
                "name": " og ".join(dayname(d)[:3] for d in ds).capitalize() if multi else dayname(d0).capitalize(),
                "long": " og ".join(dayname(d) for d in ds).capitalize() if multi else f"{dayname(d0).capitalize()} {d0.day}. desember",
                "num": f"{ds[0].day}–{ds[-1].day}" if multi else str(d0.day),
                "date": (f"{ds[0].day}.–{ds[-1].day}. desember" if multi else f"{d0.day}. desember") + part,
                "hand": (" og ".join(dayname(d)[:3] for d in ds).capitalize() + f" {ds[0].day}.–{ds[-1].day}. des" if multi else f"{dayname(d0).capitalize()} {d0.day}. des"),
                "short": dayname(d0)[:3].upper(),
            })
    return out


SLIDES = _slides()


def ven(e, sl):
    return (dayname(datetime.date.fromisoformat(e["date"])).capitalize() + " · " + e["venue"]) if sl["multi"] else e["venue"]
