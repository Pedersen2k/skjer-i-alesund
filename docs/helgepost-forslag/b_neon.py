"""B «Neon»: mørk natt, glødende farger og gradienttekst. Hver dag har sin farge (rosa, cyan, lime)."""
from felles import *

BG = "#0a0518"
DAYC = {4: ("#ff2d95", "#ff9a3c"), 5: ("#27e1ff", "#8a5cff"), 6: ("#b6ff3c", "#18e0b0")}
CATC = {"konsert": "#27e1ff", "standup": "#ffb02e", "show": "#b57bff", "barn": "#5dff9a", "klubb": "#ff2d95", "happening": "#ffe14a", "quiz": "#b57bff", "sport": "#4d8dff", "julebord": "#ff5a5a"}
M = 60
CAP = 7


def base(c1, c2, y1=260):
    img = Image.new("RGBA", (W, H), hexrgb(BG) + (255,))
    for (cx, cy, r, c) in [(0, y1, 560, c1), (W, H - 200, 620, c2)]:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).ellipse((cx - r, cy - r, cx + r, cy + r), fill=hexrgb(c) + (95,))
        img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(190)))
    dr = ImageDraw.Draw(img)
    for i in range(0, 90):  # tynne stjerner
        import random
        rnd = random.Random(i * 7)
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        dr.ellipse((x, y, x + 3, y + 3), fill=(255, 255, 255, rnd.randint(40, 140)))
    return img


def top(dr, c2):
    dr.text((M, 58), "SKJER I ÅLESUND", font=F(INS, 28), fill="#ffffff", anchor="lm")
    dr.text((W - M, 58), "kaskjerda.no", font=F(INS, 28), fill=c2, anchor="rm")


def cover(evs, s, e):
    img = base("#ff2d95", "#27e1ff", 500)
    dr = ImageDraw.Draw(img)
    top(dr, "#27e1ff")
    f, sz = fit_font(dr, "HELGA", ERICA, W - 2 * M, start=500)
    grad_text(img, (W / 2, 230), "HELGA", f, "#ff2d95", "#ffb02e", glow="#ff2d95", anchor="ma", glow_r=36)
    dr = ImageDraw.Draw(img)
    dr.text((W / 2, 230 + sz + 40), f"{s.day}.–{e.day}. {pages.MO[s.month - 1]}", font=F(BRI, 84), fill="#ffffff", anchor="ma")
    n = len(evs)
    grad_text(img, (W / 2, 230 + sz + 160), f"{n} ting å gjøre", F(SERIF_I, 120), "#27e1ff", "#8a5cff", glow="#27e1ff", anchor="ma", glow_r=22)
    dr = ImageDraw.Draw(img)
    c = counts(evs)
    y = H - 330
    for i in range(3):
        d = s + datetime.timedelta(days=i)
        c1, c2 = DAYC.get(d.day, DAYC[4])
        x0 = M + i * 313
        box = (x0, y, x0 + 290, y + 190)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle(box, radius=34, fill=(255, 255, 255, 22), outline=hexrgb(c1) + (255,), width=4)
        img.alpha_composite(ov)
        dr = ImageDraw.Draw(img)
        dr.text((x0 + 145, y + 52), dayname(d)[:3].upper(), font=F(BRI, 40), fill=c1, anchor="mm")
        dr.text((x0 + 145, y + 128), str(c.get(d.isoformat(), 0)), font=F(ERICA, 84), fill="#ffffff", anchor="mm")
    dr.text((W / 2, H - 70), "sveip for alt som skjer  →", font=F(INS, 30), fill="#c9bfe8", anchor="mm")
    return img


def day_slide(d, items, part, parts):
    c1, c2 = DAYC.get(d.day, DAYC[4])
    img = base(c1, c2)
    dr = ImageDraw.Draw(img)
    top(dr, c2)
    name = dayname(d).upper()
    f, sz = fit_font(dr, name, ERICA, W - 2 * M - 10, start=250)
    grad_text(img, (M, 110), name, f, c1, c2, glow=c1, glow_r=30)
    dr = ImageDraw.Draw(img)
    dr.text((M + 4, 110 + sz + 56), f"{d.day}. {pages.MO[d.month - 1]}" + (f"   ·   {part} av {parts}" if parts > 1 else ""), font=F(BRI, 48), fill="#ffffff")
    y = 110 + sz + 140
    rh = min((H - y - 110) / len(items), 150)
    k = min(rh / 128, 1.1)
    for e in items:
        cc = CATC.get(e["cat"], "#27e1ff")
        card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle((M, y, W - M, y + rh - 16), radius=30, fill=(255, 255, 255, 22), outline=hexrgb(cc) + (150,), width=2)
        img.alpha_composite(card)
        dr = ImageDraw.Draw(img)
        t = first_time(e) or "hele dagen"
        tf = F(ERICA, int(54 * k)) if first_time(e) else F(BRI, int(30 * k))
        mid = y + (rh - 16) / 2
        dr.text((M + 34, mid - (12 if more_times(e) else 0)), t, font=tf, fill=cc, anchor="lm")
        if more_times(e):
            dr.text((M + 34, mid + 34), "+ " + more_times(e), font=F(INS, 24), fill="#c9bfe8", anchor="lm")
        x = M + 270
        pr = price(e)
        pw = 0
        if pr:
            pf = F(BRI, int(32 * k))
            pw = tw(dr, pr, pf) + 36
            pb = (W - M - 24 - pw, mid - 28, W - M - 24, mid + 28)
            if pr == "Gratis":
                dr.rounded_rectangle(pb, radius=28, fill=hexrgb(c2))
                dr.text(((pb[0] + pb[2]) / 2, mid + 1), pr, font=pf, fill=BG, anchor="mm")
            else:
                dr.rounded_rectangle(pb, radius=28, outline="#ffffff", width=2)
                dr.text(((pb[0] + pb[2]) / 2, mid + 1), pr, font=pf, fill="#ffffff", anchor="mm")
        room = W - M - 24 - x - pw - 20
        ft, fv = F(BRI, int(40 * k)), F(INS, int(25 * k))
        dr.text((x, mid - 10 * k), fit(dr, no_emoji(e["title"]), ft, room), font=ft, fill="#ffffff", anchor="ls")
        dr.text((x, mid + 12 * k), fit(dr, e["venue"], fv, room), font=fv, fill="#c9bfe8", anchor="lt")
        y += rh
    dr.text((W / 2, H - 56), "alle priser og billetter: kaskjerda.no", font=F(INS, 28), fill="#c9bfe8", anchor="mm")
    return img


def outro(evs, s, e):
    img = base("#27e1ff", "#ff2d95", 700)
    dr = ImageDraw.Draw(img)
    top(dr, "#27e1ff")
    ys = 190
    for w, (a, b) in zip(["LAGRE", "SEND", "GÅ UT"], [("#27e1ff", "#8a5cff"), ("#ff2d95", "#ffb02e"), ("#b6ff3c", "#18e0b0")]):
        f, sz = fit_font(dr, w, ERICA, W - 2 * M, start=300)
        grad_text(img, (W / 2, ys), w, f, a, b, glow=a, anchor="ma", glow_r=30)
        ys += 300
    dr = ImageDraw.Draw(img)
    dr.text((W / 2, H - 150), "kaskjerda.no", font=F(BRI, 72), fill="#ffffff", anchor="mm")
    dr.text((W / 2, H - 85), "alle arrangementer, priser og billetter", font=F(INS, 30), fill="#c9bfe8", anchor="mm")
    return img


def slides(evs, s, e):
    out = [("forside", cover(evs, s, e))]
    for d, items in days_of(evs, s, e):
        ch = chunks(items, CAP)
        for i, c in enumerate(ch, 1):
            out.append((f"{dayname(d)}-{i}", day_slide(d, c, i, len(ch))))
    out.append(("slutt", outro(evs, s, e)))
    return out
