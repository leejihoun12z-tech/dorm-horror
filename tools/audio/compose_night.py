"""밤 음악 새로 만들기(낮 곡 변형 아님) — 악보를 코드로 쓰고 FluidSynth + GeneralUser GS로 연주. 컨셉 §7-1, 참고 docs/plan/ref-night-music.md
python -I tools/audio/compose_night.py <fluidsynth.exe> <GeneralUser-GS.sf2> <출력 폴더> [A B C]

사용자 방향(12-01): 불쾌하고, 대놓고 공포까진 아닌데 뭔가 기분 나쁘게 무서운 느낌. 시안 1차 = 참고 갈래마다 하나씩 [후보]
  A 낡은 음반(참고 갈래 A — The Caretaker): 1930~40년대 무도회 왈츠를 새로 써서 오래된 음반처럼(한 줄 소리·좁은 대역·바늘 튐·흔들림)
     D단조 3/4 76 BPM, 클라리넷 멜로디 + 피아노 쿵짝짝 + 현악 · 반쯤 그립고 반쯤 이상함
  B 어긋난 놀이(갈래 B — EarthBound "Threed"): 첼레스타 멜로디의 서너 음마다 하나가 늘어지고 반음의 1/3쯤 틀림
     E단조 4/4 63 BPM, 첼레스타 + 피치카토 + 바순 + 낮은 활 베이스
  C 공기(갈래 C — 유메닛키 상가·사일런트 힐): 멜로디보다 공기 — 반음 부딪는 낮은 피아노 되풀이·먼 종·합창 깔림·가끔 네 음 동기
     60 BPM, 거의 비어 있음
AI 작곡 아님 — 멜로디·화음·반주는 이 파일에 손으로 쓴 것. 소리 처리 부품은 make_music_variants.
"""
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose_day_theme as cd  # noqa: E402  (Song·MIDI 쓰기·화음)
import make_music_variants as mv  # noqa: E402

cd.INST.update(
	clarinet=(71, 96, 55, 58), violin=(40, 70, 60, 74), pianoA=(0, 84, 40, 50), strA=(48, 54, 60, 64),
	celesta=(8, 100, 70, 70), pizz=(45, 92, 40, 50), bassoon=(70, 84, 55, 40), cbass=(43, 70, 60, 64),
	pianoC=(0, 72, 90, 56), bells=(14, 60, 110, 90), choir=(52, 52, 90, 64), kalimba=(108, 74, 100, 34),
)
N = cd.NOTE


# ---------- A 낡은 음반 ----------
A_CH = ["Dm", "Dm/C", "Bbmaj7", "A7", "Gm", "Dm/F", "E7", "A7", "Dm", "Dm/C", "Bb", "Gm6", "Dm/A", "A7", "Dm", "A7",
        "F", "C7/E", "Dm", "Am", "Bb", "F/A", "Gm", "A7", "F", "C/E", "Dm", "Bbm6", "F/C", "A7/C#", "Dm", "A7"]
A_MEL = [
	[(0, 2, 69), (2, 1, 74)], [(0, 1.5, 72), (1.5, .5, 70), (2, 1, 69)], [(0, 2, 65), (2, 1, 67)], [(0, 2, 64), (2, 1, 73)],
	[(0, 2, 74), (2, 1, 70)], [(0, 1.5, 69), (1.5, .5, 67), (2, 1, 65)], [(0, 2, 68), (2, 1, 65)], [(0, 2, 64), (2, 1, 67)],
	[(0, 2, 69), (2, 1, 77)], [(0, 1.5, 76), (1.5, .5, 74), (2, 1, 72)], [(0, 2, 74), (2, 1, 70)], [(0, 2, 76), (2, 1, 74)],
	[(0, 1, 77), (1, 1, 74), (2, 1, 69)], [(0, 2, 73), (2, 1, 76)], [(0, 3, 74)], [(0, 1, 69), (1, 1, 73), (2, 1, 76)],
	[(0, 2, 72), (2, 1, 77)], [(0, 2, 76), (2, 1, 70)], [(0, 2, 69), (2, 1, 74)], [(0, 3, 72)],
	[(0, 2, 70), (2, 1, 74)], [(0, 2, 72), (2, 1, 69)], [(0, 1, 67), (1, 1, 70), (2, 1, 74)], [(0, 3, 73)],
	[(0, 2, 77), (2, 1, 81)], [(0, 2, 79), (2, 1, 76)], [(0, 2, 77), (2, 1, 74)], [(0, 2, 73), (2, 1, 70)],
	[(0, 2, 72), (2, 1, 69)], [(0, 2, 67), (2, 1, 64)], [(0, 3, 62)], [(0, 1, 61), (1, 1, 64), (2, 1, 67)],
]


def compose_A(song, start):
	cd.rng = np.random.default_rng(5)
	for i, name in enumerate(A_CH):
		b0 = (start + i) * 3
		r, iv, _, bass = cd.chord(name)
		low = cd.bass_pitch(bass if bass is not None else r)
		song.note("pianoA", b0, 1, low, 66)  # 쿵
		for k in (1, 2):  # 짝 짝
			for n in cd.voicing(r, iv, 60):
				song.note("pianoA", b0 + k, .6, n, 44 if k == 1 else 38)
		for n in cd.voicing(r, iv, 55):
			song.note("strA", b0, 3, n, 40)
		for b, d, n in A_MEL[i]:
			song.note("clarinet", b0 + b, d, n, 86)
			if i >= 16:  # 뒤 절은 바이올린이 한 옥타브 위로 아주 작게
				song.note("violin", b0 + b, d, n + 12, 40)
	return len(A_CH) * 3


def dsp_A(x, r):
	"""오래된 음반: 한 줄 소리·좁은 대역·포화·흔들림·바늘 튐·작은 방 울림"""
	n = len(x)
	t = np.arange(n) / mv.SR
	rate = mv.cents(9 * np.sin(2 * np.pi * .55 * t) + 2.5 * np.sin(2 * np.pi * 7 * t) + 4 * mv.smooth_noise(r, n, .25))
	y = mv.varispeed(np.vstack([x, x[:4000]]), rate)[:n]
	y = np.repeat(y.mean(1, keepdims=True), 2, 1)
	y = mv.bp(y, 280, 3600, order=3)
	y = np.tanh(y * 2.5) / 2.5
	y = mv.reverb(r, y, 1.8, .3, hi=3000)
	return mv.level(y, -22) + mv.hiss_crackle(r, n, hiss_db=-42, crackle_per_s=9, crackle_db=-26)


# ---------- B 어긋난 놀이 ----------
B_CH = ["Em", "C7", "Am6", "B7", "Em", "F", "Em/G", "B7", "Em", "C", "Am", "D#dim7", "Em/B", "F7", "B7", "Em"]
B_MEL = [
	[(0, .5, 76), (.5, .5, 79), (1, 1, 83), (2, .5, 82), (2.5, .5, 79), (3, 1, 76)],
	[(0, 1, 79), (1, .5, 76), (1.5, .5, 82), (2, 2, 79)],
	[(0, .5, 81), (.5, .5, 78), (1, 1, 76), (2, 1, 72), (3, 1, 75)],
	[(0, 2, 75), (2, 1, 78), (3, 1, 81)],
	[(0, .5, 76), (.5, .5, 79), (1, 1, 83), (2, .5, 82), (2.5, .5, 79), (3, 1, 71)],
	[(0, 1, 77), (1, 1, 81), (2, 2, 84)],
	[(0, 1, 83), (1, .5, 79), (1.5, .5, 76), (2, 2, 79)],
	[(0, 3, 78), (3, 1, 75)],
	[(0, 1, 76), (1, 1, 83), (2, 1, 88), (3, 1, 87)],
	[(0, 2, 84), (2, 1, 79), (3, 1, 76)],
	[(0, 1, 81), (1, 1, 77), (2, 2, 76)],
	[(0, 1, 75), (1, 1, 78), (2, 1, 81), (3, 1, 84)],
	[(0, 2, 83), (2, 2, 79)],
	[(0, 1, 81), (1, 1, 77), (2, 2, 75)],
	[(0, 1, 78), (1, 1, 75), (2, 2, 71)],
	[(0, 4, 76)],
]
cd.QUAL.setdefault("dim7", (0, 3, 6, 9))
cd.JAZZ.setdefault("dim7", (0, 3, 6, 9))
cd.QUAL.setdefault("m", (0, 3, 7))
cd.JAZZ.setdefault("m", (3, 7, 10, 14))


def compose_B(song, start):
	cd.rng = np.random.default_rng(6)
	k = 0
	for i, name in enumerate(B_CH):
		b0 = (start + i) * 4
		r, iv, _, bass = cd.chord(name)
		low = cd.bass_pitch(bass if bass is not None else r)
		song.note("pizz", b0, .8, low, 84)
		song.note("pizz", b0 + 2, .8, low + 7 if (low + 7) % 12 in [(r + x) % 12 for x in iv] else low, 70)
		for off in (1, 3):
			for n in cd.voicing(r, iv, 60):
				song.note("pizz", b0 + off, .4, n, 48)
		song.note("bassoon", b0, 4, cd.voicing(r, iv, 52)[1], 52)  # 화음 가운데 음을 낮게 길게
		song.note("cbass", b0, 4, 28, 40)  # E1 활 베이스(내내)
		shift = 0.0
		for b, d, n in B_MEL[i]:
			k += 1
			odd = (k % 7 in (3, 6))  # 서너 음마다 하나
			if odd:
				ext = .35
				song.bend("celesta", b0 + b + shift, -35 if k % 2 else 30)
				song.note("celesta", b0 + b + shift, d + ext, n, 78)
				song.bend("celesta", b0 + b + shift + d + ext, 0)
				shift += ext
			else:
				song.note("celesta", b0 + b + shift, d, n, 78)
	return len(B_CH) * 4


def dsp_B(x, r):
	n = len(x)
	t = np.arange(n) / mv.SR
	rate = mv.cents(5 * mv.smooth_noise(r, n, .15) + 3 * np.sin(2 * np.pi * .3 * t))
	y = mv.varispeed(np.vstack([x, x[:4000]]), rate)[:n]
	y = mv.bp(y, 60, 6000)
	return mv.reverb(r, y, 3.0, .38, hi=5000)


# ---------- C 공기 ----------
C_PAD = [(50, 57, 63), (49, 56, 62), (50, 53, 58), (48, 55, 61)]  # 4마디씩: D·A·Eb / C#·G#·D / D·F·Bb / C·G·C#
C_BELL = [(2, 1.5, 69), (5, 3.0, 75), (9, .5, 67), (12, 2.5, 75), (14, 1.0, 69)]  # (마디, 박, 음) 멀리서 땡
C_MOTIF = [(6, 0), (13, 2)]  # 네 음 동기 나오는 자리(마디, 박)


def compose_C(song, start):
	cd.rng = np.random.default_rng(7)
	for i in range(16):
		b0 = (start + i) * 4
		song.note("pianoC", b0, 3.5, 37, 42)  # C#2 + D2 반음 부딪침, 마디마다
		song.note("pianoC", b0, 3.5, 38, 46)
		if i % 2 == 1:
			song.note("pianoC", b0 + 2.5, 1.5, 50, 30)  # D3 메아리
		if i % 4 == 0:
			for n in C_PAD[i // 4]:
				song.note("choir", b0, 16, n, 40)
	for bar, b, n in C_BELL:
		song.note("bells", (start + bar) * 4 + b, 4, n, 46)
	for bar, b in C_MOTIF:
		t0 = (start + bar) * 4 + b
		song.bend("kalimba", t0, -30)
		for k, n in enumerate((74, 77, 76, 73)):  # D F E C#
			song.note("kalimba", t0 + k * .75, .9, n, 62)
	return 16 * 4


def dsp_C(x, r):
	n = len(x)
	y = mv.bp(x, 40, 4500)
	return mv.reverb(r, y, 4.5, .5, hi=3500)


PIECES = {
	"A": dict(title="밤A_낡은음반", bpm=76, comp=compose_A, dsp=dsp_A),
	"B": dict(title="밤B_어긋난놀이", bpm=63, comp=compose_B, dsp=dsp_B),
	"C": dict(title="밤C_공기", bpm=60, comp=compose_C, dsp=dsp_C),
}


def render(fs_exe, sf2, out_dir, key):
	p = PIECES[key]
	arr = dict(bpm=p["bpm"], swing=0, drums=(0, "none"), fx={})
	song = cd.Song(arr)
	per = p["comp"](cd.Song(arr), 0)  # 한 바퀴 박 수
	bars = per // (3 if key == "A" else 4)
	for k in range(3):
		p["comp"](song, k * bars)
	mid = os.path.join(out_dir, f"night_{key}.mid")
	song.write(mid)
	raw = os.path.join(out_dir, f"night_{key}_raw.wav")
	subprocess.run([os.path.abspath(fs_exe), "-ni", "-q", "-g", "0.5", "-r", "44100", "-C", "0",
	                "-o", "synth.reverb.room-size=0.5", "-o", "synth.reverb.level=0.6", "-F", raw, sf2, mid], check=True)
	x, sr = sf.read(raw)
	os.remove(raw)
	L = int(round(per * (60_000_000 // p["bpm"]) / 1e6 * sr))
	x = x[: 3 * L] if len(x) >= 3 * L else np.pad(x, ((0, 3 * L - len(x)), (0, 0)))
	y = p["dsp"](x, np.random.default_rng(21))  # 3바퀴 전체에 처리 → 가운데만 잘라 이음매 맞춤
	loop = y[L:2 * L].copy()
	X = int(sr * .08)
	tt = np.linspace(0, np.pi / 2, X)[:, None]
	loop[-X:] = loop[-X:] * np.cos(tt) + y[L - X:L] * np.sin(tt)
	loop = cd.norm(loop, -21)
	sf.write(os.path.join(out_dir, f"night_{key}_loop.wav"), loop, sr, subtype="PCM_16")
	half = loop[: L // 3].copy()
	nf = int(sr * 4)
	half[-nf:] *= np.linspace(1, 0, nf)[:, None] ** 2
	sf.write(os.path.join(out_dir, f"{p['title']}.wav"), np.concatenate([loop, half]), sr, subtype="PCM_16")
	seam = np.abs(np.diff(np.concatenate([loop[-50:], loop[:50]]).mean(1)))[45:55].max()
	print(f"{key} {p['title']}: 한 바퀴 {L / sr:.1f}초 · 이음매 튐 {seam:.3f} · 보통 {np.percentile(np.abs(np.diff(loop.mean(1))), 99.9):.3f}")


def main(fs_exe, sf2, out_dir, *keys):
	os.makedirs(out_dir, exist_ok=True)
	for k in keys or PIECES:
		render(fs_exe, sf2, out_dir, k)


if __name__ == "__main__":
	main(*sys.argv[1:])
