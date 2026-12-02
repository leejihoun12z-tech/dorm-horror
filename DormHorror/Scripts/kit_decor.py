"""칸 키트 벽 꾸미기 — 방마다 다른 포스터·시간표·수칙·폴라로이드 + 문 이름표·방 번호판 (사용자 12-01 "벽 꾸미기", building-layout §25 v5) [작업값]
종이 그림 = assets/textures/room_paper/*.png (tools/look/make_room_paper.py — 직접 그림). 재질은 hq_decor와 같은 종이 재질(양면, 거칠기 0.85).
- prepare(): 1단계(build_kit_test)에서 종이 그림을 가져와 재질을 만들어 둠(2단계에서 자산을 새로 만들지 않게)
- decorate(cells): 2단계(finish_kit_test, 충돌이 생긴 뒤)에서 벽에 선을 쏴 붙임 — 스캔 벽은 평면이 아니라(기둥·징두리 7~16 cm)
  종이 폭 아홉 점·높이 세 점이 모두 그 방 벽(R_<칸>_…)에 0.8 cm 안으로 맞는 평평한 자리를 벽을 따라 찾음(가구에 가리면 옆으로)
- 방마다 고르는 것 = 방 번호를 씨앗으로(같은 방은 늘 같고, 방끼리는 다름)
"""
import math
import os
import random

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
PLANE = unreal.load_asset("/Engine/BasicShapes/Plane")
DEST = "/Game/Ext/HQ/Paper"
POSTERS = ("poster_fest", "poster_photo", "poster_plant", "poster_concert", "poster_movie", "poster_study")
SHEETS = ("timetable", "rules_sheet")
POLAROIDS = tuple(f"polaroid_{i}" for i in range(6))
ROOMS = range(201, 217)
PLATES = {}  # 칸 라벨 → 문 위 명패 그림(층 짓기에서 잠긴 칸: 창고·비상계단·청소실)


def log(msg):
	unreal.log(f"[DormKitDecor] {msg}")


def _src_dir():
	return os.path.normpath(os.path.join(unreal.Paths.project_dir(), "..", "assets", "textures", "room_paper"))


def prepare():
	import hq_decor
	master = hq_decor._paper_master()
	names = list(POSTERS + SHEETS + POLAROIDS) + ["plate_wash", "plate_toilet", "plate_shower", "plate_lounge", "plate_storage", "plate_exit", "plate_closet", "plate_office", "plate_shop", "plate_laundry", "plate_kitchen", "plate_toilet_m", "plate_toilet_w", "plate_basement", "plate_old"] + [f"roomplate_{n}" for n in ROOMS] + [f"nametag_{n}_{k}" for n in ROOMS for k in range(2)]
	n = 0
	for nm in names:
		png = os.path.join(_src_dir(), f"{nm}.png")
		if os.path.exists(png) and hq_decor._paper_mi(nm, png, master)[0]:
			n += 1
	log(f"종이 재질 {n}/{len(names)}")


def _mi(name):
	mi = unreal.load_asset(f"{DEST}/MI_{name}")
	tex = unreal.load_asset(f"{DEST}/{name}")
	ratio = tex.blueprint_get_size_y() / max(1, tex.blueprint_get_size_x()) if tex else 1.4
	return mi, ratio


def _plane(label, loc, normal, w, h, mi, tilt=0.0):
	"""엔진 Plane을 roll 90으로 세우면 앞면이 +Y → yaw = (법선 방향 각도 − 90)"""
	yaw = math.degrees(math.atan2(normal[1], normal[0])) - 90.0
	a = eas.spawn_actor_from_object(PLANE, unreal.Vector(*loc), unreal.Rotator(roll=90.0 + tilt, pitch=0.0, yaw=yaw))
	a.set_actor_scale3d(unreal.Vector(w / 100.0, h / 100.0, 1.0))
	a.static_mesh_component.set_material(0, mi)
	a.static_mesh_component.set_cast_shadow(False)
	a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
	a.set_actor_label(label)
	a.set_folder_path("Kit/Decor")
	return a


def _trace(world, p, d, reach=400.0):  # 방 가운데에서 앞·뒤 벽까지 약 275 cm
	h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(*p), unreal.Vector(p[0] + d[0] * reach, p[1] + d[1] * reach, p[2]),
		unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
	t = h.to_tuple() if h is not None else None
	return t if t and t[0] and not t[1] else None


def _flat(world, start, d, tang, w, h, wall_prefix):
	"""start(방 안쪽 점)에서 벽 쪽 d로 쏨. 벽을 따라(tang) ±60 cm까지 옮기며 종이 크기만큼 평평한 자리를 찾음 → (가운데 점, 벽 면 좌표) 또는 None"""
	for off in [0] + [s * k for k in range(6, 66, 6) for s in (1, -1)]:
		vals = []
		ok = True
		for a in (-0.48, -0.36, -0.24, -0.12, 0.0, 0.12, 0.24, 0.36, 0.48):  # 다섯 점은 기둥(약 8 cm)을 사이로 놓쳤음(검사 POST)
			for b in (-0.3, 0.0, 0.3):
				p = (start[0] + tang[0] * (off + a * w), start[1] + tang[1] * (off + a * w), start[2] + b * h)
				t = _trace(world, p, d)
				if t is None or t[9] is None or not t[9].get_actor_label().startswith(wall_prefix):
					ok = False
					break
				vals.append(t[4].x if d[0] else t[4].y)
			if not ok:
				break
		if ok and max(vals) - min(vals) < 0.8:
			return (start[0] + tang[0] * off, start[1] + tang[1] * off, start[2]), (min(vals) if (d[0] or d[1]) > 0 else max(vals))
	return None


# 방 안 붙일 자리(칸 왼쪽 끝 기준 u, 앞벽 안쪽 면 기준 v, 높이 z) — 면: E(동쪽 벽, 법선 −x) · W(서) · B(뒤, 법선 −y) · F(앞 안쪽, 법선 +y)
SPOTS = {
	"single": (("E", 230, 172, "poster"), ("W", 420, 188, "cluster"), ("F", 0.75, 165, "sheet")),   # 책상 위 · 침대 위 · 문 옆 안쪽
	"double": (("E", 150, 176, "poster"), ("B", 0.80, 172, "poster"), ("F", 0.75, 165, "sheet"), ("W", 230, 238, "cluster")),  # 2층 침대 위쪽
}
FACE = {"E": ((1, 0), (0, 1)), "W": ((-1, 0), (0, -1)), "B": ((0, 1), (-1, 0)), "F": ((0, -1), (1, 0))}  # (벽 쪽 방향, 벽을 따라 방향)


def decorate(cells, CW, D):
	import hq_lighting as L
	from kit_cells import DEPTH, DOORW, FRONT_T, WIDTH, door_span
	doors = {a.get_actor_label()[5:-5] for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Door_") and a.get_actor_label().endswith("_Pier")}  # 문이 있는 칸
	world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
	for a in eas.get_all_level_actors():
		if a.get_actor_label().startswith("Dec_"):
			eas.destroy_actor(a)
	room_no = 201
	made, miss = 0, 0
	for label, x0, W, kind in cells:
		fy = CW / 2 + FRONT_T
		if kind in ("single", "double") and label[:1] == "R" and label[1:].isdigit():  # 층 짓기: 라벨 = 방 번호(R201)
			room_no = int(label[1:])
		if kind in ("single", "double"):
			rng = random.Random(room_no * 7919)
			posters = list(POSTERS)
			rng.shuffle(posters)
			for face, a, z, what in SPOTS[kind]:
				dvec, tang = FACE[face]
				Dd = DEPTH[kind]
				if face in ("E", "W"):
					start = (x0 + W / 2, fy + a, z)
				else:
					start = (x0 + W * a, fy + Dd / 2, z)
				items = []
				if what == "poster":
					nm = posters.pop()
					items = [(nm, 38.0 + rng.uniform(-4, 4), 0.0, 0.0, rng.uniform(-2.5, 2.5))]
				elif what == "sheet":
					nm = rng.choice(SHEETS)
					items = [(nm, 44.0 if nm == "timetable" else 22.0, 0.0, 0.0, 0.0)]
				else:  # 폴라로이드 세 장(조금씩 비뚤게)
					pol = rng.sample(POLAROIDS, 3)
					items = [(pol[0], 10.0, -9.0, 6.0, rng.uniform(-8, 8)), (pol[1], 10.0, 4.0, 10.0, rng.uniform(-8, 8)), (pol[2], 10.0, 0.0, -9.0, rng.uniform(-8, 8))]
				wmax = max(abs(du) + w for _, w, du, _, _ in items) * 2 if len(items) > 1 else items[0][1]
				hmax = 30.0 if len(items) > 1 else items[0][1] * 1.45
				# 벽 = 아무 방 벽(R_) — 두 방 경계엔 옆 방 옆벽 모듈이 이쪽으로 튀어나와 그쪽 면이 보임(K1 동쪽 = R_K2_West, 12-01)
				spot = None
				for dz in (0.0, -25.0, 20.0):  # 그 높이에 평평한 자리가 없으면 조금 아래·위
					spot = _flat(world, (start[0], start[1], start[2] + dz), dvec, tang, wmax, hmax, "R_")
					if spot:
						break
				if spot is None:
					log(f"{room_no}호 {face} 평평한 벽 못 찾음")
					miss += 1
					continue
				(cx, cy, cz), wall = spot
				for k, (nm, w, du, dz, tilt) in enumerate(items):
					mi, ratio = _mi(nm)
					if mi is None:
						continue
					px = cx + tang[0] * du
					py = cy + tang[1] * du
					if dvec[0]:
						px = wall - dvec[0] * (0.4 + 0.05 * k)
					else:
						py = wall - dvec[1] * (0.4 + 0.05 * k)
					p = _plane(f"Dec_{label}_{face}_{nm}", (px, py, cz + dz), (-dvec[0], -dvec[1]), w, w * ratio, mi, tilt)
					L._tags(p, add=(L.DAY, L.NIGHT))  # 생활 흔적 — 리미널에서 사라짐
					made += 1
			# 문(앞 짝 복도 쪽 면) 이름표 2 · 문 위 들보 방 번호판
			da, db = door_span(x0, W, DOORW.get(label), label)
			leaf = (db - da - 14) / 2 + 2
			for k, fx in enumerate((0.30, 0.74)):
				mi, ratio = _mi(f"nametag_{room_no}_{k}")
				if mi:
					_plane(f"Dec_{label}_NameTag{k}", (da + 7 + leaf * fx, CW / 2 + 2.6, 150), (0, -1), 14.0, 14.0 * ratio, mi)
					made += 1
			mi, ratio = _mi(f"roomplate_{room_no}")
			if mi:
				_plane(f"Dec_{label}_Plate", ((da + db) / 2, CW / 2 - 0.9, 228), (0, -1), 30.0, 30.0 * ratio, mi)
				made += 1
			room_no += 1
		elif kind in ("wash", "toilet", "shower") or label in PLATES or (kind == "lounge" and label in doors):
			mi, ratio = _mi(PLATES.get(label) or {"wash": "plate_wash", "toilet": "plate_toilet", "shower": "plate_shower", "lounge": "plate_lounge"}[kind])
			if mi:
				_plane(f"Dec_{label}_Plate", (sum(door_span(x0, W, DOORW.get(label), label)) / 2, CW / 2 - 0.9, 228), (0, -1), 34.0, 34.0 * ratio, mi)
				made += 1
	log(f"벽 꾸미기 {made}장 · 자리 못 찾음 {miss}")
	snap_walls(world, cells)
	door_trims(world, cells, CW)
	curtains(world, cells, CW)


def curtains(world, cells, CW):
	"""창 커튼 = 천장 레일 + 주름 천(2단계 — 뒤 벽 면을 재서). 1차는 막대를 벽 4 cm 앞·천장 40 cm 아래에 띄웠더니 받침 없이 허공에 뜬 막대 +
	윗단이 뾰족한 커튼 모델이라 걸린 것처럼 안 보였음(사용자 12-01 두 번) → 기숙사에 흔한 천장 레일에 주름 천이 바로 매달림"""
	import hq_soft
	from kit_cells import DEPTH, _bounds
	g_ch = 300.0
	# 천 = 무늬 없는 무광 살구(hq_soft M_HQ_Fab_peach) — 면 천 텍스처는 가까이서 합판 결처럼 보여 아코디언 나무 문 같았음(12-01)
	peach = unreal.load_asset("/Game/Ext/HQ/M_HQ_Fab_peach") or unreal.load_asset("/Game/Ext/HQ/MI_HQ_Fabric_Peach")
	rail_m = unreal.load_asset("/Game/Ext/HQ/M_HQ_Rod")
	by = {}
	for a in eas.get_all_level_actors():
		by.setdefault(a.get_actor_label(), []).append(a)
	for lb in list(by):
		if "_Curtain" in lb and lb.split("_")[0] in {c[0] for c in cells}:
			for a in by[lb]:
				eas.destroy_actor(a)
	n = 0
	for label, x0, W, kind in cells:
		win = by.get(f"R_{label}_Back_win")
		if not win or peach is None:
			continue
		lo, hi = _bounds(win)
		xa, xb = lo[0] + 22, hi[0] - 22  # 창 모듈 경계 = 방 모서리라 ±5면 레일·천이 옆벽에 박혔음(검사) → 창틀 안쪽
		hits = []
		for fx in (0.15, 0.5, 0.85):
			t = _trace(world, (xa + (xb - xa) * fx, CW / 2 + DEPTH[kind] / 2, 285), (0, 1))  # 창 위 벽 — 200은 창 구멍을 지나 못 맞혔고, 60은 침대·책상에 맞아 커튼이 방 가운데 섰음(12-01)
			if t is not None and t[9] is not None and t[9].get_actor_label().startswith("R_"):
				hits.append(t[4].y)
		if not hits:
			log(f"{label} 커튼: 뒤 벽 못 찾음")
			continue
		wall = min(hits)
		yr = wall - 9.0                       # 레일·커튼 = 벽 면 9 cm 앞(창틀 덧대 앞)
		# 레일 = 천장 들보 아랫면에 나사로(위로 쏴서 가장 낮은 면) — 처음엔 천장 판 높이라 주름 천이 들보를 뚫고 들어갔음(사용자 12-01)
		tops = []
		for fx in (0.0, 0.25, 0.5, 0.75, 1.0):
			px = xa - 8 + (xb - xa + 16) * fx
			for py in (yr - 3, yr, yr + 3):
				h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(px, py, 200), unreal.Vector(px, py, 400),
					unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
				t = h.to_tuple() if h is not None else None
				if t and t[0] and not t[1]:
					tops.append(t[4].z)
		top = min(tops) if tops else g_ch + 6.0
		r = hq_soft.slab(f"{label}_Curtain_Rail", ((xa + xb) / 2, yr, top - 2.0), (xb - xa + 16, 5.0, 4.0), 0, rail_m, folder="Kit/Decor")
		# 양쪽으로 모아 둔 주름 천(창 가장자리에서 안쪽 40 cm까지) — 바닥 위 92부터 레일 바로 아래까지
		hq_soft.pleats(f"{label}_Curtain_L", (xa - 6, yr), (xa + 38, yr), 92, top - 7.0, peach, n=4, depth=4.5, step=1.2)  # 레일 아래 고리 틈 3 cm
		hq_soft.pleats(f"{label}_Curtain_R", (xb - 38, yr), (xb + 6, yr), 92, top - 7.0, peach, n=4, depth=4.5, step=1.2)
		n += 1
	log(f"커튼(천장 레일 + 주름 천) {n}곳")


def _cube(label, x0, x1, y0, y1, z0, z1, mat):
	a = eas.spawn_actor_from_object(unreal.load_asset("/Engine/BasicShapes/Cube"), unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
	a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0))
	a.static_mesh_component.set_material(0, mat)
	a.set_actor_label(label)
	a.set_folder_path("Kit/DoorIn")
	return a


def door_trims(world, cells, CW, CH=300.0):
	"""문 안쪽 마감(사용자 12-01 "방 안에서 볼 때 문이 벽에 붙었다고 해야 하나, 벽을 뚫은 건지 이상해 보여"):
	문 쪽(칸 왼쪽 절반)엔 방 쪽 벽 모듈이 없어 문 위가 들보 면(복도 쪽에 가까움)이고, 옆 벽(모듈) 면은 더 방 쪽이라 면이 어긋나 구멍처럼 보였음
	→ 옆 벽 안쪽 면을 재서 ① 문 위를 그 면까지 채움 ② 문틀 기둥·머리를 그 면까지 늘림(안쌔기) ③ 그 면에 문선(나무 테두리)"""
	from kit_cells import DOORW, WET, door_span
	doors = {a.get_actor_label()[5:-5] for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Door_") and a.get_actor_label().endswith("_Pier")}
	plaster = unreal.load_asset("/Game/Ext/HQ/MI_HQ_PlasterIvory") or unreal.load_asset("/Game/Ext/HQ/M_HQ_Plaster")
	paint = unreal.load_asset("/Game/Ext/HQ/MI_HQ_PlasterIvory") or unreal.load_asset("/Game/Ext/HQ/M_HQ_WetPaint")
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood")
	for a in eas.get_all_level_actors():
		if a.get_actor_label().startswith("DoorIn_"):
			eas.destroy_actor(a)
	n = 0
	for label, x0, W, kind in cells:
		if label not in doors or kind == "locked":  # 문이 있는 칸만(트인 휴게 빼고) — 잠긴 방은 안이 안 보여 뺌
			continue
		a, b = door_span(x0, W, DOORW.get(label), label)  # 미닫이 문 = 칸 왼쪽 절반(옆 벽에서 DOOR_IN 띄움)
		t = _trace(world, (b + 25, CW / 2 + 150, 150), (0, -1))
		if t is None or t[9] is None:
			continue
		face = t[4].y  # 옆 벽(앞벽 안쪽 모듈 또는 세면 타일) 안쪽 면
		fill = plaster if kind in ("single", "double") else paint
		y_lint, y_frame = CW / 2 + 16, CW / 2 + 19
		if face > y_lint + 0.5:
			_cube(f"DoorIn_{label}_Above", x0, b, y_lint, face, 216, CH + 6, fill)
			_cube(f"DoorIn_{label}_Pier", x0, a, y_lint, face, 0, 216, fill)  # 왼쪽 벽 기둥
		if face > y_frame + 0.5:
			for k, (p0, p1) in enumerate(((a, a + 7), (b - 7, b))):
				_cube(f"DoorIn_{label}_Jamb{k}", p0, p1, y_frame, face, 0, 208, wood)
			_cube(f"DoorIn_{label}_JambHead", a, b, y_frame, face, 200, 216, wood)
		# 문선: 양옆 세로 + 위 가로 — 문틀(y_frame)이 옆 벽 면보다 방 쪽으로 나와 있으면 문틀 면에 붙임(K1·K2: 면 135.6 < 문틀 139라 처음엔 문선이 문틀 뒤에 숨었음)
		cy = max(face, y_frame)
		for k, (p0, p1) in enumerate(((a - 8, a), (b, b + 8))):
			_cube(f"DoorIn_{label}_Casing{'LR'[k]}", p0, p1, face - 0.5, cy + 1.8, 0, 224, wood)  # 벽 면에서 방 쪽으로 1.8 cm(처음엔 면 뒤 = 벽 속에 있었음)
		_cube(f"DoorIn_{label}_CasingT", a - 8, b + 8, face - 0.5, cy + 1.8, 216, 224, wood)
		n += 1
		log(f"{label} 문 안쪽 마감: 옆 벽 면 y {face:.1f} (들보 {y_lint:.0f}에서 {face - y_lint:.1f} cm)")
	log(f"문 안쪽 마감 {n}곳")


def _gap(world, acts, d, ignore):
	"""묶음 acts의 d쪽 면에서 벽(R_·W_·Wash_)까지 거리 — 면 바로 안쪽에서 3높이 × 3자리 쏴서 가장 가까운 것"""
	from kit_cells import _bounds
	lo, hi = _bounds(acts)
	ax = 0 if d[0] else 1
	sgn = d[0] or d[1]
	face = hi[ax] if sgn > 0 else lo[ax]
	best = None
	for fz in (0.3, 0.6, 0.9):
		z = lo[2] + (hi[2] - lo[2]) * fz
		for fl in (0.2, 0.5, 0.8):
			if ax == 0:
				p = (face - sgn * 2.0, lo[1] + (hi[1] - lo[1]) * fl, z)
			else:
				p = (lo[0] + (hi[0] - lo[0]) * fl, face - sgn * 2.0, z)
			h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(*p), unreal.Vector(p[0] + d[0] * 80, p[1] + d[1] * 80, p[2]),
				unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore, unreal.DrawDebugTrace.NONE, True)
			t = h.to_tuple() if h is not None else None
			if not t or not t[0] or t[1] or t[9] is None or not t[9].get_actor_label().startswith(("R_", "W_", "Wash_")):
				continue
			dist = ((t[4].x if ax == 0 else t[4].y) - face) * sgn
			if best is None or dist < best:
				best = dist
	return best


def snap_walls(world, cells):
	"""가구를 실제 벽 면에 붙임(props.csv wall 열: -x·+x·+y …). 1단계 snap은 벽 면을 어림(칸 끝에서 20 cm)으로 잡아
	침대가 벽에서 애매하게 떨어져 있었음(사용자 12-01) → 2단계에서 선을 쏴 남은 틈만큼 밀고, 그 위·안에 놓인 것(on·fit)도 같이"""
	import kit_cells
	rows = kit_cells.load_rows()
	acts_by = {}
	for a in eas.get_all_level_actors():
		acts_by.setdefault(a.get_actor_label(), []).append(a)
	DIR = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}
	moved = 0
	for label, x0, W, kind in cells:
		mine = [r for r in rows if r["cell"] == kind]
		deps = {}
		for r in mine:
			for base in ((r.get("on") or "").strip(), (r.get("fit") or "").split(":")[0].strip()):
				if base:
					deps.setdefault(base, set()).add(r["label"])

		def group(lb):
			out, todo = [], [lb]
			seen = set()
			while todo:
				k = todo.pop()
				if k in seen:
					continue
				seen.add(k)
				out += acts_by.get(f"{label}_{k}", [])
				todo += list(deps.get(k, ()))
			return out
		jobs = list(dict.fromkeys((r["label"], (r.get("wall") or "").strip()) for r in mine if (r.get("wall") or "").strip()))  # 배치 A·B 줄은 라벨이 같음 → 한 번만
		if kind == "lounge":
			jobs += [("__TV", "-x"), ("__Micro", "-x")]
		for lb, dirs in jobs:
			if lb == "__TV":
				grp = acts_by.get(f"Lounge_{label}_TV", []) + acts_by.get(f"Lounge_{label}_TVScreen", [])
			elif lb == "__Micro":
				grp = [a for lb_, al in acts_by.items() if lb_.startswith(f"Lounge_{label}_Micro") for a in al]  # 장·전자레인지 부품·주전자 전부
			else:
				grp = group(lb)
			if not grp:
				continue
			for dn in dirs.split(";"):
				d = DIR[dn.strip()]
				gap = _gap(world, grp, d, grp)
				if gap is None or not (0.3 < gap < 60.0):
					continue
				v = unreal.Vector(d[0] * (gap - 0.3), d[1] * (gap - 0.3), 0)
				for a in grp:
					a.set_actor_location(a.get_actor_location() + v, False, False)
				moved += 1
				log(f"{label}_{lb} 벽에 붙임 {dn} {gap:.1f} cm")
	log(f"벽에 붙인 가구 {moved}번")
