"""2 · Gavetag: kraftpapir, rødt silkebånd og hengelapper med håndskrift."""
from felles import *
KRAFT, RED, DRED, CREAM, GREEN = "#cfa56c", hx("#c0262d"), hx("#8f1a21"), hx("#fbf4e4"), hx("#1f5d46")
HAND, SER = "NothingYouCouldDo-Regular", "Lora-Bold"


def kraft():
    img = Image.new("RGBA", (W, H), hx(KRAFT)); paper_noise(img, 40)
    r = random.Random(3)
    def f(d, s):
        for _ in range(40):
            y = r.randrange(H); d.line((0, y * s, W * s, (y + r.randint(-3, 3)) * s), fill=(120, 80, 30, 18), width=2)
    deco(img, f); return img


def ribbon(img, cx=None, cy=None):
    def f(d, s):
        if cx is not None:
            d.rectangle(((cx - 62) * s, 0, (cx + 62) * s, H * s), fill=RED)
            d.rectangle(((cx - 62) * s, 0, (cx - 52) * s, H * s), fill=DRED); d.rectangle(((cx + 52) * s, 0, (cx + 62) * s, H * s), fill=DRED)
        if cy is not None:
            d.rectangle((0, (cy - 62) * s, W * s, (cy + 62) * s), fill=RED)
            d.rectangle((0, (cy - 62) * s, W * s, (cy - 52) * s), fill=DRED); d.rectangle((0, (cy + 52) * s, W * s, (cy + 62) * s), fill=DRED)
    deco(img, f)


def bow(img, x, y, k=1.0):
    def f(d, s):
        for sg in (-1, 1):
            d.ellipse(((x + sg * 130 * k - 120 * k) * s, (y - 80 * k) * s, (x + sg * 130 * k + 120 * k) * s, (y + 80 * k) * s), fill=RED)
            d.ellipse(((x + sg * 130 * k - 80 * k) * s, (y - 46 * k) * s, (x + sg * 130 * k + 80 * k) * s, (y + 46 * k) * s), fill=DRED)
            d.polygon([(x * s, y * s), ((x + sg * 90 * k) * s, (y + 230 * k) * s), ((x + sg * 20 * k) * s, (y + 250 * k) * s)], fill=RED)
        d.ellipse(((x - 56 * k) * s, (y - 56 * k) * s, (x + 56 * k) * s, (y + 56 * k) * s), fill=hx("#d9343b"))
    deco(img, f)


def tag(img, box, ang, fill=CREAM, hole=True):
    x1, y1, x2, y2 = box; w, h = x2 - x1, y2 - y1
    pad = 80
    lay = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    def f(d, s):
        c = 70
        poly = [((pad + c) * s, pad * s), ((pad + w - c) * s, pad * s), ((pad + w) * s, (pad + c) * s), ((pad + w) * s, (pad + h) * s), (pad * s, (pad + h) * s), (pad * s, (pad + c) * s)]
        d.polygon([(x + 6 * s, y + 10 * s) for x, y in poly], fill=(60, 30, 0, 70))
        d.polygon(poly, fill=fill)
        if hole:
            d.ellipse(((pad + w / 2 - 17) * s, (pad + 22) * s, (pad + w / 2 + 17) * s, (pad + 56) * s), fill=hx(KRAFT), outline=hx("#b08848"), width=3 * s)
    big = Image.new("RGBA", (lay.width * 2, lay.height * 2), (0, 0, 0, 0)); f(ImageDraw.Draw(big), 2)
    lay = big.resize(lay.size, Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(lay, (int((x1 + x2) / 2 - lay.width / 2), int((y1 + y2) / 2 - lay.height / 2)))
    return pad


def cover():
    img = kraft(); ribbon(img, cx=250, cy=None); ribbon(img, cy=330)
    bow(img, 250, 330, 1.0)
    tag(img, (300, 560, 1020, 1100), -4)
    dr = ImageDraw.Draw(img)
    # tekst på tagget (roteres ikke; liten vinkel skjules med lett skråstilling)
    t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
    td.text((340, 640), "Til: deg", font=F(HAND, 54), fill=hx("#8f1a21"))
    td.text((340, 710), "Jul i", font=F("Gloock-Regular", 150), fill=hx("#1b3d30"))
    td.text((340, 850), "Ålesund", font=F("Gloock-Regular", 150), fill=hx("#1b3d30"))
    td.text((340, 1010), "Fra: kaskjerda.no", font=F(HAND, 48), fill=hx("#8f1a21"))
    img.alpha_composite(t.rotate(-4, center=(660, 830), resample=Image.BICUBIC))
    dr = ImageDraw.Draw(img)
    dr.text((340, 66), "UKE 3 I ADVENT · 8.–13. DES", font=F("InstrumentSans-Bold", 30), fill=hx("#5b3a14"))
    dr.text((340, 1190), f"{len(EVS)} gaver å åpne denne uka", font=F(HAND, 46), fill=hx("#5b3a14")); dr.text((340, 1260), "sveip", font=F(HAND, 46), fill=hx("#5b3a14")); arrow(dr, 460, 1284, hx("#5b3a14"))
    return img


def day(sl):
    img = kraft(); dr = ImageDraw.Draw(img)
    def f(d, s):
        pts = [(x * s, (70 + 40 * math.sin(x / 150)) * s) for x in range(-10, W + 20, 10)]
        d.line(pts, fill=hx("#6d5b3a"), width=6 * s)
    deco(img, f)
    dr.text((66, 100), sl["long"], font=F("Gloock-Regular", 80), fill=hx("#4a2a0a"))
    dr.text((66, 196), f"{len(sl['items'])} hengelapper å åpne" + (" · " + sl["date"].split(" · ")[0] if sl["multi"] else "") + (" · del " + sl["date"].split(" · ")[1] if " · " in sl["date"] else ""), font=F(HAND, 48), fill=hx("#8f1a21"))
    ang = [-3, 2.5, 2, -2.5, -2, 3]
    for i, e in enumerate(sl["items"]):
        x = 40 + (i % 2) * 520; y = 270 + (i // 2) * 335
        tag(img, (x, y, x + 480, y + 310), ang[i], fill=CREAM)
        t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
        td.text((x + 34, y + 96), first(e), font=F(HAND, 70), fill=hx("#b3202f"))
        if extra(e): td.text((x + 220, y + 120), extra(e), font=F("InstrumentSans-Bold", 24), fill=hx("#8f1a21"))
        for j, l in enumerate(wrap(td, clean(e["title"]), F(SER, 31), 410, 2)):
            td.text((x + 34, y + 172 + j * 36), l, font=F(SER, 31), fill=hx("#2b1a0a"))
        pr = price(e)
        td.text((x + 34, y + 262), fit(td, ven(e, sl), F("InstrumentSans-Regular", 23), 300 if pr else 410), font=F("InstrumentSans-Regular", 23), fill=hx("#6b4a3a"))
        if pr: td.text((x + 446, y + 262), pr, font=F("InstrumentSans-Bold", 25), fill=hx("#1f5d46") if pr == "Gratis" else hx("#2b1a0a"), anchor="ra")
        img.alpha_composite(t.rotate(ang[i], center=(x + 240, y + 155), resample=Image.BICUBIC))
    return img


def feature():
    img = kraft(); ribbon(img, cx=540); bow(img, 540, 150, 1.05)
    tag(img, (110, 420, 970, 1250), 2.5)
    t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
    td.text((540, 560), "Ukas julegave", font=F(HAND, 70), fill=hx("#b3202f"), anchor="mm")
    td.text((540, 700), "Gjermund Larsen", font=F("Gloock-Regular", 100), fill=hx("#1b3d30"), anchor="mm")
    td.text((540, 790), "trio · Christmas Sessions", font=F("Lora-BoldItalic", 52), fill=hx("#1b3d30"), anchor="mm")
    td.line((300, 860, 780, 860), fill=hx("#c9a24a"), width=4)
    td.text((540, 940), "Fredag 11. des · kl. 19:00", font=F("InstrumentSans-Bold", 46), fill=hx("#2b1a0a"), anchor="mm")
    td.text((540, 1010), FEAT["venue"], font=F("InstrumentSans-Regular", 40), fill=hx("#6b4a3a"), anchor="mm")
    td.text((540, 1130), price(FEAT), font=F(HAND, 96), fill=hx("#b3202f"), anchor="mm")
    img.alpha_composite(t.rotate(2.5, center=(540, 835), resample=Image.BICUBIC))
    return img


def slides():
    return [cover()] + [day(sl) for sl in SLIDES] + [feature()]
