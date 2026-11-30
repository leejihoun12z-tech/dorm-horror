"""녹음된 구두 발소리(Freesound CC0)에서 한 걸음씩 잘라 게임용 발소리를 만든다. look §15-18
python -I tools/audio/slice_steps.py <타일 녹음.wav> <마루 녹음.wav> assets/audio
  - 원본: Vrymaa "Footsteps High Heels - Pavement, walk & run"(freesound 753290, 울림 없는 작은 타일 방)
          Vrymaa "Footsteps High Heels - Hardwood, walk & run"(freesound 753292, 오래된 소나무 마루) — 둘 다 CC0
  - "걷기" 구간에서 굽 소리(큰 봉우리)마다: 봉우리 12 ms 앞 ~ 다음 걸음 30 ms 앞(최대 420 ms) → 앞굽 "각"까지 한 걸음
  - 고르기: 크기가 중앙에 가까운 것(너무 세거나 약한 걸음 뺌) + 앞부분이 조용한 것(앞 걸음 꼬리 없는 것) 6개
  - 정리: 80 Hz 아래 덜어냄 · 2 ms 들어감 · 끝 40 ms 줄임 · 크기 맞춤(최고 −6 dBFS)
"""
import os
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, find_peaks, sosfiltfilt

WALK = {"tile": (2.0, 22.0), "wood": (0.5, 17.0)}  # 걷기 구간(초) — 녹음 설명·봉우리 간격(약 0.5초)으로 정함
COUNT = 6


def load(p):
	sr, x = wavfile.read(p)
	x = x.astype(float)
	if x.ndim > 1:
		x = x.mean(1)
	return sr, x / (np.abs(x).max() + 1e-9)


def env_db(x, sr, ms=5):
	w = int(sr * ms / 1000)
	e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same"))
	return 20 * np.log10(e + 1e-7)


def cut(sr, x, lo, hi):
	x = sosfiltfilt(butter(2, 80, "hp", fs=sr, output="sos"), x)
	db = env_db(x, sr)
	a, b = int(lo * sr), int(hi * sr)
	pk, _ = find_peaks(db[a:b], height=-40, distance=int(sr * 0.35), prominence=15)
	pk = pk + a
	steps = []
	for i, p in enumerate(pk):
		s = p - int(sr * 0.012)
		nxt = pk[i + 1] - int(sr * 0.03) if i + 1 < len(pk) else p + int(sr * 0.42)
		e = min(nxt, p + int(sr * 0.42))
		if e - s < int(sr * 0.2):
			continue
		pre = db[max(s - int(sr * 0.03), 0):s].max()  # 앞 30 ms가 조용해야(앞 걸음 꼬리 없음)
		steps.append((s, e, db[p], db[p] - pre))
	med = np.median([st[2] for st in steps])
	steps.sort(key=lambda st: abs(st[2] - med) - 0.3 * st[3])
	out = []
	for s, e, _, _ in steps[:COUNT]:
		y = x[s:e].copy()
		n = len(y)
		y *= np.clip(np.arange(n) / (sr * 0.002), 0, 1)
		y *= np.clip((n - np.arange(n)) / (sr * 0.04), 0, 1)
		y = y / (np.abs(y).max() + 1e-9) * 10 ** (-6 / 20)
		out.append((s / sr, y))
	return out


def main():
	tile, wood, outd = sys.argv[1], sys.argv[2], sys.argv[3]
	os.makedirs(outd, exist_ok=True)
	for surf, path in (("tile", tile), ("wood", wood)):
		sr, x = load(path)
		for k, (t0, y) in enumerate(cut(sr, x, *WALK[surf])):
			p = os.path.join(outd, f"step_{surf}_{k}.wav")
			wavfile.write(p, sr, (y * 32767).astype(np.int16))
			print(f"{os.path.basename(p)}: 원본 {t0:.2f}초부터 {len(y) / sr * 1000:.0f} ms")


if __name__ == "__main__":
	main()
