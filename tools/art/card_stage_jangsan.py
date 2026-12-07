"""장산범(jangsan) 공포 단계 그림 → 정면 종이인형 카드 (2026-12-07 사용자 「A 밤2 사람 모습」).
단계 그림은 MyGodotGame-newgame assets/art_src/dorm/ (stage_jangsan_20261207 · night_main5_20261202).

  python -I tools/art/card_stage_jangsan.py
  → assets/characters/cards/card_jangsan_stage{2,3,4,5}_front.png   (① 기본 = card_jangsan_face_neutral.png 그대로)

② = 낮 앞 그림과 픽셀 자리가 같음 → 낮 카드와 같은 알파·자르기 상자 = 그대로 바꿔 끼울 수 있음.
③ · ④ · ⑤ · ⑤b = 머리카락·손톱 외곽이 달라서 자기 그림으로 오림(카드 크기가 낮 카드와 다름, 캔버스 배율은 같음).
⑤ A(검은 몸)만 어두운 면을 불투명하게(card_stage_backmouth.solid_dark).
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


def alpha(ses, path: Path, lines: bool = False) -> Image.Image:
	cut = remove(Image.open(path).convert("RGB"), session=ses)
	a = cut.split()[3].point(lambda v: 0 if v < 24 else v)
	if lines:  # rembg가 놓친 옅은 잔머리 끝도 카드 안으로(안 넣으면 칼선 밖으로 삐져나와 잘려 보임)
		import numpy as np
		rgb = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
		cov = np.clip((245.0 - rgb.min(2)) / 45.0, 0, 1) * 255
		a = Image.fromarray(np.maximum(np.asarray(a), cov).astype(np.uint8))
	return a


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
	# 12-07 사용자 「345 다시 그려봐 5는 아예 다시」: ③④ = 낮 그림체 그대로 GPT로 다시(밤 1·2 흑백 그림 [폐기·대체])
	# ⑤ = 새로 두 안 — 5 = A 검은 몸 + 빛나는 눈·이빨(추천) · 5b = B 흰 호랑이 정령. 옛 ⑤ 밤 2 검은 실루엣 [폐기·대체]
	# 12-07 사용자 「3단계 역안 · 4·5 이빨·피부·머리카락 어색 · 3단계부터 귀랑 꼬리」 → 3판: ③ 역안 + 호랑이 귀·꼬리 · ④ 옅은 줄무늬·송곳니·손톱
	# · ⑤ 어둠 속 조명(푸른 그늘 + 빛나는 역안). 2판(찢어진 이빨 웃음 · 헝클어진 머리 · 검은 몸 / 흰 호랑이) [폐기·대체]
	# 12-07 사용자 「3,4 차이가 없는데」 → 4판: ④ 팔꿈치까지 털 장갑 · 긴 검은 손톱 · 어깨·목 털 · 귀·꼬리 크게 · 빛나는 역안 · 볼 줄무늬 2 · ⑤ = 새 ④ + 밤 푸른 조명. 3판 ④⑤ [폐기·대체]
	for n, name, dark in ((3, "s3_v3", False), (4, "s4_v4", False), (5, "s5_v4", False)):
		make(n, STAGE / f"{name}.png", alpha(ses, STAGE / f"{name}.png", lines=True), dark=dark)


if __name__ == "__main__":
	main()
