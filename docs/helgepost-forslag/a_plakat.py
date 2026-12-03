"""A «Plakat»: svart/gul/rød/blå blokkfarger, gigantiske dagsnavn i smal fet skrift, tykke streker."""
from felles import *

INK = "#0d0d0d"
DAY = {4: ("#ff4a2e", "#fff3d6"), 5: ("#ffd60a", "#0d0d0d"), 6: ("#2f55ff", "#ffffff")}  # fredag, lørdag, søndag: bakgrunn, hovedtekst
CAP = 8
M = 56


def bar(dr, dark_bg=False):
    dr.rectangle((0, 0, W, 78), fill=INK)
    dr.text((M, 39), "SKJER I ÅLESUND  ★  HELGA  4.–6. DES".replace("★", "/"), font=F(INS, 26), fill="#ffffff", anchor="lm")
    dr.text((W - M, 39), "KASKJERDA.NO", font=F(INS, 26), fill="#ffd60a", anchor="rm")


def cover(evs, s, e):
    img = Image.new("RGB", (W, H), INK)
    dr = ImageDraw.Draw(img)
    bar(dr)
    f, sz = fit_font(dr, "HELGA", BIG, W - 2 * M + 10)
    dr.text((M - 8, 70), "HELGA", font=f, fill="#ffd60a")
    dr.text((M, 690), f"{s.day}.–{e.day}. {pages.MO[s.month - 1].upper()}", font=F(BIG, 150), fill="#ffffff")
    dr.text((M, 850), f"{len(evs)} ARRANGEMENTER I ÅLESUND", font=F(BIG, 78), fill="#ff4a2e")
    c = counts(evs)
    y = 980
    for i, d in enumerate(pages.WD[4:]):
        dd = s + datetime.timedelta(days=i)
        bg, fg = DAY[dd.day] if dd.day in DAY else DAY[4]
        x0 = M + i * 330
        dr.rectangle((x0, y, x0 + 310, y + 230), fill=bg)
        dr.text((x0 + 20, y + 12), d[:3].upper(), font=F(BIG, 64), fill=fg)
        dr.text((x0 + 290, y + 224), str(c.get(dd.isoformat(), 0)), font=F(BIG, 190), fill=fg, anchor="rb")
    dr.text((M, H - 60), "SVEIP  →", font=F(BIG, 54), fill="#ffffff", anchor="lm")
    dr.text((W - M, H - 60), "ALT MED PRIS OG BILLETT PÅ KASKJERDA.NO", font=F(INS, 22), fill="#9a9a9a", anchor="rm")
    return img


def day_slide(d, items, part, parts):
    bg, fg = DAY[d.day] if d.day in DAY else DAY[4]
    img = Image.new("RGB", (W, H), bg)
    dr = ImageDraw.Draw(img)
    bar(dr)
    f, sz = fit_font(dr, dayname(d).upper(), BIG, W - 2 * M + 6, start=330)
    dr.text((M - 6, 60), dayname(d).upper(), font=f, fill=fg, anchor="la")
    ty = 60 + int(sz * 0.98) + 10
    tag = f"{d.day}. {pages.MO[d.month - 1].upper()}" + (f"   {part}/{parts}" if parts > 1 else "")
    dr.rectangle((M, ty, M + tw(dr, tag, F(BIG, 64)) + 40, ty + 80), fill=INK)
    dr.text((M + 20, ty + 40), tag, font=F(BIG, 64), fill=bg, anchor="lm")
    y = ty + 112
    rh = min((H - y - 120) / len(items), 140)
    k = min(rh / 104, 1.12)
    dr.line((M, y, W - M, y), fill=INK, width=6)
    for e in items:
        t = first_time(e) or "DAG"
        extra = more_times(e)
        tbox = (M, y + 14, M + 170, y + rh - 14)
        dr.rectangle(tbox, fill=INK)
        dr.text(((tbox[0] + tbox[2]) / 2, (tbox[1] + tbox[3]) / 2 - (14 if extra else 0)), t, font=F(BIG, int(62 * k)), fill="#ffffff", anchor="mm")
        if extra:
            dr.text(((tbox[0] + tbox[2]) / 2, tbox[3] - 18), "+ " + extra.replace(" + ", " + "), font=F(BIG, 28), fill="#ffd60a", anchor="mm")
        pr = price(e)
        pw = 0
        if pr:
            f = F(BIG, int(44 * k))
            pw = tw(dr, pr.upper(), f) + 28
            gratis = pr == "Gratis"
            box = (W - M - pw, y + 24, W - M, y + rh - 24)
            dr.rectangle(box, fill=INK if gratis else bg, outline=INK, width=5)
            dr.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2 + 1), pr.upper(), font=f, fill="#ffffff" if gratis else INK, anchor="mm")
        x = M + 195
        room = W - M - x - pw - 18
        ft, fv = F(BRI, int(40 * k)), F(INS, int(22 * k))
        dr.text((x, y + 14 * k), fit(dr, no_emoji(e["title"]), ft, room), font=ft, fill=fg)
        dr.text((x, y + 64 * k), fit(dr, e["venue"].upper(), fv, room), font=fv, fill=fg)
        y += rh
        dr.line((M, y, W - M, y), fill=INK, width=3)
    dr.rectangle((0, H - 84, W, H), fill=INK)
    dr.text((M, H - 42), "ALT MED PRIS OG BILLETT: KASKJERDA.NO", font=F(BIG, 46), fill="#ffd60a", anchor="lm")
    dr.text((W - M, H - 42), "SVEIP →" if part < parts or d.day < 6 else "", font=F(BIG, 46), fill="#ffffff", anchor="rm")
    return img


def outro(evs, s, e):
    img = Image.new("RGB", (W, H), "#ffd60a")
    dr = ImageDraw.Draw(img)
    bar(dr)
    for i, w in enumerate(["LAGRE.", "SEND.", "GÅ UT."]):
        dr.text((M - 8, 100 + i * 330), w, font=fit_font(dr, w, BIG, W - 2 * M, start=330)[0], fill=[INK, "#ff4a2e", "#2f55ff"][i])
    dr.rectangle((M, H - 210, W - M, H - 60), fill=INK)
    dr.text((W / 2, H - 135), "ALT MED PRISER: KASKJERDA.NO", font=F(BIG, 70), fill="#ffd60a", anchor="mm")
    return img


def slides(evs, s, e):
    out = [("forside", cover(evs, s, e))]
    for d, items in days_of(evs, s, e):
        ch = chunks(items, CAP)
        for i, c in enumerate(ch, 1):
            out.append((f"{dayname(d)}-{i}", day_slide(d, c, i, len(ch))))
    out.append(("slutt", outro(evs, s, e)))
    return out
