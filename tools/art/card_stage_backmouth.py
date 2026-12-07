"""눈 많은 아이(backmouth) 공포 단계 그림 → 정면 종이인형 카드 (2026-12-07 사용자 「카드 만들기」).
단계 그림(MyGodotGame-newgame assets/art_src/dorm/stage_manyeyes_20261207/)은 낮 앞 그림(four_views/backmouth_base/front.png)과
픽셀 자리가 같음 → 표정 카드와 같은 방식: 앞 그림을 한 번 오려(rembg) 그 알파·자르기 상자를 그대로 씀
= 낮 카드(card_backmouth_front.png · card_backmouth_face_*.png)와 크기·외곽이 1px도 안 다름 → 그대로 바꿔 끼울 수 있음.

  python -I tools/art/card_stage_backmouth.py
  → assets/characters/cards/card_backmouth_stage{2,3,4,5}_front.png   (① 기본 = card_backmouth_face_neutral.png 그대로)

④·⑤(검은 피부·머리)만 한 가지 더: rembg 알파는 가장자리가 부드럽고 목 옆 빈틈에서 선과 조금 어긋남 → 검은 면이 반투명해져
가장자리가 뿌옇게 보임(살색일 땐 안 보이던 것). 카드 안쪽(칼선 테두리 안)에서는 그림의 어두운 픽셀을 그 픽셀 진하기만큼 불투명하게 올림.
카드 알파(외곽·구멍)는 낮 카드와 똑같이 둠.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "dev"))
import numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove
from make_cast_cards import BORDER, card

SRC = Path(r"C:\Users\leeji\Projects\MyGodotGame-newgame\assets\art_src\dorm")
FRONT = SRC / "main_base_20261130" / "four_views" / "backmouth_base" / "front.png"
STAGE = SRC / "stage_manyeyes_20261207"
DST = ROOT / "assets" / "characters" / "cards"
# 12-07 사용자 「3을 2로 하고 3에 얼굴만 검게」: ② 얼굴 그림자(옛 ③) · ③ 얼굴만 검게(새로) · ④ 피부·머리 까매짐 · ⑤ 눈 많아짐. 옛 ② 정색(s2_cold)은 뺌.
STAGES = {2: "s3b_shadow", 3: "s3k_face", 4: "s4r_black", 5: "s5r_eyes"}


def solid_dark(im: Image.Image, ref: Image.Image) -> Image.Image:
	"""ref = card(im). 카드 안쪽에서 어두운 픽셀을 진하기만큼 불투명하게 다시 올림. 알파는 ref 그대로."""
	pad = BORDER + 4
	rgb = np.asarray(im.convert("RGB")).astype(np.float32)
	cov = np.clip((245.0 - rgb.min(2)) / 45.0, 0, 1) * 255          # 흰 바탕 0 → 어두운 선·면 255
	al = np.maximum(np.asarray(im.split()[3]).astype(np.float32), cov).astype(np.uint8)
	top = im.copy(); top.putalpha(Image.fromarray(al))
	base = Image.new("RGBA", ref.size, (0, 0, 0, 0)); base.alpha_composite(top, (pad, pad))
	out = Image.new("RGBA", ref.size, (252, 250, 245, 255)); out.alpha_composite(base)
	ra = np.asarray(ref.split()[3])
	o = np.asarray(out).copy(); r = np.asarray(ref)
	keep = ra < 255                                                   # 칼선 밖·구멍·바깥 가장자리 = 낮 카드 그대로
	o[keep] = r[keep]; o[..., 3] = ra
	return Image.fromarray(o)


def main() -> None:
	cut = remove(Image.open(FRONT).convert("RGB"), session=new_session("isnet-anime"))
	a = cut.split()[3].point(lambda v: 0 if v < 24 else v)
	box = a.getbbox()
	for n, name in STAGES.items():
		im = Image.open(STAGE / f"{name}.png").convert("RGB")
		assert im.size == a.size, (name, im.size)
		im.putalpha(a)
		out = card(im.crop(box))
		if n >= 4:
			out = solid_dark(im.crop(box), out)
		out.save(DST / f"card_backmouth_stage{n}_front.png", optimize=True)
		print(n, name, out.size, flush=True)


if __name__ == "__main__":
	main()
