# Contact sheet of a rendered set: python3 -I sheet.py out/v3 [out-file]
import sys, glob
from PIL import Image
d = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else f'{d}/contact-sheet.png'
fs = sorted(f for f in glob.glob(f'{d}/*/*.png'))
ims = [Image.open(f).convert('RGB').resize((432, 540)) for f in fs]
W = 5; H = (len(ims) + W - 1) // W
sheet = Image.new('RGB', (W * 432 + (W + 1) * 12, H * 540 + (H + 1) * 12), (40, 42, 46))
for i, im in enumerate(ims): sheet.paste(im, (12 + (i % W) * 444, 12 + (i // W) * 552))
sheet.save(out); print(out, len(fs))
