"""8 · Nissens liste: rutepapir, rød penn og avkryssing. Humor først: hvem er snill og hvem er slem i Ålesund?"""
from felles import *
PAPER, LINE, RED, INK, GREEN, BLUE = hx("#fbf7ec"), hx("#bcd3e6"), hx("#c8262f"), hx("#27303a"), hx("#1f7a4f"), hx("#2a4f9a")
HAND = "NothingYouCouldDo-Regular"


def base(margin=True):
    img = Image.new("RGBA", (W, H), PAPER); paper_noise(img, 16)
    dr = ImageDraw.Draw(img)
    for y in range(120, H, 54): dr.line((0, y, W, y), fill=LINE, width=2)
    if margin: dr.line((120, 0, 120, H), fill=hx("#e58c92"), width=3)
    for y in (180, 640, 1100): dr.ellipse((30, y, 70, y + 40), fill=hx("#8a8f98")); dr.ellipse((38, y + 8, 62, y + 32), fill=hx("#e9e3d3"))
    return img


def stamp_txt(img, cx, cy, text, col, rot, size=70, sub=None):
    lay = Image.new("RGBA", (700, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = F("EricaOne-Regular", size); w = d.textlength(text, font=f)
    d.rounded_rectangle((350 - w / 2 - 26, 150 - size * .75 - 8, 350 + w / 2 + 26, 150 + size * .75 + 8), radius=14, outline=col[:3] + (225,), width=8)
    d.text((350, 150 - (12 if sub else 0)), text, font=f, fill=col[:3] + (225,), anchor="mm")
    if sub: d.text((350, 150 + size * .5), sub, font=F("InstrumentSans-Bold", 26), fill=col[:3] + (225,), anchor="mm")
    lay = lay.rotate(rot, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))


def tick(dr, x, y, s=1.0, col=GREEN):
    dr.line((x, y + 24 * s, x + 16 * s, y + 46 * s, x + 56 * s, y - 14 * s), fill=col, width=int(9 * s), joint="curve")


def cover():
    img = base(); dr = ImageDraw.Draw(img)
    dr.text((160, 70), "UKE 3 I ADVENT · 8.–13. DES", font=F("InstrumentSans-Bold", 28), fill=RED)
    dr.text((156, 130), "Nissens", font=F(HAND, 190), fill=RED)
    dr.text((156, 330), "liste", font=F(HAND, 190), fill=RED)
    dr.text((160, 560), "Hvem i Ålesund har vært snill", font=F("Lora-BoldItalic", 50), fill=INK)
    dr.text((160, 622), "denne uka? Nissen har sjekket.", font=F("Lora-BoldItalic", 50), fill=INK)
    rows = [("Snille: gratis for alle", FREE, GREEN), ("Veldig flinke: konserter", sum(1 for e in EVS if e["cat"] == "konsert"), BLUE), ("Litt slemme: klubb og fest", sum(1 for e in EVS if e["cat"] in ("klubb", "standup", "show")), RED)]
    y = 780
    for t, n, c in rows:
        dr.rounded_rectangle((160, y, 240, y + 80), radius=10, outline=INK, width=5)
        tick(dr, 170, y + 14, 1.0, c)
        dr.text((270, y + 40), t, font=F("InstrumentSans-Bold", 38), fill=INK, anchor="lm")
        dr.text((W - 70, y + 44), str(n), font=F(HAND, 76), fill=c, anchor="rm")
        y += 112
    stamp_txt(img, 790, 430, "SJEKKET TO GANGER", RED, -9, 34)
    dr = ImageDraw.Draw(img); dr.text((160, 1290), "sveip: uka på nissens liste", font=F(HAND, 46), fill=INK); arrow(dr, 760, 1306, INK)
    return img


def day(sl):
    img = base(); dr = ImageDraw.Draw(img)
    dr.text((160, 70), sl["hand"], font=F(HAND, 110 if not sl["multi"] else 84), fill=RED)
    dr.text((160, 200), "Nissen har krysset av det som er verdt det:", font=F("Lora-Italic", 34), fill=INK)
    y = 290
    notes = ["for hele familien", "ta med bestemor", "ta med venner", "ta med humor", "stemning på topp", "kos med de nærmeste"]
    for i, e in enumerate(sl["items"]):
        dr.rounded_rectangle((160, y + 8, 220, y + 68), radius=8, outline=INK, width=4)
        tick(dr, 168, y + 12, .85, [GREEN, BLUE, GREEN, RED, GREEN, BLUE][i])
        dr.text((250, y + 36), first(e), font=F(HAND, 62), fill=RED, anchor="lm")
        pr = price(e)
        if pr: dr.text((W - 60, y + 36), pr, font=F(HAND, 42), fill=GREEN if pr == "Gratis" else INK, anchor="rm")
        dr.text((470, y + 20), fit(dr, clean(e["title"]), F("Lora-Bold", 30), 330 if pr else 520), font=F("Lora-Bold", 30), fill=INK, anchor="lm")
        dr.text((470, y + 62), fit(dr, ven(e, sl), F("InstrumentSans-Regular", 26), 540), font=F("InstrumentSans-Regular", 26), fill=hx("#5a6470"), anchor="lm")
        y += 150
    return img


def feature():
    img = base(); dr = ImageDraw.Draw(img)
    dr.text((160, 60), "Hei, nisse!", font=F(HAND, 80), fill=RED)
    dr.text((160, 170), "i uke 3 ønsker jeg meg:", font=F(HAND, 64), fill=RED)
    dr.text((160, 360), "Gjermund", font=F("Lora-Bold", 120), fill=INK)
    dr.text((160, 490), "Larsen trio", font=F("Lora-Bold", 120), fill=INK)
    dr.text((160, 640), "Christmas Sessions", font=F("Lora-BoldItalic", 62), fill=BLUE)
    dr.text((160, 760), "fredag 11. desember · kl. 19:00", font=F("InstrumentSans-Bold", 40), fill=INK)
    dr.text((160, 820), f"{FEAT['venue']} · {price(FEAT)}", font=F("InstrumentSans-Regular", 38), fill=hx("#5a6470"))
    stamp_txt(img, 760, 1050, "GODKJENT", GREEN, -8, 96, sub="AV NISSEN")
    dr = ImageDraw.Draw(img)
    dr.text((160, 1230), "Billetter og alt som skjer: kaskjerda.no", font=F(HAND, 40), fill=INK)
    return img


def slides():
    return [cover()] + [day(sl) for sl in SLIDES] + [feature()]
