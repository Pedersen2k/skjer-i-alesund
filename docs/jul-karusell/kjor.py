import sys, importlib
from felles import *
OUT = Path(__file__).parent / "bilder"; OUT.mkdir(exist_ok=True)
names = sys.argv[1:] or ["d1_kalender"]
for n in names:
    ims = importlib.import_module(n).slides()
    for old in OUT.glob(n.split("_")[0] + "-*.png"): old.unlink()
    for i, im in enumerate(ims, 1):
        im.convert("RGB").save(OUT / f"{n.split('_')[0]}-{i}.png", optimize=True)
    w = 480; h = int(w * H / W)
    cols = 4; rows = math.ceil(len(ims) / cols)
    sh = Image.new("RGB", (cols * (w + 12) + 12, rows * (h + 12) + 12), "#222")
    for i, im in enumerate(ims): sh.paste(im.convert("RGB").resize((w, h), Image.LANCZOS), (12 + i % cols * (w + 12), 12 + i // cols * (h + 12)))
    sh.save(OUT / f"_{n.split('_')[0]}.png"); print(n, "ok")
