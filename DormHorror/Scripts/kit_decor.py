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


def log(msg):
	unreal.log(f"[DormKitDecor] {msg}")


def _src_dir():
	return os.path.normpath(os.path.join(unreal.Paths.project_dir(), "..", "assets", "textures", "room_paper"))


def prepare():
	import hq_decor
	master = hq_decor._paper_master()
	names = list(POSTERS + SHEETS + POLAROIDS) + ["plate_wash", "plate_toilet", "plate_shower"] + [f"roomplate_{n}" for n in ROOMS] + [f"nametag_{n}_{k}" for n in ROOMS for k in range(2)]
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
	from kit_cells import DEPTH, FRONT_T, WIDTH
	world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
	for a in eas.get_all_level_actors():
		if a.get_actor_label().startswith("Dec_"):
			eas.destroy_actor(a)
	room_no = 201
	made, miss = 0, 0
	for label, x0, W, kind in cells:
		fy = CW / 2 + FRONT_T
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
			dw = W / 2
			leaf = (dw - 14) / 2 + 2
			for k, fx in enumerate((0.30, 0.74)):
				mi, ratio = _mi(f"nametag_{room_no}_{k}")
				if mi:
					_plane(f"Dec_{label}_NameTag{k}", (x0 + 7 + leaf * fx, CW / 2 + 2.6, 150), (0, -1), 14.0, 14.0 * ratio, mi)
					made += 1
			mi, ratio = _mi(f"roomplate_{room_no}")
			if mi:
				_plane(f"Dec_{label}_Plate", (x0 + dw / 2, CW / 2 - 0.9, 228), (0, -1), 30.0, 30.0 * ratio, mi)
				made += 1
			room_no += 1
		elif kind in ("wash", "toilet", "shower"):
			mi, ratio = _mi({"wash": "plate_wash", "toilet": "plate_toilet", "shower": "plate_shower"}[kind])
			if mi:
				_plane(f"Dec_{label}_Plate", (x0 + W / 4, CW / 2 - 0.9, 228), (0, -1), 34.0, 34.0 * ratio, mi)
				made += 1
	log(f"벽 꾸미기 {made}장 · 자리 못 찾음 {miss}")
	curtains(world, cells, CW)


def curtains(world, cells, CW):
	"""창 커튼 막대를 실제 뒤 벽 면에 붙이고 커튼 윗단을 막대에 걸침(2단계 — 1단계에선 벽 면을 몰라 막대가 허공에 떴고 커튼도 막대와 떨어져 보였음, 사용자 12-01)"""
	from kit_cells import DEPTH, _bounds
	by = {}
	for a in eas.get_all_level_actors():
		by.setdefault(a.get_actor_label(), []).append(a)
	n = 0
	for label, x0, W, kind in cells:
		rod = by.get(f"{label}_Curtain_Rod")
		if not rod:
			continue
		rlo, rhi = _bounds(rod)
		zr = (rlo[2] + rhi[2]) / 2
		# 막대 양끝 근처 두 곳에서 뒤 벽(+y)까지 쏴서 가까운 면
		hits = []
		for fx in (0.2, 0.5, 0.8):
			t = _trace(world, (rlo[0] + (rhi[0] - rlo[0]) * fx, CW / 2 + DEPTH[kind] / 2, zr), (0, 1))
			if t is not None:
				hits.append(t[4].y)
		if not hits:
			continue
		wall = min(hits)
		dy = (wall - 4.0) - (rlo[1] + rhi[1]) / 2  # 막대 가운데를 벽 면 4 cm 앞으로
		for a in rod:
			a.set_actor_location(a.get_actor_location() + unreal.Vector(0, dy, 0), False, False)
		for side in ("L", "R"):
			cur = by.get(f"{label}_Curtain_{side}")
			if not cur:
				continue
			clo, chi = _bounds(cur)
			d = unreal.Vector(0, (wall - 8.0) - chi[1], (rlo[2] + 1.0) - chi[2])  # 뒷면 = 벽 8 cm 앞 · 윗단 = 막대 아랫면 바로 위
			for a in cur:
				a.set_actor_location(a.get_actor_location() + d, False, False)
		n += 1
	log(f"커튼 막대 벽에 붙임 {n}곳")
