"""スニファ記事の図を生成する。使い方: python _tools/diagram_sniffer.py 出力.png"""
import math
import sys
from PIL import Image, ImageDraw, ImageFont

FD = "C:/Windows/Fonts/"
B = lambda s: ImageFont.truetype(FD + "meiryob.ttc", s)
R = lambda s: ImageFont.truetype(FD + "meiryo.ttc", s)
INK, GRAY = "#222222", "#555555"
BLUE = ("#dbe9fb", "#2f6db5")
ORG = ("#fde6cf", "#c06a0a")
MUTE = ("#eeeeee", "#888888")

im = Image.new("RGB", (1700, 950), "white")
d = ImageDraw.Draw(im)


def box(xy, title, sub, col):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, radius=18, fill=col[0], outline=col[1], width=5)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d.text((cx, cy - 24), title, font=B(40), fill=INK, anchor="mm")
    d.text((cx, cy + 30), sub, font=R(30), fill=GRAY, anchor="mm")


def head(p, ux, uy, color):
    x, y = p
    d.polygon([(x, y), (x - ux * 26 - uy * 14, y - uy * 26 + ux * 14),
               (x - ux * 26 + uy * 14, y - uy * 26 - ux * 14)], fill=color)


def line(a, b, color, dashed=False, both=False):
    L = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    start, end = (22 if both else 0), L - 22
    t = start
    while t < end:
        t2 = min(t + (24 if dashed else end), end)
        d.line([(a[0] + ux * t, a[1] + uy * t), (a[0] + ux * t2, a[1] + uy * t2)], fill=color, width=6)
        t = t2 + (16 if dashed else 0.1)
    head(b, ux, uy, color)
    if both:
        head(a, -ux, -uy, color)


def wave(x0, x1, y, color, amp=16, period=60):
    """両向き矢印の波線（電波を表す）。矢印の根元は直線にする。"""
    a, b = x0 + 40, x1 - 40
    n = max(1, round((b - a) / period))
    period = (b - a) / n
    pts = [(a + i, y - amp * math.sin(2 * math.pi * i / period)) for i in range(int(b - a) + 1)]
    d.line([(x0 + 20, y)] + pts + [(x1 - 20, y)], fill=color, width=6, joint="curve")
    head((x1, y), 1, 0, color)
    head((x0, y), -1, 0, color)


def text(xy, s, f, color=INK):
    bb = d.textbbox(xy, s, font=f, anchor="mm")
    d.rectangle((bb[0] - 10, bb[1] - 6, bb[2] + 10, bb[3] + 6), fill="white")
    d.text(xy, s, font=f, fill=color, anchor="mm")


def antenna(edge, x, y, color, h=100):
    """ブロックの横（x=edge, 高さ y）から出る、逆三角形のアンテナ記号。"""
    top = y - h
    d.line([(edge, y), (x, y), (x, top)], fill=color, width=6, joint="curve")
    d.line([(x - 34, top), (x + 34, top), (x, top + 40), (x - 34, top)], fill=color, width=6, joint="curve")


# 通信している2台
box((40, 110, 500, 270), "無線機器A", "スマートフォン、PCなど", BLUE)
box((1200, 110, 1660, 270), "無線機器B", "センサなど", BLUE)
antenna(500, 565, 190, BLUE[1])
antenna(1200, 1135, 190, BLUE[1])
wave(615, 1085, 112, BLUE[1])
text((850, 40), "無線通信（BLE）", B(34), BLUE[1])

# 受信するだけの経路（波線から、キャプチャデバイスのアンテナへ真下に伸ばす）
line((850, 138), (850, 482), ORG[1], dashed=True)
text((850, 232), "パッシブキャプチャ", B(34), ORG[1])
text((850, 286), "送信せず、受信だけする", R(30), GRAY)

# スニファ = キャプチャデバイス + ソフトウェア
d.rounded_rectangle((780, 360, 1490, 870), radius=24, outline=ORG[1], width=4)
text((1350, 360), "スニファ", B(40), ORG[1])
box((960, 510, 1440, 670), "キャプチャデバイス", "nRF52840 Dongle など", ORG)
antenna(960, 850, 590, ORG[1])
box((960, 720, 1440, 840), "PC: Wireshark", "解析ソフトウェア", MUTE)
line((1200, 670), (1200, 720), GRAY)
d.text((1230, 695), "USBなど", font=R(30), fill=GRAY, anchor="lm")

d.text((850, 915), "受信できなかったパケットは、記録されない。", font=R(30), fill=GRAY, anchor="mm")
im.save(sys.argv[1])
