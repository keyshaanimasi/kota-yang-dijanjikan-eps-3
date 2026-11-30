#!/usr/bin/env python3
"""Contact sheet of stills:  python3 sheet.py stills/x sheet.jpg [cols]

Urutkan frame secara NUMERIK (f15, f120, f243...), BUKAN leksikografis.
Dulu sorted() biasa membuat f1000.jpg jatuh sebelum f200.jpg, sehingga
tile qa_sheet.jpg acak dan menyesatkan (malam tersebar di mana-mana,
adegan yang sama tampak berulang) — padahal videonya benar.
"""
import sys, glob, re
from PIL import Image
d, out = sys.argv[1], sys.argv[2]; W = int(sys.argv[3]) if len(sys.argv) > 3 else 7
def fnum(p):
    m = re.search(r"f(\d+)\.jpg$", p)
    return int(m.group(1)) if m else 0
fs = sorted(glob.glob(d + "/f*.jpg"), key=fnum); ims = [Image.open(f).resize((270, 480)) for f in fs]
sh = Image.new("RGB", (270 * min(W, len(ims)), 480 * ((len(ims) + W - 1) // W)))
for i, im in enumerate(ims): sh.paste(im, ((i % W) * 270, (i // W) * 480))
sh.save(out, quality=88); print(out, len(ims))
