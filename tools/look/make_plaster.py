"""깨끗한 칠한 회벽 텍스처 만들기(사용자 12-01 "벽이랑 천장이 너무 그냥 하얀색이라 퀄리티가 떨어져 보여").
python -I tools/look/make_plaster.py <Moldy_Plaster_Wall 폴더> <출력 폴더>
원본: Megascans Moldy Plaster Wall(tmgmegtew, 이미 가져와 쓰는 표면) — 곰팡이·얼룩 색은 버리고 "고운 결"만 남김:
  - 바탕색: 밝기의 잔결(가우시안 40 px 빼기)만 ±6%로 + 아주 넓은 얼룩(가우시안 400 px)은 ±2.5%로 → 거의 흰 회색(평균 sRGB 236)
    색은 언리얼 재질 Tint로 입힘(아이보리·크림·연회색 등 — M_ExtSurface가 바탕색 × Tint)
  - 노멀·거칠기: 원본 그대로(원래 고운 결이라 칠한 벽처럼 보임)
  - 4K → 2K
"""
import glob
import os
import sys

import cv2
import numpy as np


def main():
	src, out = sys.argv[1], sys.argv[2]
	os.makedirs(out, exist_ok=True)
	bc = cv2.imread(glob.glob(os.path.join(src, "*BaseColor*"))[0])
	bc = cv2.resize(bc, (2048, 2048), interpolation=cv2.INTER_AREA)
	L = cv2.cvtColor(bc, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) / 255.0
	fine = L - cv2.GaussianBlur(L, (0, 0), 40)          # 고운 결
	broad = cv2.GaussianBlur(L, (0, 0), 400)
	broad = broad - broad.mean()                          # 아주 넓은 얼룩(벽이 너무 평평하지 않게)
	fine = fine / (np.percentile(np.abs(fine), 99) + 1e-6) * 0.06
	broad = broad / (np.abs(broad).max() + 1e-6) * 0.025
	v = np.clip(0.925 + fine + broad, 0.75, 1.0)
	img = (np.stack([v, v, v], -1) * 255).astype(np.uint8)
	cv2.imwrite(os.path.join(out, "T_HQ_Plaster_BaseColor.png"), img)
	for key, name in (("Normal", "T_HQ_Plaster_Normal.png"), ("Roughness", "T_HQ_Plaster_Roughness.png")):
		p = glob.glob(os.path.join(src, f"*{key}*"))[0]
		im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
		cv2.imwrite(os.path.join(out, name), cv2.resize(im, (2048, 2048), interpolation=cv2.INTER_AREA))
	print(f"바탕 평균 {v.mean():.3f} · 범위 {v.min():.3f}~{v.max():.3f} → {out}")


if __name__ == "__main__":
	main()
