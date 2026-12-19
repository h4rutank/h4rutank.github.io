"""Zephyr入門 (6) の図を生成する。使い方: python _tools/diagram_zephyr6.py
img/1207_10.png（記事の全体の流れ）と img/1207_11.png（移行スキルの仕組み）を書き出す。
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

IMG = Path(__file__).resolve().parent.parent / "img"
FD = "C:/Windows/Fonts/"
B = lambda s: ImageFont.truetype(FD + "meiryob.ttc", s)
R = lambda s: ImageFont.truetype(FD + "meiryo.ttc", s)
INK, GRAY, LINE = "#111827", "#4b5563", "#374151"
BLUE = ("#dbeafe", "#1d4ed8")
ORG = ("#ffedd5", "#c2410c")
FILE = ("#f3f4f6", "#6b7280")


def box(d, xy, title, sub, col, tsize=34, ssize=28):
    d.rounded_rectangle(xy, radius=16, fill=col[0], outline=col[1], width=4)
    tx, cy = xy[0] + 40, (xy[1] + xy[3]) / 2  # 文字は左端にそろえる
    if sub:
        d.text((tx, cy - 20), title, font=B(tsize), fill=INK, anchor="lm")
        d.text((tx, cy + 25), sub, font=R(ssize), fill=GRAY, anchor="lm")
    else:
        d.text((tx, cy), title, font=B(tsize), fill=INK, anchor="lm")


def arrow(d, points, color=LINE, width=5):
    """折れ線の矢印。最後の区間は水平か垂直にする。"""
    d.line(points, fill=color, width=width)
    (x0, y0), (x, y) = points[-2], points[-1]
    ux = (x > x0) - (x < x0)
    uy = (y > y0) - (y < y0)
    d.polygon([(x, y), (x - ux * 20 - uy * 11, y - uy * 20 + ux * 11),
               (x - ux * 20 + uy * 11, y - uy * 20 - ux * 11)], fill=color)


def legend(d, x, y, items):
    for col, label in items:
        d.rounded_rectangle((x, y - 16, x + 44, y + 16), radius=6, fill=col[0], outline=col[1], width=3)
        d.text((x + 60, y), label, font=R(28), fill=INK, anchor="lm")
        x += 90 + d.textlength(label, font=R(28)) + 40


def overview():
    im = Image.new("RGB", (1200, 830), "white")
    d = ImageDraw.Draw(im)
    steps = [
        ("移行元のアプリを作り、DKで動かす", "nRF54L15 DK、adv_blinky", ORG, "2章"),
        ("コードを移行して、ビルドする", "移行スキル ti-ccstudio-migrate-to-ti", BLUE, "3章"),
        ("ボードに書き込む", "LP-EM-CC2340R53、UniFlash", ORG, "4章"),
        ("動作を移行元と比べる", "シリアルモニタ、LED、nRF Sniffer", ORG, "4章"),
        ("テストを作って実行する", "動作検証スキル ti-ccstudio-test-migration", BLUE, "4章"),
    ]
    y = 20
    for i, (title, sub, col, chapter) in enumerate(steps):
        box(d, (100, y, 1020, y + 105), title, sub, col)
        d.text((1070, y + 52), chapter, font=B(32), fill=GRAY, anchor="lm")
        if i < len(steps) - 1:
            arrow(d, [(560, y + 105), (560, y + 143)])
        y += 145
    legend(d, 140, 795, [(BLUE, "スキルで実行"), (ORG, "スキルの外の作業")])
    im.save(IMG / "1207_10.png", optimize=True)


def skill():
    width = 1260
    im = Image.new("RGB", (width, 2300), "white")
    d = ImageDraw.Draw(im)
    x0, x1 = 70, 680    # サブエージェントの箱の左右
    fx0, fx1 = 820, 1225  # ファイルの箱の左右
    pad = 40            # 箱の左端から文字の左端まで
    cx = (x0 + x1) // 2
    h = 140             # 箱の高さ
    gap = 80            # 箱と箱の間（矢印の長さ）

    def lbox(xy, name, role, col, tsize=34):
        """文字を左端にそろえた箱。名前は上から48px、説明は上から98pxの高さに置く。"""
        bx0, by0, bx1, by1 = xy
        d.rounded_rectangle(xy, radius=16, fill=col[0], outline=col[1], width=4)
        if role:
            d.text((bx0 + pad, by0 + 48), name, font=B(tsize), fill=INK, anchor="lm")
            d.text((bx0 + pad, by0 + 98), role, font=R(29), fill=GRAY, anchor="lm")
        else:
            d.text((bx0 + pad, (by0 + by1) / 2), name, font=B(tsize), fill=INK, anchor="lm")

    def agent(y, name, role, col=BLUE, height=h):
        lbox((x0, y, x1, y + height), name, role, col)
        return y + height

    def down(y):
        arrow(d, [(cx, y), (cx, y + gap)], width=6)
        return y + gap

    lbox((x0, 20, fx1, 165), "オーケストレーター（SKILL.md）",
         "サブエージェントを1つずつ順に呼び出し、判断が必要ならユーザーに質問する", BLUE, 38)
    y = down(165)
    d.text((cx + 30, 205), "上から順に実行", font=R(28), fill=GRAY, anchor="lm")
    y = down(agent(y, "target-resolver", "移行先を特定する"))
    y = down(agent(y, "source-analyzer", "移行元を調べる"))
    plan_y = y
    y = down(agent(y, "migration-planner", "計画を作る"))
    y = down(agent(y, "ユーザーに実行を確認", "", ORG, 110))
    init_y = y
    y = down(agent(y, "project-initializer-zephyr", "アプリのひな形を作る"))
    group_top = y
    d.text((x0 + pad, y + 48), "領域（core、ble）ごとに繰り返す", font=B(30), fill=BLUE[1], anchor="lm")
    y = down(agent(y + 95, "devicetree-configurator", "overlayとprj.confを設定する"))
    group_bottom = agent(y, "area-porter", "コードを書き換える") + 35
    d.rounded_rectangle((35, group_top, 715, group_bottom), radius=22, outline=BLUE[1], width=3)
    y = down(group_bottom)
    verify_y = y
    end = agent(y, "build-verifier", "ビルドし、失敗したら修正する")

    def to_file(start, y, label):
        arrow(d, [(start, y), (fx0, y)], width=6)
        d.text((x1 + 50, y - 34), label, font=R(28), fill=GRAY, anchor="lm")

    lbox((fx0, plan_y, fx1, plan_y + h), "migration-plan.md", "実行順の計画", FILE, 30)
    to_file(x1, plan_y + h // 2, "作成")
    d.rounded_rectangle((fx0, init_y, fx1, end), radius=16, fill=FILE[0], outline=FILE[1], width=4)
    d.text((fx0 + pad, init_y + 48), "migration-report.md", font=B(30), fill=INK, anchor="lm")
    d.text((fx0 + pad, init_y + 98), "結果と進み具合", font=R(29), fill=GRAY, anchor="lm")
    to_file(x1, init_y + h // 2, "作成")
    to_file(715, (group_top + group_bottom) // 2, "追記")
    to_file(x1, verify_y + h // 2, "追記")
    for text, size, limit in (("migration-report.md", 30, fx1 - fx0 - pad - 15),
                              ("project-initializer-zephyr", 34, x1 - x0 - pad - 15)):
        assert d.textlength(text, font=B(size)) <= limit, text
    im.crop((0, 0, width, end + 25)).save(IMG / "1207_11.png", optimize=True)


overview()
skill()
