# -*- coding: utf-8 -*-
"""生成 Planet app 图标：暖米底 + 薄荷绿星球（径向渐变球体，无条带）"""
from PIL import Image, ImageDraw
import numpy as np

def lerp(a,b,t):
    return tuple(int(a[i] + (b[i]-a[i])*t) for i in range(3))

def make(size, path):
    S = size
    img = Image.new("RGB", (S, S), (245, 240, 232))  # 暖米 #f5f0e8
    arr = np.array(img).astype(np.float32)

    cx, cy = S*0.50, S*0.52
    R = S*0.33

    # 星点背景
    rng = np.random.default_rng(7)
    for _ in range(26):
        x = rng.uniform(0.06, 0.94)*S
        y = rng.uniform(0.06, 0.94)*S
        r = rng.uniform(0.008, 0.016)*S
        col = rng.choice([(201,164,127),(143,174,134),(184,158,124),(139,167,133)])
        yy, xx = np.ogrid[:S, :S]
        m = (xx-x)**2 + (yy-y)**2 <= r*r
        for c in range(3):
            ch = arr[:,:,c]
            ch[m] = ch[m]*(1-0.45) + col[c]*0.45
        arr[:,:,0] = ch[:S, :S] if False else arr[:,:,0]  # noop placeholder

    img = Image.fromarray(arr.astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")

    # 轨道环
    for rx, op in [(R*1.42, 120), (R*1.62, 70)]:
        d.ellipse([cx-rx, cy-rx*0.9, cx+rx, cy+rx*0.9],
                  outline=(201,164,127,op), width=max(1,int(S*0.004)))

    # 径向渐变球
    yy, xx = np.ogrid[:S, :S]
    dist = np.sqrt((xx-cx)**2 + (yy-cy)**2)
    mask = dist <= R
    t = (dist / R).clip(0, 1)  # 0 中心 -> 1 边缘
    # 渐变 stops: 0 高光白 #fbfcf8 -> 0.5 #e6ede0 -> 0.75 #c8d3bf -> 1 #9db4a0
    c0 = np.array([251,252,248])
    c1 = np.array([230,237,224])
    c2 = np.array([200,211,191])
    c3 = np.array([157,180,160])
    out = np.zeros((S, S, 3), dtype=np.float32)
    # 3段
    s1 = (t - 0) / 0.5
    seg1 = s1 < 1
    out[seg1] = c0*(1-s1[seg1])[...,None] + c1*s1[seg1][...,None]
    s2 = (t - 0.5) / 0.25
    seg2 = (t >= 0.5) & (t < 0.75)
    out[seg2] = c1*(1-s2[seg2])[...,None] + c2*s2[seg2][...,None]
    s3 = (t - 0.75) / 0.25
    seg3 = t >= 0.75
    out[seg3] = c2*(1-s3[seg3])[...,None] + c3*s3[seg3][...,None]
    out = np.clip(out, 0, 255).astype(np.uint8)

    # 把球贴到图上（仅在 mask 内）
    base = np.array(img).astype(np.float32)
    sphere = np.array(img).copy()
    sphere[mask] = out[mask]
    img = Image.fromarray(sphere.astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")

    # 表面弧线（横向细椭圆）
    arc_col = (143,162,132,160)
    for off,op in [(-0.05,180), (0.10,140), (0.28,100)]:
        y0 = cy + off*R*1.7
        w = R*1.85*(1-abs(off)*0.55)
        d.ellipse([cx-w*0.5, y0-R*0.07, cx+w*0.5, y0+R*0.07],
                  outline=(201,164,127,op), width=max(1,int(S*0.005)))

    # 白色光斑（云）
    for (fx,fy,rx,ry,op) in [(0.36,0.34,0.10,0.05,200),(0.64,0.55,0.06,0.035,170),(0.42,0.66,0.055,0.03,150)]:
        d.ellipse([cx-R*(fx-0.5)*2 - R*rx, cy-R*(fy-0.5)*2 - R*ry,
                   cx-R*(fx-0.5)*2 + R*rx, cy-R*(fy-0.5)*2 + R*ry],
                  fill=(255,255,255,op))

    # 高光（左上柔光环）
    for i in range(10,0,-1):
            rr = R*0.45*i/10
            d.ellipse([cx-R*0.45-rr*0.5, cy-R*0.45-rr*0.5,
                       cx-R*0.45+rr*0.5, cy-R*0.45+rr*0.5],
                      outline=(255,255,255,18), width=max(1,int(S*0.006)))

    img.save(path, "PNG")
    print("saved", path, size)

base = "E:/Liz/Outputs/清晰工作台/"
make(180, base+"icon-180.png")
make(192, base+"icon-192.png")
make(512, base+"icon-512.png")
make(1024, base+"icon-1024.png")
