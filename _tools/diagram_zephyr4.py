"""Zephyr入門 (4) の図を生成する。使い方: python _tools/diagram_zephyr4.py 出力フォルダ"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(sys.argv[1])
FD = "C:/Windows/Fonts/"
B = lambda s: ImageFont.truetype(FD + "meiryob.ttc", s)
R = lambda s: ImageFont.truetype(FD + "meiryo.ttc", s)
INK, GRAY = "#222222", "#555555"
BLUE = ("#dbe9fb", "#2f6db5")
GREEN = ("#dff3df", "#2f8f3a")
YELLOW = ("#fff1c7", "#b8860b")
RED = ("#fde0dc", "#c0392b")
MUTE = ("#eeeeee", "#888888")


def canvas(w, h):
    im = Image.new("RGB", (w, h), "white")
    return im, ImageDraw.Draw(im)


def box(d, xy, title, sub, col, ts=40, ss=30):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle(xy, radius=18, fill=col[0], outline=col[1], width=5)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if sub:
        d.text((cx, cy - 24), title, font=B(ts), fill=INK, anchor="mm")
        d.text((cx, cy + 30), sub, font=R(ss), fill=GRAY, anchor="mm")
    else:
        d.text((cx, cy), title, font=B(ts), fill=INK, anchor="mm")


def arrow(d, pts, color=GRAY):
    d.line(pts, fill=color, width=5, joint="curve")
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    L = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
    ux, uy = (bx - ax) / L, (by - ay) / L
    px, py = -uy, ux
    d.polygon([(bx, by), (bx - ux * 24 + px * 13, by - uy * 24 + py * 13),
               (bx - ux * 24 - px * 13, by - uy * 24 - py * 13)], fill=color)


def label(d, xy, lines, anchor="l", color=INK):
    """lines: (文字列, 太字か) の並び。xy は縦中央。白地を敷いて書く。"""
    x, y = xy
    h = 42
    y -= h * (len(lines) - 1) / 2
    for i, (s, bold) in enumerate(lines):
        f = B(32) if bold else R(30)
        a = {"l": "lm", "m": "mm", "r": "rm"}[anchor]
        bb = d.textbbox((x, y + i * h), s, font=f, anchor=a)
        d.rectangle((bb[0] - 8, bb[1] - 4, bb[2] + 8, bb[3] + 4), fill="white")
        d.text((x, y + i * h), s, font=f, fill=color, anchor=a)


def states():
    """Zephyr公式ドキュメントの thread_states.svg と同じ状態と遷移に、関数名を添える。"""
    im, d = canvas(1700, 1180)
    new = (40, 210, 380, 350)
    sus = (680, 30, 1020, 170)
    term = (1320, 210, 1660, 350)
    ready = (330, 560, 670, 720)
    run = (1030, 560, 1370, 720)
    wait = (680, 970, 1020, 1110)
    # start
    arrow(d, [(380, 280), (420, 280), (420, 560)])
    label(d, (405, 425), [("start", True), ("k_thread_create()", False), ("K_THREAD_DEFINE()", False)], "r")
    # resume / suspend
    arrow(d, [(680, 100), (580, 100), (580, 560)], RED[1])
    label(d, (600, 240), [("resume", True), ("k_thread_resume()", False)], "l", RED[1])
    arrow(d, [(1100, 560), (1100, 100), (1020, 100)], RED[1])
    label(d, (1120, 140), [("suspend", True), ("k_thread_suspend()", False)], "l", RED[1])
    # terminate / abort
    arrow(d, [(1290, 560), (1290, 280), (1320, 280)])
    label(d, (1308, 430), [("abort", True), ("k_thread_abort()", False), ("関数の終了", False)], "l")
    # interrupt / dispatch
    arrow(d, [(1200, 560), (1200, 470), (500, 470), (500, 560)])
    label(d, (850, 470), [("interrupt", True)], "m")
    arrow(d, [(500, 720), (500, 800), (1200, 800), (1200, 720)])
    label(d, (850, 800), [("dispatch", True)], "m")
    # wait
    arrow(d, [(1290, 720), (1290, 1040), (1020, 1040)], YELLOW[1])
    label(d, (1308, 885), [("I/O or event wait", True), ("k_sleep()", False), ("k_sem_take()", False),
                           ("k_msgq_get()", False), ("k_fifo_get()", False)], "l", "#8a6500")
    arrow(d, [(680, 1040), (420, 1040), (420, 720)], YELLOW[1])
    label(d, (405, 885), [("I/O or event", True), ("completion", True), ("時間の経過", False),
                          ("k_sem_give()", False), ("k_msgq_put()", False), ("k_fifo_put()", False)], "r", "#8a6500")
    box(d, new, "New", "", MUTE)
    box(d, sus, "Suspended", "", RED)
    box(d, term, "Terminated", "", MUTE)
    box(d, ready, "Ready", "実行を待つ", GREEN)
    box(d, run, "Running", "CPUで実行中", BLUE)
    box(d, wait, "Waiting", "", YELLOW)
    im.save(OUT / "z4_states.png")


def relation():
    """セマフォ、メッセージキュー、FIFOで、2つのスレッドが何を渡すか。"""
    im, d = canvas(1600, 700)
    rows = [("セマフォ", "カウンタ（合図だけ）", "k_sem_give()", "k_sem_take()", YELLOW),
            ("メッセージキュー", "データのコピー", "k_msgq_put()", "k_msgq_get()", GREEN),
            ("FIFO", "データへのポインタ", "k_fifo_put()", "k_fifo_get()", RED)]
    y = 40
    for name, what, put, get, col in rows:
        box(d, (40, y, 330, y + 160), "スレッド", "送る側", BLUE, 36)
        box(d, (590, y, 1010, y + 160), name, what, col, 36, 30)
        box(d, (1270, y, 1560, y + 160), "スレッド", "受ける側", BLUE, 36)
        for x0, x1, s in ((330, 590, put), (1010, 1270, get)):
            arrow(d, [(x0 + 8, y + 95), (x1 - 8, y + 95)])
            d.text(((x0 + x1) / 2, y + 55), s, font=R(30), fill=INK, anchor="mm")
        y += 230
    im.save(OUT / "z4_relation.png")


def timeline():
    """2章の実行順。横軸は実際の時間の長さに比例しない。"""
    im, d = canvas(1700, 860)
    x = [330, 500, 690, 880, 1150, 1330, 1500, 1660]
    lanes = [("main", "優先度0"), ("スレッドA", "優先度2"), ("スレッドB", "優先度10"), ("idle", "")]
    y = {i: 150 + i * 135 for i in range(4)}
    for i, (n, p) in enumerate(lanes):
        d.line((330, y[i] + 45, 1660, y[i] + 45), fill="#dddddd", width=3)
        d.text((40, y[i] + (28 if p else 45)), n, font=B(36), fill=INK, anchor="lm")
        if p:
            d.text((40, y[i] + 72), p, font=R(30), fill=GRAY, anchor="lm")

    def seg(lane, a, b, col, text):
        d.rounded_rectangle((x[a] + 4, y[lane] + 8, x[b] - 4, y[lane] + 82), radius=12,
                            fill=col[0], outline=col[1], width=4)
        d.text(((x[a] + x[b]) / 2, y[lane] + 45), text, font=R(30), fill=INK, anchor="mm")

    run = ("#5b93d6", "#2f6db5")

    def running(lane, a, b, text):
        d.rounded_rectangle((x[a] + 4, y[lane] + 8, x[b] - 4, y[lane] + 82), radius=12,
                            fill=run[0], outline=run[1], width=4)
        d.text(((x[a] + x[b]) / 2, y[lane] + 45), text, font=B(30), fill="white", anchor="mm")

    running(0, 0, 1, "Aを作る")
    running(1, 1, 2, "表示1")
    seg(1, 2, 5, RED, "Suspended")
    running(1, 5, 6, "表示4")
    seg(2, 0, 2, GREEN, "Ready")
    running(2, 2, 3, "表示2")
    seg(2, 3, 4, YELLOW, "Waiting")
    running(2, 4, 5, "表示3")
    seg(2, 5, 6, GREEN, "Ready")
    running(2, 6, 7, "終了")
    running(3, 3, 4, "idle")

    # 切り替えのきっかけ
    for xi, s, dy in ((2, "k_thread_suspend()", 0), (3, "k_sleep(500 ms)", 1),
                      (5, "k_thread_resume()", 0)):
        ty = 40 if dy == 0 else 100
        d.line((x[xi], ty + 22, x[xi], 690), fill="#999999", width=2)
        bb = d.textbbox((x[xi], ty), s, font=R(30), anchor="mm")
        d.rectangle((bb[0] - 6, bb[1] - 4, bb[2] + 6, bb[3] + 4), fill="white")
        d.text((x[xi], ty), s, font=R(30), fill=INK, anchor="mm")
    for xi, s in ((1, "2 ms"), (2, "6 ms"), (4, "511 ms"), (5, "514 ms")):
        d.text((x[xi] + 8, 712), s, font=B(30), fill=INK, anchor="lm")
    d.text((330, 780), "数値は、各表示の時刻。横の長さは、時間の長さに比例しない。",
           font=R(30), fill=GRAY, anchor="lm")
    d.rounded_rectangle((330, 815, 380, 850), radius=6, fill=run[0], outline=run[1], width=3)
    d.text((395, 832), "Running（CPUで実行中）", font=R(30), fill=GRAY, anchor="lm")
    im.save(OUT / "z4_timeline.png")


states()
relation()
timeline()
