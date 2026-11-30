"""발소리 합성(외부 소리 파일 없음). 기숙사 실내 = 슬리퍼 — 뒤꿈치 + 앞꿈치 두 번 "탁·탓". look §15-18
python -I tools/audio/make_steps.py assets/audio
  step_tile_0..3.wav  타일·인조석(복도·세면실·현관): 밝고 짧은 탁 + 작은 둔탁함
  step_wood_0..3.wav  나무 마루(201호): 낮고 둥근 퉁 + 마루 울림
게임에서는 C++가 4개 중 하나를 고르고 음 높이·크기를 조금씩 바꿔 재생(같은 소리 반복 티 안 나게).
"""
import os
import sys

import numpy as np
from scipy.io import wavfile

SR = 32000
DUR = 0.42
N = int(SR * DUR)
t = np.arange(N) / SR

SURF = {  # 잡음 띠(Hz) · 잡음 줄어드는 빠르기(초) · 둔탁함 높이(Hz)·줄어듦 · 울림(Hz)·줄어듦·세기
	"tile": dict(band=(700, 7500), tau=0.016, thump=(150, 0.030), ring=(0, 0, 0), click=0.5),
	"wood": dict(band=(160, 2600), tau=0.028, thump=(95, 0.045), ring=(205, 0.07, 0.35), click=0.0),
}


def band_noise(rng, lo, hi):
	x = rng.normal(size=N)
	f = np.fft.rfftfreq(N, 1 / SR)
	X = np.fft.rfft(x) * ((f >= lo) & (f <= hi))
	y = np.fft.irfft(X, n=N)
	return y / (np.abs(y).max() + 1e-9)


def hit(rng, s, t0, amp):
	u = np.clip(t - t0, 0, None)
	on = (t >= t0).astype(float)
	att = np.clip((t - t0) / 0.002, 0, 1)  # 2 ms 올라감
	x = band_noise(rng, *s["band"]) * np.exp(-u / s["tau"]) * att
	f, d = s["thump"]
	x += 0.8 * np.sin(2 * np.pi * f * u) * np.exp(-u / d) * on
	rf, rd, ra = s["ring"]
	if ra:
		x += ra * np.sin(2 * np.pi * rf * u + rng.uniform(0, 6)) * np.exp(-u / rd) * on
	if s["click"]:  # 슬리퍼 바닥이 타일을 치는 짧은 딱
		x += s["click"] * band_noise(rng, 3000, 12000) * np.exp(-u / 0.004) * att
	return amp * x


def make(surface, k):
	rng = np.random.default_rng(1000 + 17 * k + (0 if surface == "tile" else 500))
	s = SURF[surface]
	heel = 0.006
	toe = heel + rng.uniform(0.065, 0.10)
	x = hit(rng, s, heel, 1.0) + hit(rng, s, toe, rng.uniform(0.45, 0.7))
	x *= np.clip((DUR - t) / 0.03, 0, 1)  # 끝 30 ms 줄임
	x = x / (np.abs(x).max() + 1e-9) * 10 ** (-6 / 20)  # 최고 −6 dBFS
	return x


def main():
	out = sys.argv[1] if len(sys.argv) > 1 else "assets/audio"
	os.makedirs(out, exist_ok=True)
	for surface in SURF:
		for k in range(4):
			x = make(surface, k)
			p = os.path.join(out, f"step_{surface}_{k}.wav")
			wavfile.write(p, SR, (x * 32767).astype(np.int16))
			cent = np.sum(np.abs(np.fft.rfft(x)) * np.fft.rfftfreq(N, 1 / SR)) / np.sum(np.abs(np.fft.rfft(x)))
			print(f"{os.path.basename(p)}: 소리 중심 {cent:.0f} Hz")


if __name__ == "__main__":
	main()
