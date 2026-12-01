"""색 보정 LUT 후보 만들기(사용자 12-01 "남은 것 계속" — 반실사 품질 올리기, look §15-20).
python -I tools/look/make_lut.py <출력 폴더>
언리얼 LUT 형식: 256x16 가로 띠 = 16칸(B), 칸 안에서 가로 R · 세로 G, 값은 화면(sRGB 감마) 값 → 바뀐 값.
후보(전부 은은하게 — 반실사는 "연출된 빛·색"이지 필터가 아님, ref-stylized-realism §5-2):
  N  그대로(설정 확인용 — 세기 1에서 화면이 안 바뀌어야 함)
  A  따뜻한 필름: 살짝 S자 대비 · 그늘 청록 · 밝은 곳 크림 · 채도 0.95 · 초록을 노란 쪽으로
  B  부드러운 애니: 그늘 들어 올림(진한 검정 없음) · 대비 낮춤 · 채도 +8% · 그늘 라벤더 · 밝은 곳 크림 (80.lv 애니 배경 규칙)
  C  깨끗한 낮: 중립~살짝 차가움 · 대비 +5% · 채도 0.92 · 그늘 파랑
"""
import os
import sys

import cv2
import numpy as np


def grid():
	r = np.tile(np.arange(16), (16, 16))                  # 가로 256: 칸마다 0..15
	g = np.repeat(np.arange(16)[:, None], 256, 1)        # 세로
	b = np.repeat(np.arange(16), 16)[None, :].repeat(16, 0)
	return np.stack([r, g, b], -1).astype(np.float32) / 15.0


def lum(c):
	return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


def grade(c, contrast=1.0, lift=(0, 0, 0), gain=(1, 1, 1), sat=1.0, shadow_tint=(0, 0, 0), high_tint=(0, 0, 0), green_to_yellow=0.0):
	x = c.copy()
	# 대비: 0.5 둘레로 부드러운 S자
	if contrast != 1.0:
		x = 0.5 + (x - 0.5) * contrast
		x = np.clip(x, 0, 1)
	L = lum(x)[..., None]
	sh = np.clip(1.0 - L * 2.0, 0, 1)   # 그늘 가중
	hi = np.clip(L * 2.0 - 1.0, 0, 1)   # 밝은 곳 가중
	x = x + sh * np.array(shadow_tint, np.float32) + hi * np.array(high_tint, np.float32)
	x = np.array(lift, np.float32) + x * (1.0 - np.array(lift, np.float32))
	x = x * np.array(gain, np.float32)
	if green_to_yellow:
		gdom = np.clip(x[..., 1] - np.maximum(x[..., 0], x[..., 2]), 0, 1)[..., None]
		x = x + gdom * np.array([green_to_yellow, 0, -green_to_yellow * 0.5], np.float32)
	L = lum(np.clip(x, 0, 1))[..., None]
	x = L + (x - L) * sat
	return np.clip(x, 0, 1)


LUTS = {
	"N": {},
	"A": dict(contrast=1.06, sat=0.95, shadow_tint=(-0.012, 0.004, 0.016), high_tint=(0.018, 0.008, -0.014), green_to_yellow=0.25),
	"B": dict(contrast=0.94, lift=(0.035, 0.03, 0.045), sat=1.08, shadow_tint=(0.008, -0.004, 0.02), high_tint=(0.014, 0.008, -0.01)),
	"C": dict(contrast=1.05, sat=0.92, shadow_tint=(-0.01, 0.0, 0.018), high_tint=(-0.004, 0.0, 0.006)),
}


def main():
	out = sys.argv[1]
	os.makedirs(out, exist_ok=True)
	base = grid()
	for k, kw in LUTS.items():
		img = grade(base, **kw) if kw else base
		cv2.imwrite(os.path.join(out, f"T_HQ_LUT_{k}.png"), (img[..., ::-1] * 255 + 0.5).astype(np.uint8))
		print(f"LUT {k} → T_HQ_LUT_{k}.png")


if __name__ == "__main__":
	main()
