"""Lettering textures (Pillow)."""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
def font(n, s):
    for f in n:
        try: return ImageFont.truetype('C:/Windows/Fonts/' + f, s)
        except Exception: pass
    return ImageFont.load_default()
IMP = ['impact.ttf', 'arialbd.ttf']; HWY = ['arialbd.ttf']; SEG = ['segoeprb.ttf', 'comicbd.ttf']
def ctext(d, box, t, f, fill, **k):
    o = f.getoffset(t); q = d.textsize(t, font=f); b = (o[0], o[1], q[0], q[1]); x = box[0] + (box[2] - box[0] - b[2] + b[0]) / 2 - b[0]; y = box[1] + (box[3] - box[1] - b[3] + b[1]) / 2 - b[1]
    d.text((x, y), t, font=f, fill=fill, **k)
def new(w, h, c): i = Image.new('RGB', (w, h), c); return i, ImageDraw.Draw(i)
i, d = new(512, 192, '#d99a1c'); d.rectangle((14, 14, 497, 177), outline='#7a4c08', width=8); ctext(d, (0, 0, 512, 186), 'MOKINA', font(IMP, 128), '#1d1206'); i.save(T + '/belt.png')
i, d = new(1024, 560, '#0b6b34'); d.rectangle((18, 18, 1005, 541), outline='#e8efe8', width=12)
ctext(d, (0, 30, 1024, 280), 'EVERGREEN', font(HWY, 142), '#f2f5ee'); ctext(d, (0, 270, 1024, 520), 'PARQUE', font(HWY, 188), '#f2f5ee'); i.save(T + '/evergreen.png')
i, d = new(512, 128, '#0b5a30'); ctext(d, (0, 0, 512, 122), '95th ST', font(HWY, 92), '#f4f6f0'); i.save(T + '/street95.png')
i, d = new(1024, 420, '#e9e4d6')
ctext(d, (0, 10, 1024, 150), 'UNAS', font(SEG, 96), '#b3201c'); ctext(d, (0, 120, 1024, 290), 'CHRISTMAS', font(SEG, 140), '#c02420'); ctext(d, (0, 280, 1024, 410), 'EN EVERGREEN', font(SEG, 90), '#1f5a2c'); i.save(T + '/banner.png')
i, d = new(768, 320, '#e6e9ea'); ctext(d, (0, 10, 768, 180), 'CORKY', font(IMP, 160), '#0d7a35'); ctext(d, (0, 180, 768, 310), 'BASURA & NAVIDAD', font(IMP, 82), '#c3201f'); i.save(T + '/truck.png')
i, d = new(512, 128, '#f4f4ee'); ctext(d, (0, 0, 512, 120), 'MOKINA 1', font(IMP, 96), '#153a8a'); i.save(T + '/plate.png')
# the plank from the reference picture, straightened
_p = Image.open(os.path.join(T, '..', '..', 'Concept Art and Assets', '1000026839.png')).convert('RGB'); _q = lambda x, y: (980 + x / 3., y / 3.)
_p.transform((768, 400), Image.QUAD, _q(326, 938) + _q(424, 1186) + _q(1030, 932) + _q(918, 636), Image.BICUBIC).save(T + '/plank.png')
i, d = new(768, 384, '#7c5230')
random.seed(2)
for _ in range(160):
    y = random.randrange(384); x = random.randrange(768); c = random.choice(['#6a4526', '#8a5d38', '#5c3b1f']); d.line((x, y, x + random.randrange(60, 300), y + random.randrange(-3, 3)), fill=c, width=2)
ctext(d, (0, 20, 768, 190), 'El Mokina', font(SEG, 120), '#1b1009'); ctext(d, (0, 180, 768, 350), 'se pone loca!', font(SEG, 100), '#1b1009'); d.line((120, 348, 650, 338), fill='#b01c18', width=8); i.save(T + '/woodsign.png')
