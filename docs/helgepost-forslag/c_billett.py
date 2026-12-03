"""C «Billett»: hvert arrangement er en billett med utrevet kant. Kremfarget papir, stor serif og røde stempler."""
from felles import *

PAPER, INK = "#f3e6c8", "#201a14"
DAYC = {4: "#e2402a", 5: "#e8a317", 6: "#1f6f78"}
CATC = {"konsert": "#1f6f78", "standup": "#d9731a", "show": "#6a4fa3", "barn": "#2f8a4c", "klubb": "#c2307a", "happening": "#b58a10", "quiz": "#7a4fb0", "sport": "#2b5fa8", "julebord": "#b3262d"}
M = 50
CAP = 7


def paper():
    img = Image.new("RGBA", (W, H), hexrgb(PAPER) + (255,))
    import random
    rnd = random.Random(3)
    dr = ImageDraw.Draw(img)
    for _ in range(2600):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        dr.point((x, y), fill=(120, 90, 40, rnd.randint(8, 30)))
    return img


def ticket(w, h, stub_w, color, notch=22):
    """Billett med utstansede hull og stiplet linje mellom stubben og resten."""
    t = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=18, fill="#fffaf0")
    d.rounded_rectangle((0, 0, stub_w, h - 1), radius=18, fill=color)
    d.rectangle((stub_w - 20, 0, stub_w, h - 1), fill=color)
    d.rectangle((stub_w, 0, stub_w + 18, h - 1), fill="#fffaf0")
    for yy in range(14, h - 14, 16):
        d.line((stub_w, yy, stub_w, yy + 8), fill=(120, 100, 70, 255), width=3)
    m = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(m)
    md.ellipse((stub_w - notch, -notch, stub_w + notch, notch), fill=0)
    md.ellipse((stub_w - notch, h - notch, stub_w + notch, h + notch), fill=0)
    t.putalpha(ImageChops.multiply(t.getchannel("A"), m))
    return t


def shadow(img, layer, xy):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sl = Image.new("RGBA", layer.size, (0, 0, 0, 90))
    sh.paste(sl, (xy[0] + 5, xy[1] + 8), layer.getchannel("A"))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    img.alpha_composite(layer, xy)


def stamp(img, center, text, color, angle=-8, size=46):
    lay = Image.new("RGBA", (460, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = F(BIG, size)
    d.rounded_rectangle((8, 8, 452, 192), radius=16, outline=hexrgb(color) + (230,), width=8)
    d.text((230, 100), text, font=f, fill=hexrgb(color) + (230,), anchor="mm")
    rotated(img, lay, center, angle)


def cover(evs, s, e):
    img = paper()
    dr = ImageDraw.Draw(img)
    dr.text((W / 2, 70), "SKJER I ÅLESUND  ·  ADMIT ALL", font=F(INS, 28), fill=INK, anchor="mm")
    f, sz = fit_font(dr, "Helga", GLOOCK, W - 100, start=520)
    dr.text((W / 2, 110), "Helga", font=f, fill=INK, anchor="ma")
    dr.text((W / 2, 110 + sz + 30), f"{s.day}.–{e.day}. desember", font=F(BRI, 70), fill="#e2402a", anchor="ma")
    c = counts(evs)
    y = 110 + sz + 250
    for i in range(3):
        d = s + datetime.timedelta(days=i)
        col = DAYC[d.day]
        t = ticket(900, 150, 250, col)
        td = ImageDraw.Draw(t)
        td.text((125, 75), dayname(d)[:3].upper(), font=F(BIG, 96), fill="#fffaf0", anchor="mm")
        td.text((300, 75), f"{c.get(d.isoformat(), 0)} arrangementer", font=F(BRI, 54), fill=INK, anchor="lm")
        td.text((868, 75), f"{d.day}.12", font=F(BIG, 60), fill=col, anchor="rm")
        rotated(img, Image.new("RGBA", (1, 1)), (0, 0), 0)
        lay = Image.new("RGBA", (W, 190), (0, 0, 0, 0))
        shadow(lay, t, (90, 20))
        rotated(img, lay, (W / 2, y + 90 + i * 0), [-2.5, 1.8, -1.4][i])
        y += 168
    stamp(img, (W - 180, 170), f"{len(evs)} ting", "#e2402a", 9, 70)
    dr = ImageDraw.Draw(img)
    dr.text((W / 2, H - 60), "sveip for alle billettene  →", font=F(INS, 30), fill=INK, anchor="mm")
    return img


def day_slide(d, items, part, parts):
    col = DAYC[d.day]
    img = paper()
    dr = ImageDraw.Draw(img)
    dr.text((M + 6, 52), "SKJER I ÅLESUND", font=F(INS, 26), fill=INK, anchor="lm")
    dr.text((W - M - 6, 52), "kaskjerda.no", font=F(INS, 26), fill=col, anchor="rm")
    name = dayname(d).capitalize()
    f, sz = fit_font(dr, name, GLOOCK, 640, start=260)
    dr.text((M, 80), name, font=f, fill=INK)
    stamp(img, (W - 190, 200), f"{d.day}. {pages.MO[d.month - 1][:3].upper()}" + (f"  {part}/{parts}" if parts > 1 else ""), col, -7, 56)
    y = 80 + int(sz * 1.35)
    rh = min((H - y - 90) / len(items), 160)
    th = int(rh - 18)
    k = min(th / 120, 1.12)
    tx = 0
    for i, e in enumerate(items):
        cc = CATC.get(e["cat"], "#1f6f78")
        t = ticket(W - 2 * M, th, int(210 * k), cc)
        td = ImageDraw.Draw(t)
        sw = int(210 * k)
        ti = first_time(e)
        if ti:
            td.text((sw / 2 - 4, th / 2 - (12 if more_times(e) else 0)), ti, font=F(BIG, int(78 * k)), fill="#fffaf0", anchor="mm")
            if more_times(e):
                td.text((sw / 2 - 4, th / 2 + 36 * k), "+ " + more_times(e), font=F(INS, 24), fill="#fffaf0", anchor="mm")
        else:
            td.text((sw / 2 - 4, th / 2), "HELE\nDAGEN", font=F(BIG, int(48 * k)), fill="#fffaf0", anchor="mm", align="center")
        pr = price(e)
        pw = 0
        if pr:
            pf = F(BIG, int(58 * k))
            pw = tw(td, pr.upper(), pf) + 10
            td.text((W - 2 * M - 34, th / 2), pr.upper(), font=pf, fill="#e2402a" if pr == "Gratis" else INK, anchor="rm")
        x = sw + 44
        room = W - 2 * M - x - pw - 50
        ft, fv = F(GLOOCK, int(44 * k)), F(INS, int(25 * k))
        td.text((x, th / 2 - 8 * k), fit(td, no_emoji(e["title"]).replace("–", "-").replace(" - ", " · "), ft, room), font=ft, fill=INK, anchor="ls")
        td.text((x, th / 2 + 8 * k), fit(td, e["venue"].upper(), fv, room), font=fv, fill="#6b5e4c", anchor="lt")
        ang = [-0.7, 0.5, -0.3, 0.8][i % 4]
        lay = Image.new("RGBA", (W, th + 40), (0, 0, 0, 0))
        shadow(lay, t, (M, 12))
        rotated(img, lay, (W / 2, y + th / 2 + 12), ang)
        y += rh
    dr = ImageDraw.Draw(img)
    dr.text((W / 2, H - 46), "priser og billetter: kaskjerda.no", font=F(INS, 28), fill=INK, anchor="mm")
    return img


def outro(evs, s, e):
    img = paper()
    dr = ImageDraw.Draw(img)
    dr.text((W / 2, 70), "SKJER I ÅLESUND", font=F(INS, 28), fill=INK, anchor="mm")
    ys = 150
    for w, col in zip(["Lagre.", "Send.", "Gå ut."], ["#1f6f78", "#e8a317", "#e2402a"]):
        f, sz = fit_font(dr, w, GLOOCK, W - 160, start=330)
        dr.text((W / 2, ys), w, font=f, fill=col, anchor="ma")
        ys += 330
    t = ticket(840, 140, 200, "#201a14")
    td = ImageDraw.Draw(t)
    td.text((100, 70), "SE ALT", font=F(BIG, 54), fill="#fffaf0", anchor="mm")
    td.text((240, 70), "kaskjerda.no", font=F(BRI, 64), fill=INK, anchor="lm")
    lay = Image.new("RGBA", (W, 190), (0, 0, 0, 0))
    shadow(lay, t, (120, 20))
    rotated(img, lay, (W / 2, H - 120), -2)
    return img


def slides(evs, s, e):
    out = [("forside", cover(evs, s, e))]
    for d, items in days_of(evs, s, e):
        ch = chunks(items, CAP)
        for i, c in enumerate(ch, 1):
            out.append((f"{dayname(d)}-{i}", day_slide(d, c, i, len(ch))))
    out.append(("slutt", outro(evs, s, e)))
    return out
