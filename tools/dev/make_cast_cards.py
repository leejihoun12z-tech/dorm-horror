"""캐릭터 일러스트(흰 바탕 전신) → 종이인형 카드 PNG(바탕 지움 + 흰 칼선 테두리 + 발 = 그림 맨 아래).
tech-plan §5-5-5 그림 규칙 1·4. 바탕 지우기 = rembg isnet-anime(이미 받아 둔 모델, ~/.u2net).

python -I tools/dev/make_cast_cards.py <원본 폴더> <출력 폴더>
CARDS 표: 출력 이름 = 원본 상대 경로. 출력은 assets/characters/cards/ (게임에 쓸 그림만 옮김, CLAUDE.md 아트 자료 규칙)
"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter
from rembg import new_session, remove

BORDER = 16  # 칼선 두께(px, 원본 약 2000px 높이 기준 ≈ 1.3cm)
CARDS = {
	"potoo": "potoo_human_20261130/potoo_front.png",               # 쏙독새 정면 기준 [사람 고름]
	"hachi": "hachi_polish_20261129/polish_d30_1.png",             # 팔척 H2·P1-1 손 모음 다듬은 판(기본 디자인)
	"backmouth": "backmouth4_looks_20261130/D3_dorm_hoodie.png",   # 뒤통수 입 4판 3 [임시 — 사람 고르기 전]
	"angler": "angler4_looks_20261130/B4_dorm_tshirt_hr2.png",     # 초롱아귀 4판 4 [임시 — 사람 고르기 전]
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


def main() -> None:
	src, dst = Path(sys.argv[1]), Path(sys.argv[2])
	dst.mkdir(parents=True, exist_ok=True)
	ses = new_session("isnet-anime")
	for name, rel in CARDS.items():
		im = Image.open(src / rel).convert("RGB")
		cut = remove(im, session=ses)  # RGBA
		a = cut.split()[3].point(lambda v: 0 if v < 24 else v)
		cut.putalpha(a)
		cut = cut.crop(cut.getbbox())  # 발 = 그림 맨 아래
		out = card(cut)
		out.save(dst / f"card_{name}.png", optimize=True)
		print(name, out.size)


if __name__ == "__main__":
	main()
