"""Makes every icon, picture layer and texture from the family logo (source/, kept out of the repo).
Run from the project folder:  python scripts/make_logo.py [preview.png]      needs numpy, opencv, pillow
  docs/img/dog-body.webp, dog-head.webp   the dog in two layers, so it can lift and tilt its head
  docs/img/dog.webp, stalk.webp           the dog and one side plant, both as they are in the logo
  docs/img/logo-full.webp                 the whole logo
  docs/img/paws.webp, paws-dark.webp      seamless texture: paw prints and bones
  docs/icons/*.png                        app icons"""
import pathlib, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
Image.MAX_IMAGE_PIXELS = None
R = pathlib.Path(__file__).resolve().parent.parent; IMG = R/'docs/img'; ICO = R/'docs/icons'; IMG.mkdir(exist_ok=True); ICO.mkdir(exist_ok=True)
F = 3000; K = F/2000                      # coordinates below are in a 2000 px frame
src = Image.open(R/'source/AAKWANAMBWA_logo_transparent.png').convert('RGBA'); im = src.resize((F, F), Image.LANCZOS)
a = np.array(im).astype(np.float32); rgb = a[..., :3]; al = a[..., 3]/255; NAVY = np.array([13, 31, 53.])
def poly(pts, blur=.7):
    m = Image.new('L', (F, F), 0); ImageDraw.Draw(m).polygon([(x*K, y*K) for x, y in pts], fill=255); return np.array(m.filter(ImageFilter.GaussianBlur(blur*K))).astype(np.float32)/255
mirror = lambda pts: pts + [(2000-x, y) for x, y in reversed(pts)]
layer = lambda c, m: Image.fromarray(np.dstack([c, np.clip(m, 0, 1)*255]).astype(np.uint8), 'RGBA')
# ---- the dog: a generous outline, minus the sunset that is connected to the sky around it
head_edge = [(1000,284),(940,283),(880,290),(828,308),(772,318),(752,330),(728,370),(692,392),(655,424),(632,449),(608,474),(590,500),(578,537),(588,570),(600,606),(616,634),(640,662),(690,706),(697,722),(694,770),(697,798),(712,815),(730,820),(748,814),(768,794),(782,765),(790,740)]
arc = [(x, 1279+((x-1000)/364)**2*30) for x in range(634, 1001, 14)]
body_edge = [(790,740),(790,815),(783,850),(771,880),(757,915),(747,955),(740,985),(724,1012),(702,1050),(678,1087),(663,1122),(652,1152),(642,1184),(634,1222),(632,1262),(634,1309)]
flat = lambda c, t: np.abs(rgb-np.array(c, np.float32)).max(2) < t
sky = (flat((254,104,8), 26) | flat((207,16,22), 34) | flat((226,10,10), 34)).astype(np.uint8)
n, lab = cv2.connectedComponents(sky); outer = 1-poly(mirror(head_edge+body_edge[1:]+arc[1:-1]+[(1000,1279)]), 0)
seeds = {lab[int(y*K), int(x*K)] for x, y in [(700,340),(1300,340),(480,800),(1520,800),(640,640),(1360,640),(700,850),(1300,850),(745,900),(1255,900),(786,745),(1214,745)]} - {0}
skym = cv2.dilate(np.isin(lab, list(seeds)).astype(np.uint8), np.ones((7, 7), np.uint8)); skym = cv2.GaussianBlur(skym.astype(np.float32), (0, 0), .8)
strip = [(688,1052),(706,1060),(652,1182),(640,1230),(618,1230),(640,1160)]; thin = (poly(strip, 0)+poly([(2000-x, y) for x, y in strip], 0) > .5) & cv2.dilate(((rgb[..., 0] > 70) & (rgb[..., 1] < 70)).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool); rgb[thin] = NAVY      # two red slivers beside the shoulders
dog = poly(mirror(head_edge+body_edge[1:]+arc[1:-1]+[(1000,1279)])) * (1-skym)
jaw = [(790,740),(806,770),(848,800),(852,835),(872,866),(905,888),(945,893),(1000,896)]
headm = dog*poly(mirror([(1000,200),(500,200),(500,840),(768,840),(780,772),(787,735),(801,735)]+jaw[1:]), 1.2)
bodyc = rgb.copy(); u = poly(mirror([(800,640)]+[(x+4, y-6) for x, y in jaw[1:]]), 3)[..., None]; bodyc = bodyc*(1-u)+NAVY*u     # nothing of the face stays behind on the neck
bodym = dog*poly(mirror([(1000,700),(792,700),(789,800),(782,850),(740,870),(400,1000),(400,1400),(1000,1400)]))
BOX = tuple(int(v*K) for v in (570, 276, 1430, 1316)); W = 1000
def out(img, name, box, w, q=88): c = img.crop(box); c = c.resize((w, round(c.height*w/c.width)), Image.LANCZOS); c.save(IMG/name, quality=q, method=6); return c
full = layer(rgb, dog); out(full, 'dog.webp', BOX, W); out(layer(rgb, headm), 'dog-head.webp', BOX, W); out(layer(bodyc, bodym), 'dog-body.webp', BOX, W)
# ---- one mahangu plant
st = al*poly([(30,60),(570,60),(570,190),(455,470),(372,700),(372,900),(392,1050),(432,1200),(468,1330),(446,1346),(404,1366),(352,1384),(318,1396),(262,1500),(30,1500)], .4)
n, lab, stat, _ = cv2.connectedComponentsWithStats((st > .3).astype(np.uint8)); st = st*cv2.dilate((lab == 1+np.argmax(stat[1:, 4])).astype(np.uint8), np.ones((5, 5), np.uint8))
SB = tuple(int(v*K) for v in (40, 110, 560, 1490)); stalk = layer(rgb, st); out(stalk, 'stalk.webp', SB, 520)
ear = layer(rgb, st*poly([(500,100),(570,100),(565,160),(530,240),(470,380),(400,500),(335,610),(296,690),(262,706),(222,696),(204,640),(204,540),(250,430),(300,330),(380,200),(440,140)], .5))      # only its head of grain
b = src.getbbox(); lg = src.crop(b); lg.resize((1000, round(1000*lg.height/lg.width)), Image.LANCZOS).save(IMG/'logo-full.webp', quality=88, method=6)
# ---- app icon: the dog in front of the logo's sunset, between two heads of mahangu
def icon(size, corner, inset=1.0):
    S = 2048; g = np.linspace(0, 1, S)[:, None, None]; bg = np.array([24, 52, 88.])*(1-g)+np.array([9, 24, 44.])*g
    bg = Image.fromarray(np.broadcast_to(bg, (S, S, 3)).astype(np.uint8)).convert('RGBA'); yy, xx = np.mgrid[0:S, 0:S]; cx, cy, r = S/2, S*.49, S*.43*inset
    d = np.hypot(xx-cx, yy-cy); t = np.clip((yy-(cy-r))/(2*r), 0, 1)[..., None]
    disc = np.where(t < .55, np.array([255,176,52.])*(1-t/.55)+np.array([252,104,10.])*(t/.55), np.array([214,20,24.])*(1-(t-.55)/.45*.25)); m = np.clip(r-d, 0, 1)
    bg.alpha_composite(Image.fromarray(np.dstack([disc, m*255]).astype(np.uint8), 'RGBA'))
    s = ear.crop(tuple(int(v*K) for v in (195, 110, 560, 712))); s = s.resize((int(S*.31*inset), int(S*.31*inset*s.height/s.width)), Image.LANCZOS)
    for q, x in ((s, cx-S*.475*inset), (s.transpose(Image.FLIP_LEFT_RIGHT), cx+S*.475*inset-s.width)): bg.alpha_composite(q, (int(x), int(cy-S*.44*inset)))
    e = full.crop(BOX); w = int(S*.80*inset); e = e.resize((w, round(e.height*w/e.width)), Image.LANCZOS); y0 = int(cy-S*.355*inset); bot = int(cy+r)
    k = Image.new('L', (S, S), 0); dd = ImageDraw.Draw(k); dd.rectangle((0, 0, S, int(cy)), fill=255); dd.ellipse((cx-r, cy-r, cx+r, cy+r), fill=255)
    dl = Image.new('RGBA', bg.size); sh = Image.new('RGBA', bg.size); dl.paste(e, (int(cx-w/2), y0), e); sh.paste((6, 14, 28, 130), (int(cx-w/2), y0), e.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(24))
    for l in (sh, dl): l.putalpha(Image.fromarray((np.array(l.split()[3]).astype(np.float32)*np.array(k)/255).astype(np.uint8))); bg.alpha_composite(l)
    if corner: k = Image.new('L', (S, S), 0); ImageDraw.Draw(k).rounded_rectangle((0, 0, S-1, S-1), S*.225, fill=255); bg.putalpha(k)
    return bg.resize((size, size), Image.LANCZOS)
for n, s, c, i in [('icon-1024', 1024, 1, 1), ('icon-512', 512, 1, 1), ('icon-192', 192, 1, 1), ('favicon-32', 32, 1, 1), ('icon-180', 180, 0, 1), ('store-icon-512', 512, 0, 1), ('icon-maskable-512', 512, 0, .78), ('logo-full', 2048, 1, 1)]: icon(s, c, i).save(ICO/f'{n}.png', optimize=True)
# ---- texture: paw prints and bones, seamless
def paws(col, alpha, name):
    T = 480; Z = 3; m = Image.new('L', (T*Z*2, T*Z*2), 0); d = ImageDraw.Draw(m)
    def el(x, y, r, s): d.ellipse([(x-r)*Z, (y-s)*Z, (x+r)*Z, (y+s)*Z], fill=255)
    def paw(x, y, k, a):
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
        for u, v, r in ((0, 3, 9), (-5, 7, 6), (5, 7, 6), (-12, -6, 4.4), (-4.5, -13, 4.8), (4.5, -13, 4.8), (12, -6, 4.4)): el(x+(u*c-v*s)*k, y+(u*s+v*c)*k, r*k, r*k)
    def bone(x, y, k, a):
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); P = lambda u, v: (x+(u*c-v*s)*k, y+(u*s+v*c)*k)
        d.line([tuple(q*Z for q in P(-13, 0)), tuple(q*Z for q in P(13, 0))], fill=255, width=int(7*k*Z))
        for u in (-14, 14):
            for v in (-4.6, 4.6): el(*P(u, v), 5.4*k, 5.4*k)
    items = [(paw, 60, 70, 1.1, 24), (bone, 190, 50, .8, -28), (paw, 315, 95, .8, -30), (paw, 420, 45, 1., 12), (paw, 130, 185, .8, -14), (bone, 395, 195, .9, 36), (paw, 250, 215, 1.15, 30), (paw, 55, 300, .9, -34), (bone, 165, 330, .85, 18), (paw, 330, 325, .95, -10), (paw, 440, 370, .8, 28), (paw, 230, 430, .85, -24), (bone, 60, 430, .8, -40), (paw, 355, 445, 1., 16)]
    for f, x, y, k, a in items:
        for ox in (0, T):
            for oy in (0, T): f(x+ox, y+oy, k, a)
    A = np.array(m)/255.; n = T*Z; A = np.maximum(np.maximum(A[:n, :n], A[n:, :n]), np.maximum(A[:n, n:], A[n:, n:]))
    A = np.array(Image.fromarray((A*255).astype(np.uint8)).resize((T, T), Image.LANCZOS))/255.; Image.fromarray(np.dstack([np.full((T, T), v) for v in col]+[A*alpha]).astype(np.uint8), 'RGBA').save(IMG/name, quality=72, method=6)
paws((176, 96, 30), 22, 'paws.webp'); paws((255, 190, 90), 20, 'paws-dark.webp')
# ---- the logo's ox as one outline (used in the drawings): navy shape on the red field, left side
x0, y0, x1, y1 = [int(v*K) for v in (440, 795, 742, 1064)]; ox = (rgb[y0:y1, x0:x1].sum(2) < 200).astype(np.uint8); ox[:, int((735-440)*K):] = 0
n, lab, stat, _ = cv2.connectedComponentsWithStats(ox); ox = (lab == lab[int((910-795)*K), int((560-440)*K)]).astype(np.uint8)
c = max(cv2.findContours(ox, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); c = cv2.approxPolyDP(c, 1.6, True)[:, 0]/K
OX = 'M'+'L'.join(f'{x:.0f},{y:.0f}' for x, y in c)+'Z'; print(len(c), 'points', OX)
if len(sys.argv) > 1:
    P = Image.new('RGBA', (2300, 1250), (90, 170, 120, 255)); x = 10
    for f in ('dog', 'dog-body', 'dog-head', 'stalk'): i = Image.open(IMG/f'{f}.webp').convert('RGBA'); i = i.resize((int(i.width*600/i.height), 600)); P.alpha_composite(i, (x, 10)); x += i.width+10
    x = 10
    for f in ('icon-512', 'icon-maskable-512', 'icon-192', 'favicon-32'): i = Image.open(ICO/f'{f}.png').convert('RGBA'); P.alpha_composite(i, (x, 640)); x += i.width+10
    for f, k in (('paws', '#fdf6ea'), ('paws-dark', '#0d1f35')): i = Image.open(IMG/f'{f}.webp').convert('RGBA').resize((420, 420)); z = Image.new('RGBA', i.size, k); z.alpha_composite(i); P.alpha_composite(z, (x, 640)); x += 430
    P.convert('RGB').save(sys.argv[1])
