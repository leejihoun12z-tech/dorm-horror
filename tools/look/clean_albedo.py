"""바탕색 정리(반실사 §5-5 ②): 낡은 스캔 텍스처에서 때·얼룩을 빼고 나무를 밝은 꿀색 쪽으로 당긴다.
실행: python -I tools/look/clean_albedo.py <입력 폴더> <출력 폴더> [--preview 미리보기.jpg] [--strength 1.0]
  --strength: 나무 정리 세기(1 = 아래 값 그대로, 2 = 밝기 더하기·붉은기 빼기를 두 배. 노란기는 그대로)
  --gray-lift: 넓게 회색(채도 낮고 어두운) 판을 따뜻한 밝은 판으로(학교 책상 회색 상판용, 사용자 11-30 "다음 작업")
입력: dev/export_textures.py가 내보낸 *_texture_0.png(Megascans 일본 목조 학교 모듈)
방법(Lab 색 공간, 값은 전부 [작업값]):
  1) 큰 얼룩 줄이기: 밝기를 넓은 평균(가우시안) 쪽으로 BASE_K만큼 당김
  2) 결 남기기: 양방향 필터로 나눈 잔결(detail)은 DETAIL_K배로 약하게 남김
  3) 나무: 밝기 +WOOD_LIFT, 붉은기(a) WOOD_A배, 노란기(b) WOOD_B배 → 덜 붉고 밝은 나무
  4) 회벽: 채도 PL_CHROMA배 + 살짝 따뜻하게(b +PL_WARM), 밝기 대비 더 줄임
  5) UV 여백(큰 검은 덩어리)은 둘레 색으로 채움(밉맵 번짐 막기)
근거: Kubas·Polygon Pictures(텍스처 대비를 줄이고 색을 팔레트로), ref-stylized-realism §5-5
"""
import glob
import os
import sys

import cv2
import numpy as np

BASE_K = 0.55      # 큰 얼룩 대비 남길 비율
DETAIL_K = 0.6     # 잔결 남길 비율
WOOD_LIFT = 12.0   # 나무 밝기 더하기(L 0~100)
WOOD_A = 0.65
WOOD_B = 0.92
PL_CHROMA = 0.45
PL_WARM = 2.5
PL_BASE_K = 0.35


def clean(bgr8, st=1.0, gray_lift=False):
	img = bgr8.astype(np.float32) / 255.0
	lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)  # L 0~100, a/b ±127
	L, A, B = cv2.split(lab)
	pad = uv_padding(bgr8)  # UV 여백(큰 검은 덩어리만)
	chroma = np.sqrt(A * A + B * B)
	plaster = ((L > 62.0) & (chroma < 14.0)).astype(np.float32)
	plaster = cv2.GaussianBlur(plaster, (0, 0), 3.0)
	wood = (1.0 - plaster) * (~pad)

	# 1·2) 밝기: 넓은 평균 + (중간 얼룩 × BASE_K) + (잔결 × DETAIL_K)
	Lf = np.where(pad, np.nan, L)
	mean = cv2.GaussianBlur(np.nan_to_num(Lf, nan=float(np.nanmean(Lf))), (0, 0), 48.0)
	base = cv2.bilateralFilter(L, 9, 12.0, 7.0)
	detail = L - base
	k = BASE_K * wood + PL_BASE_K * plaster
	Ln = mean + (base - mean) * k + detail * DETAIL_K
	Ln = Ln + WOOD_LIFT * st * wood

	# 3·4) 색
	wa = max(0.3, 1.0 - (1.0 - WOOD_A) * st)  # 붉은기를 다 빼면 누런 카키색이 됨 → 30%는 남김
	# 붉은기(a>0)만 줄이고 초록(a<0, 칠판)은 그대로 · 노란기(b)는 세기와 무관하게 한 번만 → 바랜 회색이 아니라 밝은 원목
	A_w = np.where(A > 0, A * wa, A)
	An = A_w * wood + A * PL_CHROMA * plaster
	Bn = B * (WOOD_B * wood + PL_CHROMA * plaster) + PL_WARM * plaster
	# 얼룩 색(채도 튀는 곳)도 평균 쪽으로
	An = cv2.GaussianBlur(An, (0, 0), 1.5)
	Bn = cv2.GaussianBlur(Bn, (0, 0), 1.5)

	if gray_lift:
		# 넓게(반경 ~60px) 채도 낮고(<7) 어두운(<58) 큰 판 → 둘레 나무 평균색의 밝은 판으로(명암 차 0.35배)
		# 시행착오: ① 어두운 곳만 올림 = 얼룩덜룩 + 회색 이음새가 하얀 줄 ② 판만 골랐지만 가면에 구멍 = 젖소 무늬
		#           → 가면 구멍을 메우고(닫기 + 안쪽 채우기) 판 전체를 한 색으로
		mc = cv2.GaussianBlur(np.sqrt(An * An + Bn * Bn), (0, 0), 30.0)
		ml = cv2.GaussianBlur(Ln, (0, 0), 30.0)
		m = ((mc < 7.0) & (ml < 58.0) & (~pad)).astype(np.uint8)
		m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((61, 61), np.uint8))
		cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
		m = np.zeros_like(m)
		cv2.drawContours(m, [c for c in cs if cv2.contourArea(c) > 40000], -1, 1, thickness=-1)
		m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((41, 41), np.uint8))
		if m.any():
			woodpx = (wood > 0.5) & (m == 0)
			ta, tb, tl = float(np.median(An[woodpx])), float(np.median(Bn[woodpx])), float(np.median(Ln[woodpx]))
			g = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 5.0)
			lm = cv2.GaussianBlur(Ln, (0, 0), 12.0)
			Ln = Ln * (1.0 - g) + (tl + (Ln - lm) * 0.35) * g
			An = An * (1.0 - g) + ta * g
			Bn = Bn * (1.0 - g) + tb * g
	out = cv2.merge([np.clip(Ln, 0, 100), An, Bn])
	out = cv2.cvtColor(out, cv2.COLOR_LAB2BGR)
	out = fill_padding(np.clip(out, 0, 1), pad)
	return (np.clip(out, 0, 1) * 255.0 + 0.5).astype(np.uint8)


def uv_padding(bgr8):
	"""UV 여백 = 아주 검은 픽셀 중 큰 덩어리만. 처음엔 「밝기 < 4」 전부를 여백으로 보고 손대지 않았더니
	나무 속 아주 어두운 결·썩은 자국까지 그대로 남아, 밝아진 나무 위에 검은 얼룩으로 튐(사용자 11-30 걸어 보기)"""
	black = (bgr8.max(axis=2) <= 6).astype(np.uint8)
	black = cv2.morphologyEx(black, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
	n, lab, stats, _ = cv2.connectedComponentsWithStats(black, 8)
	keep = np.zeros(n, bool)
	keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= 20000
	return keep[lab]


def fill_padding(img, pad):
	"""여백을 둘레 색으로 채움(밉맵·필터가 여백의 검정을 끌어와 모서리가 검게 번지던 것 막기).
	가중 흐림을 여러 크기로 겹쳐 가까운 섬 색부터 채움(push-pull 비슷)"""
	if not pad.any():
		return img
	w = (~pad).astype(np.float32)
	res = img.copy()
	todo = pad.copy()
	for sig in (4, 12, 36, 108, 324):
		num = cv2.GaussianBlur(img * w[..., None], (0, 0), sig)
		den = cv2.GaussianBlur(w, (0, 0), sig)[..., None]
		ok = (den[..., 0] > 1e-3) & todo
		res[ok] = (num / np.maximum(den, 1e-6))[ok]
		todo &= ~ok
	return res


def main():
	src, dst = sys.argv[1], sys.argv[2]
	prev = sys.argv[sys.argv.index("--preview") + 1] if "--preview" in sys.argv else ""
	st = float(sys.argv[sys.argv.index("--strength") + 1]) if "--strength" in sys.argv else 1.0
	gl = "--gray-lift" in sys.argv
	os.makedirs(dst, exist_ok=True)
	pairs = []
	for f in sorted(glob.glob(os.path.join(src, "*.png"))):
		im = cv2.imread(f, cv2.IMREAD_COLOR)
		res = clean(im, st, gl)
		cv2.imwrite(os.path.join(dst, os.path.basename(f)), res)
		pairs.append((im, res))
		print("ok", os.path.basename(f))
	if prev and pairs:
		t = 420
		rows = [np.hstack([cv2.resize(a, (t, t), interpolation=cv2.INTER_AREA), cv2.resize(b, (t, t), interpolation=cv2.INTER_AREA)]) for a, b in pairs]
		half = (len(rows) + 1) // 2
		while len(rows) < half * 2:
			rows.append(np.zeros_like(rows[0]))
		sheet = np.hstack([np.vstack(rows[:half]), np.full((t * half, 12, 3), 255, np.uint8), np.vstack(rows[half:])])
		cv2.imwrite(prev, sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])


if __name__ == "__main__":
	main()
