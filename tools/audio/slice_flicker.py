"""형광등 깜빡임 소리 자르기(Freesound CC0 녹음). look §15-18
python -I tools/audio/slice_flicker.py <875944.wav> <484157.wav> assets/audio     (1차 — 사용자 "유리잔 부딪히는 소리 같음"으로 폐기)
python -I tools/audio/slice_flicker.py --on <232447.wav> assets/audio               (2차, 사용자 비교 파일에서 "2번 켜지는 등")
  - 2차 원본: mmaruska "Lights Flicker On.wav"(232447, CC0) — 켜질 때 0.9~2.4초에 "치직" 덩어리
    처음부터 끝까지 바탕 웅웅·쉬(−30 dB)가 깔려 있어 그대로 자르면 깜빡일 때마다 바탕이 툭툭 끊겨 들림
    → 켜지기 전 0.0~0.85초를 잡음 본으로 스펙트럼에서 덜어냄(바탕 −30 → 약 −50 dB)
    → 지직(시작) = 치직 덩어리 6개(0.17~0.55초) · 틱(다시 켜짐) = 홑 치직 6개(115 ms)
  - 틱(다시 켜질 때): loganzsound "Fluorescent Light Clicks"(875944, 형광등 1인치 앞 녹음, 바탕이 조용함)
    → 앞뒤 200 ms 안에 다른 딱이 없는 홑 딱 6개(딱 5 ms 앞 ~ 160 ms)
  - 지직(깜빡임 시작): TemperMode "fluorescent light flickering 1"(484157, 켜지려 애쓰는 형광등, 바탕 무음)
    → 덩어리마다(소리가 −45 dB 아래로 떨어질 때까지) 6개
  - 정리: 100 Hz 아래 덜어냄 · 2 ms 들어감 · 끝 20 ms 줄임 · 최고 −6 dBFS
"""
import os
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, find_peaks, sosfiltfilt


def load(p):
	sr, x = wavfile.read(p)
	x = x.astype(float)
	if x.ndim > 1:
		x = x.mean(1)
	x = sosfiltfilt(butter(2, 100, "hp", fs=sr, output="sos"), x)
	return sr, x / (np.abs(x).max() + 1e-9)


def env_db(x, sr, ms=3):
	w = int(sr * ms / 1000)
	return 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same")) + 1e-7)


def tidy(y, sr, fade_out=0.02):
	n = len(y)
	y = y * np.clip(np.arange(n) / (sr * 0.002), 0, 1) * np.clip((n - np.arange(n)) / (sr * fade_out), 0, 1)
	return y / (np.abs(y).max() + 1e-9) * 10 ** (-6 / 20)


def clicks(sr, x, n=6):
	db = env_db(x, sr)
	pk, _ = find_peaks(db, height=db.max() - 25, distance=int(sr * 0.03), prominence=12)
	out = []
	for i, p in enumerate(pk):
		near = [q for q in pk if q != p and abs(q - p) < sr * 0.2]
		if near:
			continue
		out.append((db[p], p))
	out.sort(reverse=True)
	return [(p / sr, tidy(x[p - int(sr * 0.005):p + int(sr * 0.16)], sr)) for _, p in out[:n]]


def bursts(sr, x, n=6):
	db = env_db(x, sr, 5)
	on = db > -45
	starts = np.where(on[1:] & ~on[:-1])[0]
	out = []
	for s in starts:
		e = s + np.argmax(~on[s + 1:]) + 1 if np.any(~on[s + 1:]) else len(x)
		if (e - s) / sr < 0.12:
			continue
		a = max(s - int(sr * 0.005), 0)
		b = min(e + int(sr * 0.05), len(x))
		out.append((b - a, a, b))
	out.sort(reverse=True)
	return [(a / sr, tidy(x[a:b], sr, 0.04)) for _, a, b in out[:n]]


def denoise(sr, x, noise_end):
	"""스펙트럼 잡음 빼기: 앞부분(0~noise_end초)을 잡음 본으로"""
	from scipy.signal import istft, stft
	f, t, Z = stft(x, sr, nperseg=1024, noverlap=768)
	prof = np.mean(np.abs(Z[:, t < noise_end]), axis=1, keepdims=True)
	mag = np.abs(Z)
	g = np.clip((mag - 1.3 * prof) / (mag + 1e-12), 0.08, 1.0)
	_, y = istft(Z * g, sr, nperseg=1024, noverlap=768)
	return y[:len(x)]


ON_BURSTS = ((1.90, 2.45), (1.58, 1.80), (0.87, 1.06), (2.12, 2.30), (1.93, 2.12), (2.30, 2.48))
ON_CLICKS = (0.91, 1.62, 1.96, 2.05, 2.16, 2.36)


def main():
	if sys.argv[1] == "--on":
		src, outd = sys.argv[2], sys.argv[3]
		os.makedirs(outd, exist_ok=True)
		sr, x = load(src)
		x = denoise(sr, x, 0.85)
		db = env_db(x, sr)
		for k, (a, b) in enumerate(ON_BURSTS):
			y = tidy(x[int(a * sr):int(b * sr)], sr, 0.04)
			wavfile.write(os.path.join(outd, f"flicker_burst_{k}.wav"), sr, (y * 32767).astype(np.int16))
			print(f"flicker_burst_{k}.wav: {a:.2f}~{b:.2f}초")
		for k, c in enumerate(ON_CLICKS):
			p = int(c * sr)
			p = p - int(sr * 0.02) + int(np.argmax(db[p - int(sr * 0.02):p + int(sr * 0.02)]))  # 근처 최고점에 맞춤
			y = tidy(x[p - int(sr * 0.005):p + int(sr * 0.11)], sr)
			wavfile.write(os.path.join(outd, f"flicker_click_{k}.wav"), sr, (y * 32767).astype(np.int16))
			print(f"flicker_click_{k}.wav: {p / sr:.3f}초")
		print(f"잡음 빼기 뒤 바탕(0~0.85초 중앙) {np.median(db[:int(sr * 0.85)]):.1f} dB · 최고 {db.max():.1f} dB")
		return
	click_src, burst_src, outd = sys.argv[1], sys.argv[2], sys.argv[3]
	os.makedirs(outd, exist_ok=True)
	for name, src, fn in (("flicker_click", click_src, clicks), ("flicker_burst", burst_src, bursts)):
		sr, x = load(src)
		for k, (t0, y) in enumerate(fn(sr, x)):
			p = os.path.join(outd, f"{name}_{k}.wav")
			wavfile.write(p, sr, (y * 32767).astype(np.int16))
			print(f"{os.path.basename(p)}: 원본 {t0:.2f}초부터 {len(y) / sr * 1000:.0f} ms")


if __name__ == "__main__":
	main()
