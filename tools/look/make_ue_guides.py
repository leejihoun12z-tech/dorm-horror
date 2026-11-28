"""Unreal 회색 상자에서 뽑은 화면·깊이(DormHorror/Scripts/dev/shoot_guides.py) → ComfyUI 구도 가이드.
결과: tools/look/guides/<보기>_depth.png (가까울수록 밝음) · <보기>_lines.png (흰 선, 검은 바탕) · <보기>_clay.png (원본 화면)
사용: python tools/look/make_ue_guides.py
"""
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
UE = HERE.parents[1] / "DormHorror" / "Saved"
W, H = 1344, 756
GW, GH = 280, 158
VIEWS = ["corridor_ue", "room_ue", "lounge_ue"]


def main() -> None:
	out = HERE / "guides"
	for v in VIEWS:
		d = np.fromfile(UE / "LookGuides" / f"{v}_depth.bin", dtype=np.float32).reshape(GH, GW)
		hit = d > 0
		inv = np.zeros_like(d)
		inv[hit] = 1.0 / np.maximum(d[hit], 30.0)  # 가까울수록 큰 값(시차)
		lo, hi = np.percentile(inv[hit], 1), np.percentile(inv[hit], 99)
		img = np.clip((inv - lo) / max(hi - lo, 1e-6), 0, 1)
		img[~hit] = 0
		img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
		img = cv2.GaussianBlur(img, (0, 0), 2.0)
		cv2.imwrite(str(out / f"{v}_depth.png"), (np.clip(img, 0, 1) * 255).astype(np.uint8))
		lit = cv2.imread(str(UE / "Screenshots" / "WindowsEditor" / f"guide_{v}.png"))
		lit = cv2.resize(lit, (W, H), interpolation=cv2.INTER_AREA)
		cv2.imwrite(str(out / f"{v}_clay.png"), lit)
		g = cv2.GaussianBlur(cv2.cvtColor(lit, cv2.COLOR_BGR2GRAY), (0, 0), 1.2)
		edges = cv2.Canny(g, 18, 55)
		edges = cv2.dilate(edges, np.ones((2, 2), np.uint8))
		cv2.imwrite(str(out / f"{v}_lines.png"), edges)
		print(v, "깊이 맞음", int(hit.sum()), "/", GW * GH, "선 비율", round(float((edges > 0).mean()), 3))


main()
