"""UI 실험 시안 찍기 → 1600x900 한 장씩 + 비교 그림.

python -I tools/ui/exp_mock/render.py <출력 폴더> [1|2]
  1 (기본) = exp_mock.html  v=1..6  → ui_exp_sheet.jpg  (2열)
  2        = exp_mock2.html v=7..14 → ui_exp2_sheet.jpg (2열)
"""
import pathlib
import sys
import tempfile

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tone_mock"))
import render as tone  # noqa: E402  (찍는 함수 재사용)

HERE = pathlib.Path(__file__).resolve().parent
SETS = {
    "1": ("exp_mock.html", range(1, 7), "ui_exp_sheet.jpg"),
    "2": ("exp_mock2.html", range(7, 15), "ui_exp2_sheet.jpg"),
}


def main():
    out = pathlib.Path(sys.argv[1]).resolve()
    page_name, vs, sheet_name = SETS[sys.argv[2] if len(sys.argv) > 2 else "1"]
    out.mkdir(parents=True, exist_ok=True)
    browser = next(b for b in tone.BROWSERS if pathlib.Path(b).exists())
    page = (HERE / page_name).as_uri()
    shots = []
    with tempfile.TemporaryDirectory() as profile:
        for v in vs:
            p = out / f"exp_{v}.png"
            tone.shoot(browser, f"{page}?v={v}", p, profile)
            img = Image.open(p).convert("RGB")
            img.save(p.with_suffix(".jpg"), quality=90)
            p.unlink()
            shots.append(img)
            print("shot", p.with_suffix(".jpg").name)
    cw, ch, gap = 800, 450, 6
    rows = (len(shots) + 1) // 2
    sheet = Image.new("RGB", (cw * 2 + gap, ch * rows + gap * (rows - 1)), (24, 24, 26))
    for i, img in enumerate(shots):
        sheet.paste(img.resize((cw, ch), Image.LANCZOS), ((i % 2) * (cw + gap), (i // 2) * (ch + gap)))
    sheet.save(out / sheet_name, quality=88)
    print("sheet", out / sheet_name)


if __name__ == "__main__":
    main()
