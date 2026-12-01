"""UI 한 벌 v1 비교 그림: set_mock.html 새 장면 4개 + 실험 시안 4개를 하루 순서로 찍어 잇는다.

python -I tools/ui/exp_mock/render_set.py docs/plan/img
  → img/ui_set_20261201/set_1..8.jpg(하루 순서) + ui_set_sheet.jpg
"""
import pathlib
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tone_mock"))
import render as tone  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
# (파일, 이름) — 하루 순서
ORDER = [  # (페이지, v, 이름) — clean=1: 시안 번호·왼쪽 위 시간 HUD 뺌(시간은 폰에서만, ui-plan §4-3)
    ("set_mock.html", 1, "① 낮 걷기 — 폰 넣음 (알림 한 줄)"),
    ("set_mock.html", 2, "② Tab — 폰 꺼냄 (시간·할 일·단톡방)"),
    ("set_mock.html", 3, "③ 짧은 말 — 공간 말풍선 + 보고 고르기"),
    ("exp_mock.html", 3, "④ 긴 대화 — 대화 화면 (15일차~ 지워지는 대사)"),
    ("set_mock.html", 4, "⑤ 밤 순찰 — 점검표 + 방향 자막 + 폰 알림"),
    ("exp_mock2.html", 9, "⑥ 밤 한 장면 — 큰 글자"),
    ("exp_mock2.html", 8, "⑦ 리미널 — 캠코더 화면"),
    ("exp_mock2.html", 14, "⑧ Esc — 게시판 메뉴"),
]


def main():
    img_root = pathlib.Path(sys.argv[1]).resolve()
    out = img_root / "ui_set_20261201"
    out.mkdir(parents=True, exist_ok=True)
    browser = next(b for b in tone.BROWSERS if pathlib.Path(b).exists())
    with tempfile.TemporaryDirectory() as profile:
        for i, (page, v, _) in enumerate(ORDER, 1):
            p = out / f"set_{i}.png"
            tone.shoot(browser, f"{(HERE / page).as_uri()}?v={v}&clean=1", p, profile)
            Image.open(p).convert("RGB").save(p.with_suffix(".jpg"), quality=90)
            p.unlink()
            print("shot", f"set_{i}.jpg")
    cw, ch, gap, lh = 800, 450, 6, 40
    font = ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", 22)
    sheet = Image.new("RGB", (cw * 2 + gap, (ch + lh) * 4 + gap * 3), (24, 24, 26))
    d = ImageDraw.Draw(sheet)
    for i, (_, _, label) in enumerate(ORDER):
        x, y = (i % 2) * (cw + gap), (i // 2) * (ch + lh + gap)
        d.text((x + 12, y + 7), label, fill=(240, 220, 150), font=font)
        sheet.paste(Image.open(out / f"set_{i + 1}.jpg").convert("RGB").resize((cw, ch), Image.LANCZOS), (x, y + lh))
    sheet.save(out / "ui_set_sheet.jpg", quality=88)
    print("sheet", out / "ui_set_sheet.jpg")


if __name__ == "__main__":
    main()
