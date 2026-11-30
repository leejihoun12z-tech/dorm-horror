"""룩 기준 잡기(look §15-17): 게임 창 스크린샷의 밝기를 숫자로 잰다.
python -I tools/look/look_metrics.py <스샷 폴더> <편집기 로그> [--sheet 모음.jpg]
로그의 [DormLook] <번호> <변형> <자리> 줄로 스샷 순서를 이름과 맞춤.
잼(CIE L*, 0~100):
  중앙값 L* — 화면 전체 밝기(사람 눈 기준)
  가운데 L* — 화면 가운데 1/3(보는 곳)
  날아감 % — 거의 흰색(L* > 97) 비율 · 뭉개짐 % — 거의 검정(L* < 6) 비율
  바닥 L* — 어두운 쪽 1% 지점(진한 검정 금지 규칙 확인)
"""
import glob
import os
import re
import sys

import cv2
import numpy as np


def lstar(bgr):
	lab = cv2.cvtColor(bgr.astype(np.float32) / 255.0, cv2.COLOR_BGR2LAB)
	return lab[..., 0]


def main():
	d, logp = sys.argv[1], sys.argv[2]
	sheet = sys.argv[sys.argv.index("--sheet") + 1] if "--sheet" in sys.argv else ""
	names = {}
	for line in open(logp, encoding="utf-8", errors="ignore"):
		m = re.search(r"\[DormLook\] (\d+) (\S+) (\S+)", line)
		if m:
			names[int(m.group(1))] = (m.group(2), m.group(3))
	shots = sorted(glob.glob(os.path.join(d, "ScreenShot*.png")))
	rows = []
	thumbs = []
	for i, f in enumerate(shots):
		img = cv2.imread(f)
		L = lstar(img)
		h, w = L.shape
		mid = L[h // 3: 2 * h // 3, w // 3: 2 * w // 3]
		v, place = names.get(i, ("?", "?"))
		r = (v, place, float(np.median(L)), float(np.median(mid)), float((L > 97).mean() * 100), float((L < 6).mean() * 100), float(np.percentile(L, 1)))
		rows.append(r)
		t = cv2.resize(img, (400, 225))
		cv2.putText(t, f"{i}", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
		thumbs.append(t)
	print("번호\t변형\t자리\t중앙값L*\t가운데L*\t날아감%\t뭉개짐%\t바닥L*")
	for i, r in enumerate(rows):
		print(f"{i}\t{r[0]}\t{r[1]}\t{r[2]:.1f}\t{r[3]:.1f}\t{r[4]:.1f}\t{r[5]:.1f}\t{r[6]:.1f}")
	if sheet and thumbs:
		cols = 5
		while len(thumbs) % cols:
			thumbs.append(np.zeros_like(thumbs[0]))
		grid = np.vstack([np.hstack(thumbs[k:k + cols]) for k in range(0, len(thumbs), cols)])
		cv2.imwrite(sheet, grid, [cv2.IMWRITE_JPEG_QUALITY, 84])


if __name__ == "__main__":
	main()
