"""F «Tegneserie»: Ben-Day-prikker, tykke svarte streker, snakkebobler og eksplosjoner. Hver dag er en tegneserieside."""
from felles import *

INK = "#111111"
DAYC = {4: ("#ff3b6b", "#ffe14a"), 5: ("#ffe14a", "#2fc4ff"), 6: ("#2fc4ff", "#ff7a2f")}  # bakgrunn, aksent
M = 54
CAP = 7


def dots(img, color, region=None, step=26, rmax=9, mode="radial", center=(0, 0)):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = region or (0, 0, W, H)
    for j, y in enumerate(range(y0, y1, step)):
        for x in range(x0 + (step // 2 if j % 2 else 0), x1, step):
            if mode == "radial":
                k = min(1, math.hypot(x - center[0], y - center[1]) / 900)
            else:
                k = (y - y0) / max(1, y1 - y0)
            r = rmax * k
            if r > 1:
                d.ellipse((x - r, y - r, x + r, y + r), fill=color)
    img.alpha_composite(lay)


def burst(d, c, r1, r2, n, fill, outline=INK, w=8, rot=0):
    pts = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180 / n)
        r = r1 if i % 2 == 0 else r2
        pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline, width=w)


def comic_bg(c1, c2):
    img = Image.new("RGBA", (W, H), hexrgb(c1) + (255,))
    dots(img, hexrgb(c2) + (110,), center=(W, 0))
    return img


def cover(evs, s, e):
    img = comic_bg("#ffe14a", "#ff3b6b")
    d = ImageDraw.Draw(img)
    # stråler
    for i in range(0, 36, 2):
        a0, a1 = math.radians(i * 10), math.radians(i * 10 + 10)
        d.polygon([(W / 2, 600), (W / 2 + 1500 * math.cos(a0), 600 + 1500 * math.sin(a0)), (W / 2 + 1500 * math.cos(a1), 600 + 1500 * math.sin(a1))], fill=(255, 255, 255, 90))
    burst(d, (W / 2 + 14, 614), 500, 395, 14, INK, INK, 0, 4)
    burst(d, (W / 2, 600), 500, 395, 14, "#ff3b6b", INK, 10, 4)
    f, sz = fit_font(d, "HELGA!", ERICA, 720, start=300)
    for off in (10, 0):
        d.text((W / 2 + off, 520 + off), "HELGA!", font=f, fill=INK if off else "#ffffff", anchor="mm", stroke_width=0 if off else 0)
    d.text((W / 2, 690), f"{s.day}.–{e.day}. DES", font=F(ERICA, 96), fill="#ffe14a", anchor="mm", stroke_width=7, stroke_fill=INK)
    # caption
    d.rectangle((M, 56, 640, 160), fill="#ffffff", outline=INK, width=8)
    d.text((M + 24, 108), "I DENNE EPISODEN …", font=F(BIG, 54), fill=INK, anchor="lm")
    d.rectangle((M + 590, H - 250, W - M, H - 70), fill="#ffffff", outline=INK, width=8)
    d.text((M + 614, H - 160), f"{len(evs)} ting skjer\ni Ålesund!", font=F(BRI, 42), fill=INK, anchor="lm")
    c = counts(evs)
    for i in range(3):
        dd = s + datetime.timedelta(days=i)
        bx = M + i * 190
        d.rounded_rectangle((bx, H - 250, bx + 170, H - 70), radius=18, fill=DAYC[dd.day][1] if i != 1 else "#2fc4ff", outline=INK, width=7)
        d.text((bx + 85, H - 205), dayname(dd)[:3].upper(), font=F(BIG, 46), fill=INK, anchor="mm")
        d.text((bx + 85, H - 130), str(c.get(dd.isoformat(), 0)), font=F(ERICA, 70), fill=INK, anchor="mm")
    return img


def bubble(img, box, tail, fill="#ffffff", w=7):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=36, fill=INK)
    d.polygon([(tail[0][0] + 6, tail[0][1] + 6), (tail[1][0] + 6, tail[1][1] + 6), (tail[2][0] + 6, tail[2][1] + 6)], fill=INK)
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    d.polygon(tail, fill=INK)
    d.rounded_rectangle(box, radius=34, fill=fill, outline=INK, width=w)
    d.polygon(tail[:3], fill=fill)
    d.line([tail[0], tail[1]], fill=INK, width=w)
    d.line([tail[1], tail[2]], fill=INK, width=w)
    # dekk skjøten
    mx = (tail[0][0] + tail[2][0]) / 2
    d.line([tail[0], tail[2]], fill=fill, width=w + 2)


def day_slide(d_, items, part, parts):
    bg, ac = DAYC[d_.day]
    img = comic_bg(bg, "#ffffff" if d_.day != 5 else "#ff7a2f")
    d = ImageDraw.Draw(img)
    name = dayname(d_).upper() + "!"
    f, sz = fit_font(d, name, ERICA, 700, start=210)
    burst(d, (W - 190, 150), 190, 130, 12, ac, INK, 8, 10)
    d.text((W - 190, 148), f"{d_.day}.{d_.month}", font=F(ERICA, 70), fill=INK, anchor="mm")
    # tittelboks
    tb = (M, 50, M + tw(d, name, f) + 60, 50 + int(sz * 1.15) + 20)
    d.rectangle((tb[0] + 10, tb[1] + 10, tb[2] + 10, tb[3] + 10), fill=INK)
    d.rectangle(tb, fill="#ffffff", outline=INK, width=8)
    d.text((tb[0] + 30, tb[1] + 14), name, font=f, fill=INK)
    if parts > 1:
        d.text((M, tb[3] + 28), f"SIDE {part} AV {parts} →" if part < parts else f"SIDE {part} AV {parts}", font=F(BIG, 44), fill=INK)
    y = tb[3] + 92
    rh = (H - y - 100) / len(items)
    k = min(rh / 136, 1.1)
    for i, e in enumerate(items):
        left = i % 2 == 0
        x0, x1 = (M, W - M - 90) if left else (M + 90, W - M)
        by0, by1 = y + 6, y + rh - 22
        mid = (by0 + by1) / 2
        tail = ([(x1 - 80, by1 - 8), (x1 + 60, by1 + 14), (x1 - 20, by1 - 8)] if left else [(x0 + 20, by1 - 8), (x0 - 60, by1 + 14), (x0 + 80, by1 - 8)])
        bubble(img, (x0, by0, x1, by1), tail)
        d = ImageDraw.Draw(img)
        ti = first_time(e) or "HELE DAGEN"
        # tid som «lydeffekt»
        tx = x0 + 34
        tf = F(ERICA, int(44 * k)) if first_time(e) else F(BIG, int(44 * k))
        d.text((tx, mid - (10 if more_times(e) else 0)), ti, font=tf, fill=ac if False else "#e8213f", anchor="lm", stroke_width=0)
        if more_times(e):
            d.text((tx, mid + 34 * k), "+ " + more_times(e), font=F(BIG, 30), fill=INK, anchor="lm")
        tw0 = x0 + 34 + (tw(d, "00:00", F(ERICA, int(44 * k))) if first_time(e) else tw(d, "HELE DAGEN", tf)) + 36
        pr = price(e)
        pw = 0
        if pr:
            pf = F(BIG, int(50 * k))
            pw = tw(d, pr.upper(), pf) + 34
            pb = (x1 - 20 - pw, mid - 30 * k, x1 - 20, mid + 30 * k)
            d.rounded_rectangle(pb, radius=14, fill="#ffe14a" if pr != "Gratis" else "#3ddc6b", outline=INK, width=5)
            d.text(((pb[0] + pb[2]) / 2, mid + 1), pr.upper(), font=pf, fill=INK, anchor="mm")
        room = x1 - 24 - tw0 - pw - 12
        ft, fv = F(BRI, int(34 * k)), F(INS, int(23 * k))
        d.text((tw0, mid - 6 * k), fit(d, no_emoji(e["title"]), ft, room), font=ft, fill=INK, anchor="ls")
        d.text((tw0, mid + 6 * k), fit(d, e["venue"], fv, room), font=fv, fill="#444", anchor="lt")
        y += rh
    d.rectangle((0, H - 70, W, H), fill=INK)
    d.text((W / 2, H - 35), "FORTSETTELSE FØLGER …  ·  kaskjerda.no" if part < parts or d_.day < 6 else "kaskjerda.no", font=F(BIG, 40), fill="#ffe14a", anchor="mm")
    return img


def outro(evs, s, e):
    img = comic_bg("#2fc4ff", "#ffffff")
    d = ImageDraw.Draw(img)
    burst(d, (W / 2, 560), 560, 440, 16, "#ffe14a", INK, 10, 0)
    for i, (w, c) in enumerate(zip(["LAGRE!", "SEND!", "GÅ UT!"], ["#ff3b6b", "#ffffff", "#2fc4ff"])):
        f = fit_font(d, w, ERICA, 700, start=190)[0]
        d.text((W / 2 + 8, 360 + i * 200 + 8), w, font=f, fill=INK, anchor="mm")
        d.text((W / 2, 360 + i * 200), w, font=f, fill=c, anchor="mm", stroke_width=8, stroke_fill=INK)
    d.rectangle((M, H - 250, W - M, H - 80), fill="#ffffff", outline=INK, width=8)
    d.text((W / 2, H - 165), "kaskjerda.no", font=F(ERICA, 96), fill=INK, anchor="mm")
    return img


def slides(evs, s, e):
    out = [("forside", cover(evs, s, e))]
    for d, items in days_of(evs, s, e):
        ch = chunks(items, CAP)
        for i, c in enumerate(ch, 1):
            out.append((f"{dayname(d)}-{i}", day_slide(d, c, i, len(ch))))
    out.append(("slutt", outro(evs, s, e)))
    return out
