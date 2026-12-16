import os
from PIL import Image
import numpy as np

d = r"C:\Users\1\Desktop\баги"
cols = 96

def classify(r, g, b):
    r, g, b = r/255.0, g/255.0, b/255.0
    mx = max(r, g, b); mn = min(r, g, b)
    lum = 0.299*r + 0.587*g + 0.114*b
    if lum < 0.04: return ' '          # космос (почти чёрный)
    if lum < 0.12: return '.'          # тёмный
    if mx - mn < 0.10:
        if lum > 0.82: return 'W'
        if lum > 0.60: return 'w'
        if lum > 0.40: return 'g'
        return 'k'
    # цветные
    if b > 0.5 and r < 0.45 and g < 0.65: return 'B'   # синий
    if g > 0.45 and r < 0.45 and b < 0.55: return 'G'  # зелёный
    if r > 0.6 and g < 0.35 and b < 0.35: return 'R'   # красный
    if r > 0.6 and 0.35 <= g <= 0.8 and b < 0.45: return 'O'  # оранжевый
    if r > 0.65 and g > 0.55 and b < 0.4: return 'Y'   # жёлтый
    if r > 0.45 and b > 0.45 and g < 0.4: return 'P'   # фиолетовый
    if g > 0.5 and b > 0.5 and r < 0.4: return 'C'     # циан
    return '?'

files = sorted(os.listdir(d))
for fn in files:
    if not fn.lower().endswith('.png'):
        continue
    p = os.path.join(d, fn)
    im = Image.open(p).convert("RGB")
    w, h = im.size
    rows = 44
    im2 = im.resize((cols, rows))
    arr = np.array(im2)
    print("\n===== %s (%dx%d) =====" % (fn, w, h))
    for y in range(rows):
        print(''.join(classify(*arr[y, x]) for x in range(cols)))
