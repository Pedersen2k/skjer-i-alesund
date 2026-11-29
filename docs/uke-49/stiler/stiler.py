"""Stilprøver for karuseller og reels, med ekte arrangementer fra data/events.json (uke 49).
Kjør: python3 docs/uke-49/stiler/stiler.py [panoramamappe]   (panoramamappe = bilder fra scripts/panorama.py --bilder)"""
import datetime, math, random, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "docs/uke-49")); sys.path.insert(0, str(ROOT / "docs/advent-forslag"))
from PIL import Image, ImageDraw, ImageFilter
import pages, ukepost as U
from ukepost import B, F, M, block, wrap, logo, footer
from helgepost import fit
import julekonsert_guide as J

W, H = 1080, 1350
INK, CREAM = "#0f1a1f", "#f6ecd6"
con, shows = J.load(datetime.date(2026, 12, 1), datetime.date(2026, 12, 6))
events = J.json.load(open(ROOT / "data/events.json")); events = events.get("events", events)
occ = [o for o in pages.occurrences(events, datetime.date(2026, 12, 4), datetime.date(2026, 12, 6)) if U.ok(o)]
def day(d): return sorted([o for o in occ if o["date"] == d and o.get("time")], key=lambda o: o["time"])
def dd(o): return datetime.date.fromisoformat(o["date"])
def price(o): return J.pr(o)
def wdn(o): return pages.WD[dd(o).weekday()]
def canvas(bg, h=H):
    im = Image.new("RGB", (W, h), bg); return im, ImageDraw.Draw(im)
def tfit(d, text, mk, sizes, width, lines=2):
    f, s, ls = block(d, text, mk, sizes, width, lines); return f, s, ls
def save(im, name): im.save(HERE / name, optimize=True)


# ---- KARUSELL 1: Plakat -------------------------------------------------------------------------------
def plakat():
    im, d = canvas("#f1ede2")
    d.rectangle((36, 36, W - 36, H - 36), outline=INK, width=8)
    d.text((W // 2, 640), str(len(con)), font=B(820, 800), fill="#ff5a3c", anchor="mm")
    d.text((72, 120), "UKE 49 · 1.–6. DES", font=M(40), fill=INK)
    d.text((72, 1010), "julekonserter", font=B(112, 800), fill=INK)
    d.text((72, 1140), "denne uka i Ålesund", font=B(64, 700), fill=INK)
    d.ellipse((780, 90, 1000, 310), fill="#ffd23c", outline=INK, width=8)
    d.text((890, 200), "fra\ngratis", font=B(52, 800), fill=INK, anchor="mm", align="center")
    save(im, "karusell-1-plakat-a.png")
    im, d = canvas("#ffd23c")
    d.rectangle((36, 36, W - 36, H - 36), outline=INK, width=8)
    rows = con[:6]
    y = 90
    for o in rows:
        d.line((72, y, W - 72, y), fill=INK, width=6)
        d.text((72, y + 24), pages.WD_SHORT[dd(o).weekday()].upper(), font=B(84, 800), fill=INK)
        f, s, ls = tfit(d, o["title"], B, (44, 40, 36), 480, 2)
        for i, l in enumerate(ls): d.text((330, y + 24 + i * 46), l, font=f, fill=INK)
        d.text((330, y + 24 + 46 * len(ls)), f"{J.tm(o)} · {o['venue']}"[:34], font=F(28, 700), fill="#5a3a00")
        pt = "GRATIS" if o.get("priceMin") == 0 else (f"{o['priceMin']},-" if o.get("priceMin") is not None else "?")
        d.rounded_rectangle((830, y + 30, W - 72, y + 120), 14, fill=INK)
        d.text(((830 + W - 72) // 2, y + 75), pt, font=B(40, 800), fill="#ffd23c", anchor="mm")
        y += 190
    d.line((72, y, W - 72, y), fill=INK, width=6)
    d.text((72, 1240), "kaskjerda.no", font=B(52, 800), fill=INK)
    save(im, "karusell-1-plakat-b.png")


# ---- KARUSELL 2: Kvittering ---------------------------------------------------------------------------
def kvittering():
    def paper(d, im, x0, y0, x1, y1):
        d.rectangle((x0, y0, x1, y1), fill="#fbf8f0")
        for x in range(x0, x1, 28):
            d.polygon([(x, y1), (x + 14, y1 + 18), (x + 28, y1)], fill="#fbf8f0")
            d.polygon([(x, y0), (x + 14, y0 - 18), (x + 28, y0)], fill="#fbf8f0")
    for n, (rows, head) in enumerate(((con[:4], True), (con, False))):
        im, d = canvas("#ff6b4a")
        paper(d, im, 110, 90, W - 110, H - 130)
        x0, x1 = 160, W - 160
        y = 150
        d.text((W // 2, y), "KASKJERDA.NO", font=M(46, 800), fill=INK, anchor="mt"); y += 70
        d.text((W // 2, y), "KVITTERING · JULEKONSERT-UKA", font=M(30, 700), fill=INK, anchor="mt"); y += 50
        d.text((W // 2, y), "TIR 1. DES – SØN 6. DES", font=M(28), fill="#555", anchor="mt"); y += 60
        d.line((x0, y, x1, y), fill=INK, width=3); y += 30
        step = 70 if head else 74
        for o in rows:
            nm = fit(d, f"1 x {pages.short_name(o['title'], 26)}", M(30, 700), 520)
            d.text((x0, y), nm, font=M(30, 700), fill=INK)
            p = "0,-" if o.get("priceMin") == 0 else (f"{o['priceMin']},-" if o.get("priceMin") is not None else "???")
            d.text((x1, y), p, font=M(30, 700), fill=INK, anchor="ra")
            d.text((x0 + 30, y + 36), f"{pages.WD_SHORT[dd(o).weekday()]} {dd(o).day}.12 kl {J.tm(o)}, {o['venue']}"[:44], font=M(22), fill="#666")
            y += step
        if head:
            d.text((x0, y), "... + 5 til →", font=M(30, 700), fill="#d9552f"); y += 60
        d.line((x0, y + 10, x1, y + 10), fill=INK, width=3); y += 40
        d.text((x0, y), f"SUM  {len(con)} julekonserter", font=M(34, 800), fill=INK); y += 52
        d.text((x1, y), "0–490 kr", font=M(34, 800), fill=INK, anchor="ra"); y += 80
        yy = H - 230 if not head else min(y + 20, H - 300)
        d.text((W // 2, yy), "TAKK FOR BESØKET!  ♥", font=M(28, 700), fill=INK, anchor="mt")
        d.text((W // 2, yy + 44), "lagre kvitteringen", font=M(24), fill="#666", anchor="mt")
        save(im, f"karusell-2-kvittering-{'a' if head else 'b'}.png")


# ---- KARUSELL 3: Hva velger du? -----------------------------------------------------------------------
def versus():
    a = next(o for o in day("2026-12-04") if "SKRUK" in o["title"])
    b = next(o for o in day("2026-12-04") if "Karaoke" in o["title"])
    im, d = canvas("#10222b")
    d.rectangle((0, 0, W // 2, H), fill="#ff6b4a"); d.rectangle((W // 2, 0, W, H), fill="#3fb6c4")
    d.text((W // 2, 130), "FREDAG 4. DES", font=M(40), fill=INK, anchor="mm")
    d.text((W // 2, 220), "Hva velger du?", font=B(100, 800), fill=INK, anchor="mm")
    for o, x, tag, col in ((a, 0, "A", "#ff6b4a"), (b, W // 2, "B", "#3fb6c4")):
        cx = x + W // 4
        d.text((cx, 480), tag, font=B(300, 800), fill=INK, anchor="mm")
        f, s, ls = tfit(d, pages.short_name(o["title"], 24) if "SKRUK" not in o["title"] else "SKRUK: Medan vi ventar", B, (56, 50, 46), 440, 3)
        for i, l in enumerate(ls): d.text((cx, 720 + i * round(s * 1.05)), l, font=f, fill=INK, anchor="mt")
        d.text((cx, 960), f"kl. {J.tm(o)}", font=M(40), fill=INK, anchor="mt")
        d.text((cx, 1020), o["venue"], font=F(34, 700), fill=INK, anchor="mt")
        d.rounded_rectangle((cx - 120, 1090, cx + 120, 1170), 40, fill=INK)
        d.text((cx, 1130), price(o), font=B(44, 800), fill="#ffd23c", anchor="mm")
    d.ellipse((W // 2 - 70, 560, W // 2 + 70, 700), fill="#ffd23c", outline=INK, width=6)
    d.text((W // 2, 630), "VS", font=B(70, 800), fill=INK, anchor="mm")
    d.text((W // 2, 1270), "Svar A eller B i kommentarfeltet 👇".replace("👇", "↓"), font=F(38, 700), fill=CREAM, anchor="mm")
    save(im, "karusell-3-avstemning-a.png")
    im, d = canvas("#10222b")
    d.text((72, 120), "FREDAG 4. DES", font=M(36), fill="#ffd23c")
    d.text((72, 170), "Har du ikke bestemt deg?", font=B(66, 800), fill=CREAM)
    y = 350
    for o in day("2026-12-04")[:6]:
        d.rounded_rectangle((72, y, W - 72, y + 122), 26, fill="#1b3340")
        d.text((110, y + 61), J.tm(o), font=M(44, 800), fill="#ffd23c", anchor="lm")
        d.text((290, y + 61), fit(d, pages.short_name(o["title"], 30), B(38, 700), 520), font=B(38, 700), fill=CREAM, anchor="lm")
        d.text((W - 100, y + 61), price(o).replace("pris hos arrangør", "?"), font=F(30, 700), fill="#9fc3cf", anchor="rm")
        y += 140
    footer(im, d, H - 56, CREAM, "kaskjerda.no/denne-helgen", "#9fc3cf")
    save(im, "karusell-3-avstemning-b.png")


# ---- KARUSELL 4: Tidslinje ----------------------------------------------------------------------------
def tidslinje():
    evs = day("2026-12-04")
    seen, rows = set(), []
    for o in evs:
        if o["title"] in seen: continue
        seen.add(o["title"]); rows.append(o)
    for n, (hd, r) in enumerate((("Fredag", rows[:3]), ("fra kl. 18", rows[:7]))):
        im, d = canvas("#0b1730")
        for i in range(0, H, 6): d.line((0, i, W, i), fill="#0b1730")
        if n == 0:
            d.text((72, 110), "4. DESEMBER", font=M(40), fill="#7fd1ff")
            d.text((66, 160), "Fredag", font=B(230, 800), fill="#ffffff")
            d.text((72, 410), "i Ålesund, time for time", font=F(50, 600), fill="#9bb7d9")
            r = rows[:5]; top = 540; step = 128
        else:
            d.text((72, 100), "FREDAG 4. DES", font=M(34), fill="#7fd1ff")
            top = 190; step = 138; r = rows[:7]
        d.line((236, top - 20, 236, top + step * len(r) - 40), fill="#2c4a7a", width=6)
        for i, o in enumerate(r):
            y = top + i * step
            d.text((72, y + 30), J.tm(o), font=M(38, 800), fill="#ffffff", anchor="lm")
            d.ellipse((222, y + 16, 250, y + 44), fill="#ffd23c", outline="#0b1730", width=5)
            f, s, ls = tfit(d, pages.short_name(o["title"], 30), B, (46, 42, 38), W - 310 - 72, 1)
            d.text((296, y + 14), ls[0], font=f, fill="#ffffff")
            d.text((296, y + 14 + round(s * 1.1)), fit(d, f"{o['venue']} · {price(o)}", F(28, 600), W - 296 - 72), font=F(28, 600), fill="#9bb7d9")
        footer(im, d, H - 56, "#ffffff", "", "#9bb7d9")
        save(im, f"karusell-4-tidslinje-{'a' if n == 0 else 'b'}.png")


# ---- KARUSELL 5: Flimmer ------------------------------------------------------------------------------
def flimmer():
    import reel as R
    R.IGNITE = -1
    def mascot(h):
        big = R.BG.copy(); d = ImageDraw.Draw(big); g = R.Gl()
        R.snow(d, 1.0); cx, by = R.flimmer(d, g, 1.0)
        big = g.apply(big)
        return big.crop((0, 1920 - h, W, 1920))
    im = mascot(H); d = ImageDraw.Draw(im)
    d.text((W // 2, 130), "UKE 49 · JULEKONSERTER", font=M(36), fill=R.GOLD, anchor="mt")
    f, s, ls = block(d, "Hvilken julekonsert tar du?", B, (120, 108, 96), W - 140, 3)
    for i, l in enumerate(ls): d.text((W // 2, 200 + i * round(s * 1.04)), l, font=f, fill="#ffffff", anchor="mt")
    by0 = 900
    f, _, ls2 = block(d, f"{len(con)} stykker! Jeg har sjekket prisene for deg.", F, (50, 46), 590, 3)
    hh = len(ls2) * 56 + 56
    d.rounded_rectangle((355, by0, 1020, by0 + hh), 40, fill="#ffffff")
    d.polygon([(358, by0 + hh - 70), (358, by0 + hh - 14), (292, by0 + hh + 18)], fill="#ffffff")
    for i, l in enumerate(ls2): d.text((388, by0 + 28 + i * 56), l, font=f, fill=(46, 22, 76))
    save(im, "karusell-5-flimmer-a.png")
    im = mascot(H); d = ImageDraw.Draw(im)
    d.text((72, 120), "FLIMMERS TIPS · SØNDAG 6. DES", font=M(34), fill=R.GOLD)
    y = 200
    for o in [o for o in con if o["date"] == "2026-12-06"]:
        d.rounded_rectangle((72, y, W - 72, y + 170), 34, fill="#ffffff")
        d.text((108, y + 24), f"KL. {J.tm(o)}", font=M(30), fill="#d9552f")
        f, s, ls = block(d, o["title"], B, (46, 42, 38), W - 216, 1)
        d.text((108, y + 66), ls[0], font=f, fill=(46, 22, 76))
        d.text((108, y + 120), fit(d, f"{o['venue']} · {price(o)}", F(30, 600), W - 216), font=F(30, 600), fill="#5a4670")
        y += 190
    save(im, "karusell-5-flimmer-b.png")


def sheet(files, out, cols, tw=360):
    th = round(tw * 1.25)
    rows = (len(files) + cols - 1) // cols
    s = Image.new("RGB", (cols * tw + (cols + 1) * 16, rows * th + (rows + 1) * 16), "#222")
    for i, f in enumerate(files):
        s.paste(Image.open(HERE / f).convert("RGB").resize((tw, th)), (16 + (i % cols) * (tw + 16), 16 + (i // cols) * (th + 16)))
    s.save(HERE / out)


# ---- REELS --------------------------------------------------------------------------------------------
RW, RH, FPS = 1080, 1920, 24
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0, min(1, x)); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def write(name, dur, fn):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{RW}x{RH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", str(HERE / name)], stdin=subprocess.PIPE)
    for n in range(int(dur * FPS)): p.stdin.write(fn(n / FPS).tobytes())
    p.stdin.close(); p.wait()

def reel_teller(t):
    im, d = canvas("#150a30", RH)
    for y in range(RH):
        k = y / RH; d.line((0, y, RW, y), fill=(int(21 + 50 * k), int(10 + 12 * k), int(48 + 40 * k)))
    n = round(len(con) * ease(t / 1.6))
    d.text((RW // 2, 200), "DENNE UKA I ÅLESUND", font=M(40), fill="#ffcf70", anchor="mm")
    d.text((RW // 2, 620), str(n), font=B(700, 800), fill="#ffffff", anchor="mm")
    d.text((RW // 2, 1000), "julekonserter", font=B(120, 800), fill="#ffcf70", anchor="mm")
    prices = sorted(o.get("priceMin") for o in con if o.get("priceMin") is not None)
    if t > 2.0:
        a = ease((t - 2.0) / 1.5); v = round(prices[-1] * a)
        d.text((RW // 2, 1220), "fra gratis til", font=F(56, 600), fill="#d9cdee", anchor="mm")
        d.text((RW // 2, 1360), f"{v} kr", font=B(240, 800), fill="#ff8a6b", anchor="mm")
    if t > 4.0:
        d.text((RW // 2, 1620), "alle med pris på", font=F(50, 600), fill="#d9cdee", anchor="mm")
        d.text((RW // 2, 1700), "kaskjerda.no", font=B(90, 800), fill="#ffffff", anchor="mm")
    return im

KIN = [o for o in con if o["date"] in ("2026-12-01", "2026-12-04", "2026-12-05", "2026-12-06")][:6]
def reel_kinetisk(t):
    seg = 0.9; i = min(int(t / seg), len(KIN) + 1)
    if i >= len(KIN):
        im, d = canvas("#150a30", RH)
        d.text((RW // 2, 800), "Alt som skjer:", font=F(64, 600), fill="#d9cdee", anchor="mm")
        d.text((RW // 2, 940), "kaskjerda.no", font=B(130, 800), fill="#ffcf70", anchor="mm")
        return im
    o = KIN[i]; lt = t - i * seg
    col = J.DAYC[dd(o).weekday()]
    im, d = canvas(col, RH)
    s = back(lt / .3)
    d.text((72, 300), f"{wdn(o).upper()} {dd(o).day}. DES", font=M(54), fill=INK)
    f, sz, ls = block(d, o["title"], B, (210, 190, 170, 150, 130), RW - 144, 4)
    off = (1 - s) * 300
    for k, l in enumerate(ls): d.text((72 - off, 480 + k * round(sz * 1.02)), l, font=f, fill=INK)
    d.text((72, 1500), f"kl. {J.tm(o)} · {o['venue']}", font=F(48, 700), fill=INK)
    pt = "GRATIS" if o.get("priceMin") == 0 else (f"{o['priceMin']} kr" if o.get("priceMin") is not None else "pris hos arrangør")
    d.rounded_rectangle((72, 1600, 72 + d.textlength(pt, font=B(80, 800)) + 80, 1730), 40, fill=INK)
    d.text((112, 1665), pt, font=B(80, 800), fill=col, anchor="lm")
    return im

def make_pan(pdir):
    files = [pdir / f"panorama-{i}.png" for i in range(1, 11)]
    strip = Image.new("RGB", (W * len(files), H))
    for i, f in enumerate(files): strip.paste(Image.open(f).convert("RGB"), (i * W, 0))
    return strip.resize((round(strip.width * 1920 / H), 1920), Image.LANCZOS)

def main():
    plakat(); kvittering(); versus(); tidslinje(); flimmer()
    sheet(sorted(p.name for p in HERE.glob("karusell-*.png")), "oversikt-karuseller.png", 4, 300)
    write("reel-1-tellerverk.mp4", 7, reel_teller)
    write("reel-2-kinetisk.mp4", 7.2, reel_kinetisk)
    if len(sys.argv) > 1:
        pan = make_pan(Path(sys.argv[1])); total = pan.width - RW; dur = 12
        def reel_pan(t):
            x = round(total * ease(t / dur) if False else total * min(1, t / dur))
            im = pan.crop((x, 0, x + RW, RH)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((60, 70, 1020, 170), 30, fill=(10, 8, 28)); d.text((RW // 2, 120), "HELGA I ÅLESUND · 4.–6. DES", font=M(36), fill="#ffcf70", anchor="mm")
            return im
        write("reel-3-panorama.mp4", dur, reel_pan)

if __name__ == "__main__":
    main()
