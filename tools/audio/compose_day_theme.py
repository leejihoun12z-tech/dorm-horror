"""낮 음악 직접 만들기 시험 — 악보를 코드로 쓰고 실제 악기 소리 모음(사운드폰트)으로 연주한다. 컨셉 §7-1
python -I tools/audio/compose_day_theme.py <fluidsynth.exe> <GeneralUser-GS.sf2> <출력 폴더>

  - 곡: "기숙사 낮"(가제) F장조 112 BPM, 살짝 스윙 · A(8) A'(8) B(8) A''(8) = 32마디 ≈ 69초 반복
        A = 마림바 + 글로켄(한 옥타브 위, 작게) 멜로디 · B = 플루트 멜로디 + 현악 깔림 · 마지막 A'' = 마림바 + 플루트
        반주 = 전자 피아노 엇박 화음 · 핑거 베이스 · 가벼운 드럼(사이드스틱·하이햇·킥)
  - 연주: FluidSynth 2.6.3(LGPL) + GeneralUser GS 2.0.3(S. Christian Collins, 상업 음악 제작 허용) — 둘 다 git 제외
          DormHorror/Saved/AudioTools/ (받는 곳: github.com/FluidSynth/fluidsynth/releases · github.com/mrbumpy409/GeneralUser-GS)
  - 끊김 없는 반복: 곡을 3번 이어 연주한 뒤 가운데 1번(앞 바퀴 울림 꼬리가 들어 있음)을 잘라 씀
  - 사람이 친 것처럼: 세기 ±6 · 시간 ±8 ms 흔들림(고정 씨앗)
  - AI 작곡 아님 — 멜로디·화음·반주 모양은 이 파일에 손으로 쓴 것
"""
import os
import struct
import subprocess
import sys

import numpy as np
import soundfile as sf

BPM = 112
PPQ = 480
SWING = 0.08  # 엇박(x.5)을 이만큼 늦춤(박 단위)
BAR = 4
rng = np.random.default_rng(3)

# ---------- 화음 ----------
NOTE = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
QUAL = {"": (0, 4, 7), "maj7": (0, 4, 7, 11), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "m6": (0, 3, 7, 9),
        "7sus4": (0, 5, 7, 10), "6": (0, 4, 7, 9)}


def chord(name):
	"""'Am7' → (뿌리 음이름 번호, 음 간격들). 'C/Bb' 같은 자리바꿈은 (뿌리, 간격, 베이스)"""
	bass = None
	if "/" in name:
		name, b = name.split("/")
		bass = NOTE[b]
	root = name[:2] if len(name) > 1 and name[1] == "b" else name[:1]
	q = name[len(root):]
	return NOTE[root], QUAL[q], bass


# 마디마다 화음(한 마디에 둘이면 2박씩)
A = ["F", "Am7", "Bbmaj7", "C7sus4|C7", "F", "Dm7", "Gm7", "C7"]
A2 = ["F", "Am7", "Bbmaj7", "Bbm6", "Am7", "Dm7", "Gm7|C7", "F"]
B = ["Bbmaj7", "C/Bb", "Am7", "Dm7", "Gm7", "C7", "Am7|D7", "Gm7|C7"]
FORM = A + A2 + B + A2
SECTION = ["A"] * 8 + ["A2"] * 8 + ["B"] * 8 + ["A3"] * 8

# 멜로디: 마디마다 (박, 길이, MIDI 음)
MEL_A = [
	[(0, 1, 72), (1, .5, 69), (1.5, .5, 72), (2, 1.5, 77), (3.5, .5, 76)],
	[(0, 1, 76), (1, .5, 74), (1.5, 1.5, 72), (3, 1, 69)],
	[(0, .5, 70), (.5, .5, 72), (1, 1, 74), (2, .5, 77), (2.5, 1.5, 74)],
	[(0, 1.5, 72), (1.5, .5, 70), (2, 1, 67), (3, 1, 64)],
	[(0, 1, 65), (1, .5, 69), (1.5, .5, 72), (2, 1, 77), (3, .5, 79), (3.5, .5, 77)],
	[(0, 1.5, 74), (1.5, .5, 72), (2, 1, 69), (3, 1, 72)],
	[(0, .5, 70), (.5, .5, 69), (1, 1, 67), (2, .5, 70), (2.5, .5, 74), (3, 1, 72)],
	[(0, 1.5, 76), (1.5, .5, 74), (2, 2, 72)],
]
MEL_A2_TAIL = [  # A' 5~8마디 자리(4~8): 4마디째 Bbm6부터
	[(0, 1.5, 73), (1.5, .5, 72), (2, 2, 70)],
	[(0, 1, 69), (1, .5, 72), (1.5, .5, 76), (2, 2, 76)],
	[(0, .5, 77), (.5, .5, 76), (1, 1, 74), (2, 1, 72), (3, 1, 69)],
	[(0, 1, 70), (1, 1, 74), (2, 1, 72), (3, 1, 70)],
]
END_TO_B = [(0, 3, 69), (3, .5, 72), (3.5, .5, 74)]
END_TO_TOP = [(0, 2, 69), (2, 1, 65), (3, 1, 67)]
MEL_B = [
	[(0, 1.5, 77), (1.5, .5, 74), (2, 2, 69)],
	[(0, 1, 72), (1, 1, 76), (2, 1.5, 79), (3.5, .5, 77)],
	[(0, 2, 76), (2, 1, 72), (3, 1, 74)],
	[(0, 1.5, 77), (1.5, .5, 76), (2, 2, 74)],
	[(0, 1, 70), (1, 1, 74), (2, 1, 77), (3, 1, 79)],
	[(0, 2, 76), (2, 1, 74), (3, 1, 70)],
	[(0, 1, 72), (1, 1, 76), (2, 1, 78), (3, 1, 74)],
	[(0, 1, 74), (1, 1, 77), (2, 1.5, 76), (3.5, .5, 72)],
]
MELODY = MEL_A + MEL_A[:3] + MEL_A2_TAIL + [END_TO_B] + MEL_B + MEL_A[:3] + MEL_A2_TAIL + [END_TO_TOP]

# 악기(GM 번호) · 채널
CH = dict(marimba=(0, 12), glock=(1, 9), flute=(2, 73), ep=(3, 4), bass=(4, 33), strings=(5, 49), drums=(9, 0))


# ---------- MIDI 쓰기 ----------
def vlq(n):
	out = [n & 0x7F]
	n >>= 7
	while n:
		out.insert(0, (n & 0x7F) | 0x80)
		n >>= 7
	return bytes(out)


def track_bytes(events):
	events.sort(key=lambda e: (e[0], e[1][0] & 0xF0 == 0x90))  # 같은 시각엔 끄기 먼저
	data, last = b"", 0
	for t, msg in events:
		data += vlq(t - last) + msg
		last = t
	data += vlq(0) + b"\xff\x2f\x00"
	return b"MTrk" + struct.pack(">I", len(data)) + data


class Song:
	def __init__(self):
		self.tracks = {k: [] for k in CH}

	def tick(self, beat):
		frac = beat % 1
		if abs(frac - .5) < 1e-6:
			beat += SWING
		ms = rng.normal(0, 8) / 1000
		return max(int(round((beat + ms * BPM / 60) * PPQ)), 0)

	def note(self, inst, beat, dur, pitch, vel):
		ch = CH[inst][0]
		v = int(np.clip(vel + rng.normal(0, 6), 1, 127))
		a = self.tick(beat)
		b = max(a + 10, int((beat + dur) * PPQ) - 12)
		self.tracks[inst] += [(a, bytes([0x90 | ch, pitch, v])), (b, bytes([0x80 | ch, pitch, 0]))]

	def write(self, path):
		head = [(0, b"\xff\x51\x03" + (60_000_000 // BPM).to_bytes(3, "big"))]
		trs = [track_bytes(head)]
		for k, (ch, prog) in CH.items():
			ev = self.tracks[k]
			if k != "drums":
				ev.append((0, bytes([0xC0 | ch, prog])))
			vol = dict(marimba=100, glock=52, flute=92, ep=78, bass=100, strings=60, drums=88)[k]
			ev += [(0, bytes([0xB0 | ch, 7, vol])), (0, bytes([0xB0 | ch, 91, 50 if k != "bass" else 15]))]
			pan = dict(marimba=54, glock=80, flute=70, ep=44, bass=64, strings=64, drums=64)[k]
			ev.append((0, bytes([0xB0 | ch, 10, pan])))
			trs.append(track_bytes(ev))
		with open(path, "wb") as f:
			f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(trs), PPQ) + b"".join(trs))


def voicing(root, iv, center=60):
	"""화음 음들을 center 근처(전자 피아노 가운데 음역)로 모음"""
	ns = sorted(((root + i - center + 6) % 12) + center - 6 for i in iv)
	return ns


def compose(song, start_bar):
	global rng
	rng = np.random.default_rng(3)  # 바퀴마다 같은 흔들림 → 가운데 바퀴를 잘라도 이음매가 맞음
	for i, name in enumerate(FORM):
		bar0 = (start_bar + i) * BAR
		sec = SECTION[i]
		parts = name.split("|")
		for j, p in enumerate(parts):
			r, iv, bass = chord(p)
			span = BAR / len(parts)
			b0 = bar0 + j * span
			# 전자 피아노 엇박 화음
			vo = voicing(r, iv, 62)
			for off, d, v in ((0, 1.25, 66), (1.5, .5, 52), (2.5, 1.0, 60), (3.5, .5, 48)):
				if off < span:
					for n in vo:
						song.note("ep", b0 + off, min(d, span - off), n, v)
			# 베이스: 뿌리 · 뿌리 · 5도 · 다음 화음으로 걸어감
			low = 36 + ((bass if bass is not None else r) - 0) % 12
			if low > 45:
				low -= 12
			fifth = low + 7
			if span == 4:
				song.note("bass", b0, 1, low, 92)
				song.note("bass", b0 + 1.5, .5, low, 70)
				song.note("bass", b0 + 2, 1, fifth, 82)
				nxt = FORM[(i + 1) % len(FORM)].split("|")[0]
				nr = chord(nxt)[0] if chord(nxt)[2] is None else chord(nxt)[2]
				tgt = 36 + nr % 12
				if tgt > 45:
					tgt -= 12
				step = 1 if (tgt - fifth) % 12 < 6 else -1
				song.note("bass", b0 + 3, 1, tgt - step if abs(tgt - step - fifth) < 7 else fifth - 2, 76)
			else:
				song.note("bass", b0, 1, low, 90)
				song.note("bass", b0 + 1, 1, fifth, 76)
			# B: 현악 깔림
			if sec == "B":
				for n in voicing(r, iv, 67):
					song.note("strings", b0, span, n, 50)
		# 드럼: 킥 1·3.5박 · 사이드스틱 2·4박 · 하이햇 8분(엇박 약하게) · B는 라이드 대신 하이햇 열림 가끔
		song.note("drums", bar0, .5, 36, 84)
		song.note("drums", bar0 + 2.5, .5, 36, 66)
		if sec == "A3" or sec == "A2":
			song.note("drums", bar0 + 3.5, .25, 36, 50)
		for b in (1, 3):
			song.note("drums", bar0 + b, .5, 37, 74)
		for k in range(8):
			song.note("drums", bar0 + k * .5, .25, 42, 58 if k % 2 == 0 else 40)
		if sec == "B" and i % 2 == 1:
			song.note("drums", bar0 + 3.5, .5, 46, 44)
		if i % 8 == 7:  # 8마디 끝 작은 넘김
			song.note("drums", bar0 + 3, .25, 38, 60)
			song.note("drums", bar0 + 3.5, .25, 38, 70)
		# 멜로디
		for (b, d, n) in MELODY[i]:
			t = bar0 + b
			if sec in ("A", "A2"):
				song.note("marimba", t, d, n, 96)
				song.note("glock", t, min(d, .5), n + 12, 60)
			elif sec == "B":
				song.note("flute", t, d, n, 88)
			else:
				song.note("marimba", t, d, n, 96)
				song.note("flute", t, d, n + 12, 64)
		# 첫 마디 심벌 대신 작은 차임(마크 트리)
		if i in (0, 16):
			song.note("drums", bar0, 1, 84, 40)


def main(fs_exe, sf2, out_dir):
	os.makedirs(out_dir, exist_ok=True)
	song = Song()
	n_bars = len(FORM)
	for k in range(3):
		compose(song, k * n_bars)
	mid = os.path.join(out_dir, "day_theme.mid")
	song.write(mid)
	raw = os.path.join(out_dir, "day_theme_raw.wav")
	cmd = [os.path.abspath(fs_exe), "-ni", "-q", "-g", "0.5", "-r", "44100", "-o", "synth.reverb.room-size=0.45",
	       "-o", "synth.reverb.level=0.6", "-o", "synth.reverb.width=0.8", "-F", raw, sf2, mid]
	subprocess.run(cmd, check=True)
	x, sr = sf.read(raw)
	L = int(round(n_bars * BAR * 60 / BPM * sr))
	loop = x[L:2 * L].copy()
	# FluidSynth는 64샘플 단위로 음을 시작해서 바퀴마다 파형이 아주 조금 다름 → 끝 60 ms를 "첫 바퀴 끝"으로 바꿔 끼워
	# 끝 → 처음이 원래 이어지던 소리 그대로 이어지게
	X = int(sr * 0.06)
	t = np.linspace(0, np.pi / 2, X)[:, None]
	loop[-X:] = loop[-X:] * np.cos(t) + x[L - X:L] * np.sin(t)
	loop = loop / (np.sqrt((loop ** 2).mean()) + 1e-9) * 10 ** (-20 / 20)
	p = np.abs(loop).max()
	if p > 0.95:
		loop = np.tanh(loop / 0.95) * 0.95
	sf.write(os.path.join(out_dir, "day_theme_loop.wav"), loop, sr, subtype="PCM_16")
	# 들어 보기용: 한 바퀴 + 처음 16마디(이음매 들리는지) 뒤 페이드
	half = loop[: L // 2].copy()
	n = int(sr * 4)
	half[-n:] *= np.linspace(1, 0, n)[:, None] ** 2
	sf.write(os.path.join(out_dir, "낮직접만든곡_시험1.wav"), np.concatenate([loop, half]), sr, subtype="PCM_16")
	print(f"한 바퀴 {L / sr:.1f}초 · {out_dir}")


if __name__ == "__main__":
	main(*sys.argv[1:4])
