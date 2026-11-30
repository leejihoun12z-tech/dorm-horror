"""낮 환경음 — 조용한 아침 방 녹음에서 튀는 소리 없는 구간을 골라 끊김 없이 돌게 만든다. 컨셉 §7-1 소리
python -I tools/audio/make_day_room.py <413852.wav> assets/audio

  - 원본(사용자 12-01 "방2 조용한 아침 방"): kyles "morning ambience quiet room"(freesound 413852, CC0)
    145초, 거의 고른 방 소리(-35 dBFS)에 가끔 튀는 소리(+7~8 dB)가 2번 — 튀는 소리 없는 가장 긴 구간을 씀
    원본은 git 제외(DormHorror/Saved/AudioSrc/day_room/) — 위 링크에서 다시 받음
  - 끝 2초와 앞 2초를 겹쳐(같은 크기 곡선) 이음매 없이 돎 · 크기 -24 dBFS(게임에선 AmbientSound 볼륨으로 맞춤)
"""
import os
import sys

import numpy as np
import soundfile as sf

LEN_S = 50  # 저장소 크기 때문에 50초(스테레오 48 kHz ≈ 9.6 MB)
XF_S = 2.0
SPIKE_DB = 4.0  # 0.5초 크기가 중앙값보다 이만큼 크면 튀는 소리


def main(src, out_dir):
	x, sr = sf.read(src)
	if x.ndim == 1:
		x = np.stack([x, x], 1)
	w = int(sr * 0.5)
	n = len(x) // w
	db = 20 * np.log10(np.sqrt((x[: n * w].mean(1).reshape(n, w) ** 2).mean(1)) + 1e-9)
	bad = db > np.median(db) + SPIKE_DB
	need = int((LEN_S + XF_S) / 0.5) + 2  # 튀는 소리 앞뒤 1칸도 피함
	best = None
	for k in range(1, n - need):
		if not bad[max(k - 1, 0):k + need + 1].any():
			sc = np.std(db[k:k + need])
			if best is None or sc < best[0]:
				best = (sc, k)
	if best is None:
		sys.exit("튀는 소리 없는 구간이 모자람 — LEN_S를 줄일 것")
	a = best[1] * w
	L, X = int(LEN_S * sr), int(XF_S * sr)
	seg = x[a:a + L + X].copy()
	t = np.linspace(0, np.pi / 2, X)[:, None]
	body = seg[:L].copy()
	body[:X] = seg[:X] * np.sin(t) + seg[L:L + X] * np.cos(t)  # 끝 꼬리를 앞에 겹침 → 끝→처음이 그대로 이어짐
	body = body / (np.sqrt((body ** 2).mean()) + 1e-9) * 10 ** (-24 / 20)
	body = np.clip(body, -0.99, 0.99)
	os.makedirs(out_dir, exist_ok=True)
	p = os.path.join(out_dir, "day_room.wav")
	sf.write(p, body, sr, subtype="PCM_16")
	print(f"{a / sr:.1f}초부터 {LEN_S}초 · 튀는 칸 {bad.sum()}개 피함 · {p}")


if __name__ == "__main__":
	main(sys.argv[1], sys.argv[2])
