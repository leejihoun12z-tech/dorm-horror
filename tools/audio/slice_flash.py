"""손전등 켜고 끄는 "철컥" — 녹음 하나를 다듬어 게임용으로. 컨셉 §7-1 소리
python -I tools/audio/slice_flash.py <830459.ogg> assets/audio

  - 원본(사용자 12-01 후보 6개 중 "6"): shaunhillyard "Single mechanical button press"(freesound 830459, CC0, 고음질 미리듣기)
    원본은 git 제외(DormHorror/Saved/AudioSrc/flashlight/) — 같이 들어 본 후보 187335·502506·410360·557509·690300
  - 정리: 80 Hz 아래 덜어냄 · 소리 시작 3 ms 앞부터 · 끝은 -50 dB 아래로 떨어진 곳에서 20 ms 줄임 · 한 줄 44.1 kHz · 최고 -3 dBFS
  - 켤 때·끌 때 같은 파일 — 끌 때는 C++이 음을 조금 낮춰 틂(FlashOffPitch)
"""
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfiltfilt


def main(src, out_dir):
	x, sr = sf.read(src)
	if x.ndim > 1:
		x = x.mean(1)
	if sr != 44100:
		x = resample_poly(x, 44100, sr)
		sr = 44100
	x = sosfiltfilt(butter(2, 80, "hp", fs=sr, output="sos"), x)
	w = int(sr * .003)
	e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same"))
	top = e.max()
	a = max(int(np.argmax(e > top * .1)) - w, 0)
	quiet = np.where(e > top * 10 ** (-50 / 20))[0]
	b = min(int(quiet[-1]) + int(sr * .02), len(x))
	y = x[a:b].copy()
	n = int(sr * .02)
	y[-n:] *= np.linspace(1, 0, n) ** 2
	y[:32] *= np.linspace(0, 1, 32)
	y = y / np.abs(y).max() * 10 ** (-3 / 20)
	os.makedirs(out_dir, exist_ok=True)
	p = os.path.join(out_dir, "flash_click.wav")
	sf.write(p, y, sr, subtype="PCM_16")
	print(f"{len(y) / sr * 1000:.0f} ms → {p}")


if __name__ == "__main__":
	main(sys.argv[1], sys.argv[2])
