"""3 · Adventslys: natteblå kveld, fire lys (tre er tent) og varm bokeh. Rolig og elegant."""
from felles import *
CREAM, GOLD = hx("#f6ead2"), hx("#ffcf70")


def bg(seed=4, glow=(540, 1100)):
    img = vgrad("#0a0f2e", "#241a52")
    r = random.Random(seed)
    def f(d, s):
        for _ in range(26):
            x, y, rad = r.randrange(W), r.randrange(H), r.uniform(20, 70)
            d.ellipse(((x - rad) * s, (y - rad) * s, (x + rad) * s, (y + rad) * s), fill=(255, r.randrange(170, 215), r.randrange(80, 140), r.randrange(14, 40)))
    deco(img, f, blur=6)
    snow(img, 50, seed, rmax=3, alpha=170)
    return img


def candle(img, x, base, h, lit=True, w=110, col="#f3e6c8"):
    def f(d, s):
        d.rounded_rectangle(((x - w / 2) * s, (base - h) * s, (x + w / 2) * s, base * s), radius=14 * s, fill=hx(col))
        d.rectangle(((x - w / 2) * s, (base - h) * s, (x - w / 2 + 16) * s, base * s), fill=(255, 255, 255, 90))
        d.rectangle(((x + w / 2 - 22) * s, (base - h) * s, (x + w / 2) * s, base * s), fill=(150, 120, 80, 70))
        d.ellipse(((x - w / 2) * s, (base - h - 10) * s, (x + w / 2) * s, (base - h + 16) * s), fill=hx("#fff6de"))
        d.line((x * s, (base - h) * s, x * s, (base - h - 22) * s), fill=hx("#3a2a20"), width=5 * s)
    deco(img, f)
    if lit:
        cy = base - h - 62
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse((x - 130, cy - 130, x + 130, cy + 130), fill=(255, 190, 90, 120))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(50)))
        def fl(d, s):
            d.polygon([(x * s, (cy - 60) * s), ((x + 24) * s, (cy + 6) * s), (x * s, (cy + 36) * s), ((x - 24) * s, (cy + 6) * s)], fill=hx("#ffb13b"))
            d.ellipse(((x - 12) * s, (cy - 8) * s, (x + 12) * s, (cy + 30) * s), fill=hx("#fff2c4"))
        deco(img, fl)


def cover():
    img = bg(); dr = ImageDraw.Draw(img)
    dr.text((66, 70), "3. SØNDAG I ADVENT  ·  8.–13. DES", font=F("InstrumentSans-Bold", 30), fill=GOLD)
    dr.text((60, 130), "Jul i", font=F("Gloock-Regular", 190), fill=CREAM)
    dr.text((60, 320), "Ålesund", font=F("Gloock-Regular", 190), fill=CREAM)
    dr.text((66, 560), "Tre lys er tent. Her er uka.", font=F("InstrumentSerif-Italic", 62), fill=GOLD)
    for i in range(4):
        candle(img, 190 + i * 235, 1130, [520, 470, 430, 380][i] * .75 if False else 300, lit=i < 3)
    dr = ImageDraw.Draw(img)
    for i in range(4):
        dr.text((190 + i * 235, 1190), str(i + 1), font=F("Gloock-Regular", 54), fill=GOLD if i < 3 else hx("#8a84b8"), anchor="mm")
    dr.text((66, 1286), f"{len(EVS)} julearrangementer · {FREE} gratis", font=F("InstrumentSans-Bold", 30), fill=CREAM); arrow(dr, 930, 1300, CREAM)
    return img


def day(sl):
    img = bg(7); dr = ImageDraw.Draw(img)
    candle(img, 140, 330, 130, w=80)
    dr = ImageDraw.Draw(img)
    dr.text((230, 120), sl["name"], font=F("Gloock-Regular", 118), fill=CREAM)
    dr.text((234, 250), sl["date"], font=F("InstrumentSerif-Italic", 56), fill=GOLD)
    y = 380
    for e in sl["items"]:
        def f(d, s, y=y): d.rounded_rectangle((60 * s, y * s, 1020 * s, (y + 132) * s), radius=30 * s, fill=(255, 255, 255, 22), outline=(255, 207, 112, 70), width=2 * s)
        deco(img, f); dr = ImageDraw.Draw(img)
        def fl(d, s, y=y):
            d.polygon([(100 * s, (y + 40) * s), (114 * s, (y + 72) * s), (100 * s, (y + 92) * s), (86 * s, (y + 72) * s)], fill=hx("#ffb13b"))
        deco(img, fl); dr = ImageDraw.Draw(img)
        dr.text((140, y + 66), first(e), font=F("Gloock-Regular", 54), fill=GOLD, anchor="lm")
        pr = price(e); pw = 0
        if pr:
            pf = F("InstrumentSans-Bold", 26); pw = dr.textlength(pr, font=pf) + 34
            pill(dr, 1000 - pw, y + 40, 1000, y + 92, fill=GOLD if pr == "Gratis" else None, outline=CREAM, w=2)
            dr.text((1000 - pw / 2, y + 66), pr, font=pf, fill=hx("#241a52") if pr == "Gratis" else CREAM, anchor="mm")
        room = 1000 - pw - 330
        dr.text((330, y + 62), fit(dr, clean(e["title"]), F("InstrumentSans-Bold", 34), room), font=F("InstrumentSans-Bold", 34), fill=CREAM, anchor="ls")
        dr.text((330, y + 72), fit(dr, ven(e, sl), F("InstrumentSans-Regular", 26), room), font=F("InstrumentSans-Regular", 26), fill=hx("#b9b4e0"))
        y += 148
    return img


def feature():
    img = bg(9); candle(img, 200, 1180, 760, w=190)
    dr = ImageDraw.Draw(img)
    dr.text((420, 250), "KVELDENS LYS", font=F("InstrumentSans-Bold", 30), fill=GOLD)
    dr.text((420, 320), "Gjermund", font=F("Gloock-Regular", 118), fill=CREAM)
    dr.text((420, 450), "Larsen trio", font=F("Gloock-Regular", 118), fill=CREAM)
    dr.text((424, 600), "Christmas Sessions", font=F("InstrumentSerif-Italic", 62), fill=GOLD)
    dr.line((424, 700, 1000, 700), fill=hx("#ffcf70", 120), width=3)
    dr.text((424, 740), "Fredag 11. desember", font=F("InstrumentSans-Bold", 40), fill=CREAM)
    dr.text((424, 800), "kl. 19:00 · Parken kulturhus", font=F("InstrumentSans-Regular", 38), fill=hx("#b9b4e0"))
    pill(dr, 424, 900, 700, 990, fill=GOLD); dr.text((562, 945), price(FEAT), font=F("Gloock-Regular", 50), fill=hx("#241a52"), anchor="mm")
    dr.text((424, 1220), "kaskjerda.no", font=F("InstrumentSans-Bold", 32), fill=CREAM)
    return img


def slides():
    return [cover()] + [day(sl) for sl in SLIDES] + [feature()]
