"""4 · Julehilsen: frimerker, poststempel og postkort på krem papir. Nostalgisk, men skarpt."""
from felles import *
PAPER, INK, RED, GREEN, BLUE = hx("#f4e9d3"), hx("#2a2320"), hx("#b3202f"), hx("#1f5d46"), hx("#25477b")


def base():
    img = Image.new("RGBA", (W, H), PAPER); paper_noise(img, 30)
    def f(d, s):
        n = 0
        for x in range(-60, W + 60, 54):  # luftpost-kant
            c = RED if n % 2 == 0 else BLUE; n += 1
            d.polygon([(x * s, 0), ((x + 40) * s, 0), ((x + 12) * s, 26 * s), ((x - 28) * s, 26 * s)], fill=c)
            d.polygon([(x * s, H * s), ((x + 40) * s, H * s), ((x + 12) * s, (H - 26) * s), ((x - 28) * s, (H - 26) * s)], fill=c)
        d.rectangle((0, 26 * s, 0, 26 * s), fill=None)
    deco(img, f); return img


def stamp(img, x, y, w, h, fill, label, sub, fg=PAPER, num=None, rot=0):
    pad = 30
    lay = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    big = Image.new("RGBA", (lay.width * 2, lay.height * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(big); s = 2
    d.rectangle((pad * s, pad * s, (pad + w) * s, (pad + h) * s), fill=hx("#fffaf0"))
    for i in range(0, w + 1, 22):
        for yy in (pad, pad + h):
            d.ellipse(((pad + i - 9) * s, (yy - 9) * s, (pad + i + 9) * s, (yy + 9) * s), fill=(0, 0, 0, 0)); 
    d.rectangle(((pad + 16) * s, (pad + 16) * s, (pad + w - 16) * s, (pad + h - 16) * s), fill=fill)
    big = big.resize(lay.size, Image.LANCZOS)
    # perforering: klipp halvsirkler
    m = Image.new("L", lay.size, 255); md = ImageDraw.Draw(m)
    for i in range(0, w + 1, 22):
        for yy in (pad, pad + h):
            md.ellipse((pad + i - 8, yy - 8, pad + i + 8, yy + 8), fill=0)
    for j in range(0, h + 1, 22):
        for xx in (pad, pad + w):
            md.ellipse((xx - 8, pad + j - 8, xx + 8, pad + j + 8), fill=0)
    big.putalpha(ImageChops.multiply(big.split()[3], m))
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); sh.paste((60, 40, 20, 70), (4, 6), big.split()[3])
    out = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)), big)
    td = ImageDraw.Draw(out)
    cx = pad + w / 2
    if num is not None:
        td.text((cx, pad + h * .46), num, font=F("Gloock-Regular", int(h * .5)), fill=fg, anchor="mm")
        td.text((cx, pad + h * .8), label, font=F("InstrumentSans-Bold", 24), fill=fg, anchor="mm")
    else:
        td.text((cx, pad + h * .42), label, font=F("Gloock-Regular", int(h * .22)), fill=fg, anchor="mm")
        td.text((cx, pad + h * .72), sub, font=F("InstrumentSans-Bold", 24), fill=fg, anchor="mm")
    if rot: out = out.rotate(rot, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(out, (int(x - pad - (out.width - lay.width) / 2), int(y - pad - (out.height - lay.height) / 2)))


def postmark(img, cx, cy, text, rot=-12):
    lay = Image.new("RGBA", (440, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = hx("#2a2320", 190)
    d.ellipse((10, 20, 190, 200), outline=c, width=5)
    d.ellipse((24, 34, 176, 186), outline=c, width=2)
    d.text((100, 92), "ÅLESUND", font=F("IBMPlexSerif-Bold", 22), fill=c, anchor="mm")
    d.text((100, 124), text, font=F("IBMPlexSerif-Bold", 22), fill=c, anchor="mm")
    for k in range(5):
        d.line([(200 + i * 6, 70 + k * 20 + (6 if (i // 3) % 2 else -6)) for i in range(40)], fill=c, width=4)
    lay = lay.rotate(rot, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))


def cover():
    img = base(); dr = ImageDraw.Draw(img)
    dr.text((66, 80), "POSTKORT · UKE 3 I ADVENT", font=F("JetBrainsMono-Bold", 28), fill=RED)
    dr.text((60, 150), "Julehilsen", font=F("IBMPlexSerif-Bold", 120), fill=INK)
    dr.text((60, 290), "fra Ålesund", font=F("Lora-BoldItalic", 120), fill=GREEN)
    dr.text((66, 450), "Kjære deg,", font=F("JetBrainsMono-Bold", 36), fill=INK)
    for i, l in enumerate([f"her er uka: {len(EVS)} julearrangementer,", f"{FREE} av dem er gratis. Sveip for å", "lese hele brevet."]):
        dr.text((66, 510 + i * 52), l, font=F("JetBrainsMono-Regular" if False else "JetBrainsMono-Regular", 36), fill=INK)
    stamp(img, 650, 640, 330, 380, GREEN, "JUL", "ÅLESUND 2026", num=None, rot=4)
    postmark(img, 770, 770, "8.–13.12")
    cols = [RED, GREEN, BLUE]
    for i, d_ in enumerate(DAYS):
        stamp(img, 66 + i * 170, 1050 + (i % 2) * 20, 140, 170, cols[i % 3], dayname(d_)[:3].upper(), "", num=str(d_.day), rot=[-3, 2, -2, 3, -1, 2][i])
    dr = ImageDraw.Draw(img)
    dr.text((66, 1260), "kaskjerda.no", font=F("JetBrainsMono-Bold", 30), fill=INK); arrow(dr, 900, 1276, INK)
    return img


def day(sl):
    img = base(); dr = ImageDraw.Draw(img)
    dr.text((66, 80), sl["long"], font=F("IBMPlexSerif-Bold", 62), fill=INK)
    dr.text((66, 176), "Dette skjer" + (f" ({sl['date'].split(' · ')[1]})" if " · " in sl["date"] else "") + ":", font=F("Lora-BoldItalic", 44), fill=GREEN)
    stamp(img, 820, 80, 150, 180, RED, sl["short"], "", num=str(sl["d"].day), rot=3)
    y = 300
    for e in sl["items"]:
        dr.text((66, y), first(e), font=F("JetBrainsMono-Bold", 44), fill=RED)
        pr = price(e) or "–"
        dr.text((W - 66, y), pr, font=F("JetBrainsMono-Bold", 36), fill=GREEN if pr == "Gratis" else INK, anchor="ra")
        t = fit(dr, clean(e["title"]), F("IBMPlexSerif-Bold", 34), 470)
        dr.text((290, y - 2), t, font=F("IBMPlexSerif-Bold", 34), fill=INK)
        dr.text((290, y + 48), fit(dr, ven(e, sl) + (("  " + extra(e)) if extra(e) else ""), F("IBMPlexSerif-Regular", 28), 700), font=F("IBMPlexSerif-Regular", 28), fill=hx("#6b5a4a"))
        dr.line((66, y + 100, W - 66, y + 100), fill=hx("#2a2320", 70), width=2)
        y += 140
    postmark(img, 850, 1230, f"{sl['d'].day}.12", rot=8)
    return img


def feature():
    img = base(); dr = ImageDraw.Draw(img)
    dr.text((66, 80), "ANBEFALT PÅ POSTKORTET", font=F("JetBrainsMono-Bold", 28), fill=RED)
    def f(d, s):
        d.rounded_rectangle((66 * s, 150 * s, 1014 * s, 1130 * s), radius=10 * s, fill=hx("#fffaf0"), outline=hx("#cdb994"), width=3 * s)
        d.line((560 * s, 190 * s, 560 * s, 1090 * s), fill=hx("#cdb994"), width=2 * s)
    deco(img, f); dr = ImageDraw.Draw(img)
    dr.text((110, 190), "Gjermund", font=F("IBMPlexSerif-Bold", 70), fill=INK)
    dr.text((110, 275), "Larsen trio", font=F("IBMPlexSerif-Bold", 70), fill=INK)
    dr.text((110, 380), "Christmas", font=F("Lora-BoldItalic", 50), fill=GREEN)
    dr.text((110, 440), "Sessions", font=F("Lora-BoldItalic", 50), fill=GREEN)
    for i, l in enumerate(["Fredag 11. des.", "kl. 19:00", FEAT["venue"], "", price(FEAT)]):
        dr.text((110, 560 + i * 62), l, font=F("JetBrainsMono-Bold" if i in (0, 1, 4) else "JetBrainsMono-Regular", 38), fill=RED if i == 4 else INK)
    for i in range(5): dr.line((600, 560 + i * 70, 980, 560 + i * 70), fill=hx("#2a2320", 120), width=2)
    dr.text((600, 520), "Til: deg", font=F("NothingYouCouldDo-Regular", 56), fill=hx("#25477b"))
    stamp(img, 800, 250, 190, 230, RED, "JUL", "", num="19", rot=3); postmark(img, 760, 330, "11.12")
    dr = ImageDraw.Draw(img)
    dr.text((540, 1210), "Billetter og alt annet som skjer: kaskjerda.no", font=F("JetBrainsMono-Bold", 28), fill=INK, anchor="mm")
    return img


def slides():
    return [cover()] + [day(sl) for sl in SLIDES] + [feature()]
