"""UI 실험 시안 찍기: exp_mock.html?v=1..6 을 1600x900으로 찍고 3x2 비교 그림을 만든다.

python -I tools/ui/exp_mock/render.py <출력 폴더>
"""
import pathlib
import sys

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tone_mock"))
import render as tone  # noqa: E402  (찍는 함수 재사용)

HERE = pathlib.Path(__file__).resolve().parent
COUNT = 6


def main():
    import tempfile
    out = pathlib.Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    browser = next(b for b in tone.BROWSERS if pathlib.Path(b).exists())
    page = (HERE / "exp_mock.html").as_uri()
    shots = []
    with tempfile.TemporaryDirectory() as profile:
        for v in range(1, COUNT + 1):
            p = out / f"exp_{v}.png"
            tone.shoot(browser, f"{page}?v={v}", p, profile)
            img = Image.open(p).convert("RGB")
            img.save(p.with_suffix(".jpg"), quality=90)
            p.unlink()
            shots.append(img)
            print("shot", p.with_suffix(".jpg").name)
    cw, ch, gap = 800, 450, 6
    sheet = Image.new("RGB", (cw * 2 + gap, ch * 3 + gap * 2), (24, 24, 26))
    for i, img in enumerate(shots):
        sheet.paste(img.resize((cw, ch), Image.LANCZOS), ((i % 2) * (cw + gap), (i // 2) * (ch + gap)))
    sheet.save(out / "ui_exp_sheet.jpg", quality=88)
    print("sheet", out / "ui_exp_sheet.jpg")


if __name__ == "__main__":
    main()
