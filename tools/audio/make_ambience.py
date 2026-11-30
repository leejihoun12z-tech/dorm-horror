"""분위기 소리를 직접 합성한다(외부 소리 파일 없음 — 권리 걱정 없음). look §15-18 · 컨셉 §7-1·7-4
python -I tools/audio/make_ambience.py assets/audio
만드는 것(모두 이음새 없는 반복 — 주기 신호·주파수 영역 잡음이라 끝과 처음이 이어짐):
  fluo_hum.wav     형광등 웅웅(한국 전기 60 Hz → 안정기 120 Hz + 배음 + 지직 소리 + 느린 흔들림) — 천장 등 자리마다 3D로
  liminal_room.wav 리미널 바탕(멀리서 겹친 형광등 웅웅 + 공기 소리, 2D)
  night_room.wav   밤 정적(아주 작은 방 소리 — 완전 무음보다 "조용함"이 들림, 2D)
"""
import os
import sys

import numpy as np
from scipy.io import wavfile

SR = 32000
DUR = 8.0  # 초 — 120 Hz × 8 = 960주기(정수) → 반복 이음새 없음
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(1201)


def periodic_noise(lo, hi, tilt=0.0):
	"""주파수 영역에서 만든 잡음(띠 lo~hi Hz, tilt = 고음 줄임 dB/옥타브) → 저절로 반복됨"""
	f = np.fft.rfftfreq(N, 1 / SR)
	spec = rng.normal(size=f.size) + 1j * rng.normal(size=f.size)
	band = (f >= lo) & (f <= hi)
	w = np.zeros_like(f)
	w[band] = 1.0
	if tilt:
		w[band] *= (np.maximum(f[band], 1.0) / max(lo, 1.0)) ** (tilt / 6.02)
	x = np.fft.irfft(spec * w, n=N)
	return x / (np.abs(x).max() + 1e-9)


def slow(cycles, phase=0.0):
	"""DUR 안에 정수 번 도는 느린 흔들림(반복 이음새 없음)"""
	return np.sin(2 * np.pi * cycles * t / DUR + phase)


def hum(base=120.0, buzz=0.35):
	x = np.zeros(N)
	for k, a in ((1, 1.0), (2, 0.55), (3, 0.32), (4, 0.22), (5, 0.12), (6, 0.08), (8, 0.05)):
		x += a * np.sin(2 * np.pi * base * k * t + rng.uniform(0, 6.28))
	# 지직: 120 Hz마다 짧은 펄스로 고음 잡음을 켬(안정기 떨림)
	gate = (np.sin(2 * np.pi * base * t) > 0.92).astype(float)
	x += buzz * gate * periodic_noise(2500, 9000)
	# 느린 흔들림(세기 ±8%) + 가끔 더 큰 떨림
	x *= 1.0 + 0.08 * slow(3) + 0.04 * slow(7, 1.3)
	return x


def norm(x, rms_db):
	r = np.sqrt(np.mean(x ** 2)) + 1e-12
	y = x * (10 ** (rms_db / 20) / r)
	return np.clip(y, -0.98, 0.98)


def save(path, x):
	wavfile.write(path, SR, (x * 32767).astype(np.int16))
	peak = 20 * np.log10(np.abs(x).max() + 1e-9)
	rms = 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
	seam = abs(x[0] - x[-1])
	print(f"{os.path.basename(path)}: {DUR:.0f}초 · RMS {rms:.1f} dBFS · 최고 {peak:.1f} dBFS · 끝-처음 차 {seam:.4f}")


def main():
	out = sys.argv[1] if len(sys.argv) > 1 else "assets/audio"
	os.makedirs(out, exist_ok=True)
	save(os.path.join(out, "fluo_hum.wav"), norm(hum(), -20))
	# 리미널 바탕: 웅웅을 낮은 쪽만(멀리서) + 공기 잡음 — 한 공간 가득 같은 소리
	far = np.fft.irfft(np.fft.rfft(hum(buzz=0.1)) * (np.fft.rfftfreq(N, 1 / SR) < 700), n=N)
	air = periodic_noise(80, 4000, tilt=-4.0)
	save(os.path.join(out, "liminal_room.wav"), norm(far / np.abs(far).max() + 0.25 * air, -26))
	# 밤 정적: 낮은 방 소리(갈색에 가까운 잡음) + 아주 작은 떨림
	room = periodic_noise(30, 1500, tilt=-6.0) * (1.0 + 0.1 * slow(1))
	save(os.path.join(out, "night_room.wav"), norm(room, -40))


if __name__ == "__main__":
	main()
