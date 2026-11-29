"""«Dagens tips i Ålesund»: åpningsbilde til «I kveld»-historien (1080 × 1920), i samme stil og farger.
Antallet arrangementer kommer fra data/events.json via ikveld.plan(). Kjør: python3 dagens_tips.py [ÅÅÅÅ-MM-DD ...] """
import datetime, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from PIL import Image, ImageDraw, ImageFilter
import pages, ikveld as K
from ukepost import B, F, M, PAD, W, block, logo

H = 1920


def card(size, fill, rot, lines=True, accent="#999"):
    w, h = size
    lay = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((40, 40, 40 + w, 40 + h), radius=44, fill=fill)
    if lines:
        for i in range(3):
            y = 130 + i * 70
            d.rounded_rectangle((90, y, 90 + (w - 100) * (0.9 - i * .18), y + 30), radius=15, fill=accent + "55" if len(accent) == 7 else accent)
    return lay.rotate(rot, resample=Image.BICUBIC, expand=True)


def render(day, path):
    tip, rest = K.plan(day)
    if not tip: return False
    n = 1 + len(rest)
    colors, accent = K.DAY_STYLE[day.weekday()]
    img = K.glow_spot(K.gradient(colors), (950, 280), 260, "#ffffff", 70)
    dr = ImageDraw.Draw(img)
    dr.text((PAD, 250), f"{pages.WD[day.weekday()].upper()} {day.day}. {pages.MO[day.month - 1].upper()}", font=M(34), fill="#ffffff")
    f, s, ls = block(dr, "Dagens tips i Ålesund", B, (168, 156, 146, 136, 126), W - 2 * PAD, 2)
    y = 290
    for l in ls:
        dr.text((PAD - 8, y), l, font=f, fill="#ffffff"); y += round(s * 1.0)
    # kortstabel
    cx, cy = W // 2, 1060
    for rot, off, alpha in ((-9, (-60, 40), 110), (7, (50, 20), 160)):
        c = card((760, 520), (255, 255, 255, alpha), rot, True, colors[1])
        img.paste(c, (cx - c.width // 2 + off[0], cy - c.height // 2 + off[1]), c)
    front = Image.new("RGBA", (840, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(front)
    d.rounded_rectangle((40, 40, 800, 560), radius=44, fill="#ffffff")
    d.text((420, 150), "I KVELD", font=M(34), fill=colors[-1], anchor="mm")
    d.text((420, 290), str(n), font=B(250, 800), fill=colors[1], anchor="mm")
    d.text((420, 440), "arrangement" + ("er" if n != 1 else "") + " i byen", font=F(44, 700), fill=K.INK, anchor="mm")
    img.paste(front, (cx - 420, cy - 300), front)
    dr = ImageDraw.Draw(img)
    label = "Trykk for å se →"
    fl = B(60, 800); lw = dr.textlength(label, font=fl)
    py = 1470
    dr.rounded_rectangle(((W - lw) // 2 - 48, py - 58, (W + lw) // 2 + 48, py + 58), radius=58, fill=accent)
    dr.text((W // 2, py), label, font=fl, fill=K.INK, anchor="mm")
    im, mask = logo(64)
    img.paste(im, (PAD, 1660), mask)
    dr.text((PAD + 84, 1692), "kaskjerda.no", font=B(34, 700), fill="#ffffff", anchor="lm")
    img.save(path, optimize=True)
    return True


if __name__ == "__main__":
    days = [datetime.date.fromisoformat(a) for a in sys.argv[1:]] or [datetime.date(2026, 12, d) for d in (1, 4, 5)]
    files = []
    for d in days:
        p = HERE / f"dagens-tips-{d.isoformat()}.png"
        if render(d, p): files.append(p)
    sh = Image.new("RGB", (len(files) * 380 + 20, 700), "#222")
    for i, p in enumerate(files): sh.paste(Image.open(p).convert("RGB").resize((360, 640)), (20 + i * 380, 30))
    sh.save(HERE / "dagens-tips-oversikt.png"); print([p.name for p in files])
