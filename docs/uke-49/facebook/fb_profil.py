"""Facebook-side: forsidebilde (1640 × 624) og festet innlegg (1200 × 630) i samme nattscene som «Uka i Ålesund».
Kjør: python3 docs/uke-49/facebook/fb_profil.py"""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "uke-49" / "wow"))
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from PIL import Image, ImageDraw, ImageFilter
import wow
from ukepost import B, F, M, logo

sc, S = wow.sc, wow.S


def scene(w1, h1, moon, near=(30, 85), far_h=(22, 62)):
    wow.W, wow.SH = w1, h1
    im = wow.sky(); wow.stars(im); im = wow.aurora(im)
    cx, cy, r = sc(moon[0]), sc(moon[1]), sc(moon[2])
    g = Image.new("RGB", im.size, (0, 0, 0)); ImageDraw.Draw(g).ellipse((cx - r * 3, cy - r * 3, cx + r * 3, cy + r * 3), fill=(60, 70, 120))
    im = wow.screen(wow.screen(im, wow.blur(g, 22)), wow.blur(g, 7))
    d = ImageDraw.Draw(im); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill="#fff6dc")
    for dx, dy, rr in ((-.3, -.2, .2), (.25, .25, .15), (-.1, .4, .12)):
        d.ellipse((cx + dx * r - rr * r, cy + dy * r - rr * r, cx + dx * r + rr * r, cy + dy * r + rr * r), fill="#efe3c0")
    far = Image.new("RGBA", im.size, (0, 0, 0, 0)); wow.city(far, h1 - 22, 5, "#4a3592", False, far_h[0], far_h[1], "#a98bff")
    im = Image.alpha_composite(im.convert("RGBA"), far.filter(ImageFilter.GaussianBlur(S * .5))).convert("RGB")
    wl = wow.city(im, h1 - 2, 11, "#0e0b30", True, near[0], near[1], "#ff9a7a")
    gl = Image.new("RGB", im.size, (0, 0, 0)); gd = ImageDraw.Draw(gl)
    for x, y, c in wl: gd.ellipse((sc(x - 12), sc(y - 12), sc(x + 12), sc(y + 12)), fill=tuple(int(v * .55) for v in wow.hexrgb(c)))
    im = wow.screen(im, wow.blur(gl, 6))
    return im


def cover():
    im = scene(820, 312, (690, 62, 24), (28, 62), (16, 44))
    im = wow.lights(im, 232, 14, 1, 14)
    im = wow.snow(im)
    cx = sc(410)
    im = wow.glow_text(im, (cx, sc(30)), "Alt som skjer", B(sc(54), 800), "#ffffff", "#7ad8ff", "ma", 14)
    im = wow.glow_text(im, (cx, sc(86)), "i Ålesund", B(sc(54), 800), "#ffffff", "#ff7ad9", "ma", 14)
    im = wow.glow_text(im, (cx, sc(150)), "Konserter · standup · show · barn · med priser", F(sc(19), 700), "#ffe9c2", "#ff8a3c", "ma", 5)
    d = ImageDraw.Draw(im); d.text((cx, sc(184)), "kaskjerda.no", font=B(sc(25), 800), fill="#ffd27a", anchor="ma")
    im = im.resize((1640, 624), Image.LANCZOS); im.save(HERE / "fb-forsidebilde-1640x624.png", optimize=True)
    # forhåndsvisning: skrivebord (820 × 312, profilbilde nederst til venstre) og mobil (midten, 640 × 360)
    sm = im.resize((820, 312), Image.LANCZOS)
    mock = Image.new("RGB", (820, 312 + 150), "#18191a"); mock.paste(sm, (0, 0))
    lg, mask = logo(150); big = Image.new("L", (150, 150), 0); ImageDraw.Draw(big).ellipse((0, 0, 149, 149), fill=255)
    d = ImageDraw.Draw(mock); d.ellipse((26, 312 - 70, 26 + 158, 312 - 70 + 158), fill="#18191a")
    mock.paste(lg, (30, 312 - 66), mask)
    d.text((210, 335), "Skjer i Ålesund", font=B(34, 800), fill="#e4e6eb"); d.text((210, 380), "kaskjerda.no · Lokal nettside", font=F(20, 500), fill="#b0b3b8")
    mock.save(HERE / "fb-forsidebilde-forhandsvisning-pc.png")
    mob = im.resize((946, 360), Image.LANCZOS).crop((153, 0, 153 + 640, 360)); mob.save(HERE / "fb-forsidebilde-forhandsvisning-mobil.png")


def festet():
    w1, h1 = 600, 315
    im = scene(w1, h1, (505, 60, 22), (22, 52), (14, 36))
    im = wow.lights(im, 246, 12, 3, 10)
    im = wow.snow(im)
    d = ImageDraw.Draw(im)
    x = sc(34)
    im = wow.glow_text(im, (x, sc(22)), "Alt som skjer", B(sc(44), 800), "#ffffff", "#7ad8ff", "la", 12)
    im = wow.glow_text(im, (x, sc(68)), "i Ålesund", B(sc(44), 800), "#ffffff", "#ff7ad9", "la", 12)
    d = ImageDraw.Draw(im)
    pts = ["Konserter, standup, show og barn", "Billettpriser og lenke til arrangøren", "Oppdateres flere ganger om dagen"]
    for i, t in enumerate(pts):
        y = sc(122 + i * 25)
        d.ellipse((x, y + sc(3), x + sc(14), y + sc(17)), fill="#ffd27a")
        d.text((x + sc(24), y + sc(10)), t, font=F(sc(16), 700), fill="#ffffff", anchor="lm")
    d.text((x, sc(204)), "kaskjerda.no", font=B(sc(24), 800), fill="#ffd27a", anchor="la")
    im = im.resize((1200, 630), Image.LANCZOS); im.save(HERE / "fb-festet-innlegg-1200x630.png", optimize=True)


if __name__ == "__main__":
    cover(); festet(); print("ok")
