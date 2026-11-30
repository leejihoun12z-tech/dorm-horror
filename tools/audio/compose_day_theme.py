"""낮 음악 직접 만들기 — 악보를 코드로 쓰고 실제 악기 소리 모음(사운드폰트)으로 연주한다. 컨셉 §7-1
python -I tools/audio/compose_day_theme.py <fluidsynth.exe> <GeneralUser-GS.sf2> <출력 폴더> [편곡 이름 …]   (낮 편곡 시안)
python -I tools/audio/compose_day_theme.py <fluidsynth.exe> <GeneralUser-GS.sf2> <출력 폴더> set v4         (낮 · 밤 1~5 · 리미널 한 벌)
python -I tools/audio/compose_day_theme.py <fluidsynth.exe> <GeneralUser-GS.sf2> <출력 폴더> liminal v4     (리미널 2차 시안 A·B·C·D)
python -I tools/audio/compose_day_theme.py <fluidsynth.exe> <GeneralUser-GS.sf2> <작업 폴더> game          (게임용 assets/audio/music_day·music_liminal.wav)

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
NOTE = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11, "C#": 1, "D#": 3, "F#": 6, "G#": 8}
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
	root = name[:2] if len(name) > 1 and name[1] in "b#" else name[:1]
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
	piano2=(0, 84, 60, 74), nylon2=(24, 90, 60, 50), trem=(44, 70, 80, 64),
)

# ---------- 밤: 낮 곡(v4 어쿠스틱)을 악보에서 단계마다 망가뜨림 [후보, 12-01] ----------
# 1 느리고 비어 있음(드럼 없음·기타 뜯기) + 가끔 틀린 음 · 2 같은 곡이 단조로 · 3 + 어긋난 겹침·박자 늦음·불협 깔림
# 4 + 음이 빠지거나 걸려 되풀이·낮은 떨림 현 · 5 + 음마다 음높이가 흔들림·옥타브가 튐 (뒤에 오디오 처리 night_dsp가 더해짐)
NIGHT_FX = {
	1: dict(bpm=84, comp=("nylon", "arp"), pad="all", fx=dict(wrong=.03, rubato=25, detune=-6)),
	2: dict(bpm=76, comp=("nylon", "arp"), pad="all", fx=dict(minor=True, wrong=.05, rubato=40, detune=-10)),
	3: dict(bpm=70, comp=("nylon", "sparse"), pad="all", fx=dict(minor=True, wrong=.08, rubato=70, detune=-14,
	                                                              double=("piano2", 38, 0, .55), cluster=True)),
	4: dict(bpm=63, comp=("nylon", "sparse"), pad="all", fx=dict(minor=True, wrong=.12, rubato=110, detune=-20, drop=.18,
	                                                              stuck=.08, double=("piano2", 55, -12, .6), cluster=True, trem=True)),
	5: dict(bpm=56, comp=("nylon2", "sparse"), pad="all", fx=dict(minor=True, wrong=.18, rubato=160, drop=.3, stuck=.12,
	                                                               bendrand=60, octjump=.15, double=("piano2", 70, -12, .7), cluster=True, trem=True)),
}
MINOR = {9: 8, 2: 1, 4: 3}  # F장조 → F단조(가·라·마 반음 내림): F→Fm, Am7→Abmaj7, C7→Cm7, Dm7→Dbmaj7 …


def night_arr(stage, base="v4"):
	a = dict(ARR[base])
	n = NIGHT_FX[stage]
	a.update(title=f"밤{stage}단계", bpm=n["bpm"], swing=0, comp=(n["comp"][0], n["comp"][1], False),
	         drums=(8, "none"), pad=("slowstr", n["pad"]), fx=n["fx"], bass=("finger", "night"),
	         lead={k: [("piano", 0)] for k in ("A", "B", "A3")})
	return a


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
		self.fx = arr.get("fx", {})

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
		if self.fx.get("minor") and inst != "drums":
			pitch = pitch - (pitch % 12) + MINOR.get(pitch % 12, pitch % 12)
		v = int(np.clip(vel + rng.normal(0, 6), 1, 127))
		a = self.tick(beat) + int(delay_ms / 1000 * self.bpm / 60 * PPQ)
		b = max(a + 10, int((beat + dur) * PPQ) - 12)
		self.tracks["drums" if inst == "drums" else inst] += [(a, bytes([0x90 | c, pitch, v])), (b, bytes([0x80 | c, pitch, 0]))]

	def bend(self, inst, beat, cents, delay_ms=0.0):
		"""음높이 밀기(기본 범위 ±2반음)"""
		c = self.ch(inst)
		v = int(np.clip(8192 + cents / 200 * 8192, 0, 16383))
		t = max(self.tick(beat, jitter=False) + int(delay_ms / 1000 * self.bpm / 60 * PPQ) - 2, 0)
		self.tracks[inst].append((t, bytes([0xE0 | c, v & 0x7F, v >> 7])))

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
			if comp_style in ("arp", "sparse"):  # 밤: 기타 뜯기(아르페지오) / 한 번 쓸고 울리게
				vo = sorted(set([bass_pitch(r) + 12] + voicing(r, iv, 57) + [voicing(r, iv, 67)[0]]))
				if comp_style == "arp":
					for k in range(int(span * 2)):
						seq = vo + vo[-2:0:-1]  # 오르내림
						song.note(comp_inst, b0 + k * .5, 1.5, seq[k % len(seq)], 50)
				else:
					for k, n in enumerate(vo):
						song.note(comp_inst, b0, span, n, 46, delay_ms=40 * k)
			elif comp_style == "strum":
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
			elif bass_style == "night":  # 밤: 뿌리 하나만 길게
				song.note(bass_inst, b0, span, low, 70)
				if song.fx.get("trem"):  # 낮은 떨림 현: 뿌리 + 반음 위(불협)
					song.note("trem", b0, span, low + 12, 44)
					song.note("trem", b0, span, low + 13, 34)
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
			if pad and (pad[1] == "all" or (sec in ("B", "A3") and sec in pad[1])):
				vo = voicing(r, jv, 67)
				if song.fx.get("cluster"):
					vo = vo + [vo[0] + 1]  # 반음 부딪침
				for n in vo:
					song.note(pad[0], b0, span, n, 46 if sec == "B" else (38 if pad[1] != "all" else 34))
		drums(song, arr["drums"][1], bar0, sec, i)
		if i == 0 and song.fx.get("comp_bend"):  # 반주 전체를 반음의 몇 분의 일만큼 어긋나게
			song.bend(comp_inst, bar0, song.fx["comp_bend"])
		for (b, d, n) in mel[i]:
			for inst, octv in arr["lead"][sec if sec != "A2" else "A"]:
				v = 92 if octv == 0 else 56
				lead_note(song, inst, bar0 + b, d, n + octv, v)


def lead_note(song, inst, beat, dur, pitch, vel):
	"""밤 효과: 틀린 음·빠짐·걸림·늦음·음높이 흔들림·옥타브 튐·어긋난 겹침(낮엔 그대로)"""
	fx = song.fx
	if not fx:
		song.note(inst, beat, dur, pitch, vel)
		return
	if rng.random() < fx.get("drop", 0):
		return
	if rng.random() < fx.get("wrong", 0):
		pitch += rng.choice([-1, 1])
	if rng.random() < fx.get("octjump", 0):
		pitch += rng.choice([-12, 12])
	late = abs(rng.normal(0, fx.get("rubato", 0)))
	cents = fx.get("detune", 0) + (rng.uniform(-1, 1) * fx.get("bendrand", 0))
	if cents:
		song.bend(inst, beat, cents, late)
	if rng.random() < fx.get("stuck", 0) and dur >= 1:
		for k in range(3):  # 같은 음이 걸려 되풀이
			song.note(inst, beat + k * .5, .45, pitch, vel - 10 * k, delay_ms=late)
	else:
		song.note(inst, beat, dur, pitch, vel, delay_ms=late)
	if fx.get("double"):
		d_inst, d_c, d_oct, d_v = fx["double"]
		song.bend(d_inst, beat, d_c, late + 30)
		song.note(d_inst, beat, dur, pitch + d_oct, int(vel * d_v), delay_ms=late + 30)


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


def render(fs_exe, sf2, out_dir, arr, stem, preview=None):
	"""3바퀴 연주 → 가운데 바퀴 = 끊김 없는 반복. 반환 (반복, sr)"""
	song = Song(arr)
	n_bars = len(FORM)
	for k in range(3):
		compose(song, k * n_bars)
	mid = os.path.join(out_dir, f"{stem}.mid")
	song.write(mid)
	raw = os.path.join(out_dir, f"{stem}_raw.wav")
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
	loop = norm(loop)
	sf.write(os.path.join(out_dir, f"{stem}_loop.wav"), loop, sr, subtype="PCM_16")
	if preview:
		half = loop[: L // 2].copy()
		n = int(sr * 4)
		half[-n:] *= np.linspace(1, 0, n)[:, None] ** 2
		sf.write(os.path.join(out_dir, preview), np.concatenate([loop, half]), sr, subtype="PCM_16")
	seam = np.abs(np.diff(np.concatenate([loop[-50:], loop[:50]]).mean(1)))[45:55].max()
	print(f"{stem} {arr['title']}: 한 바퀴 {L / sr:.1f}초 · 이음매 튐 {seam:.3f}")
	return loop, sr


def norm(y, db=-20.0):
	y = y / (np.sqrt((y ** 2).mean()) + 1e-9) * 10 ** (db / 20)
	p = np.abs(y).max()
	return np.tanh(y / 0.95) * 0.95 if p > 0.95 else y


# 밤 오디오 처리(make_music_variants 부품): 흔들림(센트)·갑자기 늘어짐(초마다, 깊이)·뒤집힘·되풀이·끊김(초마다)·바닥 울림·거칠게
NIGHT_DSP = {
	1: dict(wow=0, drag=None, rev=None, stut=None, drop=None, drone=0, crush=False, hi=6000, verb=(1.6, .2)),
	2: dict(wow=6, drag=None, rev=None, stut=None, drop=None, drone=0, crush=False, hi=5000, verb=(2.2, .28)),
	3: dict(wow=14, drag=(22, .75), rev=None, stut=None, drop=None, drone=.1, crush=False, hi=4200, verb=(3.0, .35)),
	4: dict(wow=24, drag=(13, .6), rev=(17,), stut=None, drop=(23,), drone=.22, crush=False, hi=3500, verb=(3.8, .42)),
	5: dict(wow=40, drag=(8, .45), rev=(10,), stut=(12,), drop=(15,), drone=.4, crush=True, hi=3000, verb=(5.0, .5)),
}


def night_dsp(mv, x, stage, secs, seed):
	p = NIGHT_DSP[stage]
	r = np.random.default_rng(seed)
	n = int(secs * mv.SR)
	x = np.tile(x, (int(np.ceil(n * 1.6 / len(x))) + 1, 1))  # 늘어짐 때문에 넉넉히
	t = np.arange(n) / mv.SR
	rate = mv.cents(p["wow"] * (.65 * mv.smooth_noise(r, n, .15) + .35 * np.sin(2 * np.pi * .37 * t)))
	if p["drag"]:
		rate = mv.add_drags(rate, r, mv.event_times(r, secs, p["drag"][0], .35), p["drag"][1])
	y = mv.varispeed(x, rate)[:n]
	if p["drone"]:
		y = y + mv.song_drone(x[: len(x) // 2], n, .25, p["drone"])
	if p["rev"]:
		y = mv.reverse_bits(y, r, mv.event_times(r, secs, p["rev"][0], .4, 10))
	if p["stut"]:
		y = mv.stutters(y, r, mv.event_times(r, secs, p["stut"][0], .4, 14))
	if p["crush"]:
		y = .65 * y + .35 * mv.crush(y, 9, 4)
	y = mv.bp(y, 80, p["hi"])
	y = mv.reverb(r, y, *p["verb"], hi=p["hi"])
	if p["drop"]:
		y = mv.dropouts(y, r, mv.event_times(r, secs, p["drop"][0], .4, 18))
	return mv.fade(norm(y, -21), .05, 4)


def render_set(fs_exe, sf2, out_dir, base="v4"):
	"""고른 낮 편곡 하나로 낮 · 밤 1~5 · 리미널 한 벌"""
	sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
	import make_music_variants as mv
	day, sr = render(fs_exe, sf2, out_dir, ARR[base], f"day_{base}", f"1_낮_{ARR[base]['title']}.wav")
	for st in range(1, 6):
		loop, _ = render(fs_exe, sf2, out_dir, night_arr(st, base), f"night{st}_{base}")
		secs = min(len(loop) / sr, 95)
		y = night_dsp(mv, loop, st, secs, 200 + st)
		sf.write(os.path.join(out_dir, f"2_밤{st}단계.wav"), y, sr, subtype="PCM_16")
	y, drags, bursts = mv.liminal(np.tile(day, (2, 1)), 90, 7)
	sf.write(os.path.join(out_dir, "3_리미널_로파이.wav"), y, sr, subtype="PCM_16")
	print("리미널 늘어짐(초):", [round(v, 1) for v in drags], "지직(초):", [round(v, 1) for v in bursts])


def stuck_loops(y, r, times, sr):
	"""테이프·CD가 걸린 듯 짧은 조각(0.3~1초)이 3~5번 되풀이"""
	y = y.copy()
	for t in times:
		a, s = int(t * sr), int(sr * r.uniform(.3, 1.0))
		k = r.integers(3, 6)
		if a + s * (k + 1) >= len(y):
			continue
		seg = y[a:a + s].copy()
		e = min(256, s // 4)
		seg[:e] *= np.linspace(0, 1, e)[:, None]
		seg[-e:] *= np.linspace(1, 0, e)[:, None]
		for j in range(1, k + 1):
			y[a + s * j:a + s * (j + 1)] = seg
	return y


def render_liminal(fs_exe, sf2, out_dir, base="v4"):
	"""리미널 2차(사용자 12-01 "좀 더 기괴하게 이질적이게") — 하나씩 들어 보는 시안 3개
	A 벽 너머: 82% 속도(음 3반음쯤 낮게)·좁은 대역·긴 울림 — 빈 상가에서 다른 방 노래가 새어 들어오는 느낌
	B 어긋난 조: 멜로디에 증4도(가장 어색한 음정) 겹침 + 반주만 반음의 1/4쯤 어긋남 → 로파이 + 늘어짐·지직
	C 걸린 테이프: 로파이 + 조각이 걸려 되풀이·몇 초씩 반 속도로 처짐·뒤집힘·지직"""
	sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
	import make_music_variants as mv
	day, sr = render(fs_exe, sf2, out_dir, ARR[base], f"day_{base}")
	secs = 98  # D의 마지막 지직이 끝 페이드에 묻히지 않게(90 → 98)
	n = int(secs * sr)
	# A
	r = np.random.default_rng(11)
	t = np.arange(n) / sr
	rate = .82 * mv.cents(12 * mv.smooth_noise(r, n, .2) + 3 * np.sin(2 * np.pi * 5.5 * t))
	rate = mv.add_drags(rate, r, mv.event_times(r, secs, 14, .4, 9), .55, down=1.0, hold=.5, up=.8)
	y = mv.varispeed(np.tile(day, (3, 1)), rate)[:n]
	y = np.repeat(y.mean(1, keepdims=True), 2, 1)
	y = mv.bp(y, 120, 1700, order=3)
	y = mv.reverb(r, y, 6.0, .65, hi=2500)
	y = mv.level(y, -22) + mv.hiss_crackle(r, n, hiss_db=-50, crackle_per_s=3)
	sf.write(os.path.join(out_dir, "리미널A_벽너머.wav"), mv.fade(norm(y, -21), .05, 4), sr, subtype="PCM_16")
	# B
	arr = dict(ARR[base], title="리미널B", fx=dict(double=("piano2", 0, 6, .45), comp_bend=45))
	odd, _ = render(fs_exe, sf2, out_dir, arr, f"liminalB_{base}")
	y, _, _ = mv.liminal(np.tile(odd, (2, 1)), secs, 8)
	sf.write(os.path.join(out_dir, "리미널B_어긋난조.wav"), y, sr, subtype="PCM_16")
	# C
	r = np.random.default_rng(13)
	wow = 9 * np.sin(2 * np.pi * .55 * t) + 3 * np.sin(2 * np.pi * 6.5 * t) + 5 * mv.smooth_noise(r, n, .3)
	rate = .95 * mv.cents(wow)
	rate = mv.add_drags(rate, r, mv.event_times(r, secs, 10, .4, 6), .5, down=.8, hold=.3, up=.5)
	slow_t = mv.event_times(r, secs, 24, .3, 15)
	rate = mv.add_drags(rate, r, slow_t, .5, down=.25, hold=2.5, up=.3)  # 몇 초씩 반 속도
	y = mv.varispeed(np.tile(day, (3, 1)), rate)[:n]
	m = y.mean(1, keepdims=True)
	y = m + .35 * (y - m)
	y = mv.bp(y, 220, 3300, order=3)
	y = np.tanh(y * 2.2) / 2.2
	y = .5 * y + .5 * mv.crush(y, 12, 2)
	y = stuck_loops(y, r, mv.event_times(r, secs, 8, .5, 5), sr)
	y = mv.reverse_bits(y, r, mv.event_times(r, secs, 19, .4, 12), length=1.2)
	y = mv.level(y, -22) + mv.hiss_crackle(r, n)
	y = mv.static_bursts(y, r, mv.event_times(r, secs, 11, .5, 9))
	sf.write(os.path.join(out_dir, "리미널C_걸린테이프.wav"), mv.fade(norm(y, -21), .05, 4), sr, subtype="PCM_16")
	# D = A·B·C 섞음(사용자 12-01 "3개 다 섞어서"): B의 어긋난 악보를 A처럼 느리고 멀게(85%·긴 울림) + C처럼 걸림·처짐·뒤집힘·지직
	# 2판(사용자 "바탕 잡음 조금만 줄이고, 늘어짐·어긋남·걸림이 너무 자주"): 쉭 -47→-54 dB·튐 4→2/초 · 사건 간격 약 1.7배 · 흔들림 줄임
	# 3판(사용자 "늘어짐·걸림·지직이 너무 한번에 나와"): 사건을 한 줄 시간표로 — 약 7초마다 하나씩, 종류를 돌아가며(겹치지 않음)
	# 4판(사용자 "억지로 6~7초에 맞춘 듯함, 적당히"): 간격을 4~20초로 들쭉날쭉(평균 약 11초), 종류도 무작위(같은 게 연달아 안 나옴)
	# 5판(사용자 "들어간 티가 잘 안 나는 위치, 막 배치하지 말고"): 무작위 시각 대신 **악보에서 귀에 띄는 자리**에 둠
	#   걸림 = 짧은 멜로디 음 하나가 그대로 되풀이 · 늘어짐/반 속도 = 길게 끄는 멜로디 음 위 · 뒤집힘 = B 시작 바로 앞에서 빨려 들어감
	#   지직 = 긴 음 한가운데. 원곡 위치(마디·박)를 속도 곡선으로 실제 시각으로 바꿔서 놓음
	beat = (60_000_000 // ARR[base]["bpm"]) / 1e6
	EVENTS = [  # (마디 0~31, 박, 종류, 설명)
		(4, 0.0, "stuck", "4마디 첫 음 F가 걸려 되풀이"),
		(7, 0.3, "drag", "첫 악구 끝 길게 끄는 E가 늘어짐"),
		(13, 1.3, "static", "A' 높은 G 위에 지직"),
		(16, 0.0, "reverse", "B 들어가기 직전 소리가 거꾸로 빨려 들어감"),
		(20, 0.25, "half", "B에서 가장 긴 F(3박)가 반 속도로 처짐"),
		(25, 0.0, "stuck", "돌아온 멜로디 첫 음 D가 걸려 되풀이"),
	]
	# 6판(사용자 "효과 3/2로 줄여봐" = 빈도): 세기는 5판 그대로(FX=1), 사건 9개 → 6개(B 지직·B 끝 늘어짐·마지막 지직 뺌)
	FX = 1.0  # 세기 배율(6판 첫 시도에서 2/3로 줄였다가 사용자 "세기 말고 빈도" → 1로 되돌림)
	r = np.random.default_rng(17)
	rate = .85 * mv.cents(FX * (6 * mv.smooth_noise(r, n, .2) + 4 * np.sin(2 * np.pi * .5 * t) + 2 * np.sin(2 * np.pi * 6 * t)))

	def out_t(src_s):
		"""원곡 시각(초) → 지금 속도 곡선에서 실제로 들리는 시각(초)"""
		return np.searchsorted(np.cumsum(rate), src_s * sr) / sr

	for bar, b, kind, _ in EVENTS:  # 늘어짐·반 속도를 앞에서부터 차례로(뒤 사건 시각이 밀림)
		if kind == "drag":
			rate = mv.add_drags(rate, r, [out_t((bar * 4 + b) * beat)], 1 - .5 * FX, down=.9, hold=.5 * FX, up=.6)
		elif kind == "half":
			rate = mv.add_drags(rate, r, [out_t((bar * 4 + b) * beat)], 1 - .5 * FX, down=.25, hold=2.5 * FX, up=.3)
	plan = [(out_t((bar * 4 + b) * beat), kind, desc, bar, b) for bar, b, kind, desc in EVENTS]
	y = mv.varispeed(np.tile(odd, (3, 1)), rate)[:n]
	m = y.mean(1, keepdims=True)
	y = m + .3 * (y - m)
	y = mv.bp(y, 150, 2200, order=3)
	y = np.tanh(y * 2.0) / 2.0
	y = .6 * y + .4 * mv.crush(y, 12, 2)
	for tt, kind, _, bar, b in plan:
		if kind == "reverse":  # 이 시각에서 끝나도록 1.4초 거꾸로 부풀림
			a, L = int(tt * sr), int(1.4 * FX * sr)
			seg = y[a - L:a][::-1] * np.linspace(0, 1, L)[:, None] ** 2
			y[a - L:a] = y[a - L:a] * (1 - .6 * FX * np.linspace(0, 1, L)[:, None]) + seg * .8 * FX
	y = mv.reverb(r, y, 5.0, .5, hi=2800)  # 울림을 먼저 — 걸림이 울림에 묻히지 않고 소리 전체가 튀게
	for idx in range(len(plan) - 1, -1, -1):  # 걸림: 음 하나(반 박)를 3번 더 끼워 넣음 — 뒤 음은 지우지 않고 밀림
		tt, kind, desc, bar, b = plan[idx]
		if kind != "stuck":
			continue
		a = int(tt * sr)
		s_len = int((out_t((bar * 4 + b + .5) * beat) - tt) * sr)
		seg = y[a:a + s_len].copy()
		e = min(256, s_len // 4)
		seg[:e] *= np.linspace(0, 1, e)[:, None]
		seg[-e:] *= np.linspace(1, 0, e)[:, None]
		reps = round(3 * FX)
		y = np.concatenate([y[:a + s_len], np.tile(seg, (reps, 1)), y[a + s_len:]])[:n]
		plan = [(p0 + reps * s_len / sr if p0 > tt else p0, *rest) for p0, *rest in plan]
	y = mv.level(y, -22) + mv.hiss_crackle(r, n, hiss_db=-54, crackle_per_s=2, crackle_db=-34)
	y = mv.static_bursts(y, r, [tt for tt, kind, *_ in plan if kind == "static"], dur=(.45 * FX, .7 * FX), amount=FX)
	for tt, kind, desc, *_ in plan:
		print(f"  {tt:5.1f}초 {kind:7s} {desc}")
	sf.write(os.path.join(out_dir, "리미널D_셋섞음.wav"), mv.fade(norm(y, -21), .05, 4), sr, subtype="PCM_16")
	print("리미널 A·B·C·D 만듦", out_dir)
	return odd, sr, beat, EVENTS


def liminal_game_loop(mv, odd, sr, beat, EVENTS):
	"""게임용 끊김 없는 리미널 반복 [확정 D6 그대로] — 같은 처리를 원곡 3바퀴에 하고(사건도 바퀴마다) 가운데 바퀴만 자름.
	걸림이 끼어든 만큼 자르는 자리도 같이 밀림. 대역이 2.2 kHz까지라 한 줄 32 kHz로 저장(용량)"""
	Ls = 32 * 4 * beat  # 원곡 한 바퀴(초)
	n = int(3 * Ls / .85 * 1.25 * sr)
	t = np.arange(n) / sr
	r = np.random.default_rng(17)
	rate = .85 * mv.cents(6 * mv.smooth_noise(r, n, .2) + 4 * np.sin(2 * np.pi * .5 * t) + 2 * np.sin(2 * np.pi * 6 * t))

	def out_t(src_s):
		return np.searchsorted(np.cumsum(rate), src_s * sr) / sr

	ev = [(bar + 32 * k, b, kind) for k in range(3) for bar, b, kind, _ in EVENTS]
	for bar, b, kind in ev:
		if kind == "drag":
			rate = mv.add_drags(rate, r, [out_t((bar * 4 + b) * beat)], .5, down=.9, hold=.5, up=.6)
		elif kind == "half":
			rate = mv.add_drags(rate, r, [out_t((bar * 4 + b) * beat)], .5, down=.25, hold=2.5, up=.3)
	plan = [(out_t((bar * 4 + b) * beat), kind, bar, b) for bar, b, kind in ev]
	plan += [(out_t(32 * 4 * beat), "cut", 32, 0), (out_t(64 * 4 * beat), "cut", 64, 0)]
	y = mv.varispeed(np.tile(odd, (4, 1)), rate)[:n]
	m = y.mean(1, keepdims=True)
	y = m + .3 * (y - m)
	y = mv.bp(y, 150, 2200, order=3)
	y = np.tanh(y * 2.0) / 2.0
	y = .6 * y + .4 * mv.crush(y, 12, 2)
	for tt, kind, bar, b in plan:
		if kind == "reverse":
			a, L = int(tt * sr), int(1.4 * sr)
			seg = y[a - L:a][::-1] * np.linspace(0, 1, L)[:, None] ** 2
			y[a - L:a] = y[a - L:a] * (1 - .6 * np.linspace(0, 1, L)[:, None]) + seg * .8
	y = mv.reverb(r, y, 5.0, .5, hi=2800)
	for idx in range(len(plan) - 1, -1, -1):
		tt, kind, bar, b = plan[idx]
		if kind != "stuck":
			continue
		a = int(tt * sr)
		s_len = int((out_t((bar * 4 + b + .5) * beat) - tt) * sr)
		seg = y[a:a + s_len].copy()
		e = min(256, s_len // 4)
		seg[:e] *= np.linspace(0, 1, e)[:, None]
		seg[-e:] *= np.linspace(1, 0, e)[:, None]
		y = np.concatenate([y[:a + s_len], np.tile(seg, (3, 1)), y[a + s_len:]])
		plan = [(p0 + 3 * s_len / sr if p0 > tt else p0, *rest) for p0, *rest in plan]
	y = y[:n]
	y = mv.level(y, -22) + mv.hiss_crackle(r, n, hiss_db=-54, crackle_per_s=2, crackle_db=-34)
	y = mv.static_bursts(y, r, [tt for tt, kind, *_ in plan if kind == "static"], dur=(.45, .7))
	from scipy.signal import resample_poly
	y = resample_poly(y.mean(1), 320, 441)  # 자르기 전에 전체를 32 kHz 한 줄로(자른 뒤 바꾸면 양 끝이 튐)
	sr2 = 32000
	cuts = sorted(tt for tt, kind, *_ in plan if kind == "cut")
	a, b2 = int(cuts[0] * sr2), int(cuts[1] * sr2)
	loop = y[a:b2].copy()
	X = int(sr2 * .08)
	tt_ = np.linspace(0, np.pi / 2, X)
	loop[-X:] = loop[-X:] * np.cos(tt_) + y[a - X:a] * np.sin(tt_)
	return norm(loop[:, None], -21)[:, 0], sr2


def make_game(fs_exe, sf2, work_dir, audio_dir="assets/audio"):
	"""게임에 넣을 음악 두 개 [확정, 사용자 12-01]: 낮 = 시험 4 어쿠스틱(끊김 없는 80초) · 리미널 = D6 끊김 없는 반복. 밤 = 음악 없음"""
	sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
	import make_music_variants as mv
	day, sr = render(fs_exe, sf2, work_dir, ARR["v4"], "day_v4")
	sf.write(os.path.join(audio_dir, "music_day.wav"), day, sr, subtype="PCM_16")
	odd, sr, beat, events = render_liminal(fs_exe, sf2, work_dir, "v4")
	lim, sr2 = liminal_game_loop(mv, odd, sr, beat, events)
	sf.write(os.path.join(audio_dir, "music_liminal.wav"), lim, sr2, subtype="PCM_16")
	print(f"게임 음악: 낮 {len(day) / sr:.1f}초 · 리미널 {len(lim) / sr2:.1f}초 → {audio_dir}")


def main(fs_exe, sf2, out_dir, *keys):
	os.makedirs(out_dir, exist_ok=True)
	if keys and keys[0] == "game":
		make_game(fs_exe, sf2, out_dir)
		return
	if keys and keys[0] == "liminal":
		render_liminal(fs_exe, sf2, out_dir, *(keys[1:] or ["v4"]))
		return
	if keys and keys[0] == "set":
		render_set(fs_exe, sf2, out_dir, *(keys[1:] or ["v4"]))
		return
	for key in keys or ARR:
		render(fs_exe, sf2, out_dir, ARR[key], f"day_{key}", f"낮직접만든곡_{ARR[key]['title']}.wav")


if __name__ == "__main__":
	main(*sys.argv[1:])
