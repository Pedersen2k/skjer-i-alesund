"""E «Vinyl»: helgen som et 70-talls album. Fredag er side A, lørdag side B, søndag side C. Arrangementene er sporene (01–41)."""
from felles import *

PAPER, INK, ORG, TEAL, MUST, RED = "#f2e4c4", "#2a1d17", "#e8662a", "#1f6f78", "#e9b02e", "#b8321f"
SIDE = {4: ("A", ORG), 5: ("B", TEAL), 6: ("C", RED)}
M = 64
CAP = 8


def paper():
    import random
    img = Image.new("RGBA", (W, H), hexrgb(PAPER) + (255,))
    d = ImageDraw.Draw(img)
    r = random.Random(11)
    for _ in range(3500):
        d.point((r.randint(0, W), r.randint(0, H)), fill=(110, 80, 40, r.randint(10, 36)))
    return img


def sunburst(img, c, color, n=28, alpha=255, R=1600):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(0, n * 2, 2):
        a0, a1 = math.radians(i * 180 / n), math.radians((i + 1) * 180 / n)
        d.polygon([c, (c[0] + R * math.cos(a0), c[1] + R * math.sin(a0)), (c[0] + R * math.cos(a1), c[1] + R * math.sin(a1))], fill=hexrgb(color) + (alpha,))
    img.alpha_composite(lay)


def record(img, c, r, lcolor, text=""):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill="#17110d")
    for k in range(12, int(r * 0.62), 9):
        d.ellipse((c[0] - r + k, c[1] - r + k, c[0] + r - k, c[1] + r - k), outline=(255, 255, 255, 18), width=2)
    # blank refleks
    d.pieslice((c[0] - r + 14, c[1] - r + 14, c[0] + r - 14, c[1] + r - 14), 200, 235, fill=(255, 255, 255, 26))
    lr = int(r * 0.36)
    d.ellipse((c[0] - lr, c[1] - lr, c[0] + lr, c[1] + lr), fill=lcolor)
    d.ellipse((c[0] - 14, c[1] - 14, c[0] + 14, c[1] + 14), fill=PAPER)
    sh = lay.filter(ImageFilter.GaussianBlur(0))
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 110), (10, 14), lay.getchannel("A"))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(lay)
    if text:
        ImageDraw.Draw(img).text((c[0], c[1] - lr * 0.45), text, font=F(BIG, int(lr * 0.42)), fill=PAPER, anchor="mm")


def cover(evs, s, e):
    img = paper()
    sunburst(img, (W / 2, 800), "#e8c88a", 24, 120)
    dr = ImageDraw.Draw(img)
    dr.rectangle((30, 30, W - 30, H - 30), outline=INK, width=6)
    dr.text((W / 2, 92), "SKJER I ÅLESUND PRESENTERER", font=F(INS, 30), fill=INK, anchor="mm")
    f, sz = fit_font(dr, "HELGA", ERICA, W - 150, start=330)
    for off, col in ((8, INK), (0, ORG)):
        dr.text((W / 2 + off, 130 + off), "HELGA", font=f, fill=col, anchor="ma")
    dr.text((W / 2, 130 + int(sz * 1.3) + 14), f"LIVE  {s.day}.–{e.day}. DESEMBER", font=F(BIG, 84), fill=INK, anchor="ma")
    record(img, (W / 2, 960), 300, TEAL)
    dr = ImageDraw.Draw(img)
    dr.text((W / 2, 925), "41 SPOR", font=F(BIG, 82), fill=PAPER, anchor="mm") if len(evs) == 41 else dr.text((W / 2, 925), f"{len(evs)} SPOR", font=F(BIG, 82), fill=PAPER, anchor="mm")
    dr.text((W / 2, 1005), "SIDE A · B · C", font=F(INS, 28), fill=PAPER, anchor="mm")
    dr.text((W / 2, H - 78), "STEREO  ·  PLAY LOUD  ·  SVEIP FOR SPORLISTA", font=F(INS, 24), fill=INK, anchor="mm")
    return img


def day_slide(d, items, part, parts, start_no):
    side, col = SIDE[d.day]
    img = paper()
    sunburst(img, (W + 40, -60), col, 18, 38, 1900)
    dr = ImageDraw.Draw(img)
    dr.rectangle((30, 30, W - 30, H - 30), outline=INK, width=6)
    dr.text((M, 84), "SKJER I ÅLESUND  ·  HELGA LIVE", font=F(INS, 26), fill=INK, anchor="lm")
    record(img, (W - 150, 215), 200, col, side)
    dr = ImageDraw.Draw(img)
    dr.text((M, 120), "SIDE " + side, font=fit_font(dr, "SIDE " + side, ERICA, 560, start=190)[0], fill=col)
    sz = fit_font(dr, "SIDE " + side, ERICA, 560, start=190)[1]
    dr.text((M, 120 + int(sz * 1.3)), f"{dayname(d).upper()} {d.day}. {pages.MO[d.month - 1].upper()}" + (f"  ({part}/{parts})" if parts > 1 else ""), font=F(BIG, 64), fill=INK)
    y = 120 + int(sz * 1.3) + 90
    dr.line((M, y, W - M, y), fill=INK, width=5)
    rh = min((H - y - 110) / len(items), 150)
    k = min(rh / 108, 1.12)
    for i, e in enumerate(items):
        n = start_no + i
        dr.text((M, y + rh / 2), f"{n:02d}", font=F(BIG, int(70 * k)), fill=col, anchor="lm")
        x = M + 105
        ti = first_time(e)
        pr = price(e)
        pw = tw(dr, pr, F(BIG, int(54 * k))) + 10 if pr else 0
        if pr:
            dr.text((W - M, y + rh / 2), pr.upper(), font=F(BIG, int(54 * k)), fill=RED if pr == "Gratis" else INK, anchor="rm")
        room = W - M - x - pw - 24
        ft, fv = F(GLOOCK, int(40 * k)), F(INS, int(24 * k))
        dr.text((x, y + rh / 2 - 6 * k), fit(dr, no_emoji(e["title"]).replace("–", "-"), ft, room), font=ft, fill=INK, anchor="ls")
        sub = (ti + (" + " + more_times(e) if more_times(e) else "") if ti else "Hele dagen") + "  ·  " + e["venue"]
        dr.text((x, y + rh / 2 + 6 * k), fit(dr, sub, fv, room), font=fv, fill="#6b5846", anchor="lt")
        y += rh
        dr.line((M, y, W - M, y), fill=INK, width=2 if i < len(items) - 1 else 5)
    dr.text((W / 2, H - 70), "billetter og priser: kaskjerda.no", font=F(INS, 26), fill=INK, anchor="mm")
    return img


def outro(evs, s, e):
    img = paper()
    sunburst(img, (W / 2, 560), "#e8c88a", 24, 120)
    dr = ImageDraw.Draw(img)
    dr.rectangle((30, 30, W - 30, H - 30), outline=INK, width=6)
    record(img, (W / 2, 470), 330, ORG)
    dr = ImageDraw.Draw(img)
    dr.text((W / 2, 440), "SPILL AV", font=F(BIG, 90), fill=PAPER, anchor="mm")
    dr.text((W / 2, 520), "IGJEN I MORGEN", font=F(BIG, 54), fill=PAPER, anchor="mm")
    for i, (w, c) in enumerate(zip(["Lagre.", "Send.", "Gå ut."], [TEAL, MUST, RED])):
        dr.text((W / 2, 880 + i * 140), w, font=F(GLOOCK, 130), fill=c if c != MUST else "#c98f10", anchor="mm")
    dr.text((W / 2, H - 85), "kaskjerda.no", font=F(BRI, 56), fill=INK, anchor="mm")
    return img


def slides(evs, s, e):
    out = [("forside", cover(evs, s, e))]
    n = 1
    for d, items in days_of(evs, s, e):
        ch = chunks(items, CAP)
        for i, c in enumerate(ch, 1):
            out.append((f"{dayname(d)}-{i}", day_slide(d, c, i, len(ch), n)))
            n += len(c)
    out.append(("slutt", outro(evs, s, e)))
    return out
