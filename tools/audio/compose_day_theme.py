"""낮 음악 직접 만들기 — 악보를 코드로 쓰고 실제 악기 소리 모음(사운드폰트)으로 연주한다. 컨셉 §7-1
python -I tools/audio/compose_day_theme.py <fluidsynth.exe> <GeneralUser-GS.sf2> <출력 폴더> [편곡 이름 …]

  - 곡: "기숙사 낮"(가제) F장조 · A(8) A'(8) B(8) A''(8) = 32마디 반복 · 화음 진행은 모든 편곡이 같음
  - 편곡(ARR): v1 = 시험 1(마림바·글로켄 — 사용자 "유치함") · v2~v5 = 시험 2(12-01 "유치한 느낌 빼서 몇 개 더")
        유치함 빼기: 마림바·글로켄·벨 뺌 → 로즈 전자 피아노·나일론/어쿠스틱 기타·피아노·비브라폰 · 화음에 9·13음
        (루트 없는 재즈 자리) · 멜로디 2(M2)는 엇박 길게 끄는 어른스러운 선 · 드럼은 브러시·라이드·셰이커로 작게
  - 연주: FluidSynth 2.6.3(LGPL) + GeneralUser GS 2.0.3(S. Christian Collins, 상업 음악 제작 허용) — 둘 다 git 제외
          DormHorror/Saved/AudioTools/ (받는 곳: github.com/FluidSynth/fluidsynth/releases · github.com/mrbumpy409/GeneralUser-GS)
  - 끊김 없는 반복: 곡을 3번 이어 연주한 뒤 가운데 1번(앞 바퀴 울림 꼬리가 들어 있음)을 잘라 씀
    + FluidSynth가 64샘플 단위로 음을 시작해 바퀴마다 파형이 조금 달라서 끝 60 ms를 첫 바퀴 끝과 섞어 이음
  - 사람이 친 것처럼: 세기 ±6 · 시간 ±8 ms 흔들림(바퀴마다 같은 씨앗)
  - AI 작곡 아님 — 멜로디·화음·반주 모양은 이 파일에 손으로 쓴 것
"""
import os
import struct
import subprocess
import sys

import numpy as np
import soundfile as sf

PPQ = 480
BAR = 4
rng = np.random.default_rng(3)

# ---------- 화음 ----------
NOTE = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
QUAL = {"": (0, 4, 7), "maj7": (0, 4, 7, 11), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "m6": (0, 3, 7, 9),
        "7sus4": (0, 5, 7, 10), "6": (0, 4, 7, 9)}
# 루트 없는 재즈 자리(베이스가 뿌리를 맡음) — 9·13음으로 부드럽고 어른스럽게
JAZZ = {"": (4, 7, 11, 14), "maj7": (4, 7, 11, 14), "7": (4, 9, 10, 14), "m7": (3, 7, 10, 14), "m6": (3, 7, 9, 14),
        "7sus4": (5, 10, 14, 19), "6": (4, 7, 9, 14)}


def chord(name):
	"""'Am7' → (뿌리, 화음 간격, 재즈 간격, 베이스 음). 'C/Bb'는 베이스만 Bb"""
	bass = None
	if "/" in name:
		name, b = name.split("/")
		bass = NOTE[b]
	root = name[:2] if len(name) > 1 and name[1] == "b" else name[:1]
	q = name[len(root):]
	return NOTE[root], QUAL[q], JAZZ[q], bass


A = ["F", "Am7", "Bbmaj7", "C7sus4|C7", "F", "Dm7", "Gm7", "C7"]
A2 = ["F", "Am7", "Bbmaj7", "Bbm6", "Am7", "Dm7", "Gm7|C7", "F"]
B = ["Bbmaj7", "C/Bb", "Am7", "Dm7", "Gm7", "C7", "Am7|D7", "Gm7|C7"]
FORM = A + A2 + B + A2
SECTION = ["A"] * 8 + ["A2"] * 8 + ["B"] * 8 + ["A3"] * 8

# ---------- 멜로디: 마디마다 (박, 길이, MIDI 음) ----------
M1_A = [
	[(0, 1, 72), (1, .5, 69), (1.5, .5, 72), (2, 1.5, 77), (3.5, .5, 76)],
	[(0, 1, 76), (1, .5, 74), (1.5, 1.5, 72), (3, 1, 69)],
	[(0, .5, 70), (.5, .5, 72), (1, 1, 74), (2, .5, 77), (2.5, 1.5, 74)],
	[(0, 1.5, 72), (1.5, .5, 70), (2, 1, 67), (3, 1, 64)],
	[(0, 1, 65), (1, .5, 69), (1.5, .5, 72), (2, 1, 77), (3, .5, 79), (3.5, .5, 77)],
	[(0, 1.5, 74), (1.5, .5, 72), (2, 1, 69), (3, 1, 72)],
	[(0, .5, 70), (.5, .5, 69), (1, 1, 67), (2, .5, 70), (2.5, .5, 74), (3, 1, 72)],
	[(0, 1.5, 76), (1.5, .5, 74), (2, 2, 72)],
]
M1_A2 = [
	[(0, 1.5, 73), (1.5, .5, 72), (2, 2, 70)],
	[(0, 1, 69), (1, .5, 72), (1.5, .5, 76), (2, 2, 76)],
	[(0, .5, 77), (.5, .5, 76), (1, 1, 74), (2, 1, 72), (3, 1, 69)],
	[(0, 1, 70), (1, 1, 74), (2, 1, 72), (3, 1, 70)],
]
M1_B = [
	[(0, 1.5, 77), (1.5, .5, 74), (2, 2, 69)],
	[(0, 1, 72), (1, 1, 76), (2, 1.5, 79), (3.5, .5, 77)],
	[(0, 2, 76), (2, 1, 72), (3, 1, 74)],
	[(0, 1.5, 77), (1.5, .5, 76), (2, 2, 74)],
	[(0, 1, 70), (1, 1, 74), (2, 1, 77), (3, 1, 79)],
	[(0, 2, 76), (2, 1, 74), (3, 1, 70)],
	[(0, 1, 72), (1, 1, 76), (2, 1, 78), (3, 1, 74)],
	[(0, 1, 74), (1, 1, 77), (2, 1.5, 76), (3.5, .5, 72)],
]
M1 = M1_A + M1_A[:3] + M1_A2 + [[(0, 3, 69), (3, .5, 72), (3.5, .5, 74)]] + M1_B + M1_A[:3] + M1_A2 + [[(0, 2, 69), (2, 1, 65), (3, 1, 67)]]

# 멜로디 2 — 엇박에서 시작해 길게 끄는 선(동요처럼 한 박씩 걷지 않음)
M2_A = [
	[(.5, .5, 69), (1, .5, 72), (1.5, 2.5, 76)],
	[(0, .5, 74), (.5, 1.5, 72), (2.5, .5, 69), (3, 1, 67)],
	[(0, 1.5, 69), (1.5, .5, 70), (2, .5, 72), (2.5, 1.5, 74)],
	[(0, 1.5, 77), (1.5, .5, 74), (2, 2, 76)],
	[(0, .5, 77), (.5, .5, 76), (1, 1, 72), (2, .5, 69), (2.5, 1.5, 72)],
	[(0, 1.5, 74), (1.5, .5, 76), (2, 2, 77)],
	[(0, .5, 79), (.5, .5, 77), (1, 1, 74), (2, 1, 70), (3, 1, 74)],
	[(0, 3, 76), (3.5, .5, 69)],
]
M2_A2 = [
	[(0, 1.5, 77), (1.5, .5, 73), (2, 2, 70)],
	[(0, .5, 72), (.5, .5, 76), (1, 2, 79), (3, 1, 76)],
	[(0, 1, 77), (1, .5, 76), (1.5, .5, 74), (2, 2, 72)],
	[(0, 1, 70), (1, 1, 74), (2, 1.5, 76), (3.5, .5, 79)],
]
M2_B = [
	[(0, 2, 74), (2, .5, 72), (2.5, 1.5, 69)],
	[(0, 1, 67), (1, 1, 72), (2, 2, 76)],
	[(0, 1.5, 79), (1.5, .5, 76), (2, 2, 72)],
	[(0, 1, 74), (1, 1, 77), (2, 1.5, 81), (3.5, .5, 79)],
	[(0, 3, 77), (3, 1, 74)],
	[(0, .5, 72), (.5, .5, 74), (1, 2, 76), (3, 1, 79)],
	[(0, 2, 76), (2, 1, 78), (3, 1, 81)],
	[(0, 2, 82), (2, 1, 79), (3, 1, 76)],
]
M2 = M2_A + M2_A[:3] + M2_A2 + [[(0, 2.5, 77), (3, 1, 72)]] + M2_B + M2_A[:3] + M2_A2 + [[(0, 3, 77), (3.5, .5, 69)]]
MELODIES = {"M1": M1, "M2": M2}

# ---------- 편곡 ----------
# 악기 = (GM 번호, 채널 볼륨, 울림 보내기, 좌우)
ARR = {
	"v1": dict(title="시험1_마림바", bpm=112, swing=.08, mel="M1",
	           lead={"A": [("marimba", 0), ("glock", 12)], "B": [("flute", 0)], "A3": [("marimba", 0), ("flute", 12)]},
	           comp=("ep", "push", False), bass=("finger", "two"), drums=(0, "soft"), pad=("slowstr", "B")),
	"v2": dict(title="시험2_로즈카페", bpm=100, swing=.1, mel="M2",
	           lead={"A": [("nylon", 0)], "B": [("vibes", 0)], "A3": [("nylon", 0), ("vibes", 12)]},
	           comp=("rhodes", "soft", True), bass=("upright", "two"), drums=(40, "brush"), pad=("slowstr", "B")),
	"v3": dict(title="시험3_시티팝피아노", bpm=108, swing=0, mel="M1",
	           lead={"A": [("piano", 0), ("piano", -12)], "B": [("piano", 0), ("rhodes", 12)], "A3": [("piano", 0), ("piano", -12)]},
	           comp=("ep2", "citypop", True), bass=("finger", "funk"), drums=(0, "pop16"), pad=("strings", "B"),
	           chops="cleangtr"),
	"v4": dict(title="시험4_어쿠스틱", bpm=96, swing=.05, mel="M2",
	           lead={"A": [("piano", 0)], "B": [("piano", 0)], "A3": [("piano", 0), ("piano", 12)]},
	           comp=("steel", "strum", False), bass=("finger", "two"), drums=(8, "indie"), pad=("slowstr", "BA3")),
	"v5": dict(title="시험5_재즈라이트", bpm=116, swing=.15, mel="M1",
	           lead={"A": [("vibes", 0)], "B": [("rhodes", 0)], "A3": [("vibes", 0), ("rhodes", -12)]},
	           comp=("piano", "jazz", True), bass=("upright", "walk"), drums=(32, "ride"), pad=None),
}
INST = dict(
	marimba=(12, 100, 50, 54), glock=(9, 52, 50, 80), flute=(73, 92, 55, 70), ep=(4, 78, 50, 44),
	rhodes=(4, 88, 55, 46), ep2=(5, 80, 45, 44), nylon=(24, 104, 50, 74), vibes=(11, 92, 60, 78),
	piano=(0, 100, 45, 60), steel=(25, 80, 40, 40), cleangtr=(27, 66, 40, 88),
	finger=(33, 100, 15, 64), upright=(32, 110, 20, 64), strings=(48, 58, 70, 64), slowstr=(49, 62, 70, 64),
)


# ---------- MIDI 쓰기 ----------
def vlq(n):
	out = [n & 0x7F]
	n >>= 7
	while n:
		out.insert(0, (n & 0x7F) | 0x80)
		n >>= 7
	return bytes(out)


def track_bytes(events):
	events.sort(key=lambda e: (e[0], e[1][0] & 0xF0 == 0x90))  # 같은 시각엔 끄기·설정 먼저
	data, last = b"", 0
	for t, msg in events:
		data += vlq(t - last) + msg
		last = t
	data += vlq(0) + b"\xff\x2f\x00"
	return b"MTrk" + struct.pack(">I", len(data)) + data


class Song:
	def __init__(self, arr):
		self.arr = arr
		self.bpm, self.swing = arr["bpm"], arr["swing"]
		self.chan = {}
		self.tracks = {}
		self.kit = arr["drums"][0]

	def ch(self, inst):
		if inst not in self.chan:
			c = len(self.chan)
			if c >= 9:
				c += 1
			self.chan[inst] = c
			self.tracks[inst] = []
		return self.chan[inst]

	def tick(self, beat, jitter=True):
		frac = beat % 1
		if abs(frac - .5) < 1e-6:
			beat += self.swing
		ms = rng.normal(0, 8) / 1000 if jitter else 0
		return max(int(round((beat + ms * self.bpm / 60) * PPQ)), 0)

	def note(self, inst, beat, dur, pitch, vel, delay_ms=0.0):
		if inst == "drums":
			c = 9
			self.tracks.setdefault("drums", [])
		else:
			c = self.ch(inst)
		v = int(np.clip(vel + rng.normal(0, 6), 1, 127))
		a = self.tick(beat) + int(delay_ms / 1000 * self.bpm / 60 * PPQ)
		b = max(a + 10, int((beat + dur) * PPQ) - 12)
		self.tracks["drums" if inst == "drums" else inst] += [(a, bytes([0x90 | c, pitch, v])), (b, bytes([0x80 | c, pitch, 0]))]

	def write(self, path):
		head = [(0, b"\xff\x51\x03" + (60_000_000 // self.bpm).to_bytes(3, "big"))]
		trs = [track_bytes(head)]
		for k, ev in self.tracks.items():
			if k == "drums":
				ev += [(0, bytes([0xC9, self.kit])), (0, bytes([0xB9, 7, 88])), (0, bytes([0xB9, 91, 45]))]
			else:
				prog, vol, rev, pan = INST[k]
				c = self.chan[k]
				ev += [(0, bytes([0xC0 | c, prog])), (0, bytes([0xB0 | c, 7, vol])), (0, bytes([0xB0 | c, 91, rev])),
				       (0, bytes([0xB0 | c, 10, pan])), (0, bytes([0xB0 | c, 93, 0]))]
			trs.append(track_bytes(ev))
		with open(path, "wb") as f:
			f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(trs), PPQ) + b"".join(trs))


def voicing(root, iv, center):
	"""화음 음들을 center 근처로 모음"""
	return sorted(((root + i - center + 6) % 12) + center - 6 for i in iv)


def bass_pitch(pc):
	n = 36 + pc % 12
	return n - 12 if n > 45 else n


# 반주 무늬: (박, 길이, 세기)
COMP = {
	"push": [(0, 1.25, 66), (1.5, .5, 52), (2.5, 1.0, 60), (3.5, .5, 48)],
	"soft": [(0, 1.5, 60), (1.5, 2.5, 52)],
	"citypop": [(0, .25, 62), (.75, .25, 50), (1.5, .25, 56), (2.25, .25, 48), (3, .5, 58), (3.75, .25, 46)],
	"strum": [(0, 1, 70, 1), (1, .5, 54, 1), (1.5, 1, 50, -1), (2.5, .5, 52, -1), (3, .5, 64, 1), (3.5, .5, 48, -1)],
	"jazz": [(0, .75, 58), (1.5, .5, 50), (3.5, .5, 46)],
}


def compose(song, start_bar):
	global rng
	rng = np.random.default_rng(3)  # 바퀴마다 같은 흔들림 → 가운데 바퀴를 잘라도 이음매가 맞음
	arr = song.arr
	mel = MELODIES[arr["mel"]]
	comp_inst, comp_style, jazz = arr["comp"]
	bass_inst, bass_style = arr["bass"]
	for i, name in enumerate(FORM):
		bar0 = (start_bar + i) * BAR
		sec = SECTION[i]
		parts = name.split("|")
		for j, p in enumerate(parts):
			r, iv, jv, bass = chord(p)
			span = BAR / len(parts)
			b0 = bar0 + j * span
			# 반주
			if comp_style == "strum":
				vo = sorted(set([bass_pitch(r) + 12] + voicing(r, iv, 57) + [voicing(r, iv, 67)[0]]))  # 기타처럼 넓게
				for off, d, v, direc in COMP["strum"]:
					if off < span:
						order = vo if direc > 0 else vo[::-1]
						for k, n in enumerate(order):
							song.note(comp_inst, b0 + off, min(d, span - off) + .1, n, v - 4 * k * (direc < 0), delay_ms=12 * k)
			else:
				vo = voicing(r, jv if jazz else iv, 62 if comp_style != "jazz" else 60)
				for off, d, v in COMP[comp_style]:
					if off < span:
						for n in vo:
							song.note(comp_inst, b0 + off, min(d, span - off), n, v)
			if arr.get("chops"):  # 시티팝: 깨끗한 기타 엇박 짧게
				for off in (.5, 1.5, 2.5, 3.5):
					if off < span:
						for n in voicing(r, iv, 70)[-3:]:
							song.note(arr["chops"], b0 + off, .2, n, 50)
			# 베이스
			low = bass_pitch(bass if bass is not None else r)
			fifth = low + 7
			nxt = chord(FORM[(i + 1) % len(FORM)].split("|")[0]) if j == len(parts) - 1 else chord(parts[j + 1])
			tgt = bass_pitch(nxt[3] if nxt[3] is not None else nxt[0])
			appr = tgt - 1 if tgt - 1 > low - 5 else tgt + 1
			if bass_style == "walk":
				third = low + (iv[1] if len(iv) > 1 else 4)
				line = [low, third, fifth, appr] if span == 4 else [low, appr]
				for k, n in enumerate(line):
					song.note(bass_inst, b0 + k, .95, n, 86 if k == 0 else 72)
			elif bass_style == "funk":
				pat = [(0, .5, low, 92), (.75, .25, low + 12, 62), (1.5, .5, low, 76), (2.5, .25, low, 70),
				       (2.75, .5, low + 12, 64), (3.5, .5, appr, 70)]
				for off, d, n, v in pat:
					if off < span:
						song.note(bass_inst, b0 + off, d, n, v)
			else:  # two: 뿌리·5도 두 박자 느낌
				if span == 4:
					song.note(bass_inst, b0, 1.5, low, 90)
					song.note(bass_inst, b0 + 1.5, .5, low, 64)
					song.note(bass_inst, b0 + 2, 1, fifth, 80)
					song.note(bass_inst, b0 + 3, 1, appr if abs(appr - fifth) < 7 else fifth - 2, 72)
				else:
					song.note(bass_inst, b0, 1, low, 88)
					song.note(bass_inst, b0 + 1, 1, fifth, 72)
			# 깔림
			pad = arr.get("pad")
			if pad and sec in ("B", "A3") and (sec in pad[1]):
				for n in voicing(r, jv, 67):
					song.note(pad[0], b0, span, n, 46 if sec == "B" else 38)
		drums(song, arr["drums"][1], bar0, sec, i)
		for (b, d, n) in mel[i]:
			for inst, octv in arr["lead"][sec if sec != "A2" else "A"]:
				v = 92 if octv == 0 else 56
				song.note(inst, bar0 + b, d, n + octv, v)


def drums(song, style, bar0, sec, i):
	n = song.note
	if style == "soft":
		n("drums", bar0, .5, 36, 84)
		n("drums", bar0 + 2.5, .5, 36, 66)
		for b in (1, 3):
			n("drums", bar0 + b, .5, 37, 74)
		for k in range(8):
			n("drums", bar0 + k * .5, .25, 42, 58 if k % 2 == 0 else 40)
		if i in (0, 16):
			n("drums", bar0, 1, 84, 40)
	elif style == "brush":  # 브러시 키트: 2·4 스네어 쓸기 + 8분 아주 약한 두드림 + 하이햇 페달
		n("drums", bar0, .5, 36, 60)
		n("drums", bar0 + 2.5, .5, 36, 44)
		for b in (1, 3):
			n("drums", bar0 + b, .5, 38, 62)
			n("drums", bar0 + b, .25, 44, 50)
		for k in range(8):
			n("drums", bar0 + k * .5, .25, 40, 26 if k % 2 else 34)
	elif style == "pop16":
		for b, v in ((0, 84), (1.75, 52), (2.5, 70)):
			n("drums", bar0 + b, .25, 36, v)
		for b in (1, 3):
			n("drums", bar0 + b, .25, 38, 66)
		for k in range(16):
			n("drums", bar0 + k * .25, .2, 42, (52, 30, 42, 30)[k % 4])
		if sec == "B" and i % 2 == 1:
			n("drums", bar0 + 3.5, .5, 46, 40)
	elif style == "indie":
		for b, v in ((0, 80), (1.5, 50), (2.5, 66)):
			n("drums", bar0 + b, .25, 36, v)
		for b in (1, 3):
			n("drums", bar0 + b, .25, 38 if sec != "A" else 37, 60)
		for k in range(16):
			n("drums", bar0 + k * .25, .2, 70, (54, 28, 40, 28)[k % 4])  # 셰이커
	elif style == "ride":  # 재즈 라이드: 딩 딩-다 딩 딩-다
		for b, v in ((0, 58), (1, 60), (1.5, 40), (2, 56), (3, 60), (3.5, 40)):
			n("drums", bar0 + b, .4, 51, v)
		for b in (1, 3):
			n("drums", bar0 + b, .25, 44, 52)
		n("drums", bar0, .5, 36, 40)
		if i % 4 == 3:
			n("drums", bar0 + 3.5, .25, 38, 46)
	if i % 8 == 7 and style in ("soft", "pop16", "indie"):
		n("drums", bar0 + 3, .25, 38, 56)
		n("drums", bar0 + 3.5, .25, 38, 66)


def render(fs_exe, sf2, out_dir, key):
	arr = ARR[key]
	song = Song(arr)
	n_bars = len(FORM)
	for k in range(3):
		compose(song, k * n_bars)
	mid = os.path.join(out_dir, f"day_{key}.mid")
	song.write(mid)
	raw = os.path.join(out_dir, f"day_{key}_raw.wav")
	cmd = [os.path.abspath(fs_exe), "-ni", "-q", "-g", "0.5", "-r", "44100", "-C", "0",
	       "-o", "synth.reverb.room-size=0.5", "-o", "synth.reverb.level=0.7", "-o", "synth.reverb.width=0.9",
	       "-F", raw, sf2, mid]
	subprocess.run(cmd, check=True)
	x, sr = sf.read(raw)
	os.remove(raw)
	L = int(round(n_bars * BAR * (60_000_000 // arr["bpm"]) / 1e6 * sr))
	loop = x[L:2 * L].copy()
	X = int(sr * 0.06)
	t = np.linspace(0, np.pi / 2, X)[:, None]
	loop[-X:] = loop[-X:] * np.cos(t) + x[L - X:L] * np.sin(t)
	loop = loop / (np.sqrt((loop ** 2).mean()) + 1e-9) * 10 ** (-20 / 20)
	p = np.abs(loop).max()
	if p > 0.95:
		loop = np.tanh(loop / 0.95) * 0.95
	sf.write(os.path.join(out_dir, f"day_{key}_loop.wav"), loop, sr, subtype="PCM_16")
	half = loop[: L // 2].copy()
	n = int(sr * 4)
	half[-n:] *= np.linspace(1, 0, n)[:, None] ** 2
	sf.write(os.path.join(out_dir, f"낮직접만든곡_{arr['title']}.wav"), np.concatenate([loop, half]), sr, subtype="PCM_16")
	seam = np.abs(np.diff(np.concatenate([loop[-50:], loop[:50]]).mean(1)))[45:55].max()
	print(f"{key} {arr['title']}: 한 바퀴 {L / sr:.1f}초 · 이음매 튐 {seam:.3f}")


def main(fs_exe, sf2, out_dir, *keys):
	os.makedirs(out_dir, exist_ok=True)
	for key in keys or ARR:
		render(fs_exe, sf2, out_dir, key)


if __name__ == "__main__":
	main(*sys.argv[1:])
