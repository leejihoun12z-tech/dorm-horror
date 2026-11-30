"""같은 곡 하나로 낮·밤 1~5단계·리미널 음악 시안을 만든다. 컨셉 §7-1 "음악 방향"
python -I tools/audio/make_music_variants.py <원본 폴더> <출력 폴더>

  - 원본: OpenGameArt "Morning Sky"(Centurion_of_war, CC0) https://opengameart.org/node/179462
          morning_2d.2_0.ogg(전체 판) · morning_2d.1_piano.flac(피아노 판) — 둘 다 132초, 이어 붙여 돌릴 수 있음
          원본은 git 제외(DormHorror/Saved/AudioSrc/morning_sky/) — 위 링크에서 다시 받음
  - 낮 = 그대로(크기만 맞춤)
  - 밤 1~5 = 피아노 판을 단계별로 망가뜨림: 음 흔들림(wow) · 느려짐(테이프 속도) · 음 어긋남(조금 다른 음높이로 겹침)
           · 갑자기 늘어짐 · 같은 곡을 아주 느리게 늘인 바닥 울림 · 뒤집힌 조각 · 끊김 — 뒤 단계일수록 많이·세게
  - 리미널 = 전체 판을 로파이로(대역 좁힘·살짝 느리게·테이프 쉭 소리·바늘 튐) + 가끔 테이프가 늘어지거나 "지지직" 끊김
  - 소리를 새로 지어내지 않고 원곡만 가공(쉭·튐·지직 잡음만 만든 잡음)
"""
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

SR = 44100


# ---------- 기본 부품 ----------
def bp(x, lo=None, hi=None, order=2):
	if lo:
		x = sosfilt(butter(order, lo, "hp", fs=SR, output="sos"), x, axis=0)
	if hi:
		x = sosfilt(butter(order, hi, "lp", fs=SR, output="sos"), x, axis=0)
	return x


def smooth_noise(rng, n, hz):
	"""hz 정도로 천천히 바뀌는 -1~1 무작위 곡선"""
	k = max(int(n * hz / SR) + 3, 4)
	pts = rng.uniform(-1, 1, k)
	t = np.linspace(0, k - 1, n)
	i = np.floor(t).astype(int).clip(0, k - 2)
	f = t - i
	f = f * f * (3 - 2 * f)
	return pts[i] * (1 - f) + pts[i + 1] * f


def cents(c):
	return 2.0 ** (np.asarray(c) / 1200.0)


def varispeed(x, rate):
	"""테이프 속도 바꾸기 — rate[n] = 출력 한 칸마다 원본을 몇 칸 읽나. 음높이·빠르기가 같이 바뀜(Catmull-Rom)"""
	pos = np.concatenate([[0.0], np.cumsum(rate)[:-1]])
	pos = pos[pos < len(x) - 3]
	i = np.floor(pos).astype(int)
	f = (pos - i)[:, None]
	p0, p1, p2, p3 = x[np.maximum(i - 1, 0)], x[i], x[i + 1], x[i + 2]
	return p1 + 0.5 * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0)))


def reverb(rng, x, decay, mix, hi=6000):
	n = int(SR * decay)
	t = np.arange(n) / SR
	ir = rng.standard_normal((n, 2)) * np.exp(-t * 6.9 / decay)[:, None]
	ir = bp(ir, 200, hi)
	ir[: int(SR * 0.012)] = 0  # 앞 반사 띄우기
	ir /= np.sqrt((ir ** 2).sum(0))
	wet = np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in range(2)], 1)
	return x * (1 - mix) + wet * mix * 1.4


def fade(x, a=0.05, b=3.0):
	na, nb = int(SR * a), int(SR * b)
	x = x.copy()
	x[:na] *= np.linspace(0, 1, na)[:, None]
	x[-nb:] *= np.linspace(1, 0, nb)[:, None] ** 2
	return x


def level(x, rms_db=-21.0, peak=0.89):
	r = np.sqrt((x ** 2).mean())
	x = x * 10 ** (rms_db / 20) / (r + 1e-9)
	p = np.abs(x).max()
	if p > peak:  # 부드럽게 눌러 줌
		x = np.tanh(x / peak) * peak
	return x


def event_times(rng, total_s, every, jitter, start=6.0):
	ts, t = [], start + rng.uniform(0, every)
	while t < total_s - 6:
		ts.append(t)
		t += every * rng.uniform(1 - jitter, 1 + jitter)
	return ts


def add_drags(rate, rng, times, depth, down=0.7, hold=0.25, up=0.5):
	"""갑자기 늘어짐 — 그 순간 속도가 depth까지 떨어졌다 돌아옴"""
	for t in times:
		a = int(t * SR)
		d, h, u = int(SR * down * rng.uniform(0.7, 1.3)), int(SR * hold * rng.uniform(0.5, 1.5)), int(SR * up)
		if a + d + h + u >= len(rate):
			continue
		dd = depth * rng.uniform(0.85, 1.1)
		shape = np.concatenate([1 - (1 - dd) * np.sin(np.linspace(0, np.pi / 2, d)) ** 2, np.full(h, dd),
		                        dd + (1 - dd) * np.sin(np.linspace(0, np.pi / 2, u)) ** 2])
		rate[a:a + len(shape)] *= shape
	return rate


def detuned(x, rng, n_out, base, c, drift_c=0.0, gain=0.4, delay_ms=25):
	"""조금 다른 음높이로 겹친 같은 곡 — 음이 어긋나고 박자가 천천히 밀림"""
	r = base * cents(c + drift_c * smooth_noise(rng, n_out, 0.08))
	y = varispeed(x, r)[:n_out]
	y = np.pad(y, ((int(SR * delay_ms / 1000), 0), (0, 0)))[:n_out]
	return np.pad(y, ((0, n_out - len(y)), (0, 0))) * gain


def song_drone(x, n_out, slow=0.25, gain=0.3):
	"""같은 곡을 아주 느리게(두 옥타브 아래) 늘인 바닥 울림"""
	y = varispeed(x, np.full(int(len(x) / slow) + 10, slow))
	y = bp(y, 40, 700)
	reps = int(np.ceil(n_out / len(y)))
	return np.tile(y, (reps, 1))[:n_out] * gain


def reverse_bits(y, rng, times, length=1.6, gain=0.7):
	"""그 자리 소리를 뒤집어 부풀어 오르게 덮음"""
	y = y.copy()
	for t in times:
		a, n = int(t * SR), int(SR * length * rng.uniform(0.7, 1.3))
		if a + n >= len(y):
			continue
		seg = y[a:a + n][::-1] * np.linspace(0, 1, n)[:, None] ** 2
		y[a:a + n] = y[a:a + n] * (1 - 0.6 * np.linspace(0, 1, n)[:, None]) + seg * gain
	return y


def stutters(y, rng, times, slice_ms=(70, 160), reps=(3, 6)):
	"""같은 조각이 몇 번 되풀이(튀는 CD처럼)"""
	y = y.copy()
	for t in times:
		a = int(t * SR)
		s = int(SR * rng.uniform(*slice_ms) / 1000)
		k = rng.integers(*reps)
		if a + s * (k + 1) >= len(y):
			continue
		seg = y[a:a + s].copy()
		seg[:64] *= np.linspace(0, 1, 64)[:, None]
		seg[-64:] *= np.linspace(1, 0, 64)[:, None]
		for j in range(1, k + 1):
			y[a + s * j:a + s * (j + 1)] = seg
	return y


def dropouts(y, rng, times, dur=(0.4, 1.2), floor=0.03):
	"""소리가 갑자기 꺼졌다 돌아옴"""
	y = y.copy()
	for t in times:
		a, n = int(t * SR), int(SR * rng.uniform(*dur))
		if a + n >= len(y):
			continue
		g = np.full(n, floor)
		r = int(SR * 0.15)
		g[-r:] = np.linspace(floor, 1, r)
		g[:200] = np.linspace(1, floor, 200)
		y[a:a + n] *= g[:, None]
	return y


def crush(y, bits=10, hold=3):
	q = 2 ** (bits - 1)
	z = np.round(y * q) / q
	idx = (np.arange(len(z)) // hold) * hold
	return z[idx]


def hiss_crackle(rng, n, hiss_db=-44, crackle_per_s=6, crackle_db=-30):
	w = rng.standard_normal((n, 2))
	w = bp(w, 1500, 9000) * 10 ** (hiss_db / 20) * 3
	c = np.zeros((n, 2))
	k = rng.poisson(crackle_per_s * n / SR)
	pos = rng.integers(0, n - 40, k)
	amp = 10 ** (crackle_db / 20) * rng.uniform(0.2, 1.0, k) * rng.choice([-1, 1], k)
	for p, a in zip(pos, amp):
		L = rng.integers(3, 25)
		c[p:p + L] += (a * np.exp(-np.arange(L) / 4.0))[:, None] * rng.uniform(0.6, 1, 2)
	return w + bp(c, 800, None)


def static_bursts(y, rng, times, dur=(0.25, 0.7), amount=1.0):
	"""지지직 — 음악이 끊기듯 줄고 거친 잡음이 끼어듦"""
	y = y.copy()
	for t in times:
		a, n = int(t * SR), int(SR * rng.uniform(*dur))
		if a + n >= len(y):
			continue
		gate = (smooth_noise(rng, n, 40) > -0.1).astype(float)  # 툭툭 끊김
		gate = np.convolve(gate, np.ones(80) / 80, "same")
		env = np.sin(np.linspace(0, np.pi, n)) ** 0.4
		cut = (0.85 + 0.15 * (1 - amount)) * gate[:, None] * (1 - 0.7 * amount * env[:, None]) + (1 - gate[:, None]) * (1 - amount) * 0.85
		music = y[a:a + n] * (0.15 + cut)  # amount<1: 덜 끊기고 덜 줄어듦
		nz = rng.standard_normal((n, 2))
		nz = bp(nz, 900, 5500) * (rng.random((n, 1)) < 0.35)  # 듬성듬성한 찌직
		nz = bp(nz, None, 7000) * env[:, None] * 0.09 * amount
		y[a:a + n] = music + nz
	return y


# ---------- 시안 ----------
def day(x):
	return fade(level(x, -21), 0.01, 4)


NIGHT = {  # 단계: 전체 속도, 흔들림(센트), 어긋남 겹침, 늘어짐, 바닥 울림, 뒤집힘·되풀이·끊김(초마다), 저역 통과, 울림
	1: dict(base=0.985, wow=7, dets=[], drag=None, drone=0.0, rev=None, stut=None, drop=None, hi=5200, verb=(1.8, 0.25), crush=False),
	2: dict(base=0.97, wow=16, dets=[(-30, 8, 0.35)], drag=(24, 0.85), drone=0.0, rev=None, stut=None, drop=None, hi=4300, verb=(2.4, 0.33), crush=False),
	3: dict(base=0.945, wow=28, dets=[(42, 15, 0.5)], drag=(13, 0.7), drone=0.12, rev=(22,), stut=None, drop=None, hi=3600, verb=(3.0, 0.4), crush=False),
	4: dict(base=0.9, wow=42, dets=[(-55, 20, 0.5), (33, 15, 0.35)], drag=(8, 0.55), drone=0.25, rev=(12,), stut=(15,), drop=(26,), hi=3000, verb=(3.8, 0.45), crush=False),
	5: dict(base=0.8, wow=65, dets=[(-70, 30, 0.6), (48, 25, 0.45), (-1200, 40, 0.18)], drag=(5, 0.4), drone=0.45, rev=(7,), stut=(9,), drop=(12,), hi=2600, verb=(5.0, 0.55), crush=True),
}


def night(x, stage, secs, seed):
	p = NIGHT[stage]
	rng = np.random.default_rng(seed)
	n = int(secs * SR)
	wow = p["wow"] * (0.65 * smooth_noise(rng, n, 0.15) + 0.35 * np.sin(2 * np.pi * 0.37 * np.arange(n) / SR))
	rate = p["base"] * cents(wow)
	if p["drag"]:
		rate = add_drags(rate, rng, event_times(rng, secs, *[p["drag"][0], 0.35]), p["drag"][1])
	y = varispeed(x, rate)[:n]
	y = np.pad(y, ((0, n - len(y)), (0, 0)))
	for c, dc, g in p["dets"]:
		y = y + detuned(x, rng, n, p["base"], c, dc, g)
	if p["drone"]:
		y = y + song_drone(x, n, 0.25, p["drone"])
	if p["rev"]:
		y = reverse_bits(y, rng, event_times(rng, secs, p["rev"][0], 0.4, 10))
	if p["stut"]:
		y = stutters(y, rng, event_times(rng, secs, p["stut"][0], 0.4, 14))
	if p["crush"]:
		y = 0.6 * y + 0.4 * crush(y, 9, 4)
	y = bp(y, 90, p["hi"])
	y = reverb(rng, y, *p["verb"], hi=p["hi"])
	if p["drop"]:
		y = dropouts(y, rng, event_times(rng, secs, p["drop"][0], 0.4, 18))
	return fade(level(y, -21), 0.05, 4)


def liminal(x, secs, seed, base=0.95):
	rng = np.random.default_rng(seed)
	n = int(secs * SR)
	t = np.arange(n) / SR
	wow = 9 * np.sin(2 * np.pi * 0.55 * t) + 3 * np.sin(2 * np.pi * 6.5 * t) + 4 * smooth_noise(rng, n, 0.3)
	rate = base * cents(wow)
	drag_t = event_times(rng, secs, 11, 0.4, 7)
	rate = add_drags(rate, rng, drag_t, 0.5, down=0.9, hold=0.35, up=0.6)
	y = varispeed(x, rate)[:n]
	y = np.pad(y, ((0, n - len(y)), (0, 0)))
	m = y.mean(1, keepdims=True)
	y = m + 0.35 * (y - m)  # 좁은 스테레오
	y = bp(y, 220, 3300, order=3)
	y = np.tanh(y * 2.2) / 2.2  # 테이프 포화
	y = 0.5 * y + 0.5 * crush(y, 12, 2)
	y = level(y, -22) + hiss_crackle(rng, n)
	burst_t = [tt for tt in event_times(rng, secs, 9, 0.5, 12) if all(abs(tt - d) > 2.5 for d in drag_t)]
	y = static_bursts(y, rng, burst_t)
	return fade(level(y, -21), 0.05, 4), drag_t, burst_t


def main(src, out):
	os.makedirs(out, exist_ok=True)
	full, _ = sf.read(os.path.join(src, "morning_2d.2_0.ogg"))
	piano, _ = sf.read(os.path.join(src, "morning_2d.1_piano.flac"))
	sf.write(os.path.join(out, "1_낮_전체판.wav"), day(full), SR, subtype="PCM_16")
	sf.write(os.path.join(out, "2_낮_피아노판.wav"), day(piano), SR, subtype="PCM_16")
	for s in range(1, 6):
		y = night(piano, s, 75, 100 + s)
		sf.write(os.path.join(out, f"3_밤{s}단계.wav"), y, SR, subtype="PCM_16")
	y, drags, bursts = liminal(full, 90, 7)
	sf.write(os.path.join(out, "4_리미널_로파이.wav"), y, SR, subtype="PCM_16")
	print("리미널 늘어짐(초):", [round(v, 1) for v in drags], "지직(초):", [round(v, 1) for v in bursts])


if __name__ == "__main__":
	main(sys.argv[1], sys.argv[2])
