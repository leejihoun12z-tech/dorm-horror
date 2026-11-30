"""반복 없이 이어지는 큰 얼룩 노이즈(재질 매크로 변화용, 사용자 12-01 "최대한 극한으로 퀄리티").
python -I tools/look/make_macro_noise.py <출력 png>
- 상자 벽·천장(M_ExtSurface)이 한 장 텍스처 반복이라 너무 고르게 보임 → 1~4 m 크기의 아주 옅은 밝기·광택 얼룩을 얹음
- R = 큰 얼룩(1/4 장 크기) · G = 중간 얼룩(광택용) · B = 잔 얼룩. 모두 0~1, 평균 0.5, 이음매 없음(주기 경계 FFT 노이즈)
"""
import sys

import cv2
import numpy as np

N = 1024


def fbm(seed, base, octaves, gain=0.5):
	"""주기 경계 노이즈: 주파수 영역에서 1/f 모양 걸러서 만듦 → 가장자리가 저절로 이어짐"""
	rng = np.random.default_rng(seed)
	out = np.zeros((N, N), np.float32)
	amp = 1.0
	for o in range(octaves):
		f = base * (2 ** o)
		w = rng.standard_normal((N, N)).astype(np.float32)
		F = np.fft.fft2(w)
		fy = np.fft.fftfreq(N)[:, None] * N
		fx = np.fft.fftfreq(N)[None, :] * N
		r = np.sqrt(fx * fx + fy * fy)
		band = np.exp(-((r - f) ** 2) / (2 * (f * 0.6) ** 2))
		layer = np.real(np.fft.ifft2(F * band)).astype(np.float32)
		layer /= layer.std() + 1e-6
		out += amp * layer
		amp *= gain
	out = (out - out.mean()) / (out.std() + 1e-6)
	return np.clip(0.5 + out * 0.18, 0, 1)


def main():
	r = fbm(1, 3, 4)
	g = fbm(2, 6, 4)
	b = fbm(3, 24, 3, 0.6)
	img = (np.stack([b, g, r], -1) * 255 + 0.5).astype(np.uint8)  # OpenCV는 BGR
	cv2.imwrite(sys.argv[1], img)
	print(f"매크로 노이즈 {N}x{N} → {sys.argv[1]} (평균 R {r.mean():.2f} G {g.mean():.2f} B {b.mean():.2f})")


if __name__ == "__main__":
	main()
