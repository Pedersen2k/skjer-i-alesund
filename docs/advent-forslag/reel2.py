"""Reel «Flimmer, lys nummer to» (2. søndag i advent, 6. desember): 17 sekunder, 1080×1920, 24 bilder/s.
Gjenbruker tegningene fra reel.py. Alt innhold kommer fra data/events.json (6. des.). Lyd legges på i Instagram.
Kjør: python3 reel2.py            (lager advent-reel-2.mp4)
      python3 reel2.py --stills   (lager reel2-stills.png)"""
import subprocess, sys
from pathlib import Path
import reel as R
R.IGNITE = -1                       # Flimmer og lyslenka er tent fra første bilde
from reel import *                  # noqa
from ukepost import B, F, M, block, logo  # noqa
from helgepost import fit  # noqa
IGN2 = 3.1                          # lys nummer to tennes
TITLES = [("ANDRE ADVENT · 6. DESEMBER", "Ett lys brenner …"), ("SØNDAG 6. DESEMBER", "Nå tenner vi lys nummer to!"),
          ("SØN 6. DES · KL. 18 · GRATIS", "Adventskonsert med AaUM"), ("RESTEN AV SØNDAGEN", "Flere lys i Ålesund"),
          ("OG HOS OSS", "Lys nummer to på kaskjerda.no"), ("NESTE LYS 13. DESEMBER", "Følg oss. Vi lyser opp desember.")]
LIST = [("12:00", "Førjulssøndag, Sunnmøre museum"), ("18:00", "Marie Løvås Duo, Løvenvold"), ("18:30", "Jul i nytt lys, Langevåg kyrkje")]


def bubble(sc, t):
    return ["Første lys brenner fortsatt. Er du klar for nummer to?",
            "Der ja! Nå er vi to som lyser!" if t >= IGN2 + .4 else "Nå blir det to! Hold i vinterlua!",
            "Gratis i Ålesund kirke kl. 18. Ta med deg noen!",
            "Her er mer å gjøre i kveld!",
            "Jeg lyser på kaskjerda.no også. Kom innom!",
            "Vi sees neste søndag, Ålesund!"][sc]


def render2(t, sc):
    im = BG.copy(); d = ImageDraw.Draw(im); g = Gl()
    snow(d, t); strand(d, g, t)
    if sc in (0, 1, 4, 5): wreath(d, g, t, [-1, IGN2, None, None])
    elif sc == 2: church(d, g, t)
    cx, by = flimmer(d, g, t)
    if sc in (0, 1, 4, 5):
        sparks(d, g, 540 + 330 * math.cos(math.radians(246)) * .95, 960 + 330 * .55 * math.sin(math.radians(246)) - 112, IGN2, t)
    im = g.apply(im); d = ImageDraw.Draw(im)
    local = t - BOUNDS[sc]; e = back(local / .5); dy = (1 - e) * 70
    lab, title = TITLES[sc]
    d.text((W // 2, 330 + dy), lab, font=M(46), fill=GOLD, anchor="ma")
    f, _, ls = block(d, title, B, (104, 96, 88, 80), W - 120, 2)
    y = 400 + dy
    for l in ls:
        d.text((W // 2, y), l, font=f, fill=(255, 255, 255), anchor="ma"); y += int(f.size * 1.08)
    if sc == 2: d.text((W // 2, 1235), "Ålesund kirke · gratis", font=M(42), fill=GOLD, anchor="ma")
    if sc == 3:
        for i, (tm, tx) in enumerate(LIST):
            a = back((local - .25 * i) / .5); yy = 640 + i * 190 + (1 - a) * 60
            d.rounded_rectangle((70, yy, W - 70, yy + 150), 34, fill=(255, 255, 255))
            d.text((110, yy + 75), tm, font=B(50), fill=(46, 22, 76), anchor="lm")
            ft = F(34, 700)
            d.text((292, yy + 75), fit(d, tx, ft, W - 70 - 292 - 20), font=ft, fill=(46, 22, 76), anchor="lm")
    if sc == 4: d.text((W // 2, 1250), "Alle arrangementer, med pris", font=F(40), fill=(230, 220, 255), anchor="ma")
    if sc == 5:
        lg, mask = logo(120); im.paste(lg, (210, 1205), mask); d = ImageDraw.Draw(im)
        d.text((360, 1215), "kaskjerda.no", font=B(70), fill=(255, 255, 255)); d.text((362, 1295), "lenke i bio", font=F(34), fill=(230, 220, 255))
    bp = back(local / .4) if local > 0 else 0
    by0 = 1370 + (1 - bp) * 40
    f, _, ls = block(d, bubble(sc, t), F, (50, 46, 42), 590, 3)
    hh = len(ls) * int(f.size * 1.12) + 56
    d.rounded_rectangle((355, by0, 1020, by0 + hh), 40, fill=(255, 255, 255))
    d.polygon([(358, by0 + hh - 70), (358, by0 + hh - 14), (292, by0 + hh + 18)], fill=(255, 255, 255))
    yy = by0 + 28
    for l in ls:
        d.text((388, yy), l, font=f, fill=(46, 22, 76)); yy += int(f.size * 1.12)
    return im


def frame2(t):
    sc = scene_of(t)
    for i in range(1, 6):
        b = BOUNDS[i]
        if abs(t - b) < .18:
            return Image.blend(render2(t, i - 1), render2(t, i), (t - (b - .18)) / .36)
    return render2(t, sc)


if __name__ == "__main__":
    if "--stills" in sys.argv:
        ts = (1.2, 3.3, 4.4, 6.4, 8.0, 10.5, 13.0, 16.5)
        sh = Image.new("RGB", (4 * 540, 2 * 960))
        for k, t in enumerate(ts): sh.paste(frame2(t).resize((540, 960)), ((k % 4) * 540, (k // 4) * 960))
        sh.save("reel2-stills.png"); print("stills ok")
    else:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-movflags", "+faststart", "advent-reel-2.mp4"], stdin=subprocess.PIPE)
        for n in range(int(DUR * FPS)): p.stdin.write(frame2(n / FPS).tobytes())
        p.stdin.close(); p.wait(); print("reel ok")
