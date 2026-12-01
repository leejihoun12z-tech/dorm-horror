"""캐릭터 일러스트(흰 바탕 전신) → 종이인형 카드 PNG(바탕 지움 + 흰 칼선 테두리 + 발 = 그림 맨 아래).
tech-plan §5-5-5 그림 규칙 1·4. 바탕 지우기 = rembg isnet-anime(이미 받아 둔 모델, ~/.u2net).

python -I tools/dev/make_cast_cards.py <원본 폴더> <출력 폴더>
출력은 assets/characters/cards/ (게임에 쓸 그림만 옮김, CLAUDE.md 아트 자료 규칙)

4면 (2026-12-01 사용자 「엔진에 4면 넣기」): 메인 6명 기준 그림 + 4면(아트 채팅 `main_base_20261130/four_views/<이름>/`)
  → card_<key>_front · _vleft · _vright · _back.png + cards_4view.json(크기 · 앞 그림 대비 사람 키 비율)
  vleft = 각도 LoRA 「left side view」(카메라가 캐릭터 왼쪽) 그림, vright = 「right side view」. 게임에서 어느 쪽에 쓰는지는 C++ ADormPaperCard가 정한다.
옛 한 장 카드(card_<key>.png, 11-30 임시)는 그대로 둔다(되돌릴 때 씀).

표정 (2026-12-02 사용자 「엔진 연결」): `--faces` → card_<key>_face_<표정>.png (앞 그림과 같은 크기·같은 오림)
  표정 그림(main_base_20261130/expressions/<이름>/<표정>.png)은 앞 그림과 픽셀 자리가 같고 얼굴만 다름 →
  앞 그림을 한 번 오려(rembg) 그 알파·자르기 상자를 그대로 씀 = 표정을 바꿔도 카드 외곽이 1px도 안 흔들림.
  python -I tools/dev/make_cast_cards.py <원본 폴더> <출력 폴더> --faces
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageFilter
from rembg import new_session, remove

BORDER = 16  # 칼선 두께(px, 원본 약 2000px 높이 기준 ≈ 1.3cm)
FV = "main_base_20261130/four_views"
VIEWS = {"front": "front.png", "vleft": "view_left.png", "vright": "view_right.png", "back": "back.png"}
CHARS = {   # 카드 이름 → 4면 폴더 (메인 6명 기준 그림, 사용자 11-30~12-01 고름)
	"hachi": "hachi_base",
	"backmouth": "backmouth_base",
	"potoo": "potoo_base",
	"angler": "angler_base",
	"jiangshi": "jiangshi_base",
	"jangsan": "jangsan_stage",
}


def card(im: Image.Image) -> Image.Image:
	pad = BORDER + 4
	base = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
	base.alpha_composite(im, (pad, pad))
	a = base.split()[3].point(lambda v: 255 if v > 100 else 0)
	big = a.filter(ImageFilter.MaxFilter(BORDER * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 128 else 0)
	out = Image.new("RGBA", base.size, (252, 250, 245, 0))
	out.putalpha(big)
	out.alpha_composite(base)
	return out


def cut_out(ses, path: Path) -> Image.Image:
	im = Image.open(path).convert("RGB")
	cut = remove(im, session=ses)  # RGBA
	a = cut.split()[3].point(lambda v: 0 if v < 24 else v)
	cut.putalpha(a)
	return cut.crop(cut.getbbox())  # 발 = 그림 맨 아래


FACES = ("neutral", "smile", "laugh", "laugh_burst", "shy", "surprised", "angry", "sad", "flustered", "scared")


def faces(ses, src: Path, dst: Path) -> None:
	for key, folder in CHARS.items():
		front = Image.open(src / FV / folder / "front.png").convert("RGB")
		cut = remove(front, session=ses)
		a = cut.split()[3].point(lambda v: 0 if v < 24 else v)
		box = a.getbbox()
		for e in FACES:
			p = src / "main_base_20261130" / "expressions" / key / f"{e}.png"
			im = Image.open(p).convert("RGB")
			im.putalpha(a)
			out = card(im.crop(box))
			out.save(dst / f"card_{key}_face_{e}.png", optimize=True)
		print(key, "faces", len(FACES), out.size, flush=True)


def main() -> None:
	src, dst = Path(sys.argv[1]), Path(sys.argv[2])
	if "--faces" in sys.argv:
		dst.mkdir(parents=True, exist_ok=True)
		faces(new_session("isnet-anime"), src, dst)
		return
	dst.mkdir(parents=True, exist_ok=True)
	ses = new_session("isnet-anime")
	info = {}
	for key, folder in CHARS.items():
		info[key] = {}
		front_h = None
		for view, fn in VIEWS.items():
			cut = cut_out(ses, src / FV / folder / fn)
			if front_h is None:
				front_h = cut.height
			out = card(cut)
			out.save(dst / f"card_{key}_{view}.png", optimize=True)
			# 그림 안 사람 키 / 앞 그림 사람 키 — 카드 높이를 방향마다 맞추는 데 씀
			info[key][view] = {"w": out.width, "h": out.height, "rel_h": round(cut.height / front_h, 4)}
			print(key, view, out.size, info[key][view]["rel_h"], flush=True)
	(dst / "cards_4view.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
	main()
