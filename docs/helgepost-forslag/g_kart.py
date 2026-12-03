"""G «Kart»: et tegnet kart over Ålesund (ikke målestokk). Hver dag har et kart med nåler per område, og under står alt gruppert etter område."""
from felles import *

SEA1, SEA2, LAND, LAND2, ROAD, INK, PAPER = "#8fd3e8", "#6fbfd8", "#f6edd2", "#d9e8b8", "#ffffff", "#17323a", "#fff8e6"
ZC = {"Sentrum": "#e8402a", "Moa og Spjelkavik": "#2f8a4c", "Langevåg": "#6a4fa3", "Borgund": "#e8a317", "Stadion": "#2b5fa8", "Andre steder": "#7a6a58"}
# Plassering på tegnekartet (x, y) i 1080 × 700, ikke målestokk
POS = {"Sentrum": (470, 330), "Moa og Spjelkavik": (900, 250), "Langevåg": (190, 120), "Borgund": (300, 540), "Stadion": (790, 500)}
M = 56
MAPH = 640


def land_blob(d, pts, fill, outline=INK):
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=outline, width=5, joint="curve")


def smooth(pts, n=8):
    """Glatt lukket kurve gjennom punktene (Catmull-Rom)."""
    out = []
    L = len(pts)
    for i in range(L):
        p0, p1, p2, p3 = pts[(i - 1) % L], pts[i], pts[(i + 1) % L], pts[(i + 2) % L]
        for t in [j / n for j in range(n)]:
            out.append(tuple(0.5 * ((2 * p1[a]) + (-p0[a] + p2[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t + (-p0[a] + 3 * p1[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    return out


def draw_map(img, y0, zone_counts, title=None):
    """Tegner kartet i et felt (0..W, y0..y0+MAPH) og gir posisjonene til nålene."""
    lay = Image.new("RGBA", (W, MAPH), hexrgb(SEA1) + (255,))
    d = ImageDraw.Draw(lay)
    for i in range(0, MAPH, 40):  # bølgelinjer
        for x in range(-20, W, 120):
            d.arc((x, i, x + 60, i + 20), 200, 340, fill=hexrgb(SEA2), width=4)
    # fastlandet i øst/sør
    east = smooth([(640, -40), (1120, -40), (1120, 740), (560, 740), (640, 600), (700, 470), (610, 380), (690, 270), (590, 160)], 8)
    d.polygon(east, fill=LAND)
    d.line(east + [east[0]], fill=INK, width=5)
    park = smooth([(780, 300), (1000, 320), (1040, 450), (880, 470), (790, 400)], 8)
    d.polygon(park, fill=LAND2)
    # byøyene i midten (Nørvøya/Aspøya)
    isl = smooth([(300, 300), (420, 255), (560, 285), (600, 350), (520, 400), (380, 400), (310, 360)], 8)
    d.polygon(isl, fill=LAND)
    d.line(isl + [isl[0]], fill=INK, width=5)
    for k in range(5):  # kvartaler
        d.rounded_rectangle((350 + k * 44, 310 + (k % 2) * 28, 380 + k * 44, 334 + (k % 2) * 28), radius=4, fill="#e4d4b0", outline=INK, width=2)
    # Sula i nordvest (Langevåg)
    sula = smooth([(-40, -40), (400, -40), (360, 90), (260, 200), (120, 220), (-40, 180)], 8)
    d.polygon(sula, fill=LAND)
    d.line(sula + [sula[0]], fill=INK, width=5)
    # Borgund/Vigra i sørvest
    bor = smooth([(120, 740), (180, 560), (330, 500), (470, 540), (500, 740)], 8)
    d.polygon(bor, fill=LAND)
    d.line(bor + [bor[0]], fill=INK, width=5)
    # bro-/tunnelstreker
    for a, b in [((520, 350), (640, 330)), ((470, 395), (400, 520)), ((350, 290), (260, 210))]:
        d.line([a, b], fill=INK, width=12)
        d.line([a, b], fill=ROAD, width=6)
    d.text((W - 70, 40), "N", font=F(BIG, 54), fill=INK, anchor="mm")
    d.polygon([(W - 70, 66), (W - 86, 104), (W - 70, 96), (W - 54, 104)], fill=INK)
    d.text((W - 24, MAPH - 22), "tegnet skisse, ikke målestokk", font=F(INS, 22), fill=INK, anchor="rm")
    names = {"Sentrum": (470, 440), "Moa og Spjelkavik": (860, 160), "Langevåg": (190, 40), "Borgund": (300, 612), "Stadion": (790, 590)}
    for z, (x, y) in POS.items():
        n = zone_counts.get(z, 0)
        c = hexrgb(ZC[z])
        if not n:
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill="#ffffff", outline=INK, width=4)
        else:
            r = 40 + min(n, 14) * 2.6
            sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).ellipse((x - r + 6, y - r + 10, x + r + 6, y + r + 10), fill=(0, 0, 0, 70))
            lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
            d = ImageDraw.Draw(lay)
            d.ellipse((x - r, y - r, x + r, y + r), fill=c, outline=INK, width=6)
            d.text((x, y + 2), str(n), font=F(ERICA, int(r * 1.0)), fill="#ffffff", anchor="mm")
        lx, ly = names[z]
        d.text((lx, ly), z.upper(), font=F(BIG, 44), fill=INK, anchor="mm", stroke_width=7, stroke_fill=hexrgb(PAPER))
    img.alpha_composite(lay, (0, y0))


def cover(evs, s, e):
    img = Image.new("RGBA", (W, H), hexrgb(PAPER) + (255,))
    d = ImageDraw.Draw(img)
    zc = {}
    for x in evs:
        zc[zone(x)] = zc.get(zone(x), 0) + 1
    f, sz = fit_font(d, "HELGAKARTET", ERICA, W - 2 * M, start=200)
    d.text((M, 70), "SKJER I ÅLESUND", font=F(INS, 28), fill=INK)
    d.text((M, 110), "HELGAKARTET", font=f, fill=INK)
    d.text((M, 110 + int(sz * 1.2)), f"{s.day}.–{e.day}. desember  ·  {len(evs)} arrangementer", font=F(BRI, 46), fill="#e8402a")
    draw_map(img, 420, zc)
    d = ImageDraw.Draw(img)
    y = 420 + MAPH + 34
    i = 0
    for z, c in ZC.items():
        if z in zc:
            x, yy = M + (i % 2) * 500, y + (i // 2) * 48
            d.ellipse((x, yy + 4, x + 30, yy + 34), fill=c, outline=INK, width=3)
            d.text((x + 44, yy + 19), f"{z}: {zc[z]}", font=F(INS, 30), fill=INK, anchor="lm")
            i += 1
    d.text((W - M, H - 50), "sveip for dag for dag  →", font=F(INS, 28), fill=INK, anchor="rm")
    return img


def rows_for(items):
    """Radene gruppert etter område (i fast rekkefølge), med overskrift foran hver gruppe."""
    out = []
    for z in ZC:
        g = [x for x in items if zone(x) == z]
        if g:
            out.append(("h", z))
            out += [("e", x) for x in g]
    return out


def split(rows, cap):
    """Del opp radene i sider; en overskrift blir aldri alene nederst."""
    pages_, cur = [], []
    for r in rows:
        if len(cur) >= cap or (len(cur) == cap - 1 and r[0] == "h"):
            pages_.append(cur)
            cur = []
        cur.append(r)
    if cur:
        pages_.append(cur)
    k = len(pages_)
    return pages_


def map_slide(d_, items):
    img = Image.new("RGBA", (W, H), hexrgb(PAPER) + (255,))
    d = ImageDraw.Draw(img)
    zc = {}
    for x in items:
        zc[zone(x)] = zc.get(zone(x), 0) + 1
    d.text((M, 62), "SKJER I ÅLESUND", font=F(INS, 26), fill=INK, anchor="lm")
    d.text((W - M, 62), "kaskjerda.no", font=F(INS, 26), fill="#e8402a", anchor="rm")
    name = dayname(d_).upper()
    f, sz = fit_font(d, name, ERICA, W - 2 * M, start=170)
    d.text((M, 100), name, font=f, fill=INK)
    d.text((M, 100 + int(sz * 1.2)), f"{d_.day}. {pages.MO[d_.month - 1]}  ·  {len(items)} arrangementer", font=F(BRI, 46), fill="#e8402a")
    draw_map(img, 100 + int(sz * 1.2) + 80, zc)
    d = ImageDraw.Draw(img)
    y0 = 100 + int(sz * 1.2) + 80 + MAPH + 26
    i = 0
    for z, c in ZC.items():
        if z in zc:
            x = M + (i % 2) * 500
            y = y0 + (i // 2) * 66
            d.rounded_rectangle((x, y, x + 70, y + 54), radius=14, fill=c, outline=INK, width=3)
            d.text((x + 35, y + 29), str(zc[z]), font=F(ERICA, 34), fill="#ffffff", anchor="mm")
            d.text((x + 86, y + 28), z, font=F(BRI, 30), fill=INK, anchor="lm")
            i += 1
    d.text((W - M, H - 40), "sveip for listen  →", font=F(INS, 28), fill=INK, anchor="rm")
    return img


def list_slide(d_, rows, part, parts):
    img = Image.new("RGBA", (W, H), hexrgb(PAPER) + (255,))
    d = ImageDraw.Draw(img)
    d.text((M, 62), "SKJER I ÅLESUND", font=F(INS, 26), fill=INK, anchor="lm")
    d.text((W - M, 62), "kaskjerda.no", font=F(INS, 26), fill="#e8402a", anchor="rm")
    d.text((M, 100), f"{dayname(d_).upper()} {d_.day}.{d_.month}.", font=F(ERICA, 96), fill=INK)
    d.text((W - M, 150), f"{part}/{parts}", font=F(BIG, 64), fill="#e8402a", anchor="rm")
    y = 250
    nh = sum(1 for r in rows if r[0] == "h")
    ne = len(rows) - nh
    rh = min((H - y - 90 - nh * 74) / max(1, ne), 126)
    k = min(rh / 100, 1.1)
    for kind, v in rows:
        if kind == "h":
            c = ZC[v]
            d.rounded_rectangle((M, y + 8, W - M, y + 62), radius=18, fill=c, outline=INK, width=4)
            d.ellipse((M + 18, y + 22, M + 48, y + 52), fill="#ffffff", outline=INK, width=3)
            d.text((M + 66, y + 36), v.upper(), font=F(BIG, 44), fill="#ffffff", anchor="lm")
            y += 74
            continue
        e = v
        ti = first_time(e) or "DAG"
        d.text((M + 6, y + rh / 2 - 4), ti, font=F(BIG, int(66 * k)), fill=INK, anchor="lm")
        x = M + 190
        pr = price(e)
        pw = 0
        if pr:
            pf = F(BIG, int(48 * k))
            pw = tw(d, pr.upper(), pf) + 8
            d.text((W - M, y + rh / 2), pr.upper(), font=pf, fill="#e8402a" if pr == "Gratis" else INK, anchor="rm")
        room = W - M - x - pw - 20
        ft, fv = F(BRI, int(36 * k)), F(INS, int(24 * k))
        d.text((x, y + rh / 2 - 4 * k), fit(d, no_emoji(e["title"]), ft, room), font=ft, fill=INK, anchor="ls")
        sub = e["venue"] + ("  ·  + " + more_times(e) if more_times(e) else "")
        d.text((x, y + rh / 2 + 6 * k), fit(d, sub, fv, room), font=fv, fill="#5a6d72", anchor="lt")
        y += rh
        d.line((M, y - 6, W - M, y - 6), fill="#e1d6b8", width=2)
    d.text((W / 2, H - 46), "alle priser og billetter: kaskjerda.no", font=F(INS, 26), fill=INK, anchor="mm")
    return img


def outro(evs, s, e):
    img = Image.new("RGBA", (W, H), hexrgb(SEA1) + (255,))
    d = ImageDraw.Draw(img)
    for i in range(0, H, 50):
        for x in range(-20, W, 140):
            d.arc((x + (i % 100) / 2, i, x + 70, i + 22), 200, 340, fill=hexrgb(SEA2), width=4)
    d.rounded_rectangle((60, 120, W - 60, 1060), radius=40, fill=PAPER, outline=INK, width=8)
    for i, (w, c) in enumerate(zip(["LAGRE.", "SEND.", "GÅ UT."], ["#2f8a4c", "#e8a317", "#e8402a"])):
        f = fit_font(d, w, ERICA, W - 240, start=190)[0]
        d.text((W / 2, 300 + i * 270), w, font=f, fill=c, anchor="mm", stroke_width=6, stroke_fill=hexrgb(INK))
    d.text((W / 2, H - 150), "kaskjerda.no", font=F(ERICA, 110), fill=INK, anchor="mm", stroke_width=0)
    d.text((W / 2, H - 70), "ta helgekartet med deg ut", font=F(INS, 32), fill=INK, anchor="mm")
    return img


def slides(evs, s, e):
    out = [("forside", cover(evs, s, e))]
    for d_, items in days_of(evs, s, e):
        out.append((f"{dayname(d_)}-kart", map_slide(d_, items)))
        pg = split(rows_for(items), 9)
        for i, rows in enumerate(pg, 1):
            out.append((f"{dayname(d_)}-liste{i}", list_slide(d_, rows, i, len(pg))))
    out.append(("slutt", outro(evs, s, e)))
    return out
