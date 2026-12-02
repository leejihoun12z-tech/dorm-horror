"""받은 외부 모델(glb) 텍스처에서 일부만 우리 색으로 다시 칠해 PNG로 둔다(원본 glb는 그대로, git 제외 폴더에만 씀).
실행: python -I tools/look/ext_retex.py <glb 폴더(DORM_EXT_SF)>
결과: <폴더>/sf_<이름>__retex_<파라미터>.png → import_ext_assets.py가 그 모델 재질의 <파라미터> 텍스처로 바꿔 끼움
규칙(RULES): 모델 이름 → (텍스처 번호, 파라미터, [(x0, y0, x1, y1, 고를 색 조건, 새 색)])
  sf_purifier: 몸통 앞 세로 띠·위 네모의 파란 대리석 무늬 → 은회색(한국 냉온정수기처럼 무늬 없는 몸통, 12-02).
               같은 텍스처의 파란 냉수 표시(오른쪽 아래)는 건드리지 않음
"""
import json
import os
import struct
import sys
from io import BytesIO

from PIL import Image


def bluish(p):
	r, g, b = p[:3]
	return b > r + 12 or (r + g + b) < 300  # 대리석 = 파랑~검정 얼룩(바탕 회색 0xDD는 제외)


SILVER = (184, 186, 189)
RULES = {
	"sf_purifier": (0, "DiffuseTexture", [(40, 1160, 270, 1810, bluish, SILVER), (585, 565, 860, 880, bluish, SILVER), (615, 1380, 845, 1415, bluish, SILVER)]),
}


def glb_images(path):
	b = open(path, "rb").read()
	jl = struct.unpack("<I", b[12:16])[0]
	j = json.loads(b[20:20 + jl])
	bin0 = 20 + jl + 8
	out = []
	for im in j.get("images", []):
		bv = j["bufferViews"][im["bufferView"]]
		o = bin0 + bv.get("byteOffset", 0)
		out.append(b[o:o + bv["byteLength"]])
	return out


def main(folder):
	for name, (idx, param, boxes) in RULES.items():
		src = os.path.join(folder, f"{name}.glb")
		if not os.path.exists(src):
			print(f"없음: {src}")
			continue
		im = Image.open(BytesIO(glb_images(src)[idx])).convert("RGB")
		px = im.load()
		n = 0
		for x0, y0, x1, y1, pick, col in boxes:
			for y in range(max(0, y0), min(im.height, y1)):
				for x in range(max(0, x0), min(im.width, x1)):
					if pick(px[x, y]):
						px[x, y] = col
						n += 1
		dst = os.path.join(folder, f"{name}__retex_{param}.png")
		im.save(dst)
		print(f"{name}: {n} 화소 다시 칠함 → {dst}")


if __name__ == "__main__":
	main(sys.argv[1])
