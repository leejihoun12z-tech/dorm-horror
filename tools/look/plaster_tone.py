"""스캔 벽 모듈(복도·방 Megascans 목조 학교 벽)의 회벽 부분만 색·결을 다시 입힘(사용자 12-01 "벽이 너무 그냥 하얀색").
python -I tools/look/plaster_tone.py <정리한 PNG 폴더(tex_clean3)> <출력 폴더> [--keys wal_01,wal_02,window] [--L 87 --a 1 --b 7 --grain 1.8]
- clean_albedo.py가 회벽을 거의 흰 단색(채도 0.45배·대비 0.35배)으로 만들어 "그냥 하얀 판"처럼 보였음
- 회벽 픽셀(밝고 채도 낮음, clean_albedo와 같은 기준) → 밝기 평균을 L로, 잔결은 grain배로 되살리고, 색은 아이보리(a, b)
- 나무·기둥은 그대로. 회벽과 나무 경계는 3 px 흐린 가면으로 섞음
상자 벽(현관·세면실)은 같은 색을 언리얼 재질 Tint로 맞춤(hq_finish.py, 값은 IVORY_LAB 같게)
"""
import glob
import os
import shutil
import sys

import cv2
import numpy as np


def arg(name, default):
	return type(default)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def tone(bgr8, Lt, at, bt, grain):
	img = bgr8.astype(np.float32) / 255.0
	lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
	L, A, B = cv2.split(lab)
	chroma = np.sqrt(A * A + B * B)
	m = ((L > 62.0) & (chroma < 14.0)).astype(np.uint8)
	# 넓은 회벽 판만(나무 가장자리·UV 여백의 밝은 점까지 칠하면 나무 둘레에 흰 점이 생겼음)
	m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
	n, lab_, stats, _ = cv2.connectedComponentsWithStats(m, 8)
	keep = np.zeros(n, bool)
	keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= 20000
	m = cv2.GaussianBlur(keep[lab_].astype(np.float32), (0, 0), 3.0)
	fine = L - cv2.GaussianBlur(L, (0, 0), 24.0)
	Ln = Lt + fine * grain
	out = cv2.merge([L * (1 - m) + Ln * m, A * (1 - m) + at * m, B * (1 - m) + bt * m])
	out = cv2.cvtColor(out, cv2.COLOR_LAB2BGR)
	return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), float(m.mean())


def main():
	src, dst = sys.argv[1], sys.argv[2]
	keys = arg("--keys", "wal_01,wal_02,window_dular").split(",")
	Lt, at, bt, grain = arg("--L", 87.0), arg("--a", 1.0), arg("--b", 7.0), arg("--grain", 1.8)
	os.makedirs(dst, exist_ok=True)
	for f in sorted(glob.glob(os.path.join(src, "*.png"))):
		name = os.path.basename(f)
		if any(k in name for k in keys):
			res, cover = tone(cv2.imread(f, cv2.IMREAD_COLOR), Lt, at, bt, grain)
			cv2.imwrite(os.path.join(dst, name), res)
			print(f"회벽 다시 칠함 {name} (회벽 {cover * 100:.0f}%)")
		else:
			shutil.copy(f, os.path.join(dst, name))


if __name__ == "__main__":
	main()
