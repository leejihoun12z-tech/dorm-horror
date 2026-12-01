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
WIDTH = {"single": 300.0, "double": 420.0}
FRONT_T = 18.0                             # 복도–방 벽 두께(앞벽 안쪽 면까지)
FUR = "/Game/JapaneseFurniture_Modern/Assets"


def log(msg):
	unreal.log(f"[DormKit] {msg}")


def _ev(expr, W):
	return float(eval(str(expr), {"__builtins__": {}}, {"W": W, "D": D})) if str(expr).strip() else 0.0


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
	for a in g["place"](fl, x, 0, CH + 5, 0, f"{label}_Fluo", folder=folder):
		a.static_mesh_component.set_cast_shadow(False)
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


def corridor_cell(g, x0, W, door, label):
	"""복도 한 칸: 남쪽(중정) 창 + 벽 · 북쪽(방) 문 + 벽(또는 벽 둘) · 천장 판 · 형광등 1"""
	CW, CH, MOD = g["CW"], g["CH"], g["MOD"]
	place, mq, box = g["place"], g["mq"], g["box"]
	s = W / (2 * MOD)
	folder = f"Kit/{label}"
	for i, k in enumerate(("window_wood_modular", "wall_wooden_modular_01")):
		place(mq(k), x0 + s * MOD * i, -CW / 2, 0, 0, f"W_{label}_S{i}", scale=(s, 1, 1), folder=folder)
	transom = g["make_color_mat"]("M_HQ_TransomGlass", (0.84, 0.88, 0.89), 0.2)
	for i in range(2):
		a, b = x0 + s * MOD * i, x0 + s * MOD * (i + 1)
		if i == 0 and door:
			g["sliding_door"](f"Door_{label}", a, b, folder=folder)
			box(f"Door_{label}_Lintel", a, b, CW / 2 - 0.5, CW / 2 + 16, 208, CH + 20, g["plaster"], folder)
			continue
		place(mq("wall_wooden_modular_02"), b, CW / 2, 0, 180, f"W_{label}_N{i}", scale=(s, 1, 1), folder=folder)
		box(f"C_Transom_{label}_{i}", a + 2, b - 2, CW / 2 + 8.5, CW / 2 + 9.5, 102, 238, transom, folder)
	for i in range(2):
		place(mq("ceiling_wooden_old_01")[:1], x0 + s * MOD * i, -200, CH + 8, 0, f"Ceil_{label}_{i}", scale=(s, 1, 1), folder=folder)
	_fluo(g, x0 + W / 2, label, folder)


def room_cell(g, x0, kind, label, rows):
	"""방 한 칸: 앞벽 안쪽 면 · 옆벽 · 뒤 창 + 벽 · 천장 · 천장등 · 가구(props.csv)"""
	CW, CH, MOD = g["CW"], g["CH"], g["MOD"]
	place, mq = g["place"], g["mq"]
	W = WIDTH[kind]
	s, sy = W / (2 * MOD), D / (3 * MOD)
	y0 = CW / 2
	folder = f"Kit/{label}"
	place(mq("wall_wooden_modular_02"), x0 + s * MOD, y0 + FRONT_T, 0, 0, f"R_{label}_Front_in", scale=(s, 1, 1), folder=folder)
	for k in range(3):
		place(mq("wall_wooden_modular_01"), x0, y0 + sy * MOD * (k + 1), 0, -90, f"R_{label}_West_{k}", scale=(sy, 1, 1), folder=folder)
		place(mq("wall_wooden_modular_01"), x0 + W, y0 + sy * MOD * k, 0, 90, f"R_{label}_East_{k}", scale=(sy, 1, 1), folder=folder)
	place(mq("window_wood_modular"), x0 + s * MOD, y0 + D, 0, 180, f"R_{label}_Back_win", scale=(s, 1, 1), folder=folder)
	place(mq("wall_wooden_modular_01"), x0 + 2 * s * MOD, y0 + D, 0, 180, f"R_{label}_Back_wall", scale=(s, 1, 1), folder=folder)
	for i in range(2):
		for j in range(2):
			place(mq("ceiling_wooden_old_01")[:1], x0 + s * MOD * i, y0 + D / 2 * j, CH + 8, 0, f"R_{label}_Ceil_{i}{j}", scale=(s, D / 800.0, 1), folder=folder)
	# 천장등(고퀄 한 칸 201호의 낮 실제 세기 ≈ 8 × 3 × 0.77)
	lamp = unreal.load_asset(f"{FUR}/Light/SM_CeilingLight_01")
	cx, cy = x0 + W / 2, y0 + D / 2
	la = place(lamp, cx, cy, CH - 25, 0, f"{label}_Lamp", folder=folder)
	top = _bounds(la)[1][2]
	for a in la:  # 천장에 붙임(처음엔 천장 31 cm 아래 허공에 떠 있었음 — 검사 FLOAT)
		a.static_mesh_component.set_cast_shadow(False)
		a.set_actor_location(a.get_actor_location() + unreal.Vector(0, 0, CH + 6 - top), False, False)  # 천장 판 아랫면 = CH + 6
	pl = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(cx, cy, CH - 45))
	pl.set_actor_label(f"{label}_LampLight")
	pl.set_folder_path(folder)
	c = pl.point_light_component
	c.set_intensity(18.0 * max(1.0, W / 320.0))  # 넓은 방(2인실 4.2 m)은 더 — 처음 같은 세기에 2인실 문 쪽 L* 40
	c.set_light_color(unreal.LinearColor(1.0, 0.90, 0.76, 1.0))
	c.set_editor_property("source_radius", 12.0)
	c.set_attenuation_radius(800.0)
	furnish(g, x0, kind, label, rows)


def _meshes(g, src, asset):
	if src == "mq":
		return g["mq"](asset)
	if src == "ext":
		return g["ext"](asset)
	if src == "fur":
		m = unreal.load_asset(f"{FUR}/{asset}")
		return [m] if m else []
	return []


def furnish(g, x0, kind, label, rows):
	W = WIDTH[kind]
	fy = g["CW"] / 2 + FRONT_T
	placed = {}
	n = 0
	for r in rows:
		if r["cell"] != kind:
			continue
		lb = f"{label}_{r['label']}"
		X, Y = x0 + _ev(r["x"], W), fy + _ev(r["y"], W)
		yaw = _ev(r["yaw"], W)
		if r["src"] == "bunk":  # 고퀄 한 칸과 같은 2층 침대 조각(원점이 -6,-107에 모여 있어 yaw 90이면 +107,-6만큼 밀림)
			dorm = g["ext"](r["asset"])
			bunk = [m for m in dorm if m.get_name() in {f"Object_{k}" for k in (6, 8, 10, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38)}]
			upper = [m for m in dorm if m.get_name() in ("Object_6", "Object_8", "Object_10")]
			acts = g["place"](bunk, X - 107, Y + 6, 0, yaw, lb, folder=f"Kit/{label}")
			acts += g["place"](upper, X - 107, Y + 6, 100, yaw, lb + "_Upper", folder=f"Kit/{label}")
			placed[r["label"]] = acts
			n += 1
			continue
		ms = _meshes(g, r["src"], r["asset"])
		if not ms:
			log(f"없음 {r['src']}:{r['asset']}")
			continue
		z = _ev(r["z"], W)
		if r["on"]:
			base = placed.get(r["on"])
			if base:
				z = _bounds(base)[1][2]
		h = float(r["h"]) if r["h"].strip() else None
		acts = g["put"](ms, X, Y, z, yaw, lb, h=h, folder=f"Kit/{label}")
		if acts and r["snap"].strip():
			lo, hi = _bounds(acts)
			d = [0.0, 0.0, 0.0]
			for part in r["snap"].split(";"):
				ax, side, expr = part.split(":", 2)
				i = "xyz".index(ax)
				v = _ev(expr, W) + (x0 if ax == "x" else fy if ax == "y" else 0.0)
				d[i] = (v - lo[i]) if side == "min" else (v - hi[i])
			for a in acts:
				a.set_actor_location(a.get_actor_location() + unreal.Vector(*d), False, False)
		placed[r["label"]] = acts
		n += 1
	log(f"{label}({kind}) 가구 {n}개")


def load_rows():
	p = os.path.normpath(os.path.join(unreal.Paths.project_dir(), "..", "data", "props.csv"))
	with open(p, encoding="utf-8") as f:
		return list(csv.DictReader(f))
