"""UI 톤 시안 찍기: tone_mock.html을 톤(a·b·c) x 낮·밤으로 1600x900 찍고 비교 그림을 만든다.

python -I tools/ui/tone_mock/render.py <출력 폴더>
글꼴은 Google Fonts·jsdelivr에서 받아 오므로 인터넷이 필요하다.
"""
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]
TONES = [("a", "A 기숙사 게시판"), ("b", "B 관리 서류"), ("c", "C 반투명 유리")]
TIMES = [("day", "낮 · 대화"), ("night", "밤 · 순찰")]


def shoot(browser, url, out, profile):
    subprocess.run([
        browser, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1",
        "--window-size=1600,900", "--virtual-time-budget=8000", "--allow-file-access-from-files",
        f"--user-data-dir={profile}", f"--screenshot={out}", url,
    ], check=True, capture_output=True, timeout=120)


def main():
    out = pathlib.Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    browser = next(b for b in BROWSERS if pathlib.Path(b).exists())
    page = (HERE / "tone_mock.html").as_uri()
    shots = {}
    with tempfile.TemporaryDirectory() as profile:
        for tone, _ in TONES:
            for t, _ in TIMES:
                p = out / f"tone_{tone}_{t}.png"
                shoot(browser, f"{page}?tone={tone}&t={t}", p, profile)
                img = Image.open(p).convert("RGB")
                img.save(p.with_suffix(".jpg"), quality=90)
                p.unlink()
                shots[tone, t] = img
                print("찍음", p.with_suffix(".jpg").name, img.size)

    # 비교 그림: 줄 = 톤, 칸 = 낮·밤
    cw, ch, lw, th = 800, 450, 190, 44
    sheet = Image.new("RGB", (lw + cw * 2, th + ch * len(TONES)), (24, 24, 26))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", 24)
    for j, (_, label) in enumerate(TIMES):
        d.text((lw + j * cw + 14, 8), label, fill=(240, 220, 150), font=font)
    for i, (tone, label) in enumerate(TONES):
        d.text((12, th + i * ch + ch // 2 - 14), label, fill=(240, 220, 150), font=font)
        for j, (t, _) in enumerate(TIMES):
            sheet.paste(shots[tone, t].resize((cw, ch), Image.LANCZOS), (lw + j * cw, th + i * ch))
    sheet.save(out / "ui_tone_sheet.jpg", quality=88)
    print("비교 그림", out / "ui_tone_sheet.jpg")


if __name__ == "__main__":
    main()
