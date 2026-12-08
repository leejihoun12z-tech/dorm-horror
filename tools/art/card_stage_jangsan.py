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
		a = np.maximum(np.asarray(a), cov)
		# 12-08 6판 ⑤: 긴 머리카락 가닥 사이 작은 빈틈이 투명하게 뚫려 카드에 어두운 점·「ㄱ」 자국 → 작은 구멍만 메움(큰 빈 곳은 그대로)
		import scipy.ndimage as nd
		solid = a > 24
		holes, n = nd.label(nd.binary_fill_holes(solid) & ~solid)
		if n:
			area = nd.sum(np.ones_like(holes), holes, range(1, n + 1))
			small = np.isin(holes, 1 + np.flatnonzero(area < 6000))
			a[small] = 255
		a = Image.fromarray(a.astype(np.uint8))
	return a


def round_card(im: Image.Image) -> Image.Image:
	"""make_cast_cards.card와 같은 칼선(두께 BORDER)인데 네모 MaxFilter 대신 둥근 거리로 넓힘.
	12-08 8판 ⑤: 털 귀·갈기 끝마다 네모가 붙어 칼선이 계단처럼 보였음."""
	import numpy as np
	import scipy.ndimage as nd
	from make_cast_cards import BORDER
	pad = BORDER + 4
	base = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
	base.alpha_composite(im, (pad, pad))
	solid = np.asarray(base)[..., 3] > 100
	near = nd.distance_transform_edt(~solid) <= BORDER
	big = nd.gaussian_filter(near.astype(np.float32), 1.2) > 0.5
	out = Image.new("RGBA", base.size, (252, 250, 245, 0))
	out.putalpha(Image.fromarray((big * 255).astype(np.uint8)))
	out.alpha_composite(base)
	return out


def make(n: int, path: Path, a: Image.Image, dark: bool = False) -> None:
	im = Image.open(path).convert("RGB")
	assert im.size == a.size, (path, im.size)
	im.putalpha(a)
	box = a.getbbox()
	out = round_card(im.crop(box))
	if dark:
		out = solid_dark(im.crop(box), out)
	# 12-08 6판 ⑤: 칼선이 머리카락 사이를 둘러싸며 생긴 작은 빈 곳(어두운 「ㄱ」 자국) → 칼선 종이색으로 메움
	import numpy as np
	import scipy.ndimage as nd
	o = np.asarray(out).copy()
	solid = o[..., 3] > 0
	holes, k = nd.label(nd.binary_fill_holes(solid) & ~solid)
	if k:
		area = nd.sum(np.ones_like(holes), holes, range(1, k + 1))
		small = np.isin(holes, 1 + np.flatnonzero(area < 8000))
		o[small] = (252, 250, 245, 255)
		out = Image.fromarray(o)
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
	# 12-08 사용자 참고 그림 + 「기존 그림체랑 너무 달라짐 · 3단계부터 얼굴 팔 다리 피부 다 하얗게」 → 6판: ③④⑤ 모두 낮 원본에서 한 번씩만 고침(이어 그리면 그림체가 흐려짐) · 흰 피부 · ③ 이마 무늬 · ④ 허리 머리·뺨 무늬·붉은 역안·다문 이빨 · ⑤ 무릎 아래 털 머리·호랑이 탈 얼굴·벌린 이빨 웃음 · 푸른 조명 뺌(게임 조명으로)
	# 12-08 사용자 「4 5 너무 다른 캐릭터 같고 팔이랑 손쪽 어색 · 5번 머리카락 과해」 → 7판: ④⑤ = ③ 그림 그대로 + GPT가 고친 칸만 끼움(얼굴 · 손톱 · ⑤ 허벅지 무늬) · 단발 그대로 · 털 장갑·긴 머리 [폐기·대체]
	# 12-08 사용자 「3에서 4 5 얼굴 표정 말고는 너무 차이가 없는데」 → 8판: 7판 위에 칸 3개씩 더 끼움(머리·포즈 그대로) — ④ 큰 귀·목 털·팔 줄무늬·굵은 꼬리 ·
	# ⑤ 아주 큰 털 귀·목·어깨 털 갈기·팔꿈치 아래 털·긴 손톱·아주 굵고 높이 든 꼬리. 귀 자리 때문에 캔버스 위 +120px(카드는 자기 그림으로 오림). 7판 ④⑤ [폐기·대체]
	for n, name, dark in ((3, "s3_v6", False), (4, "s4_v8", False), (5, "s5_v8", False)):
		make(n, STAGE / f"{name}.png", alpha(ses, STAGE / f"{name}.png", lines=True), dark=dark)


if __name__ == "__main__":
	main()
