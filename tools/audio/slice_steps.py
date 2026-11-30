"""녹음된 구두 발소리(Freesound CC0)에서 한 걸음씩 잘라 게임용 발소리를 만든다. look §15-18
python -I tools/audio/slice_steps.py <타일 녹음.wav> <마루 녹음.wav> assets/audio      (1차, Vrymaa 두 녹음)
python -I tools/audio/slice_steps.py --bright <녹음.wav> assets/audio                 (2차, 한 녹음을 밝기로 나눔 — 사용자 "너무 찌르는 소리"로 폐기)
python -I tools/audio/slice_steps.py --hall <녹음.wav> assets/audio                   (3차, 복도 녹음 하나 → 타일 + 고음 덜어 낸 마루)
  - 3차 원본(사용자 12-01 "georgisound 복도로 변경"): georgisound "Footsteps_Hallway.wav"(freesound 368834, CC0)
    복도 자연 울림이 들어 있는 굽 소리. 30 Hz 아래 웅웅이 대부분이라 120 Hz 아래 덜어냄.
    마루 = 같은 걸음에 2.2 kHz 위를 덜어 둔하게(마루 녹음 없음 — 다른 녹음을 섞으면 구두가 달라 들림)
  - 2차 원본(사용자 12-01 비교 파일에서 "3번"): craigsmith "R11-35-High Heels on Two Surfaces"(freesound 480647, CC0)
    "아주 큰 딱(clack) + 조금 낮은 딱" 두 바닥 — 걸음마다 소리 중심 주파수를 재면 약 2,000 Hz / 약 600 Hz로 뚜렷이 나뉨
    → 밝은 딱 = 타일(복도·세면실·현관) · 낮은 똑 = 마루(201호)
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


def cut_bright(sr, x):
	"""한 녹음에서 걸음마다 밝기(소리 중심)를 재 밝은 것 = 타일, 낮은 것 = 마루로 나눠 6개씩"""
	x = sosfiltfilt(butter(2, 80, "hp", fs=sr, output="sos"), x)
	db = env_db(x, sr)
	pk, _ = find_peaks(db, height=db.max() - 35, distance=int(sr * 0.25), prominence=12)
	info = []
	for i, p in enumerate(pk):
		a = x[max(p - int(sr * 0.01), 0):p + int(sr * 0.06)]
		F = np.abs(np.fft.rfft(a * np.hanning(len(a)))) ** 2
		fr = np.fft.rfftfreq(len(a), 1 / sr)
		c = float(np.sum(F * fr) / F.sum())
		s = p - int(sr * 0.012)
		e = min(pk[i + 1] - int(sr * 0.02) if i + 1 < len(pk) else p + int(sr * 0.4), p + int(sr * 0.4))
		pre = db[max(s - int(sr * 0.03), 0):s].max() if s > 0 else -100
		# 앞뒤 걸음도 같은 바닥이어야(바닥이 바뀌는 경계 걸음 뺌)
		info.append(dict(s=s, e=e, c=c, lvl=db[p], clean=db[p] - pre, i=i))
	cs = np.array([d["c"] for d in info])
	groups = {"tile": [d for d in info if d["c"] > 1600], "wood": [d for d in info if d["c"] < 900]}
	out = {}
	for surf, g in groups.items():
		g = [d for d in g if 0 < d["i"] < len(info) - 1 and (cs[d["i"] - 1] > 1600) == (surf == "tile") and (cs[d["i"] + 1] > 1600) == (surf == "tile")]
		med = np.median([d["lvl"] for d in g])
		g.sort(key=lambda d: abs(d["lvl"] - med) - 0.3 * d["clean"])
		res = []
		for d in g[:COUNT]:
			y = x[d["s"]:d["e"]].copy()
			n = len(y)
			y *= np.clip(np.arange(n) / (sr * 0.002), 0, 1)
			y *= np.clip((n - np.arange(n)) / (sr * 0.04), 0, 1)
			y = y / (np.abs(y).max() + 1e-9) * 10 ** (-6 / 20)
			res.append((d["s"] / sr, y, d["c"]))
		out[surf] = res
	return out


def cut_hall(sr, x):
	"""복도 녹음 하나: 걷는 걸음 6개 → 타일 그대로 · 마루는 고음 덜어 둔하게"""
	x = sosfiltfilt(butter(4, 120, "hp", fs=sr, output="sos"), x)  # 웅웅(30 Hz 아래) 덜어냄
	x = x / (np.abs(x).max() + 1e-9)
	steps = cut(sr, x, 0.5, len(x) / sr - 0.5)
	lp = butter(2, 2200, "lp", fs=sr, output="sos")
	out = {"tile": steps, "wood": []}
	for t0, y in steps:
		z = sosfiltfilt(lp, y)
		out["wood"].append((t0, z / (np.abs(z).max() + 1e-9) * 10 ** (-6 / 20)))
	return out


def main():
	if sys.argv[1] == "--hall":
		src, outd = sys.argv[2], sys.argv[3]
		os.makedirs(outd, exist_ok=True)
		sr, x = load(src)
		for surf, res in cut_hall(sr, x).items():
			for k, (t0, y) in enumerate(res):
				p = os.path.join(outd, f"step_{surf}_{k}.wav")
				wavfile.write(p, sr, (y * 32767).astype(np.int16))
				print(f"{os.path.basename(p)}: 원본 {t0:.2f}초부터 {len(y) / sr * 1000:.0f} ms")
		return
	if sys.argv[1] == "--bright":
		src, outd = sys.argv[2], sys.argv[3]
		os.makedirs(outd, exist_ok=True)
		sr, x = load(src)
		for surf, res in cut_bright(sr, x).items():
			for k, (t0, y, c) in enumerate(res):
				p = os.path.join(outd, f"step_{surf}_{k}.wav")
				wavfile.write(p, sr, (y * 32767).astype(np.int16))
				print(f"{os.path.basename(p)}: 원본 {t0:.2f}초부터 {len(y) / sr * 1000:.0f} ms · 소리 중심 {c:.0f} Hz")
		return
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
