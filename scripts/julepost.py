"""«Jul i Ålesund»: ukentlig Instagram-karusell med bare julearrangementene, i strikkemønster-stil (marineblå, rødt, hvitt og gull).

Bildene (1080 × 1350) lages av scripts/pages.py ved hver publisering og ligger i jul-uka/ på nettsiden. Teksten lages av
.github/workflows/julepost.yml mandag morgen og legges i et issue, så eieren får den på e-post. Alt kommer fra data/events.json
(samme julearrangementer som siden «Jul i Ålesund», se is_jul() i pages.py). Ingenting finnes på.

I sesongen (30. nov – 26. des) erstatter denne posten «Uka i Ålesund» (ukepost.py hopper da over «uka»). Færre enn MIN_EVENTS
julearrangementer den uka: ingen post.

Kjør: python3 scripts/julepost.py [fil]                       (issue-teksten)
      python3 scripts/julepost.py --bilder mappe [åååå-mm-dd]  (bare bildene, for å se på dem lokalt)
Skrifter (FONT_DIR): EricaOne-Regular.ttf til overskriftene og Figtree.ttf til resten, ellers brukes DejaVu.
"""
import datetime
import json
import math
import os
import re
import sys
from pathlib import Path

import pages
import helgepost
from helgepost import font as _font, no_emoji, fit
import ukepost

W, H = 1080, 1350
MIN_EVENTS = 6    # færre julearrangementer enn dette den uka: ingen post
MAX_SLIDES = 10   # Instagram tar 10 bilder i en karusell
CAP = 6           # flest rader på ett dagsbilde
NAVY, NAVY2, RED, WHITE, GOLD, MUTED = "#162a55", "#1d3770", "#d8323c", "#fbf6ea", "#f4c542", "#a9b8dc"
SHADOW, DASH = "#08142e", "#6f86b8"
FLAKE = ["..#...#..", "#..#.#..#", ".#..#..#.", "..#.#.#..", "###.#.###", "..#.#.#..", ".#..#..#.", "#..#.#..#", "..#...#.."]
DIAM = ["....#....", "...###...", "..#####..", ".#######.", "#########", ".#######.", "..#####..", "...###...", "....#...."]
STAR = ["....#....", "....#....", "...###...", "#########", ".#######.", "..#####..", ".###.###.", ".##...##.", ".#.....#."]


def active(today):
    """Julesesongen for ukeposten: 30. november til og med 26. desember."""
    return datetime.date(today.year, 11, 30) <= today <= datetime.date(today.year, 12, 26)


def span(today):
    """(første dag, siste dag) posten gjelder: resten av denne uka, men søndag er det neste uke. Aldri etter 26. des."""
    mon = today + datetime.timedelta(days=1) if today.weekday() == 6 else today - datetime.timedelta(days=today.weekday())
    start = max(today, mon)
    return start, min(mon + datetime.timedelta(days=6), datetime.date(mon.year, 12, 26))


# --- Skrifter ---

def ER(size):
    """Overskriftsskriften (Erica One, ikke variabel). Mangler den, brukes fet DejaVu."""
    from PIL import ImageFont
    try:
        return ImageFont.truetype(str(Path(os.environ.get("FONT_DIR", "")) / "EricaOne-Regular.ttf"), size)
    except OSError:
        return _font("Missing.ttf", size, weight=800)


def FG(size, w=600):
    return _font("Figtree.ttf", size, weight=w)


# --- Utvalg ---

def events(today):
    start, end = span(today)
    data = json.loads((pages.ROOT / "data" / "events.json").read_text())["events"]
    cfg = pages.jul_config()
    occ = pages.occurrences([e for e in data if ukepost.ok(e)], start, end)
    evs = sorted((o for o in occ if pages.is_jul(o, cfg)), key=lambda o: (o["date"], o.get("time") or "99"))
    return start, end, evs


def will_post(today):
    return active(today) and len(events(today)[2]) >= MIN_EVENTS


def groups(evs):
    """Dagene som egne bilder: små dager som følger på hverandre slås sammen (høyst `limit` rader), store deles. Høyst MAX_SLIDES i alt."""
    by = {}
    for o in evs:
        by.setdefault(o["date"], []).append(o)
    days = sorted(by)
    for limit in (3, 4, 5, 6):
        out, cur = [], []
        for d in days:
            n_cur = sum(len(by[x]) for x in cur)
            adjacent = cur and (datetime.date.fromisoformat(d) - datetime.date.fromisoformat(cur[-1])).days == 1
            if cur and adjacent and len(by[d]) <= limit and n_cur <= limit and n_cur + len(by[d]) <= limit + 1:
                cur.append(d)
            else:
                if cur:
                    out.append(cur)
                cur = [d]
        out.append(cur)
        slides = [s for g in out for s in split(g, by)]
        if len(slides) + 2 <= MAX_SLIDES:
            return slides
    return slides


def split(g, by):
    items = [o for d in g for o in by[d]]
    k = math.ceil(len(items) / CAP)
    size = math.ceil(len(items) / k)
    parts = [items[i:i + size] for i in range(0, len(items), size)]
    ds = [datetime.date.fromisoformat(d) for d in g]
    multi = len(ds) > 1
    ab = lambda d: pages.WD[d.weekday()][:3]
    name = (f"{ab(ds[0])} og {ab(ds[1])}" if len(ds) == 2 else f"{ab(ds[0])}–{ab(ds[-1])}").capitalize() if multi else pages.WD[ds[0].weekday()].capitalize()
    date = (f"{ds[0].day}.–{ds[-1].day}. " if multi else f"{ds[0].day}. ") + pages.MO[ds[-1].month - 1]
    return [{"items": it, "multi": multi, "name": name, "date": date + (f" · {i} AV {len(parts)}" if len(parts) > 1 else "")}
            for i, it in enumerate(parts, 1)]


def headliner(evs):
    """Ukas tips: en konsert, show eller standup som ikke går hver dag, helst den dyreste (altså mest «ut på byen»)."""
    c = [o for o in evs if o["cat"] in ("konsert", "show", "standup") and ukepost.n_dates(o) <= 2 and o.get("priceMin") is not None]
    return max(c, key=lambda o: (o["priceMin"], o["date"]), default=None)


def plan(today):
    start, end, evs = events(today)
    return start, end, evs, groups(evs) if evs else [], headliner(evs)


# --- Tegning ---

def hx(c):
    return tuple(int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))


def band(dr, y, cell=15):
    dr.rectangle((0, y - cell, W, y), fill=RED)
    dr.rectangle((0, y, W, y + 9 * cell), fill=NAVY)
    dr.rectangle((0, y + 9 * cell, W, y + 10 * cell), fill=RED)
    x, k = 0, 0
    while x < W:
        pat, col = (FLAKE, WHITE) if k % 2 == 0 else (DIAM, RED)
        for r, row in enumerate(pat):
            for c, ch in enumerate(row):
                if ch == "#":
                    dr.rectangle((x + c * cell, y + r * cell, x + c * cell + cell - 2, y + r * cell + cell - 2), fill=col)
        x += 10 * cell
        k += 1


def new():
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), NAVY)
    return img, ImageDraw.Draw(img)


def pill(dr, x1, y1, x2, y2, fill):
    dr.rounded_rectangle((x1, y1, x2, y2), radius=(y2 - y1) // 2, fill=fill)


def price(e):
    p = pages.price_text(e)
    return "" if p == "Pris hos arrangør" else p


def clock(e):
    ts = (e.get("time") or "").split(" og ")
    return ts[0], ("+ " + " + ".join(ts[1:]) if len(ts) > 1 else "")


def label(start, end):
    return f"ADVENT · {start.day}.–{end.day}. {pages.MO[end.month - 1][:3].upper()}"


def cover(start, end, evs, path):
    img, dr = new()
    band(dr, 60)
    band(dr, H - 60 - 9 * 15 - 15)
    dr.text((66, 250), label(start, end), font=FG(30, 800), fill=GOLD)
    dr.text((74, 318), "JUL I", font=ER(250), fill=SHADOW)
    dr.text((66, 310), "JUL I", font=ER(250), fill=WHITE)
    sz = 250
    while dr.textlength("ÅLESUND", font=ER(sz)) > W - 140:
        sz -= 4
    dr.text((74, 608), "ÅLESUND", font=ER(sz), fill=SHADOW)
    dr.text((66, 600), "ÅLESUND", font=ER(sz), fill=RED)
    for r, row in enumerate(STAR):
        for c, ch in enumerate(row):
            if ch == "#":
                dr.rectangle((730 + c * 30, 290 + r * 30, 730 + c * 30 + 27, 290 + r * 30 + 27), fill=GOLD)
    free = sum(1 for e in evs if e.get("priceMin") == 0)
    dr.text((66, 880), f"{len(evs)} julearrangementer", font=ER(54), fill=GOLD)
    dr.text((66, 955), (f"{free} er gratis. " if free > 1 else "Én er gratis. " if free == 1 else "") + "Sveip!", font=FG(40, 700), fill=WHITE)
    img.save(path, optimize=True)


def day_slide(sl, path):
    img, dr = new()
    band(dr, 40, 11)
    nsz = 130
    while nsz > 60 and dr.textlength(sl["name"].upper(), font=ER(nsz)) > W - 120:
        nsz -= 6
    dr.text((60, 190 + (130 - nsz) // 2), sl["name"].upper(), font=ER(nsz), fill=WHITE)
    dr.text((66, 345), sl["date"].upper(), font=FG(46, 800), fill=RED)
    n = len(sl["items"])
    rh = min(165, 830 // n)
    h = rh - 14
    k = max(.95, min(1.12, h / 130))
    y = 440
    for e in sl["items"]:
        dr.rounded_rectangle((50, y, W - 50, y + h), radius=22, fill=NAVY2)
        for x in range(66, W - 66, 22):
            dr.line((x, y + 8, x + 12, y + 8), fill=DASH, width=3)
            dr.line((x, y + h - 8, x + 12, y + h - 8), fill=DASH, width=3)
        mid = y + h / 2
        t, more = clock(e)
        dr.text((84, mid), t, font=FG(int(52 * k), 800), fill=GOLD, anchor="lm")
        if more:
            dr.text((84, mid + 34 * k), more, font=FG(int(22 * k), 700), fill=MUTED, anchor="lm")
        pr, pw = price(e), 0
        if pr:
            pf = FG(int(28 * k), 800)
            pw = dr.textlength(pr, font=pf) + 34 * k
            gratis = pr == "Gratis"
            pill(dr, W - 74 - pw, mid - 27 * k, W - 74, mid + 27 * k, GOLD if gratis else RED)
            dr.text((W - 74 - pw / 2, mid), pr, font=pf, fill=NAVY if gratis else WHITE, anchor="mm")
        tx = 84 + 230 * k
        room = W - 74 - pw - 20 - tx
        venue = (pages.WD[datetime.date.fromisoformat(e["date"]).weekday()].capitalize() + " · " if sl["multi"] else "") + e["venue"]
        dr.text((tx, mid - 4 * k), fit(dr, no_emoji(e["title"]), FG(int(34 * k), 800), room), font=FG(int(34 * k), 800), fill=WHITE, anchor="ls")
        dr.text((tx, mid + 8 * k), fit(dr, venue, FG(int(26 * k), 500), room), font=FG(int(26 * k), 500), fill=MUTED)
        y += rh
    dr.text((W // 2, 1302), "alle priser og billetter: kaskjerda.no", font=FG(28, 800), fill=GOLD, anchor="mm")
    img.save(path, optimize=True)


def wrap(dr, text, f, width, maxl):
    lines, cur = [], ""
    for w in text.split():
        if not cur or dr.textlength(cur + " " + w, font=f) <= width:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines if len(lines) <= maxl and all(dr.textlength(l, font=f) <= width for l in lines) else None


def feature_slide(e, path):
    img, dr = new()
    band(dr, 60)
    band(dr, H - 60 - 9 * 15 - 15)
    dr.text((66, 250), "UKAS GENSER-TIPS", font=FG(32, 800), fill=GOLD)
    title = no_emoji(e["title"]).replace(" – ", " ")
    lines, size = None, 120
    for size in (120, 100, 84, 72, 62, 54):
        lines = wrap(dr, title.upper(), ER(size), 860, 3)
        if lines:
            break
    lines = lines or [fit(dr, title.upper(), ER(size), 860)]
    d = datetime.date.fromisoformat(e["date"])
    when = f"{pages.WD[d.weekday()].capitalize()} {d.day}. {pages.MO[d.month - 1][:3]}." + (f" · kl. {clock(e)[0]}" if e.get("time") else "")
    venue = fit(dr, e["venue"], FG(38, 500), 860)
    block = len(lines) * int(size * 1.08) + 44 + 56 + 54 + 60 + 90
    top = max(350, (210 + 1140 - block) // 2 - 20)
    card = (50, top - 60, W - 50, top + block + 20)
    dr.rounded_rectangle(card, radius=36, fill=WHITE)
    for x in range(70, W - 70, 24):
        dr.line((x, card[1] + 20, x + 13, card[1] + 20), fill=RED, width=4)
        dr.line((x, card[3] - 20, x + 13, card[3] - 20), fill=RED, width=4)
    y = top - 10
    for i, l in enumerate(lines):
        dr.text((90, y), l, font=ER(size), fill=NAVY if i == 0 else RED)
        y += int(size * 1.08)
    y += 44
    dr.text((94, y), when, font=FG(42, 800), fill=NAVY)
    dr.text((94, y + 56), venue, font=FG(38, 500), fill="#4a5a80")
    y += 56 + 54 + 20
    pr = price(e) or "Se kaskjerda.no"
    pw = dr.textlength(pr, font=FG(46, 800)) + 60
    pill(dr, 94, y + 10, 94 + pw, y + 90, NAVY)
    dr.text((94 + pw / 2, y + 50), pr, font=FG(46, 800), fill=GOLD, anchor="mm")
    dr.text((W - 90, y + 50), "kaskjerda.no", font=FG(34, 800), fill=NAVY, anchor="rm")
    img.save(path, optimize=True)


def names(slides, feat):
    n = 1 + len(slides) + (1 if feat else 0)
    return [f"jul-{i}.png" for i in range(1, n + 1)] if slides else []


def render_all(today, folder):
    """Lager alle bildene i folder (jul-uka/). Kalles fra pages.py ved hver publisering."""
    start, end, evs, slides, feat = plan(today)
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.png"):
        old.unlink()
    if len(evs) < MIN_EVENTS:
        return []
    ns = names(slides, feat)
    cover(start, end, evs, folder / ns[0])
    for sl, name in zip(slides, ns[1:]):
        day_slide(sl, folder / name)
    if feat:
        feature_slide(feat, folder / ns[-1])
    return ns


# --- Tekst til issuet ---

def themes(evs):
    t = []
    if any(e["cat"] == "konsert" for e in evs):
        t.append("🎶 julekonserter og adventskonserter")
    if any(e["cat"] in ("show", "standup") for e in evs):
        t.append("🎭 juleshow og standup")
    if any(re.search(r"julemarked|juleverksted|julemesse", e["title"], re.I) for e in evs):
        t.append("🎁 julemarked og juleverksted")
    if any(e["cat"] == "barn" for e in evs):
        t.append("🧸 jul for barn og familie")
    if any(e["cat"] in ("klubb", "quiz") for e in evs):
        t.append("🪩 julefest og klubb")
    return t


def tags(evs):
    t = ["#ålesund", "#alesund", "#skjeriålesund", "#kaskjerda", "#hvaskjeriålesund", "#visitålesund", "#sunnmøre", "#jul", "#førjul", "#advent", "#julestemning"]
    if any(e["cat"] == "konsert" for e in evs):
        t += ["#julekonsert", "#konsert"]
    if any(e["cat"] in ("show", "standup") for e in evs):
        t.append("#juleshow")
    if any(re.search(r"julemarked", e["title"], re.I) for e in evs):
        t.append("#julemarked")
    return t


def caption(start, end, evs):
    free = sum(1 for e in evs if e.get("priceMin") == 0)
    lines = ["Jul i Ålesund denne uka 🎄", f"{len(evs)} julearrangementer {pages.range_text(start, end)}" + (f", og {free} av dem er gratis." if free > 1 else "."), ""]
    lines += themes(evs) + ["", "Sveip for dag for dag!", "", "🎟️ Alle priser og billettlenker: kaskjerda.no (lenke i bio)",
                            "💾 Lagre innlegget og send det til den du skal på julekonsert med!", "",
                            " ".join(tags(evs))]
    return "\n".join(lines)


def body(start, end, evs, ns, feat, v):
    imgs = "\n\n".join(f"![Jul i Ålesund, bilde {i}]({pages.BASE}jul-uka/{n}?v={v})" for i, n in enumerate(ns, 1))
    return f"""Her er ukas «Jul i Ålesund»: {len(evs)} julearrangementer {pages.range_text(start, end)}, ett bilde per dag. Post den mandag formiddag (eller tirsdag).

### Bilder (Instagram-karusell, 1080 × 1350)
Det er {len(ns)} bilder. Trykk på hvert bilde og lagre det, og legg dem ut sammen som karusell i denne rekkefølgen.

{imgs}

### Bildetekst
```text
{caption(start, end, evs)}
```

Utvalget er laget automatisk (julearrangementer slik siden «Jul i Ålesund» finner dem; ikke utsolgte, usikre eller arrangementer for bedrifter). Ukas tips{f" er «{no_emoji(feat['title'])}»" if feat else ""} (en konsert, show eller standup som ikke går hver dag, den dyreste først). Bytt gjerne ut en tekst eller et bilde hvis du vet om noe bedre; programmet hentes automatisk og kan endre seg. Dette issuet lukkes når neste ukes post kommer.
"""


def main():
    today = datetime.datetime.now(pages.TZ).date()
    if len(sys.argv) > 2 and sys.argv[1] == "--bilder":
        if len(sys.argv) > 3:
            today = datetime.date.fromisoformat(sys.argv[3])
        print(render_all(today, Path(sys.argv[2])))
        return
    start, end, evs, slides, feat = plan(today)
    title = f"Jul i Ålesund: {pages.range_text(start, end)}"
    skip = not (active(today) and len(evs) >= MIN_EVENTS)
    text = "" if skip else body(start, end, evs, names(slides, feat), feat, today.isoformat())
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(text)
    else:
        print(title + "\n\n" + (text or "(ingen julepost denne uka)"))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"title={title}\nskip={'true' if skip else 'false'}\n")


if __name__ == "__main__":
    main()
