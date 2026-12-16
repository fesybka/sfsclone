import os
import numpy as np
from PIL import Image, ImageDraw

src_dir = r"C:\Users\1\Desktop\текстуры"
out_dir = r"C:\Users\1\Documents\deepseek-harness\default-workspace\sfs-clone\assets\parts"
os.makedirs(out_dir, exist_ok=True)

def median_ch(pixels, ch):
    s = sorted(p[ch] for p in pixels)
    return s[len(s) // 2]

def dist(c, bg):
    return sum((c[i] - bg[i]) ** 2 for i in range(3)) ** 0.5

for fn in sorted(os.listdir(src_dir)):
    if not fn.lower().endswith(('.jpg', '.jpeg', '.png')):
        continue
    p = os.path.join(src_dir, fn)
    im = Image.open(p).convert("RGBA")
    w, h = im.size
    px = im.load()

    # border sample
    cols = []
    step = max(1, min(w, h) // 80)
    for x in range(0, w, step):
        cols.append(px[x, 0]); cols.append(px[x, h - 1])
    for y in range(0, h, step):
        cols.append(px[0, y]); cols.append(px[w - 1, y])
    bg = (median_ch(cols, 0), median_ch(cols, 1), median_ch(cols, 2))

    # seed flood-fill from many border points close to bg
    thresh = 50
    seeds = []
    step2 = max(1, min(w, h) // 50)
    for x in range(0, w, step2):
        for y in (0, h - 1):
            if px[x, y][3] >= 8 and dist(px[x, y], bg) < thresh * 0.6:
                seeds.append((x, y))
    for y in range(0, h, step2):
        for x in (0, w - 1):
            if px[x, y][3] >= 8 and dist(px[x, y], bg) < thresh * 0.6:
                seeds.append((x, y))
    for s in seeds:
        if px[s[0], s[1]][3] >= 8:
            ImageDraw.floodfill(im, s, (0, 0, 0, 0), thresh=thresh)

    # de-fringe: fade alpha of edge pixels close to bg
    arr = np.array(im).astype(np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    d = np.sqrt((r - bg[0]) ** 2 + (g - bg[1]) ** 2 + (b - bg[2]) ** 2)
    opaque = a > 8
    t = a <= 8
    nbr_t = np.zeros_like(t)
    nbr_t[1:, :] |= t[:-1, :]
    nbr_t[:-1, :] |= t[1:, :]
    nbr_t[:, 1:] |= t[:, :-1]
    nbr_t[:, :-1] |= t[:, 1:]
    edge = opaque & nbr_t
    decontam = 85.0
    factor = np.clip(d / decontam, 0.0, 1.0)
    new_a = np.where(edge, a * factor, a)
    arr[..., 3] = new_a
    im = Image.fromarray(arr.astype(np.uint8), "RGBA")

    # bbox of opaque
    px2 = im.load()
    minx = w; miny = h; maxx = -1; maxy = -1; n = 0
    for y in range(h):
        for x in range(w):
            if px2[x, y][3] > 8:
                n += 1
                if x < minx: minx = x
                if x > maxx: maxx = x
                if y < miny: miny = y
                if y > maxy: maxy = y
    if n == 0:
        print(fn, "-> nothing opaque, skipping")
        continue
    pad = 4
    box = (max(0, minx - pad), max(0, miny - pad), min(w, maxx + pad), min(h, maxy + pad))
    out = im.crop(box)
    outname = os.path.splitext(fn)[0] + ".png"
    out.save(os.path.join(out_dir, outname))
    print("%s  bg=%s  ->  %dx%d  opaque=%d" % (fn, bg, out.size[0], out.size[1], n))
