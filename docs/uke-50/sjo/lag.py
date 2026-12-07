"""Uke 50, tirsdag 8.–søndag 13. des.: «Sjø»-karusellen (som helgeposten) for hele uka. Kjør: python3 lag.py"""
import sys
sys.path.insert(0, ".")
from felles import *
import d_sjo
s, e = datetime.date(2026, 12, 8), datetime.date(2026, 12, 13)
d = json.loads((ROOT / "data" / "events.json").read_text())
evs = pages.occurrences([x for x in d["events"] if x["cat"] not in pages.SEPARATE and not x.get("uncertain") and not x.get("soldOut")], s, e)
out = Path(__file__).parent / "bilder"; out.mkdir(exist_ok=True)
for f in out.glob("*.png"): f.unlink()
sl = d_sjo.slides(evs, s, e)
for i, (n, im) in enumerate(sl, 1):
    im.convert("RGB").save(out / f"{i:02d}-{n}.png", optimize=True)
print(len(evs), "arrangementer,", len(sl), "bilder")
w = 360; h = int(w * H / W)
sheet = Image.new("RGB", (5 * (w + 16) + 16, 2 * (h + 16) + 16), "#222")
for i, (_, im) in enumerate(sl):
    sheet.paste(im.convert("RGB").resize((w, h)), (16 + i % 5 * (w + 16), 16 + i // 5 * (h + 16)))
sheet.save(out / "_oversikt.png")
