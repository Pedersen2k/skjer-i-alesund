import sys, importlib
from felles import *

def contact(imgs, path, cols=5, w=360):
    h = int(w * H / W)
    rows = math.ceil(len(imgs) / cols)
    sheet = Image.new("RGB", (cols * (w + 16) + 16, rows * (h + 16) + 16), "#222")
    for i, im in enumerate(imgs):
        sheet.paste(im.convert("RGB").resize((w, h), Image.LANCZOS), (16 + i % cols * (w + 16), 16 + i // cols * (h + 16)))
    sheet.save(path)

if __name__ == "__main__":
    evs, s, e = load()
    for name in sys.argv[1:]:
        m = importlib.import_module(name)
        sl = m.slides(evs, s, e)
        out = Path(__file__).parent / name.split("_")[0]
        out.mkdir(exist_ok=True)
        for old in out.glob("*.png"): old.unlink()
        for i, (n, im) in enumerate(sl, 1):
            im.convert("RGB").save(out / f"{i:02d}-{n}.png", optimize=True)
        contact([im for _, im in sl], out / "_oversikt.png")
        print(name, len(sl), "bilder")
