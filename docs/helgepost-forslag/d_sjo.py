"""D «Sjø»: sidens egne farger (dyp havgrønn, korall, krem), gigantiske dato-tall og en tidslinje gjennom dagen."""
from felles import *

TOP, BOT = "#0b3a42", "#06171c"
CREAM, CORAL, SAGE, GOLD = "#fbf1de", "#ff6a4d", "#8fc3c0", "#ffc857"
DAYC = {4: CORAL, 5: GOLD, 6: "#7fe0c8"}
M = 64
CAP = 7


def bg(c):
    img = vgrad((W, H), TOP, BOT).convert("RGBA")
    # bølger nederst
    import math as m
    for k, (amp, yb, a) in enumerate([(26, H - 150, 40), (34, H - 100, 70), (22, H - 55, 110)]):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        pts = [(x, yb + amp * m.sin(x / 95 + k * 1.7)) for x in range(0, W + 8, 8)] + [(W, H), (0, H)]
        d.polygon(pts, fill=hexrgb(c) + (a,))
        img.alpha_composite(lay)
    return img


def cover(evs, s, e):
    img = bg(CORAL)
    dr = ImageDraw.Draw(img)
    dr.text((M, 64), "SKJER I ÅLESUND", font=F(INS, 28), fill=SAGE, anchor="lm")
    # sol/måne
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((W - 300, 680, W - 40, 940), fill=hexrgb(CORAL) + (255,))
    glow = lay.filter(ImageFilter.GaussianBlur(60))
    img.alpha_composite(glow)
    img.alpha_composite(lay)
    dr = ImageDraw.Draw(img)
    f, sz = fit_font(dr, "HELGA", BIG, W - 2 * M, start=640)
    dr.text((M - 8, 120), "HELGA", font=f, fill=CREAM)
    dr.text((M, 120 + int(sz * 0.98) + 20), f"{s.day}.–{e.day}. desember", font=F(SERIF_I, 110), fill=GOLD)
    n = len(evs)
    dr.text((M, 120 + int(sz * 0.98) + 150), f"{n} arrangementer i Ålesund", font=F(BRI, 54), fill=CREAM)
    c = counts(evs)
    y = H - 400
    for i in range(3):
        d = s + datetime.timedelta(days=i)
        x0 = M + i * 320
        col = DAYC[d.day]
        dr.text((x0, y), str(c.get(d.isoformat(), 0)), font=F(BIG, 190), fill=col)
        dr.text((x0 + 4, y + 190), dayname(d).upper(), font=F(INS, 30), fill=CREAM)
    dr.text((W - M, H - 52), "sveip  →", font=F(INS, 32), fill=CREAM, anchor="rm")
    return img


def day_slide(d, items, part, parts):
    col = DAYC[d.day]
    img = bg(col)
    # gigantisk dato-tall som vannmerke
    ghost = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ghost).text((W - 10, 20), str(d.day), font=F(BIG, 900), fill=hexrgb(col) + (46,), anchor="ra")
    img.alpha_composite(ghost)
    dr = ImageDraw.Draw(img)
    dr.text((M, 64), "SKJER I ÅLESUND", font=F(INS, 28), fill=SAGE, anchor="lm")
    dr.text((W - M, 64), "kaskjerda.no", font=F(INS, 28), fill=col, anchor="rm")
    dr.text((M - 4, 100), dayname(d).capitalize(), font=fit_font(dr, dayname(d).capitalize(), SERIF_I, 700, start=240)[0], fill=CREAM)
    sz = fit_font(dr, dayname(d).capitalize(), SERIF_I, 700, start=240)[1]
    dr.text((M, 100 + sz + 20), f"{d.day}. {pages.MO[d.month - 1]}" + (f"  ·  {part} av {parts}" if parts > 1 else ""), font=F(BRI, 46), fill=col)
    y0 = 100 + sz + 110
    rh = min((H - y0 - 150) / len(items), 150)
    k = min(rh / 120, 1.1)
    lx = M + 8
    dr.line((lx, y0 + 18, lx, y0 + rh * len(items) - 18), fill=hexrgb(col) + (120,), width=4)
    y = y0
    for e in items:
        dr.ellipse((lx - 14, y + rh / 2 - 22, lx + 14, y + rh / 2 + 6), fill=col)
        ti = first_time(e)
        x = M + 54
        bf = F(BIG, int(96 * k))
        mid = y + (rh - 14) / 2
        if ti:
            dr.text((x, mid - (8 if more_times(e) else 0)), ti, font=bf, fill=col, anchor="lm")
            if more_times(e):
                dr.text((x + 2, mid + 44 * k), "+ " + more_times(e), font=F(INS, 24), fill=SAGE, anchor="lm")
        else:
            dr.text((x, mid), "Hele\ndagen", font=F(BIG, int(54 * k)), fill=col, anchor="lm", align="left")
        tx = M + 54 + 235
        pr = price(e)
        pw = 0
        if pr:
            pf = F(BRI, int(32 * k))
            pw = tw(dr, pr, pf) + 36
            pb = (W - M - pw, mid - 28 * k, W - M, mid + 28 * k)
            if pr == "Gratis":
                dr.rounded_rectangle(pb, radius=30, fill=col)
                dr.text(((pb[0] + pb[2]) / 2, mid + 1), pr, font=pf, fill=TOP, anchor="mm")
            else:
                dr.rounded_rectangle(pb, radius=30, outline=CREAM, width=3)
                dr.text(((pb[0] + pb[2]) / 2, mid + 1), pr, font=pf, fill=CREAM, anchor="mm")
        room = W - M - tx - pw - 18
        ft, fv = F(BRI, int(38 * k)), F(INS, int(26 * k))
        title = no_emoji(e["title"])
        for sh in (38, 35, 32, 30):  # krymp skriften litt før tittelen kortes ned
            ft = F(BRI, int(sh * k))
            if tw(dr, title, ft) <= room:
                break
        dr.text((tx, mid - 6 * k), fit(dr, title, ft, room), font=ft, fill=CREAM, anchor="ls")
        dr.text((tx, mid + 8 * k), fit(dr, e["venue"], fv, room), font=fv, fill=SAGE, anchor="lt")
        y += rh
    dr.text((M, H - 60), "alle priser og billetter: kaskjerda.no", font=F(INS, 28), fill=CREAM, anchor="lm")
    return img


def outro(evs, s, e):
    img = bg(CORAL)
    dr = ImageDraw.Draw(img)
    dr.text((M, 64), "SKJER I ÅLESUND", font=F(INS, 28), fill=SAGE, anchor="lm")
    ys = 140
    for w, col in zip(["Lagre.", "Send.", "Gå ut."], [CREAM, GOLD, CORAL]):
        f, sz = fit_font(dr, w, SERIF_I, W - 2 * M, start=330)
        dr.text((M, ys), w, font=f, fill=col)
        ys += 300
    dr.text((M, H - 250), "kaskjerda.no", font=F(BRI, 96), fill=CREAM)
    dr.text((M, H - 160), "Alle arrangementer, priser og billetter", font=F(INS, 32), fill=SAGE)
    return img


def slides(evs, s, e):
    out = [("forside", cover(evs, s, e))]
    for d, items in days_of(evs, s, e):
        ch = chunks(items, CAP)
        for i, c in enumerate(ch, 1):
            out.append((f"{dayname(d)}-{i}", day_slide(d, c, i, len(ch))))
    out.append(("slutt", outro(evs, s, e)))
    return out
