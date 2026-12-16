import statistics
import sys
from PIL import Image, ImageDraw

src = sys.argv[1] if len(sys.argv) > 1 else None
if src is None:
    print("usage: python remove_bg.py <input.jpg> [output.png]")
    sys.exit(1)
dst = sys.argv[2] if len(sys.argv) > 2 else (src.rsplit(".", 1)[0] + ".png")

im = Image.open(src).convert("RGBA")
w, h = im.size
px = im.load()

def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]

# border sampling
cols = []
step = max(1, min(w, h) // 80)
for x in range(0, w, step):
    cols.append(px[x, 0]); cols.append(px[x, h - 1])
for y in range(0, h, step):
    cols.append(px[0, y]); cols.append(px[w - 1, y])

def med(ch):
    s = sorted(c[ch] for c in cols)
    return s[len(s) // 2]

bg = (med(0), med(1), med(2))
lums = [lum(c) for c in cols]
print("size", w, h)
print("border median RGB", bg)
print("border luminance min/median/max", round(min(lums),1), round(statistics.median(lums),1), round(max(lums),1))

# flood fill connected near-black background from all corners
thresh = 60
seeded = 0
for corner in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
    if lum(px[corner[0], corner[1]]) < 60:
        ImageDraw.floodfill(im, corner, (0, 0, 0, 0), thresh=thresh)
        seeded += 1
print("corners seeded", seeded)

# stats + bounding box of remaining opaque pixels
px2 = im.load()
minx = w; miny = h; maxx = -1; maxy = -1
n_opaque = 0; n_transparent = 0
for y in range(h):
    for x in range(w):
        if px2[x, y][3] > 0:
            n_opaque += 1
            if x < minx: minx = x
            if x > maxx: maxx = x
            if y < miny: miny = y
            if y > maxy: maxy = y
        else:
            n_transparent += 1
print("opaque px", n_opaque, "transparent px", n_transparent)
print("opaque bbox", (minx, miny, maxx, maxy))

pad = 4
box = (max(0, minx - pad), max(0, miny - pad), min(w, maxx + pad), min(h, maxy + pad))
cropped = im.crop(box)
cropped.save(dst)
print("cropped size", cropped.size, "saved", dst)
