"""WOW-bilde til mandag: «Uka i Ålesund» som nattscene (nordlys, måne, Ålesund-silhuett, lyslenker, snø, speiling i
havna) med glasspanel som viser uka. Alt innhold fra data/events.json. Kjør: python3 docs/uke-49/wow/wow.py [mandag]"""
import datetime, json, math, random, re, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "docs/uke-49"))
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import pages, ukepost as U
from ukepost import B, F, M, logo
from helgepost import fit
import julekonsert_guide as J

W, H, S = 1080, 1350, 2
mon = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.date(2026, 11, 30)
sun = mon + datetime.timedelta(days=6)
ev = json.load(open(ROOT / "data/events.json")); ev = ev.get("events", ev)
occ = [o for o in pages.occurrences(ev, mon, sun) if U.ok(o) and not re.search(r"DJ hver|hver lørdag|hver helg", o["title"], re.I)]
dd = lambda o: datetime.date.fromisoformat(o["date"])
R = random.Random(7)
SH = 840  # scenen går ned til hit (i 1x)


def sc(v): return int(v * S)
def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def blur(im, r): return im.filter(ImageFilter.GaussianBlur(r * S))
def screen(a, b): return ImageChops.screen(a, b)


def sky():
    h = sc(SH); w = sc(W)
    top, mid, bot = np.array(hexrgb("#050a22")), np.array(hexrgb("#2a1a6e")), np.array(hexrgb("#e0668a"))
    t = np.linspace(0, 1, h)[:, None]
    col = np.where(t < .42, top + (mid - top) * (t / .42), np.where(t < .76, mid + (bot - mid) * ((t - .42) / .34), bot))
    arr = np.repeat(col[:, None, :], w, axis=1).reshape(h, w, 3).astype("uint8")
    return Image.fromarray(arr, "RGB")


def stars(im):
    d = ImageDraw.Draw(im)
    for _ in range(260):
        x, y = R.random() * sc(W), R.random() * sc(SH * .6)
        r = R.uniform(.6, 2.2) * S / 2
        a = R.randint(110, 255)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255))


def aurora(im):
    w, h = im.size
    layer = Image.new("RGB", (w, h), (0, 0, 0))
    for k, (c, y0, amp, ph) in enumerate((("#35ff9c", .17, 100, 0), ("#2de0d0", .25, 80, 1.6), ("#b86bff", .11, 60, 3.1))):
        col = hexrgb(c)
        for strand in range(46):
            x0 = strand / 46 * w
            pts = []
            for i in range(0, 41):
                x = i / 40 * w
                y = y0 * h + sc(amp) * math.sin(x / w * 5.2 + ph) + sc(40) * math.sin(x / w * 11 + ph * 2)
                pts.append((x, y))
            d = ImageDraw.Draw(layer)
            # lodrette «gardiner»
            if strand % 1 == 0:
                for (x, y) in pts[::2]:
                    ln = sc(150 + 80 * math.sin(x / w * 9 + ph + strand))
                    for j in range(0, ln, 6):
                        f = (1 - j / ln) ** 1.6
                        d.line((x, y + j, x, y + j + 7), fill=tuple(min(255, int(v * f * 1.0)) for v in col), width=sc(5))
    core = blur(layer, 4); halo = blur(layer, 26)
    return screen(screen(im, core), halo)


def moon(im):
    w, h = im.size; cx, cy, r = sc(850), sc(210), sc(70)
    g = Image.new("RGB", (w, h), (0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((cx - r * 3, cy - r * 3, cx + r * 3, cy + r * 3), fill=(60, 70, 120))
    g = blur(g, 46)
    im = screen(im, g)
    im = screen(im, blur(g, 14))
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill="#fff6dc")
    for (dx, dy, rr) in ((-.3, -.2, .2), (.25, .25, .15), (-.1, .4, .12)):
        d.ellipse((cx + dx * r - rr * r, cy + dy * r - rr * r, cx + dx * r + rr * r, cy + dy * r + rr * r), fill="#efe3c0")
    return im


def mountain(im):
    d = ImageDraw.Draw(im)
    pts = [(0, SH - 120), (0, 560), (90, 520), (190, 470), (300, 430), (380, 400), (470, 420), (560, 470), (700, 540), (860, 590), (1080, 640), (1080, SH - 120)]
    d.polygon([(sc(x), sc(y)) for x, y in pts], fill="#3b2a86")
    # Aksla-toppen med lyspunkt
    d.ellipse((sc(376), sc(394), sc(388), sc(406)), fill="#ffd27a")
    return im


def city(im, base, seed, shade, wins, lo, hi, rim=None):
    d = ImageDraw.Draw(im); r = random.Random(seed)
    x = -30; out = []
    while x < W + 30:
        bw = 70 + r.random() * 110; top = base - (lo + r.random() * (hi - lo)); kind = r.random()
        if kind < .35:
            peak = top - 36 - r.random() * 40
            shp = [(x, base), (x, top), (x + bw / 2, peak), (x + bw, top), (x + bw, base)]
        elif kind < .6:
            s = 16 + r.random() * 8
            shp = [(x, base), (x, top), (x, top - s), (x + bw * .2, top - s), (x + bw * .2, top - 2 * s), (x + bw * .8, top - 2 * s), (x + bw * .8, top - s), (x + bw, top - s), (x + bw, base)]
        elif kind < .8:
            t = top - 80 - r.random() * 50
            shp = [(x, base), (x, top), (x + bw * .35, top), (x + bw * .35, t + 30), (x + bw * .5, t), (x + bw * .65, t + 30), (x + bw * .65, top), (x + bw, top), (x + bw, base)]
        else:
            pts = [(x + bw * k / 12, top - 55 * math.sin(math.pi * k / 12)) for k in range(13)]
            shp = [(x, base), (x, top)] + pts + [(x + bw, base)]
        d.polygon([(sc(a), sc(b)) for a, b in shp], fill=shade)
        if rim: d.line([(sc(a), sc(b)) for a, b in shp[1:-1]], fill=rim, width=sc(2), joint="curve")
        wy = top + 22
        while wins and wy < base - 26:
            wx = x + 14
            while wx < x + bw - 24:
                if r.random() < .32:
                    c = r.choice(["#ffd27a", "#ffcf6e", "#ffb860", "#fff0b8"])
                    d.rounded_rectangle((sc(wx), sc(wy), sc(wx + 12), sc(wy + 19)), radius=sc(3), fill=c)
                    out.append((wx + 6, wy + 10, c))
                wx += 32
            wy += 44
        x += bw + (6 if r.random() < .3 else 0)
    return out


def lights(im, y0, sag, seed, n=22):
    w, h = im.size
    g = Image.new("RGB", (w, h), (0, 0, 0)); gd = ImageDraw.Draw(g); d = ImageDraw.Draw(im)
    pal = ["#ff5d5d", "#ffd166", "#6cc98a", "#7ab8ff", "#ff9ac5"]
    pts = [(W * i / n, y0 + sag * math.sin(math.pi * ((W * i / n) % (W / 3)) / (W / 3))) for i in range(n + 1)]
    d.line([(sc(x), sc(y)) for x, y in pts], fill="#05060f", width=sc(2))
    for i in range(0, n * 3 + 1):
        x = W * i / (n * 3); k = (x % (W / 3)) / (W / 3); y = y0 + sag * math.sin(math.pi * k)
        c = pal[i % 5]; r = sc(5.5)
        gd.ellipse((sc(x) - sc(16), sc(y) - sc(16), sc(x) + sc(16), sc(y) + sc(16)), fill=tuple(int(v * .55) for v in hexrgb(c)))
        d.ellipse((sc(x) - r, sc(y) - r + sc(5), sc(x) + r, sc(y) + r + sc(7)), fill=c)
    return screen(im, blur(g, 6))


def snow(im):
    w, h = im.size
    for size, n, bl, al in ((2.2, 160, 0, 255), (4, 55, 1.5, 200), (9, 14, 5, 130)):
        l = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
        for _ in range(n):
            x, y = R.random() * w, R.random() * h; r = sc(size) * R.uniform(.6, 1.3) / 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, al))
        if bl: l = l.filter(ImageFilter.GaussianBlur(bl * S))
        im = Image.alpha_composite(im.convert("RGBA"), l).convert("RGB")
    return im


def scene():
    im = sky(); stars(im)
    im = aurora(im); im = moon(im); mountain(im)
    far = Image.new("RGBA", im.size, (0, 0, 0, 0)); city(far, SH - 92, 5, "#4a3592", False, 50, 130, "#a98bff")
    far = far.filter(ImageFilter.GaussianBlur(S * .6))
    im = Image.alpha_composite(im.convert("RGBA"), far).convert("RGB")
    wl = city(im, SH - 40, 11, "#0e0b30", True, 70, 200, "#ff9a7a")
    gl = Image.new("RGB", im.size, (0, 0, 0)); gd = ImageDraw.Draw(gl)
    for x, y, c in wl: gd.ellipse((sc(x - 12), sc(y - 12), sc(x + 12), sc(y + 12)), fill=tuple(int(v * .55) for v in hexrgb(c)))
    im = screen(im, blur(gl, 6))
    d = ImageDraw.Draw(im); d.rectangle((0, sc(SH - 40), sc(W), sc(SH)), fill="#05061a")
    im = lights(im, 560, 44, 1); im = lights(im, 640, 36, 2, 16)
    return im, wl


def water(sc_img, wl):
    h = sc(H - SH + 40); w = sc_img.width
    strip = sc_img.crop((0, sc(SH - 330), w, sc(SH - 40))).transpose(Image.FLIP_TOP_BOTTOM)
    strip = strip.resize((w, h))
    arr = np.array(strip).astype("float32")
    for y in range(h):  # krusninger: sidelengs forskyvning
        sh = int(math.sin(y / 9) * (2 + y / h * 14) * S / 2)
        arr[y] = np.roll(arr[y], sh, axis=0)
    wimg = Image.fromarray(arr.astype("uint8"))
    wimg = wimg.filter(ImageFilter.GaussianBlur(S * 3.2))
    fade = np.linspace(.55, 0, h)[:, None, None]
    base = np.array(Image.new("RGB", (w, h), "#04061a")).astype("float32")
    out = base + (np.array(wimg).astype("float32") - base) * fade
    return Image.fromarray(np.clip(out, 0, 255).astype("uint8"))


def glow_text(im, xy, text, f, fill, gcol, anchor="la", gr=18):
    w, h = im.size
    g = Image.new("RGB", (w, h), (0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.text(xy, text, font=f, fill=gcol, anchor=anchor)
    im = screen(im, blur(g, gr)); d = ImageDraw.Draw(im)
    d.text(xy, text, font=f, fill=fill, anchor=anchor)
    return im


def panel(im, rows, total):
    x0, y0, x1, y1 = sc(48), sc(858), sc(W - 48), sc(H - 112)
    reg = im.crop((x0, y0, x1, y1)); reg = blur(reg, 22)
    tint = Image.new("RGB", reg.size, "#150b3a"); reg = Image.blend(reg, tint, .66)
    mask = Image.new("L", reg.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, reg.width - 1, reg.height - 1), radius=sc(38), fill=255)
    im.paste(reg, (x0, y0), mask)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), radius=sc(38), outline="#8f7ad6", width=sc(2))
    return im


def main():
    scn, wl = scene()
    wat = water(scn, wl)
    full = Image.new("RGB", (sc(W), sc(H)), "#04061a")
    full.paste(scn, (0, 0)); full.paste(wat, (0, sc(SH - 40)))
    full = snow(full)
    # tekst
    full = glow_text(full, (sc(60), sc(78)), f"{mon.day}. NOV – {sun.day}. DES · UKE {mon.isocalendar()[1]}".upper() if mon.month == 11 else f"UKE {mon.isocalendar()[1]}", M(sc(36), 700), "#ffe08a", "#ff9a3c", gr=8)
    full = glow_text(full, (sc(52), sc(100)), "Uka i", B(sc(156), 800), "#ffffff", "#7ad8ff", gr=22)
    full = glow_text(full, (sc(52), sc(262)), "Ålesund", B(sc(156), 800), "#ffffff", "#ff7ad9", gr=22)
    uniq = {o["title"] for o in occ}
    full = glow_text(full, (sc(60), sc(452)), f"{len(uniq)} arrangementer · fra gratis til juleshow", F(sc(38), 700), "#ffe9c2", "#ff8a3c", gr=8)
    full = panel(full, None, None)
    d = ImageDraw.Draw(full)
    used, y = set(), 884
    cols = ["#5ab7bf", "#f7c873", "#ec78ab", "#f08a4b", "#7fd49a", "#a995ff", "#ff8a6b"]
    for i in range(7):
        day = mon + datetime.timedelta(days=i)
        todays = {}
        for o in occ:
            if dd(o) == day: todays.setdefault(o["title"], o)
        pick = sorted(todays.values(), key=lambda o: (o["title"] in used, (o.get("time") or "99") < "16:00", U.CAT_RANK.get(o["cat"], 3), o.get("priceMin") is None, o.get("time") or "99"))
        o = pick[0]; used.add(o["title"])
        ry = y + i * 49
        d.rounded_rectangle((sc(72), sc(ry), sc(150), sc(ry + 40)), radius=sc(20), fill=cols[i])
        d.text((sc(111), sc(ry + 20)), pages.WD_SHORT[i], font=B(sc(28), 800), fill="#150b3a", anchor="mm")
        t = (o.get("time") or "")[:5]
        d.text((sc(168), sc(ry + 20)), t, font=M(sc(26), 700), fill="#ffd27a", anchor="lm")
        name = fit(d, pages.short_name(o["title"], 30), B(sc(31), 700), sc(520))
        d.text((sc(262), sc(ry + 20)), name, font=B(sc(31), 700), fill="#ffffff", anchor="lm")
        p = J.pr(o).replace("pris hos arrangør", "")
        if p: d.text((sc(W - 76), sc(ry + 20)), p, font=F(sc(27), 800), fill="#c9bdf0", anchor="rm")
    # logo + adresse
    lg, mask = logo(sc(56)); full.paste(lg, (sc(60), sc(H - 94)), mask); d = ImageDraw.Draw(full)
    d.text((sc(130), sc(H - 66)), "kaskjerda.no", font=B(sc(42), 800), fill="#ffffff", anchor="lm")
    d.text((sc(W - 60), sc(H - 66)), "alle med pris og billett", font=F(sc(30), 700), fill="#ffd27a", anchor="rm")
    out = full.resize((W, H), Image.LANCZOS)
    out.save(HERE / "wow-uka-i-alesund.png", optimize=True)
    print("ok", len(uniq))


if __name__ == "__main__":
    main()
