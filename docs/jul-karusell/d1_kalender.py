"""1 · Adventskalender: dype røde luker i krem, grønt og gull. Hver dag er en luke."""
from felles import *
BG1, BG2 = "#8c1a2b", "#4e0c1a"
CREAM, GOLD, GREEN, INKR = hx("#f7e9cb"), hx("#f5c451"), hx("#1f5d46"), hx("#5d0f20")
DOOR = [CREAM, GREEN, GOLD, CREAM, GREEN, GOLD]


def base(seed=2):
    img = vgrad(BG1, BG2)
    r = random.Random(seed)
    def f(d, s):
        for _ in range(60):
            star(d, r.randrange(W), r.randrange(H), r.uniform(4, 10), GOLD[:3] + (r.randrange(50, 130),), s, 4, .35)
    deco(img, f)
    return img


def cover():
    img = base(); dr = ImageDraw.Draw(img)
    dr.text((66, 70), "UKE 3 I ADVENT  ·  8.–13. DESEMBER", font=F("InstrumentSans-Bold", 30), fill=GOLD)
    dr.text((60, 120), "Jul i", font=F("Gloock-Regular", 200), fill=CREAM)
    dr.text((60, 310), "Ålesund", font=F("Gloock-Regular", 200), fill=CREAM)
    dr.text((66, 560), f"{len(EVS)} julearrangementer. Én luke for hver dag.", font=F("InstrumentSerif-Italic", 50), fill=GOLD)
    for i, d in enumerate(DAYS):
        x, y = 66 + (i % 3) * 324, 660 + (i // 3) * 300
        def f(dd, s, x=x, y=y, i=i):
            dd.rounded_rectangle((x * s, y * s, (x + 300) * s, (y + 276) * s), radius=26 * s, fill=(0, 0, 0, 70))
            dd.rounded_rectangle((x * s, (y - 6) * s, (x + 300) * s, (y + 270) * s), radius=26 * s, fill=DOOR[i])
            dd.rounded_rectangle(((x + 22) * s, (y + 16) * s, (x + 278) * s, (y + 252) * s), radius=18 * s, outline=(0, 0, 0, 50), width=3 * s)
            dd.ellipse(((x + 250) * s, (y + 124) * s, (x + 270) * s, (y + 144) * s), fill=(0, 0, 0, 90))
        deco(img, f); dr = ImageDraw.Draw(img)
        dark = DOOR[i] == GREEN
        fg = CREAM if dark else INKR
        dr.text((x + 150, y + 112), str(d.day), font=F("Gloock-Regular", 140), fill=fg, anchor="mm")
        dr.text((x + 150, y + 210), f"{dayname(d)[:3].upper()}  ·  {CNT[d]} ting", font=F("InstrumentSans-Bold", 28), fill=fg, anchor="mm")
    arrow(dr, 930, 1296, CREAM)
    return img


def day(sl):
    img = base(5); dr = ImageDraw.Draw(img)
    dr.text((66, 66), "ÅPNE LUKA", font=F("InstrumentSans-Bold", 30), fill=GOLD)
    dr.text((W - 66, 66), "kaskjerda.no", font=F("InstrumentSans-Bold", 30), fill=GOLD, anchor="ra")
    # åpen dør: mørkt hull med varm glød og døra som en skråstilt flate til venstre
    def f(d, s):
        d.rounded_rectangle((40 * s, 130 * s, 1040 * s, 1300 * s), radius=36 * s, fill=hx("#2a0810"))
        d.polygon([(40 * s, 130 * s), (130 * s, 170 * s), (130 * s, 1260 * s), (40 * s, 1300 * s)], fill=CREAM)
        d.ellipse((120 * s, 300 * s, 1000 * s, 1200 * s), fill=hx("#ffb24a", 40))
    deco(img, f, blur=0); dr = ImageDraw.Draw(img)
    dr.text((170, 150 if len(sl["num"]) < 3 else 190), sl["num"], font=F("Gloock-Regular", 220 if len(sl["num"]) < 3 else 130), fill=GOLD)
    dr.text((470, 190), sl["name"], font=F("Gloock-Regular", 96), fill=CREAM)
    dr.text((474, 300), sl["date"], font=F("InstrumentSerif-Italic", 40), fill=hx("#e9c9a0"))
    y = 420
    for e in sl["items"]:
        pill(dr, 170, y, 1000, y + 130, fill=hx("#ffffff", 16)) if False else dr.rounded_rectangle((170, y, 1000, y + 132), radius=30, fill=hx("#4a1020"))
        dr.text((200, y + 66), first(e), font=F("Gloock-Regular", 52), fill=GOLD, anchor="lm")
        if extra(e): dr.text((200, y + 108), extra(e), font=F("InstrumentSans-Bold", 20), fill=hx("#e9c9a0"), anchor="lm")
        pr = price(e); pw = 0
        if pr:
            pf = F("InstrumentSans-Bold", 26); pw = dr.textlength(pr, font=pf) + 36
            pill(dr, 984 - pw, y + 40, 984, y + 92, fill=GOLD if pr == "Gratis" else None, outline=CREAM, w=3)
            dr.text((984 - pw / 2, y + 66), pr, font=pf, fill=INKR if pr == "Gratis" else CREAM, anchor="mm")
        room = 984 - pw - 360
        dr.text((360, y + 52), fit(dr, clean(e["title"]), F("InstrumentSans-Bold", 34), room), font=F("InstrumentSans-Bold", 34), fill=CREAM, anchor="ls")
        dr.text((360, y + 66), fit(dr, ven(e, sl), F("InstrumentSans-Regular", 26), room), font=F("InstrumentSans-Regular", 26), fill=hx("#e9c9a0"))
        y += 146
    return img


def feature():
    img = base(8); dr = ImageDraw.Draw(img)
    dr.text((66, 70), "LUKETIPS · FREDAG 11. DES", font=F("InstrumentSans-Bold", 30), fill=GOLD)
    def f(d, s):
        d.rounded_rectangle((66 * s, 150 * s, 1014 * s, 1230 * s), radius=44 * s, fill=CREAM)
        d.rounded_rectangle((90 * s, 174 * s, 990 * s, 1206 * s), radius=30 * s, outline=hx("#c9a24a"), width=4 * s)
        for i in range(8): star(d, 160 + i * 110, 230, 18, hx("#c9a24a"), s, 4, .38)
    deco(img, f); dr = ImageDraw.Draw(img)
    dr.text((540, 330), "Konsert", font=F("InstrumentSerif-Italic", 60), fill=hx("#b3202f"), anchor="mm")
    lines = wrap(dr, clean(FEAT["title"]).replace(" – ", "\n").split("\n")[0] if False else "Gjermund Larsen", F("Gloock-Regular", 104), 900, 1)
    for i, l in enumerate(lines): dr.text((540, 470 + i * 120), l, font=F("Gloock-Regular", 104), fill=INKR, anchor="mm")
    dr.text((540, 600), "trio · Christmas Sessions", font=F("InstrumentSerif-Italic", 70), fill=hx("#1f5d46"), anchor="mm")
    dr.line((300, 740, 780, 740), fill=hx("#c9a24a"), width=4)
    dr.text((540, 830), "Fredag 11. desember · kl. 19:00", font=F("InstrumentSans-Bold", 44), fill=INKR, anchor="mm")
    dr.text((540, 910), FEAT["venue"], font=F("InstrumentSans-Regular", 40), fill=hx("#6b4a3a"), anchor="mm")
    pill(dr, 380, 990, 700, 1090, fill=hx("#b3202f"))
    dr.text((540, 1040), price(FEAT), font=F("Gloock-Regular", 54), fill=CREAM, anchor="mm")
    dr.text((540, 1160), "Billetter og alle jule-ting: kaskjerda.no", font=F("InstrumentSans-Bold", 28), fill=hx("#6b4a3a"), anchor="mm")
    return img


def slides():
    return [cover()] + [day(sl) for sl in SLIDES] + [feature()]
