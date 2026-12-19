"""スニファ記事 2章の図（インストールするソフトの機能と関係）を生成する。
使い方: python _tools/diagram_sniffer_install.py
img/1212_10.png を書き出す。

1章の図（diagram_sniffer.py）と、幅、色、配置をそろえる。
上から、キャプチャデバイス、PC の順（無線通信の部分は1章の図にあるので省く）。矢印の説明は矢印のすぐ右に置く。
文字は左端にそろえる。
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "img" / "1212_10.png"
FD = "C:/Windows/Fonts/"
B = lambda s: ImageFont.truetype(FD + "meiryob.ttc", s)
R = lambda s: ImageFont.truetype(FD + "meiryo.ttc", s)
INK, GRAY = "#222222", "#555555"
ORG = ("#fde6cf", "#c06a0a")
MUTE = ("#eeeeee", "#888888")

W, H = 1700, 910
im = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(im)
PAD = 24


def box(xy, title, lines, col):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, radius=18, fill=col[0], outline=col[1], width=5)
    x = x0 + PAD
    assert x + d.textlength(title, font=B(40)) < x1 - 8, title
    d.text((x, y0 + 48), title, font=B(40), fill=INK, anchor="lm")
    for i, s in enumerate(lines):
        assert x + d.textlength(s, font=R(29)) < x1 - 8, s
        d.text((x, y0 + 104 + 44 * i), s, font=R(29), fill=GRAY, anchor="lm")


def head(x, y, ux, uy, color):
    d.polygon([(x, y), (x - ux * 26 - uy * 14, y - uy * 26 + ux * 14),
               (x - ux * 26 + uy * 14, y - uy * 26 - ux * 14)], fill=color)


def varrow(x, y0, y1, color, dashed=False):
    s = 1 if y1 > y0 else -1
    t, end = y0, y1 - 22 * s
    while (end - t) * s > 0:
        t2 = t + s * (24 if dashed else abs(end - t))
        if (t2 - end) * s > 0:
            t2 = end
        d.line([(x, t), (x, t2)], fill=color, width=6)
        t = t2 + s * (16 if dashed else 1)
    head(x, y1, 0, s, color)


def label(x, y, lines, right, color=INK, first_bold=False):
    """矢印のすぐ右に置く説明。y は説明全体の中央。"""
    top = y - 21 * (len(lines) - 1)
    for i, t in enumerate(lines):
        f = B(32) if first_bold and i == 0 else R(29)
        assert x + d.textlength(t, font=f) < right, t
        d.text((x, top + 42 * i), t, font=f, fill=color if i == 0 else INK, anchor="lm")


def antenna(edge, x, y, color, h=100):
    top = y - h
    d.line([(edge, y), (x, y), (x, top)], fill=color, width=6, joint="curve")
    d.line([(x - 34, top), (x + 34, top), (x, top + 40), (x - 34, top)], fill=color, width=6, joint="curve")


box((960, 40, 1660, 200), "nRF52840 Dongle", ["FW: nRF Sniffer for Bluetooth LE"], ORG)
antenna(960, 850, 120, ORG[1])
d.text((40, 95), "キャプチャデバイス", font=B(40), fill=ORG[1], anchor="lm")

# PC の中
d.rounded_rectangle((20, 300, 1690, 895), radius=24, outline=MUTE[1], width=4)
d.text((40, 348), "PC（Windows）", font=B(40), fill=INK, anchor="lm")
d.rounded_rectangle((940, 390, 1680, 620), radius=20, outline=ORG[1], width=4)
d.text((40, 465), "nRF Util（手順1）", font=B(40), fill=ORG[1], anchor="lm")
d.text((40, 525), "右の2つのコマンドを追加する（手順2）", font=R(29), fill=GRAY, anchor="lm")
box((960, 410, 1300, 600), "ble-sniffer", ["Wiresharkへ中継", "FWを含む"], ORG)
box((1320, 410, 1660, 600), "device", ["Dongleへ書き込む", "認識を確認する"], ORG)

# Dongle ⇔ nRF Util
varrow(1000, 204, 406, GRAY)
label(1024, 250, ["受信した", "パケット"], 1325)
varrow(1360, 406, 204, GRAY)
label(1384, 250, ["FWを書き込む", "（手順4）"], 1690)

# ble-sniffer → Wireshark
varrow(1000, 604, 716, GRAY)
label(1024, 670, ["パケットを渡す（手順3で登録する）"], 1660)
box((960, 720, 1660, 875), "Wireshark", ["一覧、中身の表示、フィルタ（3.1）"], MUTE)
d.text((40, 798), "解析ソフトウェア", font=B(40), fill=INK, anchor="lm")

im.save(OUT, optimize=True)
print(OUT.name)
