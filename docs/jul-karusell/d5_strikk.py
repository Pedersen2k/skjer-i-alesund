"""5 · Strikkegenser: marineblå, rødt og hvitt med strikkemønster. Lekent og tydelig."""
from felles import *
NAVY, RED, WHITE, GOLD = hx("#162a55"), hx("#d8323c"), hx("#fbf6ea"), hx("#f4c542")
FLAKE = ["..#...#..", "#..#.#..#", ".#..#..#.", "..#.#.#..", "###.#.###", "..#.#.#..", ".#..#..#.", "#..#.#..#", "..#...#.."]
DIAM = ["....#....", "...###...", "..#####..", ".#######.", "#########", ".#######.", "..#####..", "...###...", "....#...."]


def band(img, y, cell=15, rows=9, alpha=255):
    dr = ImageDraw.Draw(img)
    dr.rectangle((0, y - cell, W, y + rows * cell + cell), fill=NAVY)
    dr.rectangle((0, y - cell, W, y), fill=RED); dr.rectangle((0, y + rows * cell, W, y + rows * cell + cell), fill=RED)
    x = 0; k = 0
    while x < W:
        pat = FLAKE if k % 2 == 0 else DIAM
        col = WHITE if k % 2 == 0 else RED
        for r, row in enumerate(pat):
            for c, ch in enumerate(row):
                if ch == "#": dr.rectangle((x + c * cell, y + r * cell, x + c * cell + cell - 2, y + r * cell + cell - 2), fill=col)
        x += 10 * cell; k += 1


def bg():
    img = Image.new("RGBA", (W, H), NAVY)
    return img


def cover():
    img = bg(); band(img, 60); band(img, H - 60 - 9 * 15 - 15)
    dr = ImageDraw.Draw(img)
    dr.text((66, 250), "UKE 3 I ADVENT · 8.–13. DES", font=F("InstrumentSans-Bold", 30), fill=GOLD)
    dr.text((66 + 8, 310 + 8), "JUL I", font=F("EricaOne-Regular", 250), fill=hx("#08142e"))
    dr.text((66, 310), "JUL I", font=F("EricaOne-Regular", 250), fill=WHITE)
    sz = 250
    while dr.textlength("ÅLESUND", font=F("EricaOne-Regular", sz)) > W - 140: sz -= 4
    dr.text((66 + 8, 600 + 8), "ÅLESUND", font=F("EricaOne-Regular", sz), fill=hx("#08142e"))
    dr.text((66, 600), "ÅLESUND", font=F("EricaOne-Regular", sz), fill=RED)
    # stor pikselstjerne
    cells = ["....#....", "....#....", "...###...", "#########", ".#######.", "..#####..", ".###.###.", ".##...##.", ".#.....#."]
    for r, row in enumerate(cells):
        for c, ch in enumerate(row):
            if ch == "#": dr.rectangle((730 + c * 30, 290 + r * 30, 730 + c * 30 + 27, 290 + r * 30 + 27), fill=GOLD)
    dr.text((66, 880), f"{len(EVS)} julearrangementer", font=F("EricaOne-Regular", 54), fill=GOLD)
    dr.text((66, 955), f"{FREE} er gratis. Sveip!", font=F("InstrumentSans-Bold", 40), fill=WHITE)
    return img


def day(sl):
    img = bg(); band(img, 40, cell=11, rows=9)
    dr = ImageDraw.Draw(img)
    dr.text((60, 190), sl["name"].upper(), font=F("EricaOne-Regular", 130 if len(sl["name"]) < 8 else 104), fill=WHITE)
    dr.text((66, 345), sl["date"].upper(), font=F("Outfit-Bold", 46), fill=RED)
    n = len(sl["items"]); rh = min(165, 830 // n); h = rh - 14; k = max(.95, min(1.12, h / 130))
    y = 440
    for i, e in enumerate(sl["items"]):
        dr.rounded_rectangle((50, y, W - 50, y + h), radius=22, fill=hx("#1d3770"))
        for x in range(66, W - 66, 22): dr.line((x, y + 8, x + 12, y + 8), fill=hx("#6f86b8"), width=3); dr.line((x, y + h - 8, x + 12, y + h - 8), fill=hx("#6f86b8"), width=3)
        mid = y + h / 2
        dr.text((84, mid), first(e), font=F("Outfit-Bold", int(52 * k)), fill=GOLD, anchor="lm")
        if extra(e): dr.text((84, mid + 34 * k), extra(e), font=F("InstrumentSans-Bold", int(22 * k)), fill=hx("#a9b8dc"), anchor="lm")
        pr = price(e); pw = 0
        if pr:
            pf = F("InstrumentSans-Bold", int(28 * k)); pw = dr.textlength(pr, font=pf) + 34 * k
            pill(dr, W - 74 - pw, mid - 27 * k, W - 74, mid + 27 * k, fill=RED if pr != "Gratis" else GOLD)
            dr.text((W - 74 - pw / 2, mid), pr, font=pf, fill=WHITE if pr != "Gratis" else NAVY, anchor="mm")
        room = W - 74 - pw - 20 - (84 + 230 * k)
        tx = 84 + 230 * k
        dr.text((tx, mid - 4 * k), fit(dr, clean(e["title"]), F("InstrumentSans-Bold", int(34 * k)), room), font=F("InstrumentSans-Bold", int(34 * k)), fill=WHITE, anchor="ls")
        dr.text((tx, mid + 8 * k), fit(dr, ven(e, sl), F("InstrumentSans-Regular", int(26 * k)), room), font=F("InstrumentSans-Regular", int(26 * k)), fill=hx("#a9b8dc"))
        y += rh
    dr.text((W // 2, 1302), "alle priser og billetter: kaskjerda.no", font=F("InstrumentSans-Bold", 28), fill=GOLD, anchor="mm")
    return img


def feature():
    img = bg(); band(img, 60); band(img, H - 60 - 9 * 15 - 15)
    dr = ImageDraw.Draw(img)
    dr.text((66, 250), "UKAS GENSER-TIPS", font=F("InstrumentSans-Bold", 32), fill=GOLD)
    dr.rounded_rectangle((50, 320, W - 50, 1010), radius=36, fill=WHITE)
    for x in range(70, W - 70, 24): dr.line((x, 340, x + 13, 340), fill=RED, width=4); dr.line((x, 990, x + 13, 990), fill=RED, width=4)
    dr.text((90, 380), "GJERMUND", font=F("EricaOne-Regular", 120), fill=NAVY)
    dr.text((90, 510), "LARSEN TRIO", font=F("EricaOne-Regular", 100), fill=RED)
    dr.text((94, 640), "Christmas Sessions", font=F("Lora-BoldItalic", 56), fill=NAVY)
    dr.text((94, 740), "Fredag 11. des. · kl. 19:00", font=F("InstrumentSans-Bold", 42), fill=NAVY)
    dr.text((94, 800), FEAT["venue"], font=F("InstrumentSans-Regular", 38), fill=hx("#4a5a80"))
    pill(dr, 94, 880, 380, 960, fill=NAVY); dr.text((237, 920), price(FEAT), font=F("Outfit-Bold", 46), fill=GOLD, anchor="mm")
    dr.text((W - 90, 920), "kaskjerda.no", font=F("InstrumentSans-Bold", 34), fill=NAVY, anchor="rm")
    return img


def slides():
    return [cover()] + [day(sl) for sl in SLIDES] + [feature()]
