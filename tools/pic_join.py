#!/usr/bin/env python3
"""Склеить лист Gemini из двух снимков (левая и правая половина): python3 tools/pic_join.py LEFT.jpg RIGHT.jpg лист.jpg"""
import sys
from PIL import Image
a, b = (Image.open(p).convert("RGB") for p in sys.argv[1:3]); h = min(a.height, b.height)
im = Image.new("RGB", (a.width + b.width, h)); im.paste(a.crop((0, 0, a.width, h)), (0, 0)); im.paste(b.crop((0, 0, b.width, h)), (a.width, 0))
im.save(sys.argv[3], quality=95); print(im.size)
