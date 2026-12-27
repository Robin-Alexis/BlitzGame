"""Assemble des images en une planche (python système) :  python montage.py <sortie> <colonnes> <image...>"""
import sys
from PIL import Image, ImageDraw
s, c, *f = sys.argv[1:]; c = int(c); im = [Image.open(x).convert('RGB') for x in f]; w, h = im[0].size
k = min(1, 1900 / (w * c)); w, h = int(w * k), int(h * k); n = -(-len(im) // c)
p = Image.new('RGB', (w * c, h * n)); d = ImageDraw.Draw(p)
for i, x in enumerate(im): p.paste(x.resize((w, h), Image.LANCZOS), (i % c * w, i // c * h)); d.text((i % c * w + 8, i // c * h + 6), f[i].replace('\\', '/').split('/')[-1].rsplit('.', 1)[0], fill='white')
p.save(s)
