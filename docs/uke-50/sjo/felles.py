"""Felles for helgepost-forslagene: data, fonter, tegnehjelpere og sideinndeling.
Bruker skriftene i canvas-fonts (Big Shoulders, Erica One, Bricolage, Instrument, Gloock) bare til forslag."""
import datetime, json, math, re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import pages  # noqa

FD = Path("/mnt/skills/examples/canvas-design/canvas-fonts")
W, H = 1080, 1350
_cache = {}


def F(name, size):
    k = (name, size)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(str(FD / name), size)
    return _cache[k]


BIG, ERICA, BRI, INS, GLOOCK, SERIF_I, BOLD_IT = ("BigShoulders-Bold.ttf", "EricaOne-Regular.ttf", "BricolageGrotesque-Bold.ttf",
                                                  "InstrumentSans-Bold.ttf", "Gloock-Regular.ttf", "InstrumentSerif-Italic.ttf", "InstrumentSans-BoldItalic.ttf")
REG = "InstrumentSans-Regular.ttf"


def load(today=None):
    d = json.loads((ROOT / "data" / "events.json").read_text())
    today = today or datetime.datetime.now(pages.TZ).date()
    s, e = pages.weekend_range(today)
    evs = pages.occurrences([x for x in d["events"] if x["date"] >= today.isoformat() and x["cat"] not in pages.SEPARATE], s, e)
    return evs, s, e


def no_emoji(t):
    return re.sub(r"[\U0001F000-\U0001FFFF☀-➿️‍]", "", t).strip()


def price(e):
    p = pages.price_text(e)
    return "" if p == "Pris hos arrangør" else p


def first_time(e):
    return (e.get("time") or "").split(" og ")[0]


def more_times(e):
    ts = (e.get("time") or "").split(" og ")
    return " + ".join(ts[1:])


def fit(dr, text, f, width):
    if dr.textlength(text, font=f) <= width:
        return text
    while text and dr.textlength(text + "…", font=f) > width:
        text = text[:-1]
    return text.rstrip(" ,–-") + "…"


def tw(dr, t, f):
    return dr.textlength(t, font=f)


def days_of(evs, s, e):
    n = (e - s).days + 1
    out = []
    for i in range(n):
        d = s + datetime.timedelta(days=i)
        out.append((d, [x for x in evs if x["date"] == d.isoformat()]))
    return out


def chunks(items, cap):
    """Del i like store biter, hver med høyst cap rader."""
    k = max(1, math.ceil(len(items) / cap))
    size = math.ceil(len(items) / k)
    return [items[i:i + size] for i in range(0, len(items), size)]


def pick_headliners(evs, n=3):
    """Dyrest/mest sceneaktige først, ellers de første: brukes på forsiden. Ikke serier, ikke utsolgt."""
    ok = [e for e in evs if not e.get("soldOut") and not e.get("uncertain") and len(e.get("moreShows") or []) < 6
          and e["cat"] not in ("klubb",) and not re.search(r"hver (helg|lørdag|fredag)", e["title"], re.I)]
    seen, out = set(), []
    for e in sorted(ok, key=lambda e: -(e.get("priceMin") or 0)):
        if e["title"] not in seen:
            seen.add(e["title"])
            out.append(e)
    return out[:n]


def counts(evs):
    c = {}
    for e in evs:
        c[e["date"]] = c.get(e["date"], 0) + 1
    return c


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def vgrad(size, top, bot):
    w, h = size
    g = Image.new("RGB", (1, h))
    t, b = hexrgb(top), hexrgb(bot)
    for y in range(h):
        k = y / max(1, h - 1)
        g.putpixel((0, y), tuple(int(t[i] + (b[i] - t[i]) * k) for i in range(3)))
    return g.resize(size)


def hgrad(size, left, right):
    w, h = size
    g = Image.new("RGB", (w, 1))
    a, b = hexrgb(left), hexrgb(right)
    for x in range(w):
        k = x / max(1, w - 1)
        g.putpixel((x, 0), tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)))
    return g.resize(size)


def grad_text(img, xy, text, font, c1, c2, glow=None, anchor="la", glow_r=24):
    """Tekst med fargeovergang (venstre→høyre) og eventuelt glød."""
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).text(xy, text, font=font, fill=255, anchor=anchor)
    bb = mask.getbbox()
    if not bb:
        return
    if glow:
        gl = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gl.paste(Image.new("RGBA", img.size, hexrgb(glow) + (255,)), mask=mask)
        gl = gl.filter(ImageFilter.GaussianBlur(glow_r))
        img.alpha_composite(gl) if img.mode == "RGBA" else img.paste(gl, mask=gl.split()[3])
    gr = hgrad((bb[2] - bb[0], bb[3] - bb[1]), c1, c2)
    layer = Image.new("RGB", img.size)
    layer.paste(gr, (bb[0], bb[1]))
    img.paste(layer, mask=mask)


def rotated(img, layer, center, angle):
    r = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(r, (int(center[0] - r.width / 2), int(center[1] - r.height / 2)))


def dayname(d):
    return pages.WD[d.weekday()]


def datestr(d):
    return f"{d.day}. {pages.MO[d.month - 1]}"


def fit_font(dr, text, name, width, start=700, step=6):
    """Største skriftstørrelse der teksten får plass i bredden."""
    s = start
    while s > 20 and dr.textlength(text, font=F(name, s)) > width:
        s -= step
    return F(name, s), s


# Sone per sted (grov, til tegnet kart og gruppering). Ukjent plassering = «Andre steder».
ZONE = {
    "Parken kulturhus": "Sentrum", "Arbeideren kulturhus": "Sentrum", "Thon Hotel Ålesund": "Sentrum", "Løvenvold Theater": "Sentrum",
    "Forum Ålesund": "Sentrum", "Racoon Coffee": "Sentrum", "Venterommet, Terminalen": "Sentrum", "Terminalen Byscene": "Sentrum",
    "Ålesund kirke": "Sentrum", "Dampsentralen": "Sentrum", "Ålesund bibliotek": "Sentrum", "Kreativklynge": "Sentrum",
    "Mottaket Kunstscene": "Sentrum", "Bryt Tapas": "Sentrum", "Sobra Scene": "Sentrum",
    "Liv & Røre Moa": "Moa og Spjelkavik", "Spjelkavik kirke": "Moa og Spjelkavik", "Spjelkavikhallen": "Moa og Spjelkavik",
    "Devoldfabrikken": "Langevåg", "KaaB Bryggeri": "Langevåg", "Langevåg kyrkje": "Langevåg",
    "Kulturhuset Varde": "Borgund", "Sunnmøre museum": "Borgund", "Borgund Dyreklubb": "Borgund",
    "Color Line Stadion": "Stadion",
}


def zone(e):
    return ZONE.get(e["venue"], "Andre steder")
