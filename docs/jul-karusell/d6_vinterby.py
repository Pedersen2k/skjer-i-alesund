"""6 · Vinterby: Ålesund i snø under nordlys. Det elegante og stemningsfulle forslaget."""
from felles import *
CREAM, GOLD, MINT = hx("#f7ecd6"), hx("#f5c96a"), hx("#7fe0c8")


def sky(seed=1, h_city=300):
    img = vgrad("#06162a", "#0f4a50")
    r = random.Random(seed)
    def aur(d, s):
        for k, (col, y0) in enumerate([((90, 255, 190, 130), 260), ((150, 120, 255, 90), 330), ((90, 220, 255, 80), 210)]):
            pts = [(x * s, (y0 + 70 * math.sin(x / 190 + k * 2) + 40 * math.sin(x / 70 + k)) * s) for x in range(-20, W + 40, 20)]
            d.polygon(pts + [(W * s, (y0 + 380) * s), (0, (y0 + 380) * s)], fill=col)
    deco(img, aur, blur=38)
    def st(d, s):
        for _ in range(130):
            x, y = r.randrange(W), r.randrange(int(H * .6)); rr = r.choice((1, 1, 1.5, 2))
            d.ellipse(((x - rr) * s, (y - rr) * s, (x + rr) * s, (y + rr) * s), fill=(255, 255, 240, r.randrange(110, 255)))
        d.ellipse(((W - 230) * s, 120 * s, (W - 130) * s, 220 * s), fill=hx("#f4f1e6"))
    deco(img, st)
    def city(d, s):
        rr = random.Random(11); x = -10; base = H
        while x < W:
            bw = rr.randrange(70, 140); bh = rr.randrange(70, h_city - 60)
            col = hx("#071318"); top = base - bh
            d.rectangle((x * s, top * s, (x + bw) * s, base * s), fill=col)
            kind = rr.random()
            if kind < .45:
                d.polygon([(x * s, top * s), ((x + bw) * s, top * s), ((x + bw / 2) * s, (top - rr.randrange(40, 90)) * s)], fill=col)
            elif kind < .7:  # tårn med spir
                tw = 34; tx = x + bw / 2
                d.rectangle(((tx - tw / 2) * s, (top - 80) * s, (tx + tw / 2) * s, top * s), fill=col)
                d.polygon([((tx - tw / 2 - 4) * s, (top - 80) * s), ((tx + tw / 2 + 4) * s, (top - 80) * s), (tx * s, (top - 150) * s)], fill=col)
            # snø på taket
            d.rectangle((x * s, (top - 2) * s, (x + bw) * s, (top + 5) * s), fill=hx("#dfeaf0", 190))
            for wy in range(top + 18, base - 10, 30):
                for wx in range(int(x) + 12, int(x + bw) - 14, 26):
                    if rr.random() < .42: d.rectangle((wx * s, wy * s, (wx + 9) * s, (wy + 15) * s), fill=hx("#ffc766"))
            x += bw + rr.randrange(-6, 10)
        d.rectangle((0, (H - 74) * s, W * s, H * s), fill=hx("#071318"))
    deco(img, city)
    snow(img, 70, seed + 3, rmax=4)
    return img


def cover():
    img = sky(1); dr = ImageDraw.Draw(img)
    dr.text((66, 70), "UKE 3 I ADVENT  ·  8.–13. DESEMBER", font=F("InstrumentSans-Bold", 30), fill=MINT)
    dr.text((60, 120), "Jul i", font=F("Lora-BoldItalic", 190), fill=CREAM)
    dr.text((60, 310), "Ålesund", font=F("Gloock-Regular", 220), fill=CREAM)
    dr.text((66, 580), f"{len(EVS)} julearrangementer · {FREE} gratis", font=F("InstrumentSerif-Italic", 56), fill=GOLD)
    dr.text((66, 1312), "sveip for uka dag for dag", font=F("InstrumentSans-Bold", 30), fill=CREAM); arrow(dr, 640, 1326, CREAM)
    return img


def day(sl):
    img = sky(2, 200); dr = ImageDraw.Draw(img)
    dr.text((66, 66), sl["date"].upper(), font=F("InstrumentSans-Bold", 30), fill=MINT)
    dr.text((60, 100), sl["name"], font=F("Gloock-Regular", 150), fill=CREAM)
    y = 320
    for e in sl["items"]:
        dr.text((66, y + 48), first(e), font=F("Gloock-Regular", 56), fill=GOLD, anchor="lm")
        pr = price(e); pw = 0
        if pr:
            pf = F("InstrumentSans-Bold", 28); pw = dr.textlength(pr, font=pf)
            dr.text((W - 66, y + 48), pr, font=pf, fill=MINT if pr == "Gratis" else CREAM, anchor="rm")
        room = W - 66 - pw - 40 - 300
        dr.text((300, y + 40), fit(dr, clean(e["title"]), F("InstrumentSans-Bold", 36), room), font=F("InstrumentSans-Bold", 36), fill=CREAM, anchor="ls")
        dr.text((300, y + 52), fit(dr, ven(e, sl), F("InstrumentSans-Regular", 27), room), font=F("InstrumentSans-Regular", 27), fill=hx("#9fc4c4"))
        dr.line((66, y + 112, W - 66, y + 112), fill=hx("#ffffff", 40), width=2)
        y += 132
    return img


def feature():
    img = sky(3); dr = ImageDraw.Draw(img)
    dr.text((66, 70), "UKAS ANBEFALING", font=F("InstrumentSans-Bold", 30), fill=MINT)
    dr.text((60, 130), "Gjermund", font=F("Gloock-Regular", 160), fill=CREAM)
    dr.text((60, 300), "Larsen trio", font=F("Gloock-Regular", 160), fill=CREAM)
    dr.text((66, 490), "Christmas Sessions", font=F("Lora-BoldItalic", 70), fill=GOLD)
    dr.text((66, 610), "Fredag 11. desember · kl. 19:00", font=F("InstrumentSans-Bold", 40), fill=CREAM)
    dr.text((66, 670), f"{FEAT['venue']} · {price(FEAT)}", font=F("InstrumentSans-Regular", 38), fill=hx("#9fc4c4"))
    dr.text((66, 1312), "kaskjerda.no", font=F("InstrumentSans-Bold", 30), fill=CREAM)
    return img


def slides():
    return [cover()] + [day(sl) for sl in SLIDES] + [feature()]
