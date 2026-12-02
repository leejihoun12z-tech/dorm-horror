"""칸 키트 v1 — 복도 한 칸 · 1인실 · 2인실을 폭만 주면 찍어 내는 함수 (배경 2단계, bg-roadmap · building-layout §19-1·§24) [작업값]
build_kit_test.py가 부름. 고퀄 한 칸(build_hq_slice.py)의 함수(place·mq·box·sliding_door·put…)를 그대로 받아 씀(g = 그 모듈의 전역).

치수(building-layout §11·tools/dev/building_plan.py와 같게): 복도 폭 240 · 천장 300 · 1인실 폭 300 · 2인실 폭 420 · 방 깊이 550.
스캔 벽 모듈은 200 cm라 한 칸 = 모듈 2개를 칸 폭에 맞게 가로로 늘림/줄임(1인실 ×0.75 · 2인실 ×1.05), 방 옆벽 = 모듈 3개 ×(550/600).
좌표: 칸 왼쪽 끝 x0에서 +X로 폭 W. 복도 가운데 y = 0, 방 쪽 = +Y(복도 벽 면 y = CW/2). 방 안 가구 좌표는 앞벽 안쪽 면(y = CW/2 + 18)이 0.
가구 = data/props.csv(칸 종류별 한 줄). x·y는 식(W = 방 폭, D = 방 깊이) · snap = 놓은 뒤 실제 경계를 그 값에 맞춤(벽에 붙이기) · on = 그 물건 위에.
"""
import csv
import os

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
D = 550.0                                  # 방 깊이
WIDTH = {"single": 300.0, "double": 420.0, "wash": 420.0, "toilet": 420.0, "shower": 420.0, "lounge": 420.0, "stairs": 420.0,
	"entry": 300.0, "office": 720.0, "shop": 1210.0, "laundry": 600.0, "kitchen": 1020.0}  # 1층(12-02): 현관 홀 · 사감실 2칸 · 매점 · 세탁실 · 휴게·취사실
DEPTH = {k: D for k in WIDTH}  # 층 휴게 4.2×5.5 — 실제 층 휴게실(TV·소파·탁자·냉장고·전자레인지·정수기, 사용자 12-01 "자료 찾아보고")
SMALL_WASH = {}  # 라벨 → (폭, 깊이): 작은 1인 화장실(build_dorm — 1층 남자 화장실, 사용자 12-03)
WET = ("wash", "toilet", "shower")  # 물 쓰는 칸: wash = 고퀄 한 칸식 섞음 · toilet = 화장실·세면(칸 4·세면대 4) · shower = 샤워실(부스 4)  # 층 휴게 = 복도로 열린 얕은 칸(building-layout §19-3)
FRONT_T = 18.0                             # 복도–방 벽 두께(앞벽 안쪽 면까지)
DOOR_IN = 28.0                             # 미닫이 문을 칸 왼쪽 끝(옆 벽)에서 띄우는 거리 — 처음(0)엔 왼쪽 문틀이 옆 벽(타일) 속에 묻혀 방 안에서 문짝이 벽을 뚫고 들어간 듯 보였음(사용자 12-01)


def door_span(x0, W, dw=None, label=None):
	"""문 자리(문틀 바깥 a..b): 폭 = 칸 절반(dw로 바꿀 수 있음) · 왼쪽 DOOR_IN만큼 벽 기둥 — DOOR_AT[label]이 있으면 그만큼 띄움(매점 = 가운데)"""
	off = DOOR_AT.get(label, DOOR_IN) if label else DOOR_IN
	return x0 + off, x0 + off + (dw or W / 2)


WOVR = {}  # 칸 라벨 → 폭(층 짓기에서 모서리 칸처럼 표준 폭이 아닌 칸) — 없으면 WIDTH[종류]
DOORW = {}  # 칸 라벨 → 문 폭(없으면 칸 절반) — 넓은 칸(휴게 7.9 m·비상계단)은 문을 좁게
DOOR_AT = {}  # 칸 라벨 → 문 시작을 칸 왼쪽 끝에서 띄우는 거리(없으면 DOOR_IN) — 매점 문이 구석이라 가운데로(사용자 12-02)
OPEN = set()  # 앞이 트인 칸(front_wall "open") — 방 쪽 앞벽 안쪽 면을 안 붙임
FRONT_IN = {}  # 칸 라벨 → False면 방 쪽 앞벽 안쪽 면을 안 붙임(현관 홀 = 복도로 트임)
BACK = {}  # 칸 라벨 → 뒤(바깥)벽 = "door"(현관 바깥문 자리 — 벽 모듈만 양옆에, 문은 kit_f1이 지음)
NO_SIDE = set()  # (라벨, "West"|"East") — 그 옆벽 모듈을 안 놓음(사감실 창구 벽처럼 칸 함수가 직접 지음)


def _w(label, kind):
	return WOVR.get(label, WIDTH.get(kind, 300.0))
FUR = "/Game/JapaneseFurniture_Modern/Assets"
# 시험 맵(build_kit_test·finish_kit_test가 같이 씀): 칸 왼쪽 끝 x 5000부터(고퀄 한 칸 빛 배율 상자와 안 겹치게)
TEST_X0 = 5000.0
TEST_LAYOUT = (("K1", "single"), ("K2", "double"), ("K3", "stairs"), ("K4", "toilet"), ("K5", "shower"), ("K6", "lounge"))


def test_cells():
	out, x = [], TEST_X0
	for label, kind in TEST_LAYOUT:
		W = WIDTH.get(kind, 300.0)
		out.append((label, x, W, kind))
		x += W
	return out


def log(msg):
	unreal.log(f"[DormKit] {msg}")


def _ev(expr, W, Dd=D):
	return float(eval(str(expr), {"__builtins__": {}}, {"W": W, "D": Dd})) if str(expr).strip() else 0.0


def _bounds(acts):
	lo, hi = [1e9] * 3, [-1e9] * 3
	for a in acts:
		o, e = a.get_actor_bounds(False)
		for i, (c, h) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
			lo[i] = min(lo[i], c - h)
			hi[i] = max(hi[i], c + h)
	return lo, hi


def _fluo(g, x, label, folder):
	CH = g["CH"]
	fl = g["ext"]("fluorescent_ceiling_lamp")
	fl = [m for m in fl if "vgyidebaw" in m.get_path_name()] or fl[:1]
	fx = g["place"](fl, x, 0, CH + 5, 0, f"{label}_Fluo", folder=folder)
	for a in fx:
		a.static_mesh_component.set_cast_shadow(False)
	import hq_lighting
	hq_lighting.fluo_tubes(fx, f"{label}_Fluo", folder)
	rl = eas.spawn_actor_from_class(unreal.RectLight, unreal.Vector(x, 0, CH - 18), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0))
	rl.set_actor_label(f"{label}_FluoLight")
	rl.set_folder_path(folder)
	c = rl.rect_light_component
	c.set_intensity(14.0)                      # 고퀄 한 칸 복도와 같게
	c.set_light_color(unreal.LinearColor(0.95, 0.97, 1.0, 1.0))
	c.set_editor_property("source_width", 115.0)
	c.set_editor_property("source_height", 18.0)
	c.set_editor_property("barn_door_angle", 80.0)
	c.set_attenuation_radius(900.0)


def corridor_cell(g, x0, W, door, label, open_front=False, skip_north=False, front=None, court_door=False):
	"""복도 한 칸: 남쪽(중정) 창 + 벽 · 북쪽(방) 문 + 벽(또는 벽 둘, open_front = 통째로 열림 — 층 휴게) · 천장 판 · 형광등 1
	court_door = 남쪽에 중정으로 나가는 유리 여닫이 문(두 짝, 바깥으로 열어 둠 — 사용자 12-03 "중정 나가는 문 추가")"""
	CW, CH, MOD = g["CW"], g["CH"], g["MOD"]
	place, mq, box = g["place"], g["mq"], g["box"]
	s = W / (2 * MOD)
	folder = f"Kit/{label}"
	if court_door:
		court_door_wall(g, x0, W, label, folder)
	else:
		for i, k in enumerate(("window_wood_modular", "wall_wooden_modular_01")):
			place(mq(k), x0 + s * MOD * i, -CW / 2, 0, 0, f"W_{label}_S{i}", scale=(s, 1, 1), folder=folder)
	front_wall(g, x0, W, label, front or ("open" if open_front else "none" if skip_north else "door" if door else "wall"))
	for i in range(2):
		place(mq("ceiling_wooden_old_01")[:1], x0 + s * MOD * i, -200, CH + 8, 0, f"Ceil_{label}_{i}", scale=(s, 1, 1), folder=folder)
	_fluo(g, x0 + W / 2, label, folder)


def court_door_wall(g, x0, W, label, folder):
	"""복도 남쪽(중정 쪽) 벽 + 가운데 유리 여닫이 문 160 × 225: 양옆 벽 모듈 · 위 들보 · 검은 철 문틀 · 유리 두 짝(바깥으로 90° 열어 둠) · 바깥 디딤판(중정 땅 −12 → −6)"""
	import hq_spaces
	CW, CH, MOD = g["CW"], g["CH"], g["MOD"]
	place, mq, box = g["place"], g["mq"], g["box"]
	da, db = x0 + W / 2 - 80, x0 + W / 2 + 80
	yi = -CW / 2  # 복도 쪽 벽 면
	place(mq("wall_wooden_modular_01"), x0, yi, 0, 0, f"W_{label}_S0", scale=((da - x0) / MOD, 1, 1), folder=folder)
	place(mq("wall_wooden_modular_01"), db, yi, 0, 0, f"W_{label}_S1", scale=((x0 + W - db) / MOD, 1, 1), folder=folder)
	box(f"CourtDoor_{label}_Lintel", da, db, yi - 16, yi + 0.5, 225, CH + 20, g["plaster"], folder)
	metal = g["make_color_mat"]("M_HQ_DoorMetal", (0.18, 0.19, 0.20), 0.35)
	glass = hq_spaces._special_mat("M_HQ_Glass", (0.75, 0.85, 0.90), 0.05, opacity=0.18)
	for nm, a, b, z0, z1 in (("L", da, da + 6, 0, 225), ("R", db - 6, db, 0, 225), ("T", da, db, 219, 225)):
		box(f"CourtDoor_{label}_Frame{nm}", a, b, yi - 12, yi - 2, z0, z1, metal, folder)
	box(f"CourtDoor_{label}_Sill", da, db, yi - 16, yi + 0.5, -1, 0.6, metal, folder)
	lw = (db - da - 12) / 2  # 짝 폭
	for k, hx in enumerate((da + 6, db - 6)):  # 경첩 = 문틀 안쪽, 짝은 바깥(−y)으로 90° 열림 → 벽에 붙어 섬
		sx = 1 if k == 0 else -1
		a0, a1 = (hx, hx + 4) if k == 0 else (hx - 4, hx)
		y1, y0 = yi - 12, yi - 12 - lw
		for nm, b0, b1, z0, z1 in (("Stile0", y0, y0 + 5, 2, 218), ("Stile1", y1 - 5, y1, 2, 218), ("Top", y0 + 5, y1 - 5, 212, 218), ("Bot", y0 + 5, y1 - 5, 2, 14)):
			box(f"CourtDoor_{label}_Leaf{k}_{nm}", a0, a1, b0, b1, z0, z1, metal, folder)
		box(f"CourtDoor_{label}_Leaf{k}_Glass", a0 + 1, a1 - 1, y0 + 5, y1 - 5, 14, 212, glass, folder)
		box(f"CourtDoor_{label}_Leaf{k}_Handle", a0 + (4 if sx > 0 else -2), a0 + (6 if sx > 0 else 0), y0 + 8, y0 + 10, 90, 130, metal, folder)
	pad = g["make_color_mat"]("M_Court_Curb", (0.60, 0.58, 0.54), 0.9)
	box(f"CourtDoor_{label}_Step", da - 30, db + 30, yi - 16 - 90, yi - 16, -12, -6, pad, folder)


def front_wall(g, x0, W, label, mode="door", dw=None):
	"""방 쪽 앞벽(복도 y = CW/2 선): mode = door(미닫이, 오른쪽 반 열림) · closed(잠긴 방 — 문 닫힘) · wall(문 없는 벽) · open(층 휴게 — 들보 + 양옆 기둥) · none(칸 함수가 직접 지음)"""
	CW, CH, MOD = g["CW"], g["CH"], g["MOD"]
	place, mq, box = g["place"], g["mq"], g["box"]
	folder = f"Kit/{label}"
	transom = g["make_color_mat"]("M_HQ_TransomGlass", (0.84, 0.88, 0.89), 0.2)
	dw = dw or DOORW.get(label)
	if mode == "open":
		OPEN.add(label)  # 층 휴게: 북쪽 벽 없이 위 들보 + 양옆 기둥(벽 두께만큼)
		box(f"Lounge_{label}_Lintel", x0, x0 + W, CW / 2 - 0.5, CW / 2 + 16, 232, CH + 20, g["plaster"], folder)
		for k, (a, b) in enumerate(((x0, x0 + 8), (x0 + W - 8, x0 + W))):
			box(f"Lounge_{label}_Post{k}", a, b, CW / 2 - 0.5, CW / 2 + 16, 0, 232, g["plaster"], folder)
	elif mode in ("door", "closed"):  # 문: 왼쪽 벽 기둥(DOOR_IN) + 미닫이 + 오른쪽 벽 모듈(남은 폭에 맞춰 늘림)
		a, b = door_span(x0, W, dw, label)
		lint0 = x0
		if a - x0 > 60:  # 문이 가운데(DOOR_AT): 왼쪽도 벽 모듈 + 창살(오른쪽과 같게) · 기둥 상자는 문틀 옆 2 cm만(door_trims가 이 이름으로 문 있는 칸을 찾음)
			place(mq("wall_wooden_modular_02"), a, CW / 2, 0, 180, f"W_{label}_N0", scale=((a - x0) / MOD, 1, 1), folder=folder)
			box(f"C_Transom_{label}_0", x0 + 2, a - 2, CW / 2 + 8.5, CW / 2 + 9.5, 102, 238, transom, folder)
			box(f"Door_{label}_Pier", a - 2, a, CW / 2 - 0.5, CW / 2 + 16, 0, 208, g["plaster"], folder)
			lint0 = a - 2
		else:
			box(f"Door_{label}_Pier", x0, a, CW / 2 - 0.5, CW / 2 + 16, 0, 208, g["plaster"], folder)
		acts = g["sliding_door"](f"Door_{label}", a, b, folder=folder)
		if mode == "closed":  # 앞 짝을 오른쪽 반으로 밀어 닫음(잠긴 방 — 빈 방·창고·비상계단)
			w = (b - a - 14) / 2 + 2
			for d in acts:
				if d.get_actor_label().endswith(("_Panel0", "_Glass0", "_Handle0")):
					d.set_actor_location(d.get_actor_location() + unreal.Vector(w - 2, 0, 0), False, False)
		box(f"Door_{label}_Lintel", lint0, b, CW / 2 - 0.5, CW / 2 + 16, 208, CH + 20, g["plaster"], folder)
		place(mq("wall_wooden_modular_02"), x0 + W, CW / 2, 0, 180, f"W_{label}_N1", scale=((x0 + W - b) / MOD, 1, 1), folder=folder)
		box(f"C_Transom_{label}_1", b + 2, x0 + W - 2, CW / 2 + 8.5, CW / 2 + 9.5, 102, 238, transom, folder)
	elif mode == "wall":
		s = W / (2 * MOD)
		for i in range(2):
			a, b = x0 + s * MOD * i, x0 + s * MOD * (i + 1)
			place(mq("wall_wooden_modular_02"), b, CW / 2, 0, 180, f"W_{label}_N{i}", scale=(s, 1, 1), folder=folder)
			box(f"C_Transom_{label}_{i}", a + 2, b - 2, CW / 2 + 8.5, CW / 2 + 9.5, 102, 238, transom, folder)


def room_cell(g, x0, kind, label, rows):
	"""방 한 칸: 앞벽 안쪽 면 · 옆벽 · 뒤 창 + 벽 · 천장 · 천장등 · 가구(props.csv). 층 휴게(lounge)는 앞이 열려 앞벽 안쪽 면 없음"""
	CW, CH, MOD = g["CW"], g["CH"], g["MOD"]
	place, mq = g["place"], g["mq"]
	W, Dd = _w(label, kind), DEPTH[kind]
	nside = 3 if Dd > 400 else 2
	s, sy = W / (2 * MOD), Dd / (nside * MOD)
	y0 = CW / 2
	folder = f"Kit/{label}"
	if label not in OPEN and FRONT_IN.get(label, True):  # 앞이 트인 휴게(칸 키트 시험 맵)만 빼고 — 2층 전체 휴게는 벽 + 문(사용자 12-02 "뻥 뚫려 있어서 이상해")
		db = door_span(x0, W, DOORW.get(label), label)[1]  # 문 오른쪽부터 칸 끝까지
		place(mq("wall_wooden_modular_02"), db, y0 + FRONT_T, 0, 0, f"R_{label}_Front_in", scale=((x0 + W - db) / MOD, 1, 1), folder=folder)
	for k in range(nside):
		if (label, "West") not in NO_SIDE:
			place(mq("wall_wooden_modular_01"), x0, y0 + sy * MOD * (k + 1), 0, -90, f"R_{label}_West_{k}", scale=(sy, 1, 1), folder=folder)
		if (label, "East") not in NO_SIDE:
			place(mq("wall_wooden_modular_01"), x0 + W, y0 + sy * MOD * k, 0, 90, f"R_{label}_East_{k}", scale=(sy, 1, 1), folder=folder)
	# 뒤(바깥)벽: 창 + 벽 한 쌍을 폭에 맞춰 여러 번(넓은 1층 칸은 창 하나가 6 m로 늘어났음) · 현관은 바깥문 자리만 비움
	npair = max(1, round(W / 420.0))
	pw = W / npair
	for i in range(npair):
		sfx = "" if npair == 1 else str(i)
		px = x0 + pw * i
		if BACK.get(label) == "door":  # 현관: 가운데 바깥문(kit_f1.entry_cell) 양옆만 벽
			a, b = x0 + W / 2 - 80, x0 + W / 2 + 80
			place(mq("wall_wooden_modular_01"), a, y0 + Dd, 0, 180, f"R_{label}_Back_L", scale=((a - x0) / MOD, 1, 1), folder=folder)
			place(mq("wall_wooden_modular_01"), x0 + W, y0 + Dd, 0, 180, f"R_{label}_Back_R", scale=((x0 + W - b) / MOD, 1, 1), folder=folder)
			break
		place(mq("window_wood_modular"), px + pw / 2, y0 + Dd, 0, 180, f"R_{label}_Back_win{sfx}", scale=(pw / 2 / MOD, 1, 1), folder=folder)
		place(mq("wall_wooden_modular_01"), px + pw, y0 + Dd, 0, 180, f"R_{label}_Back_wall{sfx}", scale=(pw / 2 / MOD, 1, 1), folder=folder)
	nx = max(2, round(W / 200.0))
	for i in range(nx):
		for j in range(2):
			place(mq("ceiling_wooden_old_01")[:1], x0 + W / nx * i, y0 + Dd / 2 * j, CH + 8, 0, f"R_{label}_Ceil_{i}{j}", scale=(W / nx / MOD, Dd / 800.0, 1), folder=folder)
	# 천장등(고퀄 한 칸 201호의 낮 실제 세기 ≈ 8 × 3 × 0.77)
	lamp = unreal.load_asset(f"{FUR}/Light/SM_CeilingLight_01")
	for i in range(npair):  # 넓은 칸은 창 쌍마다 등 하나
		sfx = "" if npair == 1 else str(i)
		cx, cy = x0 + pw * (i + 0.5), y0 + Dd / 2
		la = place(lamp, cx, cy, CH - 25, 0, f"{label}_Lamp{sfx}", folder=folder)
		top = _bounds(la)[1][2]
		for a in la:  # 천장에 붙임(처음엔 천장 31 cm 아래 허공에 떠 있었음 — 검사 FLOAT)
			a.static_mesh_component.set_cast_shadow(False)
			a.set_actor_location(a.get_actor_location() + unreal.Vector(0, 0, CH + 6 - top), False, False)  # 천장 판 아랫면 = CH + 6
		pl = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(cx, cy, CH - 45))
		pl.set_actor_label(f"{label}_LampLight{sfx}")
		pl.set_folder_path(folder)
		c = pl.point_light_component
		c.set_intensity(18.0 * max(1.0, pw / 320.0))  # 넓은 방(2인실 4.2 m)은 더 — 처음 같은 세기에 2인실 문 쪽 L* 40
		c.set_light_color(unreal.LinearColor(1.0, 0.90, 0.76, 1.0))
		c.set_editor_property("source_radius", 12.0)
		c.set_attenuation_radius(800.0)
	furnish(g, x0, kind, label, rows)


def wash_cell(g, x0, label, kind="wash"):
	"""세면·샤워·화장실 한 칸 — 고퀄 한 칸과 같은 함수(hq_spaces.washroom)를 칸 자리로 부름 + 앞벽 안쪽 타일·칠(고퀄 한 칸의 Wash_NorthIn 같은 것)"""
	import hq_spaces
	CW, CH = g["CW"], g["CH"]
	W, Dd = _w(label, kind), DEPTH[kind]
	F = f"Kit/{label}"
	small = SMALL_WASH.get(label)
	if small:  # 1인 화장실: 칸 안 앞쪽 서편만 방으로 쓰고 나머지(동쪽·뒤)는 막힌 덩어리(배관 자리)
		sw, sd = small
		hq_spaces.washroom(g, X0=x0, Y1=CW / 2 + sd, W=sw - 14, sfx=f"_{label}", make_door=False, F=F, layout="single")
		outer = g["make_color_mat"]("M_Floor2_Outer", (0.74, 0.70, 0.62), 0.9)
		g["box"](f"Out_{label}_Fill_E", x0 + sw, x0 + W, CW / 2 + FRONT_T + 2, CW / 2 + Dd + 20, 0, CH + 20, outer, F)
		g["box"](f"Out_{label}_Fill_B", x0 - 10, x0 + sw, CW / 2 + sd + 12, CW / 2 + Dd + 20, 0, CH + 20, outer, F)
		W = sw
	else:
		# 안쪽 동쪽 벽을 14 cm 당김: 옆 칸(방·휴게)의 스캔 옆벽 모듈이 이쪽으로 약 10 cm 튀어나와 세면대·거울이 벽에 박혔음(검사)
		hq_spaces.washroom(g, X0=x0, Y1=CW / 2 + Dd, W=W - 14, sfx=f"_{label}", make_door=False, F=F,
			layout={"wash": "mixed", "toilet": "toilets", "shower": "showers"}[kind])
	tile = hq_spaces._tinted_surface("MI_HQ_TileMint", "Surfaces/clean_white_tiles/MI_clean_white_tiles", hq_spaces.TILE_TINT)
	paint = g["make_color_mat"]("M_HQ_WetPaint", (0.90, 0.89, 0.85), 0.6)
	a, b = door_span(x0, _w(label, kind), DOORW.get(label), label)[1], x0 + W - 16  # 문 옆 벽 — 안쪽에 젖빛 창살(C_Transom)이 비쳤던 자리
	g["box"](f"Wash_Tile_F_{label}", a, b, CW / 2 + FRONT_T, CW / 2 + FRONT_T + 2, 0, 150, tile or paint, folder=F)
	g["box"](f"Wash_Paint_F_{label}", a, b, CW / 2 + FRONT_T, CW / 2 + FRONT_T + 2, 150, CH, paint, folder=F)


FH = 340.0           # 층 높이 = 천장 300 + 지붕·바닥 판 40 (build_kit_test Roof = CH+20..CH+40)
STEPS, RISE, RUN = 10, 17.0, 28.0   # 반 층 = 10단 × 17 cm(blockout 16 cm·FH 320 → 우리 천장 300이라 17) · 디딤 28 cm
ELEV_W = 170.0       # 엘리베이터 승강로 폭(서쪽) — 나머지 = 계단실
STAIR_V0 = 140.0     # 앞(복도 쪽)에서 계단이 시작하는 거리 — 그 앞은 들어서는 자리(위층 바닥 판 아래)


def _rot_box(g, label, p0, p1, thick, mat, folder, width=None):
	"""두 점(p0 → p1)을 잇는 막대(난간 손잡이 등) — 기울어진 상자. width = 옆 폭(계단 밑판), 없으면 thick"""
	import math
	dx, dy, dz = (p1[i] - p0[i] for i in range(3))
	L = math.sqrt(dx * dx + dy * dy + dz * dz)
	yaw = math.degrees(math.atan2(dy, dx))
	pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
	c = unreal.Vector((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2)
	a = eas.spawn_actor_from_object(g["CUBE"], c, unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
	a.set_actor_scale3d(unreal.Vector(L / 100.0, (width or thick) / 100.0, thick / 100.0))
	a.static_mesh_component.set_material(0, mat)
	a.set_actor_label(label)
	a.set_folder_path(folder)
	return a


def _stair_terrazzo():
	"""계단용 인조석: 복도 바닥 재질(타일 줄눈 있음)을 그대로 쓰니 단마다 줄눈이 가로질러 보였음(사용자 12-01) → 무늬를 크게(한 장 6 m) 해서 계단 폭 안엔 줄눈이 거의 안 지나가게"""
	eal = unreal.EditorAssetLibrary
	mel = unreal.MaterialEditingLibrary
	src = unreal.load_asset("/Game/Ext/Surfaces/terrazzo_floor/MI_terrazzo_floor")
	if src is None:
		return None
	p = "/Game/Ext/HQ/MI_Kit_StairTerrazzo"
	mi = unreal.load_asset(p) if eal.does_asset_exist(p) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
		"MI_Kit_StairTerrazzo", "/Game/Ext/HQ", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
	mel.set_material_instance_parent(mi, src)
	mel.set_material_instance_scalar_parameter_value(mi, "Tiling", 600.0)
	eal.save_loaded_asset(mi)
	return mi


def stair_cell(g, x0, label, cap=True, below=False, above=False):
	"""계단·엘리베이터 한 칸(폭 420 · 깊이 550, building-layout §16-4·§19-2·§20 · blockout 주 계단과 같은 방식).
	서쪽 170 = 엘리베이터(복도 쪽 철문 · 층 표시 · 부르는 버튼, 안은 막힘) · 동쪽 250 = 두 번 꺾는 계단(위로 반 층 10단 → 뒤 참 → 10단 → 다음 층).
	복도 쪽은 계단 쪽만 열림. 비상구 유도등(초록, 늘 켜짐 — 점검 4) · cap = 시험 맵용 위층 막힌 참(벽·천장·등) — 건물에선 위층 칸이 대신함.
	층을 쌓을 때(1·2층 맵, 12-02): above = 위층 계단 칸이 있음 → 벽·가운데 벽은 이 층 높이까지만, 위층 판 가장자리 난간 없음(위층 1판 오르는 자리) ·
	below = 아래층 계단 칸이 있음 → 바닥은 들어서는 자리만(아래층 2판이 올라오는 구멍), 1판 밑판은 판 가장자리부터(아래층 천장 밑으로 안 내려옴)"""
	import hq_finish
	import hq_lighting as L
	import hq_spaces
	CW, CH = g["CW"], g["CH"]
	box, place, ext = g["box"], g["place"], g["ext"]
	W, Dd = WIDTH["stairs"], DEPTH["stairs"]
	F = f"Kit/{label}"
	Y0 = CW / 2
	ex = x0 + ELEV_W            # 계단실 서쪽 끝
	plaster = g["plaster"]
	terr = _stair_terrazzo() or plaster
	steel = hq_finish._mat("M_HQ_ElevSteel", (0.62, 0.63, 0.64), 0.28, metallic=1.0)
	rail = hq_finish._mat("M_HQ_StairRail", (0.20, 0.21, 0.22), 0.4, metallic=1.0)
	dark = hq_finish._mat("M_HQ_ElevPanel", (0.05, 0.05, 0.06), 0.5)
	amber = hq_spaces._special_mat("M_HQ_ElevLamp", (1.0, 0.55, 0.15), 0.4, emissive=8.0)
	btn = hq_spaces._special_mat("M_HQ_ElevBtn", (0.95, 0.92, 0.85), 0.4, emissive=2.0)
	nosing = hq_finish._mat("M_HQ_StairNosing", (0.30, 0.31, 0.30), 0.6)

	# ---- 복도 쪽 앞면: 엘리베이터 벽(문 구멍) | 계단 쪽은 열림(위 들보)
	yA, yB = Y0 - 0.5, Y0 + 16
	dx0, dx1 = x0 + 40, x0 + 130   # 문 구멍 90 × 210
	box(f"Elev_{label}_WallL", x0, dx0, yA, yB, 0, CH + 20, plaster, folder=F)
	box(f"Elev_{label}_WallR", dx1, ex, yA, yB, 0, CH + 20, plaster, folder=F)
	box(f"Elev_{label}_WallTop", dx0, dx1, yA, yB, 210, CH + 20, plaster, folder=F)
	box(f"Stair_{label}_Lintel", ex, x0 + W, yA, yB, 232, CH + 20, plaster, folder=F)
	box(f"Stair_{label}_PostR", x0 + W - 8, x0 + W, yA, yB, 0, 232, plaster, folder=F)
	# 철문 두 짝(닫힘) + 문틀 + 층 표시(호박빛 등) + 부르는 버튼
	for i, (a, b) in enumerate(((dx0, (dx0 + dx1) / 2 - 0.3), ((dx0 + dx1) / 2 + 0.3, dx1))):
		box(f"Elev_{label}_Door{i}", a, b, Y0 + 6, Y0 + 8, 0, 210, steel, folder=F)
	for nm, a, b, z0, z1 in (("FrameL", dx0 - 6, dx0, 0, 216), ("FrameR", dx1, dx1 + 6, 0, 216), ("FrameT", dx0 - 6, dx1 + 6, 210, 216)):
		box(f"Elev_{label}_{nm}", a, b, Y0 - 2.5, Y0 + 1, z0, z1, steel, folder=F)
	# 문턱 철판 — 벽 면과 안쪽으로 들어간 문 사이에 바닥 띠가 드러나 밝게 번쩍였음(사용자 12-03 스크린샷)
	box(f"Elev_{label}_Sill", dx0, dx1, Y0 - 2.5, Y0 + 9, 0, 0.8, steel, folder=F)
	box(f"Elev_{label}_Indicator", (dx0 + dx1) / 2 - 18, (dx0 + dx1) / 2 + 18, Y0 - 2.5, Y0 - 0.5, 226, 238, dark, folder=F)
	for k in range(5):  # B · 1 · 2 · 3 · 4 — 지금 층(2) 불만 켬
		cx = (dx0 + dx1) / 2 - 14 + k * 7
		box(f"Elev_{label}_Floor{k}", cx - 2, cx + 2, Y0 - 3.0, Y0 - 2.5, 230, 234, amber if k == 2 else nosing, folder=F)
	box(f"Elev_{label}_CallPlate", dx1 + 14, dx1 + 22, Y0 - 2.0, Y0 - 0.5, 100, 116, steel, folder=F)
	for k, z in enumerate((104, 112)):
		box(f"Elev_{label}_CallBtn{k}", dx1 + 16.5, dx1 + 19.5, Y0 - 2.6, Y0 - 2.0, z - 1.5, z + 1.5, btn, folder=F)
	# 승강로(안은 막힘)
	wall_top = FH if above else FH + CH + 20  # 위층 칸이 있으면 그 칸 벽이 이어감(겹치면 깜빡임)
	box(f"Elev_{label}_ShaftE", ex - 12, ex, Y0, Y0 + Dd, 0, wall_top, plaster, folder=F)
	box(f"Elev_{label}_ShaftBack", x0, ex, Y0 + Dd, Y0 + Dd + 12, 0, wall_top, plaster, folder=F)

	# ---- 계단실: 바닥 · 벽(동·뒤) · 계단 두 판 · 참 · 가운데 벽 · 난간
	box(f"Stair_{label}_Floor", ex, x0 + W, Y0, Y0 + STAIR_V0 if below else Y0 + Dd, 0, 0.6, terr, folder=F)
	box(f"Stair_{label}_WallE", x0 + W - 16, x0 + W, Y0, Y0 + Dd, 0, wall_top, plaster, folder=F)  # 16: 옆 칸 벽 모듈 기둥이 3.2 cm 넘어와 손잡이와 겹쳤음(사용자 12-02) → 덮음
	box(f"Stair_{label}_WallBack", ex, x0 + W, Y0 + Dd - 12, Y0 + Dd, 0, wall_top, plaster, folder=F)
	ua, ub = ex + 5, ex + 117          # 위 판(꺾어 돌아오는 쪽, 서쪽) · 계단 폭 112
	mid0, mid1 = ub, ub + 12           # 가운데 벽
	ra, rb = mid1, x0 + W - 12         # 아래 판(먼저 오르는 쪽, 동쪽)
	v0 = Y0 + STAIR_V0
	vL = v0 + STEPS * RUN              # 참 시작
	for k in range(STEPS):
		top = RISE * (k + 1)
		box(f"Stair_{label}_A{k}", ra, rb, v0 + RUN * k, v0 + RUN * (k + 1), 0 if k < 3 else top - 40, top, terr, folder=F)
		box(f"Stair_{label}_A{k}_Nose", ra, rb, v0 + RUN * k, v0 + RUN * k + 3, top - 0.6, top + 0.4, nosing, folder=F)
		top2 = FH / 2 + RISE * (k + 1)
		vb = vL - RUN * (k + 1)
		box(f"Stair_{label}_B{k}", ua, ub, vb, vb + RUN, top2 - 40, top2, terr, folder=F)
		box(f"Stair_{label}_B{k}_Nose", ua, ub, vb + RUN - 3, vb + RUN, top2 - 0.6, top2 + 0.4, nosing, folder=F)
	box(f"Stair_{label}_Landing", ua, rb, vL, Y0 + Dd - 12, FH / 2 - 45, FH / 2, terr, folder=F)  # 아래면을 2판 밑판과 맞춤
	# 계단 밑면: 단 덩어리가 아래에서 계단 모양 그대로 보였음(사용자 12-01 "계단 바닥이 원래 이렇게 되나?") → 비스듬한 회벽 밑판
	#   단 덩어리의 가장 낮은 모서리보다 조금 아래(1판: 디딤 선 −60 · 2판: −45)를 지나는 3 cm 판
	k = RISE / RUN
	sa0 = 0.0 if below else 120.0  # 아래층이 있으면 판 가장자리(v0)부터 — 앞으로 내밀면 아래층 들어서는 자리 천장 밑으로 비스듬히 튀어나옴
	_rot_box(g, f"Stair_{label}_SoffitA", ((ra + rb) / 2, v0 - sa0, RISE - 60 - sa0 * k), ((ra + rb) / 2, vL, FH / 2 + RISE - 60), 3.0, plaster, F, width=rb - ra)
	_rot_box(g, f"Stair_{label}_SoffitB", ((ua + ub) / 2, vL, FH / 2 - 45), ((ua + ub) / 2, v0, FH - 45), 3.0, plaster, F, width=ub - ua)
	box(f"Stair_{label}_MidWall", mid0, mid1, v0, vL, 0, FH if above else FH + 105, plaster, folder=F)
	# 위층 바닥 판(들어서는 자리 위) = 이 칸 천장 + 다음 층 바닥
	box(f"Stair_{label}_UpperSlab", ex, x0 + W - 12, Y0, v0, CH, FH, plaster, folder=F)
	box(f"Elev_{label}_Ceil", x0, ex - 12, Y0, Y0 + Dd, CH, FH, plaster, folder=F)
	# 난간: 벽 손잡이(오르는 쪽 바깥 벽 · 가운데 벽 양쪽) + 위층 판 가장자리 난간(아래 판 위로 떨어지지 않게)
	for nm, x, (va, vb_, za, zb) in (("A_Wall", rb - 7, (v0, vL, RISE + 90, FH / 2 + 90)), ("A_Mid", mid1 + 2, (v0, vL, RISE + 90, FH / 2 + 90)),
			("B_Mid", mid0 - 2, (vL, v0, FH / 2 + RISE + 90, FH + 90))):
		_rot_box(g, f"Stair_{label}_Rail_{nm}", (x, va, za), (x, vb_, zb), 4.0, rail, F)
	for k in range(0 if above else 6):  # 위층 계단이 있으면 그 1판이 여기서 오름 → 난간 없음
		x = ra + (rb - ra) * k / 5
		box(f"Stair_{label}_EdgePost{k}", x - 1, x + 1, v0 - 1, v0 + 1, FH, FH + 90, rail, folder=F)
	if not above:
		box(f"Stair_{label}_EdgeRail", ra, rb, v0 - 2, v0 + 2, FH + 88, FH + 92, rail, folder=F)

	# ---- 빛: 들어서는 자리 천장 · 참 위(위층 천장) · 비상구 유도등(늘 켜짐)
	rl = eas.spawn_actor_from_class(unreal.RectLight, unreal.Vector((ex + x0 + W) / 2, Y0 + 70, CH - 10), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0))
	rl.set_actor_label(f"Stair_{label}_Light0")
	rl.set_folder_path(F)
	c = rl.rect_light_component
	c.set_intensity(10.0)
	c.set_light_color(unreal.LinearColor(0.95, 0.97, 1.0, 1.0))
	c.set_editor_property("source_width", 60.0)
	c.set_editor_property("source_height", 20.0)
	c.set_attenuation_radius(700.0)
	es = ext("sf_exit_sign")
	if es:  # 계단 입구 위(복도 쪽에서 보이게)
		# yaw 180 = 앞면이 복도(−y) 쪽 — 처음 0은 앞면이 들보를 봐서 표시판이 안 보이고 초록 빛만 보였음(가까이 찍기). 고퀄 한 칸은 동쪽 끝 벽에 yaw 90(−x를 봄)
		#   그리고 모델 원점이 몸통에서 1 m쯤 떨어져 있어(고퀄 한 칸도 놓은 자리와 108 cm 어긋남) place 대신 경계 기준 put + 뒷면을 들보 면에
		sa = g["put"](es, (ex + x0 + W) / 2, Y0 - 4, 238, 180, f"Stair_{label}_ExitSign", s=0.012, folder=F)
		if sa:
			hi_y = _bounds(sa)[1][1]
			for a in sa:
				a.set_actor_location(a.get_actor_location() + unreal.Vector(0, (Y0 - 0.6) - hi_y, 0), False, False)
	L._point(f"Always_ExitGlow_{label}", ((ex + x0 + W) / 2, Y0 - 12, 250), L.EXIT_CD, (0.30, 1.0, 0.45), 420.0, tag=None, shadows=False, src=8.0)

	if cap:  # 시험 맵: 위층 막힌 참(벽·천장·등)
		top = FH + CH
		box(f"StairCap_{label}_Front", x0, x0 + W, Y0 - 12, Y0, FH, top + 20, plaster, folder=F)
		box(f"StairCap_{label}_WestIn", ex - 12, ex, Y0, Y0 + Dd, FH, top + 20, plaster, folder=F)
		box(f"StairCap_{label}_Ceil", x0, x0 + W, Y0 - 12, Y0 + Dd + 12, top, top + 20, plaster, folder=F)
		pl = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector((ex + x0 + W) / 2, Y0 + Dd / 2, top - 40))
		pl.set_actor_label(f"Stair_{label}_Light1")
		pl.set_folder_path(F)
		c = pl.point_light_component
		c.set_intensity(14.0)
		c.set_light_color(unreal.LinearColor(1.0, 0.92, 0.80, 1.0))
		c.set_editor_property("source_radius", 10.0)
		c.set_attenuation_radius(900.0)
	log(f"{label}(stairs) 엘리베이터 + 계단 {STEPS * 2}단 · 층 높이 {FH:.0f}")


def _meshes(g, src, asset):
	if src == "mq":
		return g["mq"](asset)
	if src == "ext":
		return g["ext"](asset)
	if src == "fur":
		m = unreal.load_asset(f"{FUR}/{asset}")
		return [m] if m else []
	return []


COLORS = {"rose": (0.62, 0.36, 0.38), "lilac": (0.50, 0.44, 0.62), "mint": (0.40, 0.56, 0.47),
	"peach": (0.66, 0.44, 0.34), "butter": (0.76, 0.64, 0.38), "cream": (0.68, 0.62, 0.52),
	"sky": (0.42, 0.52, 0.64), "sage": (0.52, 0.56, 0.42)}  # hq_soft와 같은 따뜻한 파스텔
BEDDING = ("rose", "lilac", "mint", "peach", "butter", "sky", "sage")  # 방마다 이불 색(사용자 12-03 "방별로 배치 조금씩 다르게")


def room_rng(label, salt=""):
	"""방마다 늘 같은(다시 지어도 안 바뀌는) 난수 — 라벨로 씨앗"""
	import random
	import zlib
	return random.Random(zlib.crc32(f"{label}{salt}".encode("utf-8")))
LIFE = "Kit_Life"  # 생활 흔적 표시 — moods()가 낮·밤에만 보이게(리미널에서 사라짐)


def _fit_xy(acts, lo_t, hi_t, grow=1.0):
	"""묶음을 바닥 평면에서 목표 상자(lo_t..hi_t)에 맞춰 가운데 맞춤(높이는 그대로). 늘리기는 grow배까지(기본 = 줄이기만).
	액터마다 yaw가 ±90이면 월드 x/y가 국소 y/x라 배율을 바꿔 줌. 중심 기준으로 위치도 같이 줄여 모양이 안 흐트러짐"""
	import math
	lo, hi = _bounds(acts)
	short = 0 if hi_t[0] - lo_t[0] < hi_t[1] - lo_t[1] else 1  # 늘리기는 폭(짧은 쪽)만 — 길이까지 늘리니 이불이 침대 발판을 뚫었음(12-01)
	k = [min(grow if i == short else 1.0, (hi_t[i] - lo_t[i]) / max(1e-3, hi[i] - lo[i])) for i in (0, 1)]
	if grow > 1.0:
		log(f"맞춤 {acts[0].get_actor_label()}: 배율 x {k[0]:.2f} · y {k[1]:.2f}")
	c = [(lo[i] + hi[i]) / 2 for i in (0, 1)]
	ct = [(lo_t[i] + hi_t[i]) / 2 for i in (0, 1)]
	for a in acts:
		yaw = a.get_actor_rotation().yaw
		swap = abs(math.sin(math.radians(yaw))) > 0.7
		sc = a.get_actor_scale3d()
		kx, ky = (k[1], k[0]) if swap else (k[0], k[1])  # 국소 x ← 월드 y (yaw ±90)
		a.set_actor_scale3d(unreal.Vector(sc.x * kx, sc.y * ky, sc.z))
		l = a.get_actor_location()
		a.set_actor_location(unreal.Vector(ct[0] + (l.x - c[0]) * k[0], ct[1] + (l.y - c[1]) * k[1], l.z), False, False)


def _tint(acts, color, parts):
	"""이불처럼 무늬 있는 천의 색만 바꿈(hq_soft 이불과 같은 방법): parts = 바꿀 조각 이름"""
	import hq_renovate as R
	import hq_soft
	hit = [a for a in acts if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh.get_name() in parts]
	if not hit:
		return 0
	_, tex = R._src_textures(hit[0].static_mesh_component.static_mesh)
	if "BaseColorTexture" not in tex:
		return 0
	master = hq_soft.make_tint_master(tex["BaseColorTexture"])
	inst = R.mi(f"MI_Kit_Blanket_{color}", master, {"K": 1.7, "Amount": 0.85}, {"Tint": COLORS[color]}, {"BaseColorTexture": tex["BaseColorTexture"]})
	for a in hit:
		a.static_mesh_component.set_material(0, inst)
	return len(hit)


def _life(acts):
	for a in acts:
		t = [x for x in a.tags if str(x) != LIFE] + [unreal.Name(LIFE)]
		a.set_editor_property("tags", t)


def furnish(g, x0, kind, label, rows):
	W, Dd = _w(label, kind), DEPTH[kind]
	fy = g["CW"] / 2 + FRONT_T
	placed = {}
	loose_lb = []
	n = 0
	# 방마다 조금씩 다르게(사용자 12-03): 배치(props.csv var 열 A·B — 책상·옷장 자리) · 이불 색 · 생활 소품 몇 개 빼기 · 자리·방향 살짝
	rng = room_rng(label)
	vars_ = sorted({(r.get("var") or "").strip() for r in rows if r["cell"] == kind} - {""})
	var = rng.choice(vars_) if vars_ else ""
	beds = rng.sample(BEDDING, 2)
	for r in rows:
		if r["cell"] != kind:
			continue
		rv = (r.get("var") or "").strip()
		if rv and rv != var:
			continue
		life = r["life"].strip() == "1"
		loose = life and not r["on"].strip() and not r["snap"].strip()  # 바닥에 그냥 놓인 생활 소품
		if loose and vars_ and rng.random() < 0.25:
			continue
		lb = f"{label}_{r['label']}"
		X, Y = x0 + _ev(r["x"], W, Dd), fy + _ev(r["y"], W, Dd)
		yaw = _ev(r["yaw"], W, Dd)
		jit = (0.0, 0.0, 0.0)
		if loose and vars_:
			jit = (rng.uniform(-8, 8), rng.uniform(-8, 8), rng.uniform(-25, 25))
			X, Y, yaw = X + jit[0], Y + jit[1], yaw + jit[2]
		if vars_ and r["tint"].strip():  # 이불 색: 표의 색 대신 방마다 고른 색(2층 침대 = 아래·위 두 색)
			col, sep, parts = r["tint"].partition(":")
			n_col = len(col.split("|"))
			r = dict(r, tint="|".join(beds[:n_col]) + sep + parts)
		if r["src"] == "bunk":  # 고퀄 한 칸과 같은 2층 침대 조각(원점이 -6,-107에 모여 있어 yaw 90이면 +107,-6만큼 밀림)
			dorm = g["ext"](r["asset"])
			bunk = [m for m in dorm if m.get_name() in {f"Object_{k}" for k in (6, 8, 10, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38)}]
			upper = [m for m in dorm if m.get_name() in ("Object_6", "Object_8", "Object_10")]
			low = g["place"](bunk, X - 107, Y + 6, 0, yaw, lb, folder=f"Kit/{label}")
			up = g["place"](upper, X - 107, Y + 6, 100, yaw, lb + "_Upper", folder=f"Kit/{label}")
			# 위층 침구 = 아래층 것 복사 → 위층 틀이 좁아 이불이 난간 사이로 삐져나왔음(사용자 12-01) → 아래층 침구 자리보다 사방 10 cm 안으로
			low_bed = [a for a in low if a.static_mesh_component.static_mesh.get_name() in ("Object_6", "Object_8", "Object_10")]
			if low_bed and up:
				blo, bhi = _bounds(low_bed)
				_fit_xy(up, (blo[0] + 10, blo[1] + 10), (bhi[0] - 10, bhi[1] - 10))  # 5 cm는 아직 난간에 걸쳤음(12-01)
			cols = r["tint"].split("|") if r["tint"].strip() else []
			for grp, col in zip((low, up), cols):  # 아래층·위층 이불 색(hq_soft: 무늬 있는 조각 = Object_6·Object_10)
				_tint(grp, col, ("Object_6", "Object_10"))
			placed[r["label"]] = low + up
			n += 1
			continue
		ms = _meshes(g, r["src"], r["asset"])
		if r["parts"].strip():
			keep = set(r["parts"].split("|"))
			ms = [m for m in ms if m.get_name() in keep]
		if not ms:
			log(f"없음 {r['src']}:{r['asset']} {r['parts']}")
			continue
		z = _ev(r["z"], W, Dd)
		if r["on"]:
			base = placed.get(r["on"])
			if base:  # 그 자리(X, Y)에 걸친 조각 중 가장 높은 윗면 — 묶음 전체 윗면(베개 꼭대기)에 두니 오리 인형이 침구 위 허공에 떴음(12-01)
				under = [a for a in base if (lambda b: b[0][0] <= X <= b[1][0] and b[0][1] <= Y <= b[1][1])(_bounds([a]))]
				z = _bounds(under or base)[1][2]
		h = float(r["h"]) if r["h"].strip() else None
		sc = float(r["s"]) if r["s"].strip() else 1.0
		acts = g["put"](ms, X, Y, z, yaw, lb, s=sc, h=h, folder=f"Kit/{label}")
		if acts and r["snap"].strip():
			lo, hi = _bounds(acts)
			d = [0.0, 0.0, 0.0]
			for part in r["snap"].split(";"):
				ax, side, expr = part.split(":", 2)
				i = "xyz".index(ax)
				v = _ev(expr, W, Dd) + (x0 if ax == "x" else fy if ax == "y" else 0.0)
				d[i] = (v - lo[i]) if side == "min" else (v - hi[i])
			for a in acts:
				a.set_actor_location(a.get_actor_location() + unreal.Vector(*d), False, False)
		fit = (r.get("fit") or "").strip()
		if acts and fit:  # 받침(침대 틀) 안쪽에 맞춤 — "라벨:여유cm[:최대 늘림 배]"
			base_lb, _, margin = fit.partition(":")
			margin, _, grow = margin.partition(":")
			grow, _, fill_part = grow.partition(":")  # 넷째 = 폭을 받침 안쪽에 꽉 채울 조각(매트리스 — 묶음 폭은 이불이 정해 매트리스가 좁아 옆에 침대 살이 비쳤음, 12-01)
			base = placed.get(base_lb)
			if base:
				m = float(margin or 0)
				blo, bhi = _bounds(base)
				_fit_xy(acts, (blo[0] + m, blo[1] + m), (bhi[0] - m, bhi[1] - m), float(grow or 1.0))
				for a in [a for a in acts if fill_part and isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh.get_name() == fill_part]:
					plo, phi = _bounds([a])
					ax = 0 if bhi[0] - blo[0] < bhi[1] - blo[1] else 1  # 받침의 폭 방향
					want = (bhi[ax] - blo[ax]) - 2 * m
					k = want / max(1e-3, phi[ax] - plo[ax])
					import math
					local_x = abs(math.sin(math.radians(a.get_actor_rotation().yaw))) > 0.7  # yaw ±90 → 국소 x = 월드 y
					sc = a.get_actor_scale3d()
					if (ax == 1) != local_x:
						a.set_actor_scale3d(unreal.Vector(sc.x, sc.y * k, sc.z))
					else:
						a.set_actor_scale3d(unreal.Vector(sc.x * k, sc.y, sc.z))
					plo2, phi2 = _bounds([a])
					d = (blo[ax] + bhi[ax]) / 2 - (plo2[ax] + phi2[ax]) / 2
					l = a.get_actor_location()
					a.set_actor_location(l + unreal.Vector(d if ax == 0 else 0.0, d if ax == 1 else 0.0, 0.0), False, False)
					log(f"맞춤 {lb} {fill_part}: 폭 {phi[ax] - plo[ax]:.0f} → {want:.0f} cm")
		zs = (r.get("zs") or "").strip()
		if acts and zs:  # 높이만 키움(바닥은 그대로) — 침구를 도톰하게
			blo = _bounds(acts)[0][2]
			for a in acts:
				sc = a.get_actor_scale3d()
				a.set_actor_scale3d(unreal.Vector(sc.x, sc.y, sc.z * float(zs)))
				l = a.get_actor_location()
				a.set_actor_location(unreal.Vector(l.x, l.y, blo + (l.z - blo) * float(zs)), False, False)
			nlo = _bounds(acts)[0][2]
			for a in acts:
				a.set_actor_location(a.get_actor_location() + unreal.Vector(0, 0, blo - nlo), False, False)
		if acts and r["tint"].strip():
			col, _, parts = r["tint"].partition(":")
			_tint(acts, col, tuple(parts.split("|")) if parts else tuple(m.get_name() for m in ms))
		if acts and r["life"].strip() == "1":
			_life(acts)
		placed[r["label"]] = acts
		if loose and vars_ and acts:
			loose_lb.append((r["label"], jit))
		n += 1
	# 흩뜨린 바닥 소품이 가구와 겹치면(빨래 바구니 ↔ 책상·옷장, 12-03 검사) 표에 적은 자리로 되돌림(표 자리는 겹치지 않게 잡은 것)
	def _hit(lb_):
		lo, hi = _bounds(placed[lb_])
		for k, grp in placed.items():
			if k == lb_ or not grp or k in {l for l, _ in loose_lb}:
				continue
			blo, bhi = _bounds(grp)
			if all(lo[i] < bhi[i] - 1 and hi[i] > blo[i] + 1 for i in range(3)):
				return k
		return None
	for lb_, (dx, dy, dyaw) in loose_lb:
		if _hit(lb_):
			grp = placed[lb_]
			lo, hi = _bounds(grp)
			c = unreal.Vector((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0)
			for a in grp:  # 흩뜨린 방향도 되돌림(묶음 가운데를 축으로)
				l = a.get_actor_location() - c
				l = unreal.MathLibrary.rotate_angle_axis(l, -dyaw, unreal.Vector(0, 0, 1))
				a.set_actor_location(c + l - unreal.Vector(dx, dy, 0), False, False)
				r_ = a.get_actor_rotation()
				a.set_actor_rotation(unreal.Rotator(roll=r_.roll, pitch=r_.pitch, yaw=r_.yaw - dyaw), False)
			log(f"{label} {lb_}: 흩뜨림 되돌림" + (f" (아직 {_hit(lb_)}와 겹침)" if _hit(lb_) else ""))
	soft(g, x0, kind, label)
	log(f"{label}({kind}) 가구 {n}개" + (f" · 배치 {var} · 이불 {beds[0]}" if vars_ else ""))


def soft(g, x0, kind, label):
	"""창 커튼(살구 천, 양쪽 묶음) + 줄무늬 러그 — hq_soft와 같은 재료, 칸 좌표로"""
	import hq_renovate as R
	import hq_soft
	W, Dd = _w(label, kind), DEPTH[kind]
	CW = g["CW"]
	folder = f"Kit/{label}"
	win = [a for a in eas.get_all_level_actors() if a.get_actor_label() == f"R_{label}_Back_win"]
	rod = g["make_color_mat"]("M_HQ_Rod", (0.70, 0.70, 0.68), 0.4)
	fab_src = unreal.load_asset("/Game/Ext/Surfaces/fabric_clothes_cotton_plain_weave_white/MI_fabric_clothes_cotton_plain_weave_white")
	wc = [m for m in g["ext"]("sf_window_curtains") if m.get_name().startswith("Curtain_")]
	if win:
		lo, hi = _bounds(win)
		y = CW / 2 + Dd - 22  # 뒤벽 안쪽 면 바로 앞(고퀄 한 칸 698 = 720 − 22)
		xa, xb = lo[0] + 5, hi[0] - 5
		if fab_src:  # 커튼 자체는 2단계(kit_decor.curtains)에서 벽 면을 재고 천장 레일 + 주름 천으로 — 여기선 재질만
			R.mi("MI_HQ_Fabric_Peach", fab_src, None, {"Tint": (0.92, 0.66, 0.52)})
	if kind in ("lounge", "kitchen"):  # 1층 휴게·취사실은 TV만(전자레인지는 취사대 위)
		lounge_extras(g, x0, label, tv_only=(kind == "kitchen"))
	if kind not in ("single", "double"):
		return
	flat = R.make_flat_master()
	rr = room_rng(label, "rug")
	if rr.random() < 0.2:  # 방마다 다르게: 러그 없는 방도
		return
	c2 = rr.choice(("rose", "lilac", "mint", "sky", "sage"))
	rug = R.mi(f"MI_HQ_RugStripe_{c2}" if c2 != "rose" else "MI_HQ_RugStripe", flat, {"GX": 1000, "GY": 14, "LW": 4.5, "Var": 0.0, "Rough": 0.95}, {"Col": COLORS["cream"], "Col2": COLORS[c2]})
	fy = CW / 2 + FRONT_T
	if kind == "single":  # 침대(서쪽)와 책상(동쪽) 사이
		r = hq_soft.slab(f"{label}_Rug", (x0 + 170, fy + 330, 0.5), (80, 130, 1.0), 0, rug, folder=folder)
	else:
		r = hq_soft.slab(f"{label}_Rug", (x0 + W / 2 - 5, fy + 330, 0.5), (130, 90, 1.0), 0, rug, folder=folder)
	_life([r] if not isinstance(r, list) else r)


def lounge_extras(g, x0, label, tv_only=False):
	"""층 휴게: 벽걸이 TV(서쪽 벽, 소파를 봄) + 전자레인지(작은 장 위) — 모델이 없어 상자로(검은 화면·흰 몸통·어두운 유리문)"""
	import hq_finish
	CW = g["CW"]
	box = g["box"]
	F = f"Kit/{label}"
	fy = CW / 2 + FRONT_T
	black = hq_finish._mat("M_HQ_TVScreen", (0.02, 0.02, 0.025), 0.15)
	frame = hq_finish._mat("M_HQ_TVFrame", (0.06, 0.06, 0.07), 0.4)
	white = hq_finish._mat("M_HQ_Microwave", (0.86, 0.86, 0.84), 0.35)
	glass = hq_finish._mat("M_HQ_MicroGlass", (0.05, 0.06, 0.07), 0.1)
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood") or white
	tx = x0 + 22  # 서쪽 벽 면 근처(2단계에서 벽에 붙임: Lounge_TV·Lounge_Micro*)
	ty = fy + 300
	box(f"Lounge_{label}_TV", tx, tx + 4, ty - 58, ty + 58, 118, 186, frame, folder=F)
	box(f"Lounge_{label}_TVScreen", tx + 4, tx + 4.4, ty - 55, ty + 55, 121, 183, black, folder=F)
	if tv_only:  # 1층 휴게·취사실: 전자레인지는 취사대 위(kit_f1.kitchen_extras)
		return
	# 전자레인지(사용자 12-01 "그냥 박스잖아" → 문·창·조작판·손잡이·다리 — 앞면 = +x(방 쪽), 2단계에서 서쪽 벽에 붙임)
	import hq_spaces
	panel = hq_finish._mat("M_HQ_MicroPanel", (0.10, 0.10, 0.11), 0.35)
	btn = hq_finish._mat("M_HQ_MicroBtn", (0.62, 0.63, 0.64), 0.4)
	disp = hq_spaces._special_mat("M_HQ_MicroDisplay", (0.35, 1.0, 0.55), 0.3, emissive=3.0)
	cy = fy + 150
	box(f"Lounge_{label}_MicroCab", tx, tx + 45, cy - 50, cy + 50, 0, 80, wood, folder=F)      # 작은 장(전자레인지 + 주전자)
	microwave(g, label, tx, cy - 22, 80.0, F)
	kettle = g["ext"]("vintage_electric_kettle")
	if kettle:
		g["put"](kettle, tx + 22, cy + 30, 80, 200, f"Lounge_{label}_MicroKettle", h=24, folder=F)
	# 음료 자판기: 서쪽 벽 안쪽 구석(TV 뒤 · 창가 탁자 의자와 안 겹침), 앞 = +x(방 쪽) — 층 휴게마다 하나(사용자 12-02 "1층 말고 2·3층에 하나씩")
	import ext_props
	ext_props.vending(g, f"Lounge_{label}", x0 + 18, fy + 445, F)



def microwave(g, label, tx, my, z0, F):
	"""전자레인지(사용자 12-01 "그냥 박스잖아" → 문·창·조작판·손잡이·다리): 뒤 = tx, 앞면 = +x(tx+40), 가운데 y = my, 바닥 = z0. 돌려 놓으려면 돌려받은 액터를 돌림(kit_f1)"""
	import ext_props
	acts = ext_props.microwave(g, label, tx + 4, my, z0, F)  # 받은 모델(12-02, 문 닫아 놓음) — 없으면 아래 직접 만든 것
	if acts:
		return acts
	import hq_finish
	import hq_spaces
	box = g["box"]
	white = hq_finish._mat("M_HQ_Microwave", (0.86, 0.86, 0.84), 0.35)
	glass = hq_finish._mat("M_HQ_MicroGlass", (0.05, 0.06, 0.07), 0.1)
	panel = hq_finish._mat("M_HQ_MicroPanel", (0.10, 0.10, 0.11), 0.35)
	btn = hq_finish._mat("M_HQ_MicroBtn", (0.62, 0.63, 0.64), 0.4)
	disp = hq_spaces._special_mat("M_HQ_MicroDisplay", (0.35, 1.0, 0.55), 0.3, emissive=3.0)
	out = []
	out.append(box(f"Lounge_{label}_Micro", tx + 6, tx + 40, my - 24, my + 24, z0 + 1.2, z0 + 28, white, folder=F))
	for k, (fx, fy_) in enumerate(((tx + 9, my - 21), (tx + 9, my + 21), (tx + 37, my - 21), (tx + 37, my + 21))):
		out.append(box(f"Lounge_{label}_MicroFoot{k}", fx - 1.2, fx + 1.2, fy_ - 1.2, fy_ + 1.2, z0, z0 + 1.2, panel, folder=F))
	fx0 = tx + 40
	out.append(box(f"Lounge_{label}_MicroDoor", fx0, fx0 + 0.8, my - 9, my + 24, z0 + 1.6, z0 + 27.6, white, folder=F))       # 문(앞판) — 조작판은 보는 사람 오른쪽(-y, 처음엔 반대라 거울에 비친 듯했음)
	out.append(box(f"Lounge_{label}_MicroGlass", fx0 + 0.8, fx0 + 1.0, my - 5, my + 20, z0 + 5, z0 + 24, glass, folder=F))  # 어두운 창
	out.append(box(f"Lounge_{label}_MicroHandle", fx0 + 0.8, fx0 + 3.0, my - 8, my - 6, z0 + 6, z0 + 23, btn, folder=F))    # 손잡이
	out.append(box(f"Lounge_{label}_MicroPanel", fx0, fx0 + 0.5, my - 24, my - 9.5, z0 + 1.6, z0 + 27.6, panel, folder=F))  # 조작판
	out.append(box(f"Lounge_{label}_MicroDisplay", fx0 + 0.5, fx0 + 0.7, my - 22, my - 11.5, z0 + 21, z0 + 24.5, disp, folder=F))  # 시계 표시창
	for r_ in range(4):
		for c_ in range(2):
			yb = my - 21.0 + c_ * 5.0
			zb = z0 + 15.5 - r_ * 3.2
			out.append(box(f"Lounge_{label}_MicroBtn{r_}{c_}", fx0 + 0.5, fx0 + 0.9, yb, yb + 3.5, zb, zb + 2.0, btn, folder=F))
	out.append(box(f"Lounge_{label}_MicroStart", fx0 + 0.5, fx0 + 1.0, my - 21, my - 12.5, z0 + 3, z0 + 5.5, btn, folder=F))
	return out

def moods(g, cells, area):
	"""낮·밤·리미널 세 벌(고퀄 한 칸 hq_lighting과 같은 규칙, 칸 좌표로): cells = [(라벨, x0, 폭, 방 종류)]
	밤 = 달빛·후처리·안개(전역) + 칸마다 복도 발밑등 + 방마다 창빛 · 리미널 = 실내 빛을 그림자 없이 바랜 노랑으로 복사 + 생활 흔적 사라짐"""
	import hq_lighting as L
	import hq_spaces
	CW = g["CW"]
	L.tag_day()
	n = 0
	for a in eas.get_all_level_actors():
		if any(str(t) == LIFE for t in a.tags):
			L._tags(a, add=(L.DAY, L.NIGHT))
			n += 1
	made = L.night_global(g)
	mat = hq_spaces._special_mat("M_HQ_FootLamp", (1.0, 0.78, 0.50), 0.4, emissive=6.0)
	wash_done = False
	for label, x0, W, kind in cells:
		if kind in WET and not wash_done:  # 밤 = 세면실에 하나 남은 형광등(고퀄 한 칸 Night_WashLamp와 같은 값·이름 → 깜빡임·웅웅 소리가 붙음)
			rl = L._spawn(unreal.RectLight, "Night_WashLamp" if not wash_done else f"Night_WashLamp_{label}", (x0 + SMALL_WASH.get(label, (W,))[0] / 2, CW / 2 + min(180, SMALL_WASH.get(label, (0, 360))[1] / 2), g["CH"] - 20), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0))
			rc = rl.rect_light_component
			rc.set_mobility(unreal.ComponentMobility.MOVABLE)
			rc.set_intensity(L.WASH_NIGHT)
			rc.set_light_color(unreal.LinearColor(0.86, 0.95, 1.0, 1.0))
			rc.set_editor_property("source_width", 110.0)
			rc.set_editor_property("source_height", 30.0)
			rc.set_editor_property("barn_door_angle", 80.0)
			rc.set_attenuation_radius(700.0)
			L._tags(rl, add=(L.NIGHT, "Flicker"))
			made.append(rl)
			wash_done = True
		if kind not in ("single", "double", "locked", "office", "shop", "laundry", "kitchen") + WET:  # 휴게(앞벽 없음)·계단(열림)·문 없는 벽·현관 = 발밑등 자리 없음
			continue
		x, y = x0 + W * 0.75, CW / 2 + 1.5  # 방 쪽 벽 면에 붙임(처음 −2.5는 4 cm 떠 있었음 — 검사), 문(왼쪽 절반) 옆
		g["box"](f"FootLamp_{label}", x - 8, x + 8, y - 1.2, y + 0.5, 26, 33, mat, folder=L.F_NIGHT)
		made.append(L._point(f"Night_FootLight_{label}", (x, y - 8, 30), L.FOOT_CD, (1.0, 0.74, 0.45), 380.0, shadows=False, src=3.0))  # 그림자 끔: 칸마다 하나씩이라 그림자 지도가 넘쳤음(12-02)
		if kind in ("single", "double", "lounge", "office", "kitchen", "laundry"):  # 뒤 창으로 드는 푸른 밤빛(그림자 없음) — 고퀄 한 칸 201호 창빛과 같은 값
			wg = L._spawn(unreal.RectLight, f"Night_WindowGlow_{label}", (x0 + W * 0.25, CW / 2 + DEPTH[kind] - 20, 165), unreal.Rotator(roll=0.0, pitch=-20.0, yaw=-90.0))
			wc = wg.rect_light_component
			wc.set_mobility(unreal.ComponentMobility.MOVABLE)
			wc.set_intensity(L.WINDOW_GLOW)
			wc.set_light_color(unreal.LinearColor(0.66, 0.74, 1.0, 1.0))
			wc.set_editor_property("source_width", W * 0.4)
			wc.set_editor_property("source_height", 120.0)
			wc.set_editor_property("barn_door_angle", 60.0)
			wc.set_attenuation_radius(700.0)
			wc.set_cast_shadows(False)
			L._tags(wg, add=(L.NIGHT,))
	made += L.liminal(g, area=area)
	for a in eas.get_all_level_actors():
		if (L._has(a, L.NIGHT) or L._has(a, L.LIM)) and not L._has(a, L.DAY):
			L._hide_in_editor(a)
	flick = [a for a in eas.get_all_level_actors() if a.get_actor_label() == f"Lim_{cells[-1][0]}_FluoLight"]
	for a in flick:  # 리미널 = 복도 끝 칸 형광등이 깜빡임(C++ UDormFlickerSubsystem)
		L._tags(a, add=("Flicker",))
	try:
		import hq_sound
		hq_sound.build()
	except Exception as e:  # noqa: BLE001
		log(f"소리 놓기 실패: {e}")
	log(f"분위기 세 벌: 생활 흔적 {n}개 · 밤·리미널 {len(made)}개 추가 · 깜빡임 {len(flick)}")


def load_rows():
	p = os.path.normpath(os.path.join(unreal.Paths.project_dir(), "..", "data", "props.csv"))
	with open(p, encoding="utf-8") as f:
		return list(csv.DictReader(f))
