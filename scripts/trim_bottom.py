# -*- coding: utf-8 -*-
"""从底部裁掉与 body 背景(#f5efe2)相同的空行，保留完整马报内容"""
import sys
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
w, h = im.size
px = im.load()
BG = px[2, h - 2]   # 取左下角像素为底色，自动适配任意主题配色
TOL = 14

def row_is_bg(y):
    for x in range(0, w, 4):  # 每4像素采样一列，足够判断
        r, g, b = px[x, y]
        if abs(r - BG[0]) > TOL or abs(g - BG[1]) > TOL or abs(b - BG[2]) > TOL:
            return False
    return True

bottom = h
while bottom > 100 and row_is_bg(bottom - 1):
    bottom -= 1
im.crop((0, 0, w, bottom)).save(dst)
print("trimmed:", (w, h), "->", (w, bottom))