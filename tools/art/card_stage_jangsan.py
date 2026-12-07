"""장산범(jangsan) 공포 단계 그림 → 정면 종이인형 카드 (2026-12-07 사용자 「A 밤2 사람 모습」).
단계 그림은 MyGodotGame-newgame assets/art_src/dorm/ (stage_jangsan_20261207 · night_main5_20261202).

  python -I tools/art/card_stage_jangsan.py
  → assets/characters/cards/card_jangsan_stage{2,3,4,5}_front.png   (① 기본 = card_jangsan_face_neutral.png 그대로)

② = 낮 앞 그림과 픽셀 자리가 같음 → 낮 카드와 같은 알파·자르기 상자 = 그대로 바꿔 끼울 수 있음.
③ 밤1 · ④ 밤2 = 머리카락·손톱 외곽이 달라서 자기 그림으로 오림(카드 크기가 낮 카드와 다름, 캔버스 배율은 같음).
⑤ = 밤2 외곽을 검게 채운 그림 → ④와 같은 알파 + 어두운 면을 불투명하게(card_stage_backmouth.solid_dark).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "dev"))
sys.path.insert(0, str(ROOT / "tools" / "art"))
from PIL import Image
from rembg import new_session, remove
from make_cast_cards import card
from card_stage_backmouth import solid_dark

SRC = Path(r"C:\Users\leeji\Projects\MyGodotGame-newgame\assets\art_src\dorm")
FRONT = SRC / "main_base_20261130" / "four_views" / "jangsan_stage" / "front.png"
STAGE = SRC / "stage_jangsan_20261207"
NIGHT = SRC / "night_main5_20261202"
DST = ROOT / "assets" / "characters" / "cards"


def alpha(ses, path: Path) -> Image.Image:
	cut = remove(Image.open(path).convert("RGB"), session=ses)
	return cut.split()[3].point(lambda v: 0 if v < 24 else v)


def make(n: int, path: Path, a: Image.Image, dark: bool = False) -> None:
	im = Image.open(path).convert("RGB")
	assert im.size == a.size, (path, im.size)
	im.putalpha(a)
	box = a.getbbox()
	out = card(im.crop(box))
	if dark:
		out = solid_dark(im.crop(box), out)
	out.save(DST / f"card_jangsan_stage{n}_front.png", optimize=True)
	print(n, path.name, out.size, flush=True)


def main() -> None:
	ses = new_session("isnet-anime")
	make(2, STAGE / "s2_odd.png", alpha(ses, FRONT))
	make(3, NIGHT / "n1" / "jangsan_night1.png", alpha(ses, NIGHT / "n1" / "jangsan_night1.png"))
	a2 = alpha(ses, NIGHT / "n2" / "jangsan_night2.png")
	make(4, NIGHT / "n2" / "jangsan_night2.png", a2)
	make(5, STAGE / "s5_black.png", a2, dark=True)


if __name__ == "__main__":
	main()
