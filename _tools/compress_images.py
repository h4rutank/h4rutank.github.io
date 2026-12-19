"""ブログ用の画像を img/ に圧縮して追加する。

ルール:
  - 写真: 長辺1920px以下に縮小し、JPEG品質85で保存 (拡張子 .jpeg)
  - 文字入りの図やスクリーンショット (--png): 劣化を避けてPNGのまま。可逆最適化のみ
  - ファイル名: MMDD_N (例: 0927_1.jpeg)。N は img/ 内の既存番号の続きから振る
  - EXIF (撮影位置のGPS情報など) は削除する。回転情報だけは画素に反映してから捨てる

使い方 (リポジトリのルートで):
  python _tools/compress_images.py 0927 写真1.HEIC 写真2.jpg
  python _tools/compress_images.py 0927 --png スクショ.png
"""
import argparse
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()  # iPhoneのHEICを読めるようにする
except ImportError:
    pass

MAX_EDGE = 1920
JPEG_QUALITY = 85
IMG_DIR = Path(__file__).resolve().parent.parent / "img"


def next_index(prefix):
    used = [int(m.group(1)) for p in IMG_DIR.iterdir()
            if (m := re.fullmatch(rf"{prefix}_(\d+)\.\w+", p.name))]
    return max(used, default=0) + 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix", help="日付4桁 (MMDD)")
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--png", action="store_true", help="文字入り画像としてPNGのまま保存する")
    args = ap.parse_args()

    if not re.fullmatch(r"\d{4}", args.prefix):
        sys.exit("prefix は MMDD の4桁で指定してください")

    idx = next_index(args.prefix)
    total_in = total_out = 0
    for src in args.files:
        im = ImageOps.exif_transpose(Image.open(src))
        if args.png:
            dst = IMG_DIR / f"{args.prefix}_{idx}.png"
            # スクリーンショットには使っていない透明チャンネルが付くことがあるので、
            # 完全に不透明なら RGB にして容量を減らす
            if im.mode == "RGBA" and im.getchannel("A").getextrema() == (255, 255):
                im = im.convert("RGB")
            im.save(dst, "PNG", optimize=True)
            # 元のPNGのほうが小さければ、再保存せず元ファイルをそのまま使う
            if src.suffix.lower() == ".png" and src.stat().st_size < dst.stat().st_size:
                dst.write_bytes(src.read_bytes())
        else:
            im.thumbnail((MAX_EDGE, MAX_EDGE), Image.LANCZOS)
            dst = IMG_DIR / f"{args.prefix}_{idx}.jpeg"
            im.convert("RGB").save(dst, "JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)
        size_in, size_out = src.stat().st_size, dst.stat().st_size
        total_in += size_in
        total_out += size_out
        print(f"{src.name} -> img/{dst.name}  {im.size[0]}x{im.size[1]}  "
              f"{size_in / 1e6:.2f}MB -> {size_out / 1e6:.2f}MB")
        idx += 1
    print(f"total {total_in / 1e6:.1f}MB -> {total_out / 1e6:.1f}MB")


if __name__ == "__main__":
    main()
