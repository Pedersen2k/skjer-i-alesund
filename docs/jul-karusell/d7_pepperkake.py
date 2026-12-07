"""7 · Pepperkake: brune kaker med hvit glasur, drops og sukkerstenger. Det mest lekne."""
from felles import *
CREAM, BROWN, DBROWN, ICING = hx("#f8ebd2"), hx("#a85a2a"), hx("#7a3f1c"), hx("#fffdf6")
RED, GREEN, YEL, BLUE = hx("#d8323c"), hx("#2f9a62"), hx("#f4c542"), hx("#3c7bd8")


def base(top_band=True):
    img = Image.new("RGBA", (W, H), CREAM)
    def f(d, s):
        for y0 in (0, H):
            sg = 1 if y0 == 0 else -1
            d.rectangle((0, min(y0, y0 + sg * 40) * s, W * s, max(y0, y0 + sg * 40) * s), fill=DBROWN)
            for x in range(0, W + 60, 60):
                d.ellipse(((x - 30) * s, (y0 + sg * 40 - 30 + (30 if sg == 1 else 0) * 0) * s, (x + 30) * s, (y0 + sg * 40 + 30) * s), fill=ICING) if False else None
            x = 0
            while x < W + 70:
                cy = y0 + sg * 40
                d.ellipse(((x - 34) * s, (cy - 34) * s, (x + 34) * s, (cy + 34) * s), fill=ICING)
                x += 68
        for i in range(0, W, 70):  # drops
            pass
    deco(img, f)
    return img


def cane(d, s, x, y, h=240, w=36):
    d.rounded_rectangle(((x - w / 2) * s, y * s, (x + w / 2) * s, (y + h) * s), radius=w // 2 * s, fill=ICING)
    for k in range(0, h, 40):
        d.polygon([((x - w / 2) * s, (y + k) * s), ((x + w / 2) * s, (y + k + 18) * s), ((x + w / 2) * s, (y + k + 38) * s), ((x - w / 2) * s, (y + k + 20) * s)], fill=RED)


def man(d, s, cx, cy, k=1.0):
    def cap(x1, y1, x2, y2, w):
        d.line((x1 * s, y1 * s, x2 * s, y2 * s), fill=BROWN, width=int(w * s))
        for (x, y) in ((x1, y1), (x2, y2)): d.ellipse(((x - w / 2) * s, (y - w / 2) * s, (x + w / 2) * s, (y + w / 2) * s), fill=BROWN)
    # skygge
    for dx, dy, col in ((8, 10, (60, 30, 10, 60)), (0, 0, None)):
        pass
    cap(cx - 150 * k, cy - 20 * k, cx + 150 * k, cy - 20 * k, 90 * k)      # armer
    cap(cx, cy - 90 * k, cx, cy + 150 * k, 190 * k)                         # kropp
    cap(cx - 70 * k, cy + 170 * k, cx - 90 * k, cy + 330 * k, 90 * k)       # ben
    cap(cx + 70 * k, cy + 170 * k, cx + 90 * k, cy + 330 * k, 90 * k)
    d.ellipse(((cx - 105 * k) * s, (cy - 290 * k) * s, (cx + 105 * k) * s, (cy - 80 * k) * s), fill=BROWN)
    lw = max(2, int(7 * k))
    for (x1, y1, x2, y2) in ((cx - 150 * k, cy - 60 * k, cx - 200 * k, cy - 20 * k), (cx + 150 * k, cy - 60 * k, cx + 200 * k, cy - 20 * k), (cx - 100 * k, cy + 330 * k, cx - 60 * k, cy + 330 * k), (cx + 60 * k, cy + 330 * k, cx + 100 * k, cy + 330 * k)):
        d.line((x1 * s, y1 * s, x2 * s, y2 * s), fill=ICING, width=lw * s)
    d.arc(((cx - 105 * k) * s, (cy - 290 * k) * s, (cx + 105 * k) * s, (cy - 80 * k) * s), 0, 360, fill=ICING, width=lw * s)
    for (x, y, c) in ((cx - 45 * k, cy - 200 * k, ICING), (cx + 45 * k, cy - 200 * k, ICING)):
        d.ellipse(((x - 14 * k) * s, (y - 14 * k) * s, (x + 14 * k) * s, (y + 14 * k) * s), fill=c); d.ellipse(((x - 6 * k) * s, (y - 6 * k) * s, (x + 6 * k) * s, (y + 6 * k) * s), fill=DBROWN)
    d.arc(((cx - 50 * k) * s, (cy - 200 * k) * s, (cx + 50 * k) * s, (cy - 130 * k) * s), 20, 160, fill=ICING, width=lw * s)
    for i, c in enumerate((RED, YEL, GREEN)):
        y = cy - 30 * k + i * 62 * k
        d.ellipse(((cx - 20 * k) * s, (y - 20 * k) * s, (cx + 20 * k) * s, (y + 20 * k) * s), fill=c)
    # sløyfe
    d.polygon([((cx) * s, (cy - 82 * k) * s), ((cx - 60 * k) * s, (cy - 112 * k) * s), ((cx - 60 * k) * s, (cy - 52 * k) * s)], fill=RED)
    d.polygon([((cx) * s, (cy - 82 * k) * s), ((cx + 60 * k) * s, (cy - 112 * k) * s), ((cx + 60 * k) * s, (cy - 52 * k) * s)], fill=RED)
    d.ellipse(((cx - 14 * k) * s, (cy - 96 * k) * s, (cx + 14 * k) * s, (cy - 68 * k) * s), fill=hx("#a31f2a"))


def icing_text(dr, xy, t, size, fill=ICING, edge=DBROWN, anchor="la"):
    dr.text(xy, t, font=F("EricaOne-Regular", size), fill=fill, anchor=anchor, stroke_width=max(4, size // 14), stroke_fill=edge)


def cover():
    img = base(); 
    deco(img, lambda d, s: [man(d, s, 800, 960, 0.92), cane(d, s, 120, 960, 260), cane(d, s, 190, 990, 230), cane(d, s, 1010, 1030, 200)])
    dr = ImageDraw.Draw(img)
    dr.text((66, 120), "UKE 3 I ADVENT · 8.–13. DES", font=F("InstrumentSans-Bold", 30), fill=DBROWN)
    icing_text(dr, (60, 170), "JUL I", 250)
    sz = 250
    while dr.textlength("ÅLESUND", font=F("EricaOne-Regular", sz)) > W - 130: sz -= 4
    icing_text(dr, (60, 430), "ÅLESUND", sz)
    dr.text((66, 690), f"{len(EVS)} julekaker å bite i", font=F("EricaOne-Regular", 54), fill=RED)
    dr.text((66, 760), f"{FREE} er helt gratis!", font=F("InstrumentSans-Bold", 40), fill=DBROWN)
    dr.text((66, 1290), "sveip for ukas pepperkaker", font=F("InstrumentSans-Bold", 30), fill=DBROWN); arrow(dr, 640, 1304, DBROWN)
    return img


def day(sl):
    img = base(); dr = ImageDraw.Draw(img)
    icing_text(dr, (60, 90), sl["name"].upper(), 150 if len(sl["name"]) < 8 else 120)
    dr.text((66, 285), sl["date"].upper(), font=F("InstrumentSans-Bold", 30), fill=RED)
    cols = [RED, YEL, GREEN, BLUE, RED, YEL]
    y = 350
    for i, e in enumerate(sl["items"]):
        def f(d, s, y=y, i=i):
            d.rounded_rectangle((50 * s, (y + 6) * s, 1030 * s, (y + 136) * s), radius=36 * s, fill=(60, 30, 10, 55))
            d.rounded_rectangle((50 * s, y * s, 1030 * s, (y + 130) * s), radius=36 * s, fill=BROWN)
            x = 70
            while x < 1010:
                d.ellipse((x * s, (y - 2) * s, (x + 30) * s, (y + 22) * s), fill=ICING); x += 28
            d.ellipse((72 * s, (y + 52) * s, 108 * s, (y + 88) * s), fill=cols[i])
        deco(img, f); dr = ImageDraw.Draw(img)
        dr.text((130, y + 72), first(e), font=F("Outfit-Bold", 48), fill=ICING, anchor="lm")
        pr = price(e); pw = 0
        if pr:
            pf = F("InstrumentSans-Bold", 28); pw = dr.textlength(pr, font=pf) + 36
            pill(dr, 1010 - pw, y + 46, 1010, y + 100, fill=ICING)
            dr.text((1010 - pw / 2, y + 73), pr, font=pf, fill=GREEN if pr == "Gratis" else DBROWN, anchor="mm")
        room = 1010 - pw - 360
        dr.text((340, y + 70), fit(dr, clean(e["title"]), F("InstrumentSans-Bold", 34), room), font=F("InstrumentSans-Bold", 34), fill=ICING, anchor="ls")
        dr.text((340, y + 80), fit(dr, ven(e, sl), F("InstrumentSans-Regular", 26), room), font=F("InstrumentSans-Regular", 26), fill=hx("#f1d3b0"))
        y += 150
    return img


def feature():
    img = base()
    def f(d, s):
        cx, cy, R = 540, 700, 440
        pts = []
        for i in range(0, 360, 3):
            r = R + 22 * math.sin(math.radians(i * 16))
            pts.append(((cx + r * math.cos(math.radians(i))) * s, (cy + r * math.sin(math.radians(i))) * s))
        d.polygon([(x + 8 * s, y + 12 * s) for x, y in pts], fill=(60, 30, 10, 60))
        d.polygon(pts, fill=BROWN)
        d.ellipse(((cx - R + 40) * s, (cy - R + 40) * s, (cx + R - 40) * s, (cy + R - 40) * s), outline=ICING, width=6 * s)
        for i in range(0, 360, 20):
            x, y = cx + (R - 40) * math.cos(math.radians(i)), cy + (R - 40) * math.sin(math.radians(i))
            d.ellipse(((x - 14) * s, (y - 14) * s, (x + 14) * s, (y + 14) * s), fill=[RED, YEL, GREEN, BLUE][(i // 20) % 4])
    deco(img, f); dr = ImageDraw.Draw(img)
    dr.text((540, 130), "UKAS KJEKS", font=F("InstrumentSans-Bold", 30), fill=RED, anchor="mm") 
    icing_text(dr, (540, 510), "GJERMUND", 120, anchor="mm")
    icing_text(dr, (540, 640), "LARSEN TRIO", 100, anchor="mm")
    dr.text((540, 740), "Christmas Sessions", font=F("Lora-BoldItalic", 54), fill=ICING, anchor="mm")
    dr.text((540, 830), "Fre 11. des · kl. 19:00", font=F("InstrumentSans-Bold", 42), fill=ICING, anchor="mm")
    dr.text((540, 890), FEAT["venue"], font=F("InstrumentSans-Regular", 36), fill=hx("#f1d3b0"), anchor="mm")
    pill(dr, 400, 940, 680, 1020, fill=ICING); dr.text((540, 980), price(FEAT), font=F("Outfit-Bold", 46), fill=RED, anchor="mm")
    dr.text((540, 1285), "kaskjerda.no", font=F("InstrumentSans-Bold", 32), fill=DBROWN, anchor="mm")
    return img


def slides():
    return [cover()] + [day(sl) for sl in SLIDES] + [feature()]
