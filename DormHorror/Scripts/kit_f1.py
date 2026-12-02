"""1층 칸(배경 4단계, building-layout §14·§15·§19-2 · 평면 tools/dev/building_plan.py F1_*): 키트 방 껍데기(kit_cells.room_cell) 위에
모델이 없는 것만 직접 짓는다 — 사감실 창구 벽 · 현관 바깥문·우편함 · 세탁기·건조기 · 매점 계산대·냉동고·상품·셔터·옛 배식구·자판기 · 취사대.
모델로 놓는 가구는 data/props.csv(office·shop·laundry·kitchen·entry 줄). 좌표 = 칸 로컬(복도 +x, 방 +y, 복도 가운데 y 0) — 층 짓기가 날개째 돌림.
"""
import math
import random

import unreal

import ext_props

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
	unreal.log(f"[DormF1] {msg}")


def _m(g, name, rgb, rough=0.6, metallic=0.0):
	import hq_finish
	return hq_finish._mat(name, rgb, rough, metallic=metallic)


def _glow(name, rgb, k):
	import hq_spaces
	return hq_spaces._special_mat(name, rgb, 0.4, emissive=k)


def _cyl(g, label, x, y, z0, z1, r, mat, F, axis="z"):
	"""원기둥(엔진 Cylinder, 지름 100 · 높이 100) — axis = 기둥 방향"""
	cyl = unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder")
	h = z1 - z0
	if axis == "z":
		a = eas.spawn_actor_from_object(cyl, unreal.Vector(x, y, (z0 + z1) / 2))
		a.set_actor_scale3d(unreal.Vector(r / 50.0, r / 50.0, h / 100.0))
	else:  # y 방향으로 누움(앞을 보는 둥근 문) — z0..z1 = y 범위, (x, y=중심 높이) 대신 (x, z) 중심
		a = eas.spawn_actor_from_object(cyl, unreal.Vector(x, (z0 + z1) / 2, y), unreal.Rotator(roll=90.0, pitch=0.0, yaw=0.0))
		a.set_actor_scale3d(unreal.Vector(r / 50.0, r / 50.0, h / 100.0))
	a.static_mesh_component.set_material(0, mat)
	a.set_actor_label(label)
	a.set_folder_path(F)
	return a


# ---------------- 사감실 창구 벽(현관 홀 ↔ 사감실) ----------------
def hatch_wall(g, x, label):
	"""두 칸 사이 벽(x 선, 두께 16)을 상자로: 창구 구멍(폭 120 · 높이 95..165, 앞에서 240..360) + 받침 선반 + 미닫이 유리(반쯤 엶) + 양면 나무 징두리.
	방 옆벽 모듈 둘(현관 East·사감실 West)은 kit_cells.NO_SIDE로 빼고 이걸로 대신(§15 "창구 서쪽 벽 → 현관 홀")"""
	box, CW, CH = g["box"], g["CW"], g["CH"]
	F = f"Kit/{label}"
	plaster = g["plaster"]
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood") or plaster
	glass = g["make_color_mat"]("M_F1_HatchGlass2", (0.16, 0.19, 0.20), 0.02)  # 맑은 유리 느낌(문 젖빛 유리는 흰 판처럼 보였음)
	y0, y1 = CW / 2, CW / 2 + 550
	ha, hb, za, zb = CW / 2 + 240, CW / 2 + 360, 95, 165
	xa, xb = x - 8, x + 8
	box(f"R_{label}_Hatch_A", xa, xb, y0, ha, 0, CH + 20, plaster, F)
	box(f"R_{label}_Hatch_B", xa, xb, hb, y1, 0, CH + 20, plaster, F)
	box(f"R_{label}_Hatch_Low", xa, xb, ha, hb, 0, za, plaster, F)
	box(f"R_{label}_Hatch_High", xa, xb, ha, hb, zb, CH + 20, plaster, F)
	box(f"{label}_Hatch_Ledge", xa - 14, xb + 6, ha - 6, hb + 6, za - 3, za + 0.8, wood, F)  # 서류를 주고받는 받침(현관 쪽으로 더 나옴) — 윗면이 벽 아래 상자 윗면(za)과 같아 흰 줄이 지지직거렸음(사용자 12-02) → 0.8 cm 위
	for k, (ya, yb) in enumerate(((ha, ha + 4), (hb - 4, hb))):
		box(f"{label}_Hatch_Jamb{k}", xa - 1, xb + 1, ya, yb, za, zb, wood, F)
	box(f"{label}_Hatch_Head", xa - 1, xb + 1, ha, hb, zb - 4, zb, wood, F)
	box(f"{label}_Hatch_Glass", x + 1, x + 2, ha + 50, hb - 4, za + 2, zb - 6, glass, F)  # 유리 한 짝을 반쯤 밀어 둠
	for side, (a, b) in (("W", (xa - 1.5, xa)), ("E", (xb, xb + 1.5))):  # 양면 징두리(방 벽 모듈과 같은 높이쯤)
		box(f"{label}_Hatch_Wains{side}", a, b, y0, y1, 0, 92, wood, F)
		box(f"{label}_Hatch_Rail{side}", a - (1.5 if side == "W" else 0), b + (1.5 if side == "E" else 0), y0, y1, 90, 95, wood, F)


# ---------------- 현관 홀 ----------------
def entry_extras(g, x0, label, W):
	"""바깥문(유리 두 짝, 닫힘 = 잠금 — 점검 1) + 발판 · 우산꽂이 · 우편함(방마다 칸) — 신발장·게시판·시계는 props.csv"""
	box, CW, CH = g["box"], g["CW"], g["CH"]
	F = f"Kit/{label}"
	yb = CW / 2 + 550  # 뒤(바깥)벽 선
	a, b = x0 + W / 2 - 80, x0 + W / 2 + 80
	steel = _m(g, "M_F1_DoorSteel", (0.32, 0.33, 0.34), 0.35, 1.0)
	import hq_finish
	glass = hq_finish._mat("M_F1_EntryGlassT", (0.62, 0.70, 0.72), 0.05, opacity=0.22)  # 비치는 유리(밖 길·맞은편 동이 보임) — 불투명 회색은 흰 판처럼 막혀 보였음(5단계)
	plaster = g["plaster"]
	box(f"R_{label}_Entry_Lintel", a, b, yb - 16, yb + 2, 230, CH + 20, plaster, F)
	for k, (p0, p1) in enumerate(((a, a + 6), (b - 6, b), (x0 + W / 2 - 2, x0 + W / 2 + 2))):
		box(f"{label}_Entry_Post{k}", p0, p1, yb - 10, yb, 0, 230, steel, F)
	box(f"{label}_Entry_Head", a, b, yb - 10, yb, 222, 230, steel, F)
	for k, (p0, p1) in enumerate(((a + 6, x0 + W / 2 - 2), (x0 + W / 2 + 2, b - 6))):
		box(f"{label}_Entry_Glass{k}", p0, p1, yb - 6, yb - 4, 6, 222, glass, F)
		box(f"{label}_Entry_Kick{k}", p0, p1, yb - 7, yb - 3, 0, 22, steel, F)
		hx = (x0 + W / 2 - 9) if k == 0 else (x0 + W / 2 + 7)
		box(f"{label}_Entry_Handle{k}", hx, hx + 2, yb - 10, yb - 6, 80, 150, steel, F)  # 유리 면(yb−6)에 붙임 — 처음 4 cm 떠 있었음(검사)
	box(f"{label}_Entry_Lock", x0 + W / 2 - 6, x0 + W / 2 + 6, yb - 12, yb - 10, 100, 112, _m(g, "M_F1_Brass", (0.62, 0.50, 0.25), 0.35, 1.0), F)
	mat = _m(g, "M_F1_Mat", (0.18, 0.17, 0.16), 0.95)
	box(f"{label}_Entry_Mat", x0 + W / 2 - 70, x0 + W / 2 + 70, yb - 110, yb - 20, 0, 1.2, mat, F)
	# 바깥: 디딤돌(문 밖 한 단)
	box(f"Out_{label}_Step", a - 40, b + 40, yb + 2, yb + 60, -12, -2, _m(g, "M_F1_Concrete", (0.55, 0.54, 0.51), 0.9), F)
	# 우편함: 동쪽 벽(창구 앞쪽)
	mailbox(g, label, x0 + W - 8, CW / 2 + 52, 104, F)
	# 우산꽂이(문 옆)
	_cyl(g, f"{label}_Umbrella", b + 25, yb - 30, 0, 50, 13, _m(g, "M_F1_UmbrellaBin", (0.30, 0.34, 0.38), 0.4, 0.8), F)
	merge_group(label, [f"{label}_Mail"], "Mail", F)


def mailbox(g, label, xm, ya, za, F):
	"""아파트·기숙사식 스테인리스 우편함(앞 = −x, 벽 면 xm): 칸 4 × 4 = 201~216호. 상자 하나 + 칸 12개였던 것이 너무 밋밋했음(사용자 12-03 "퀄리티가 낮아") →
	테두리 틀 · 칸마다 살짝 나온 문짝(틈 = 어두운 뒤판이 비쳐 줄눈) · 투입구 + 위 덮개 · 방 번호 명패(kit_decor roomplate 그림) · 작은 자물쇠 · 몇 칸엔 꽂힌 전단지 · 위 덮개"""
	box = g["box"]
	steel = _m(g, "M_F1_MailSteel", (0.66, 0.67, 0.66), 0.32, 1.0)
	frame = _m(g, "M_F1_MailFrame", (0.40, 0.41, 0.41), 0.4, 1.0)
	dark = _m(g, "M_F1_MailSlot", (0.03, 0.03, 0.03), 0.7)
	chrome = _m(g, "M_F1_MailLock", (0.85, 0.85, 0.83), 0.18, 1.0)
	paper = [_m(g, f"M_F1_Flyer{k}", c, 0.85) for k, c in enumerate(((0.95, 0.93, 0.88), (0.95, 0.80, 0.30), (0.80, 0.88, 0.95)))]
	NC, NR, CWd, CHt, B, D = 4, 4, 30.0, 22.0, 3.5, 24.0
	y1, z1 = ya + NC * CWd + 2 * B, za + NR * CHt + 2 * B
	fx = xm - D  # 앞면
	box(f"{label}_MailBody", fx + 1, xm, ya, y1, za, z1, frame, F)               # 몸통(옆·위·아래 면)
	box(f"{label}_MailBack", fx + 0.6, fx + 1, ya + B, y1 - B, za + B, z1 - B, dark, F)  # 칸 사이 줄눈으로 비치는 어두운 뒤판
	for nm, a0, a1, b0, b1 in (("L", ya, ya + B, za, z1), ("R", y1 - B, y1, za, z1), ("B", ya, y1, za, za + B), ("T", ya, y1, z1 - B, z1)):
		box(f"{label}_MailRim{nm}", fx, fx + 1, a0, a1, b0, b1, steel, F)       # 앞 테두리
	box(f"{label}_MailCap", fx - 1.2, xm, ya - 1.2, y1 + 1.2, z1, z1 + 1.6, frame, F)  # 위 덮개(살짝 나옴)
	import kit_decor
	rng = random.Random(7)
	flyers = set(rng.sample(range(NC * NR), 4))
	for r in range(NR):
		for c in range(NC):
			k = r * NC + c
			room = 201 + (NR - 1 - r) * NC + c  # 위 왼쪽 = 201
			cy0, cz0 = ya + B + c * CWd, za + B + r * CHt
			a0, a1, b0, b1 = cy0 + 0.5, cy0 + CWd - 0.5, cz0 + 0.5, cz0 + CHt - 0.5
			box(f"{label}_MailDoor{k}", fx - 0.4, fx + 0.6, a0, a1, b0, b1, steel, F)
			sa, sb = a0 + 4, a1 - 4
			box(f"{label}_MailSlot{k}", fx - 0.5, fx, sa, sb, b1 - 6.0, b1 - 4.2, dark, F)          # 투입구
			box(f"{label}_MailLip{k}", fx - 1.4, fx - 0.4, sa - 0.5, sb + 0.5, b1 - 4.2, b1 - 3.4, frame, F)  # 투입구 위 덮개
			lx = a1 - 5
			box(f"{label}_MailLock{k}", fx - 1.2, fx - 0.4, lx - 1.0, lx + 1.0, b0 + 3.0, b0 + 5.0, chrome, F)
			box(f"{label}_MailKey{k}", fx - 1.3, fx - 1.2, lx - 0.2, lx + 0.2, b0 + 3.4, b0 + 4.6, dark, F)
			mi, ratio = kit_decor._mi(f"roomplate_{room}")
			if mi:
				pw = 11.0
				ph = min(6.0, pw * ratio)
				kit_decor._plane(f"{label}_MailPlate{k}", (fx - 0.45, a0 + 3 + pw / 2, b0 + 3 + ph / 2), (-1, 0, 0), pw, ph, mi).set_folder_path(F)
			if k in flyers:  # 꽂힌 전단지(투입구에서 비스듬히 나옴)
				fl = eas.spawn_actor_from_object(g["CUBE"], unreal.Vector(fx - 2.5, (sa + sb) / 2, b1 - 3.0), unreal.Rotator(roll=0.0, pitch=-35.0, yaw=rng.uniform(-6, 6)))
				fl.set_actor_scale3d(unreal.Vector(0.07, (sb - sa - 3) / 100.0, 0.002))
				fl.static_mesh_component.set_material(0, paper[k % len(paper)])
				fl.set_actor_label(f"{label}_MailFlyer{k}")
				fl.set_folder_path(F)
	return (fx, xm, ya, y1, za, z1)


SHELF_LEVELS = (0.27, 0.52, 0.77)  # 철제 선반(steel_frame_shelves_01) 판 높이 비율 — 매점 상품으로 맞춰 봄


def _bounds_of(label):
	"""라벨이 label인(또는 label_로 시작하는) 액터들의 경계 — 가구 표로 놓은 모델 자리를 재려고"""
	lo, hi = [1e9] * 3, [-1e9] * 3
	ok = False
	for a in eas.get_all_level_actors():
		lb = a.get_actor_label()
		if lb == label or lb.startswith(label + "_"):
			o, e = a.get_actor_bounds(False)
			for i, (c, h) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
				lo[i] = min(lo[i], c - h)
				hi[i] = max(hi[i], c + h)
			ok = True
	return (lo, hi) if ok else (None, None)


def _rotate(acts, cx, cy, yaw):
	"""액터 묶음을 (cx, cy) 축으로 yaw만큼 돌림(만든 방향 +x → 원하는 방향)"""
	a_ = math.radians(yaw)
	for a in acts:
		l = a.get_actor_location()
		dx, dy = l.x - cx, l.y - cy
		a.set_actor_location(unreal.Vector(cx + dx * math.cos(a_) - dy * math.sin(a_), cy + dx * math.sin(a_) + dy * math.cos(a_), l.z), False, False)
		r = a.get_actor_rotation()
		a.set_actor_rotation(unreal.Rotator(roll=r.roll, pitch=r.pitch, yaw=r.yaw + yaw), False)


def _goods(g, label, F, shelves, seed):
	"""진열대(철제 선반 모델) 판마다 상품(색 상자 — 과자·라면·생필품). 선반 실제 경계에서 판 높이·긴 쪽을 잼 → 선반을 옮겨도 안 뜸
	(처음엔 고정 좌표라 선반을 옮기자 상품이 허공에 떴음 — 사용자 12-02)"""
	box = g["box"]
	rng = random.Random(seed)
	pal = ((0.85, 0.20, 0.18), (0.95, 0.75, 0.15), (0.20, 0.45, 0.80), (0.95, 0.95, 0.92), (0.30, 0.65, 0.35), (0.90, 0.45, 0.65), (0.55, 0.35, 0.20))
	mats = [_m(g, f"M_F1_Goods{k}", c, 0.55) for k, c in enumerate(pal)]
	n = 0
	for sh in shelves:
		lo, hi = _bounds_of(sh)
		if lo is None:
			continue
		along_x = (hi[0] - lo[0]) >= (hi[1] - lo[1])
		a0, a1 = (lo[0], hi[0]) if along_x else (lo[1], hi[1])
		b0, b1 = (lo[1], hi[1]) if along_x else (lo[0], hi[0])
		bc = (b0 + b1) / 2
		for lv in SHELF_LEVELS:
			z = lo[2] + (hi[2] - lo[2]) * lv + 1.0
			t = a0 + 4
			while t < a1 - 10:
				w = rng.uniform(7, 15)
				d = min(rng.uniform(9, 16), (b1 - b0) - 8)
				hh = rng.uniform(9, (hi[2] - lo[2]) * 0.18)
				if t + w > a1 - 4:
					break
				if along_x:
					box(f"{label}_Goods{n}", t, t + w, bc - d / 2, bc + d / 2, z, z + hh, mats[rng.randrange(len(mats))], F)
				else:
					box(f"{label}_Goods{n}", bc - d / 2, bc + d / 2, t, t + w, z, z + hh, mats[rng.randrange(len(mats))], F)
				t += w + rng.uniform(0.6, 2.5)
				n += 1
	return n


def merge_group(label, prefixes, name, F):
	"""작은 물건(상품·책·열쇠·택배 …)을 칸마다 한 덩어리로 합침 — 하나하나 따로면 물체 수가 늘어 휴게실 20 fps까지 떨어졌음(12-02).
	충돌은 합친 모양 그대로(Complex as Simple) — 매대에 막히고 통로는 지나감. 합친 메시 = /Game/Kit/Merged/SM_<라벨>_<이름>"""
	eal = unreal.EditorAssetLibrary
	acts = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.StaticMeshActor) and a.get_actor_label().startswith(tuple(prefixes))]
	if len(acts) < 2:
		return None
	path = f"/Game/Kit/Merged/SM_{label}_{name}"
	if eal.does_asset_exist(path):
		eal.delete_asset(path)
	sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
	o = unreal.MergeStaticMeshActorsOptions()
	o.set_editor_property("base_package_name", path)
	o.set_editor_property("destroy_source_actors", True)
	o.set_editor_property("spawn_merged_actor", True)
	o.set_editor_property("new_actor_label", f"{label}_Merged_{name}")
	ms = o.get_editor_property("mesh_merging_settings")
	ms.set_editor_property("merge_materials", False)
	ms.set_editor_property("merge_physics_data", True)
	ms.set_editor_property("generate_light_map_uv", False)
	o.set_editor_property("mesh_merging_settings", ms)
	sub.merge_static_mesh_actors(acts, o)
	out = None
	for a in eas.get_all_level_actors():
		if a.get_actor_label() == f"{label}_Merged_{name}":
			out = a
			a.set_folder_path(F)
			sm = a.static_mesh_component.static_mesh
			bs = sm.get_editor_property("body_setup")
			if bs:
				bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
			eal.save_loaded_asset(sm)
	log(f"{label}: {name} {len(acts)}개 → 한 덩어리" + ("" if out else " (실패)"))
	return out


# ---------------- 사감실 ----------------
def office_extras(g, x0, label, W):
	"""열쇠함(방마다 고리 + 마스터키 + 맞는 게 없는 열쇠 하나, §19-2) · 내선 전화 · 바닥 택배 더미"""
	box, CW = g["box"], g["CW"]
	F = f"Kit/{label}"
	fy = CW / 2 + 18
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood") or g["plaster"]
	brass = _m(g, "M_F1_Brass", (0.62, 0.50, 0.25), 0.35, 1.0)
	# 열쇠함: 서쪽 벽(창구 앞쪽, 앞에서 110..190), 높이 140..200
	xk, ya = x0 + 10, fy + 100
	box(f"{label}_KeyBox", xk, xk + 8, ya, ya + 80, 135, 205, wood, F)
	box(f"{label}_KeyBox_Back", xk + 8, xk + 8.5, ya + 4, ya + 76, 139, 201, _m(g, "M_F1_KeyFelt", (0.15, 0.22, 0.18), 0.95), F)
	rng = random.Random(1979)
	for r in range(4):
		for c in range(6):
			y = ya + 10 + c * 12
			z = 192 - r * 15
			box(f"{label}_KeyHook{r}{c}", xk + 8.5, xk + 11, y - 0.4, y + 0.4, z - 0.4, z + 0.4, brass, F)
			if rng.random() < 0.8:  # 걸린 열쇠(몇 개는 빔 — 외출·분실)
				box(f"{label}_Key{r}{c}", xk + 10, xk + 10.6, y - 1.0, y + 1.0, z - 7, z - 0.5, brass, F)
	# 내선 전화(책상 끝)
	dark = _m(g, "M_F1_Phone", (0.12, 0.12, 0.13), 0.4)
	dlo, dhi = _bounds_of(f"{label}_Desk")  # 책상 실제 경계 — 처음엔 고정 좌표라 반쯤 책상 밖 허공에 떠 있었음(사용자 12-02)
	if dlo is not None:
		px1, py0, pz = dhi[0] - 10, dlo[1] + 14, dhi[2]
		box(f"{label}_Phone", px1 - 22, px1, py0, py0 + 20, pz, pz + 7, dark, F)
		box(f"{label}_PhoneHandset", px1 - 24, px1 + 1, py0 + 2, py0 + 8, pz + 7, pz + 10, dark, F)
	# 밤 = 책상 스탠드 하나 켜 둠(사감실 = 순찰 출발·복귀점, 밤에도 불 켜진 안전지대 — 처음엔 밤에 완전히 깜깜했음)
	import hq_lighting as L
	L._point(f"Night_DeskLamp_{label}", (x0 + 55, fy + 385, 125), 12.0, (1.0, 0.78, 0.52), 650.0, src=3.0)
	# 택배 보관 선반(props Shelf1·2) 위 상자 — 선반 실제 자리(경계)에서 판 높이를 재서 올림 + 테이프·송장(처음엔 민짜 큰 상자)
	parcel = _m(g, "M_F1_Parcel", (0.62, 0.47, 0.30), 0.9)
	tape = _m(g, "M_F1_Tape", (0.80, 0.72, 0.52), 0.6)
	labelm = _m(g, "M_F1_Label", (0.93, 0.93, 0.90), 0.7)
	rng = random.Random(15)
	n = 0
	for sh in (f"{label}_Shelf1", f"{label}_Shelf2"):
		lo, hi = _bounds_of(sh)
		if lo is None:
			continue
		for lv in SHELF_LEVELS:
			z = lo[2] + (hi[2] - lo[2]) * lv + 1.0
			y = lo[1] + 4
			while y < hi[1] - 26:
				w, d, h = rng.uniform(20, 32), rng.uniform(22, min(34, hi[0] - lo[0] - 6)), rng.uniform(12, 26)
				if y + w > hi[1] - 4:
					break
				if rng.random() < 0.8:
					xa = lo[0] + 3
					if ext_props.parcel(g, f"{label}_ShelfParcel{n}", xa, xa + d, y, y + w, z, h, F, rng):  # 받은 상자 모델(송장·테이프 그림 있음)
						n += 1
						y += w + 3
						continue
					box(f"{label}_ShelfParcel{n}", xa, xa + d, y, y + w, z, z + h, parcel, F)
					box(f"{label}_ShelfParcelTape{n}", xa - 0.2, xa + d + 0.2, y + w / 2 - 2.5, y + w / 2 + 2.5, z + h - 0.1, z + h + 0.25, tape, F)
					box(f"{label}_ShelfParcelLabel{n}", xa - 0.3, xa, y + 4, y + min(w - 4, 14), z + 4, z + min(h - 2, 12), labelm, F)  # 송장(방 쪽 면)
					n += 1
				y += w + 3
	# 바닥 택배 더미(선반 옆)
	parcel = _m(g, "M_F1_Parcel", (0.62, 0.47, 0.30), 0.9)
	tape = _m(g, "M_F1_Tape", (0.80, 0.72, 0.52), 0.6)
	ztop = 0.0
	for k, (dx, dy, w, d, h, z) in enumerate(((0, 0, 44, 34, 30, 0), (4, 2, 36, 28, 24, 30), (50, -4, 30, 30, 22, 0))):
		xa, yb0 = x0 + W - 150 + dx, fy + 20 + dy  # 앞벽 동쪽 구석(처음 선반 옆은 간이침대와 겹쳤음)
		if k == 1:
			z = ztop  # 아래 상자 실제 윗면(받은 모델은 크기가 달라 30 고정이면 떴음 — 사용자 12-02)
		pa = ext_props.parcel(g, f"{label}_ParcelP{k}", xa, xa + w, yb0, yb0 + d, z, h + 6, F, rng)
		if pa:
			if k == 0:
				ztop = ext_props._bounds(pa)[1][2]
			continue
		if k == 0:
			ztop = z + h
		box(f"{label}_ParcelP{k}", xa, xa + w, yb0, yb0 + d, z, z + h, parcel, F)
		box(f"{label}_ParcelPTape{k}", xa + w / 2 - 3, xa + w / 2 + 3, yb0 - 0.2, yb0 + d + 0.2, z + h - 0.1, z + h + 0.2, tape, F)
	merge_group(label, [f"{label}_Key"], "Keys", F)
	merge_group(label, [f"{label}_ShelfParcel", f"{label}_ParcelP"], "Parcels", F)


# ---------------- 세탁실 ----------------
def laundry_extras(g, x0, label, W):
	"""세탁실(building-layout §29 배치도): 뒤 창 아래 통돌이 4 · 동쪽 벽 드럼 세탁기 + 건조기(위) 2벌 · 가운데 접이식 탁자 + 바구니 ·
	앞 동쪽 구석 분실물 상자 · 세제 선반 위 세제 통. 스위치 함·게시판·선반·바구니 하나는 props.csv"""
	box, CW = g["box"], g["CW"]
	F = f"Kit/{label}"
	fy = CW / 2 + 18
	white = _m(g, "M_F1_Appliance", (0.88, 0.88, 0.86), 0.35)
	panel = _m(g, "M_F1_AppPanel", (0.72, 0.73, 0.74), 0.3, 0.3)
	dark = _m(g, "M_F1_AppGlass", (0.06, 0.07, 0.08), 0.08)
	chrome = _m(g, "M_F1_Chrome", (0.75, 0.76, 0.78), 0.15, 1.0)
	disp = _glow("M_F1_AppDisplay", (0.30, 0.95, 0.60), 2.5)
	cyl = unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder")
	yb = fy + 532 - 12  # 뒤벽 안쪽(징두리 앞)
	for i in range(4):  # 통돌이(위 뚜껑 + 뒤 조작판 + 카드 대는 곳)
		cx = x0 + 236 + i * 68
		if ext_props.topwasher(g, f"{label}_Washer{i}_M", cx, yb, F):  # 받은 모델(뒤 다이얼 판 통돌이, 12-02)
			continue
		a, b = cx - 31, cx + 31
		box(f"{label}_Washer{i}", a, b, yb - 64, yb, 0, 88, white, F)
		box(f"{label}_Washer{i}_Base", a + 1, b - 1, yb - 63, yb - 1, 0, 6, panel, F)
		box(f"{label}_Washer{i}_Lid", a + 3, b - 3, yb - 60, yb - 18, 88, 90, white, F)
		box(f"{label}_Washer{i}_LidGlass", a + 9, b - 9, yb - 54, yb - 24, 90, 90.6, dark, F)
		box(f"{label}_Washer{i}_Back", a, b, yb - 16, yb, 88, 104, panel, F)
		box(f"{label}_Washer{i}_Display", cx - 7, cx + 7, yb - 16.4, yb - 16, 96, 101, disp, F)
		_cyl(g, f"{label}_Washer{i}_Knob", cx + 18, 98, yb - 19, yb - 16, 3.0, chrome, F, axis="y")
		box(f"{label}_Washer{i}_Card", cx - 24, cx - 14, yb - 16.4, yb - 16, 93, 99, chrome, F)
	for i in range(3):  # 동쪽 벽: 드럼 세탁기(아래) + 건조기(위) 3벌, 앞 = −x (사용자 12-02 "위아래 크기 맞추고 6개로")
		cy = fy + 140 + i * 78
		xa = x0 + W - 12 - 64
		wa = ext_props.washer(g, f"{label}_Stack{i}_WasherM", x0 + W - 14, cy, 0, F, h=85.0)  # 받은 모델(낡은 드럼 세탁기) — 건조기도 같은 모양 · 뒤 = 벽
		if wa:
			ext_props.washer(g, f"{label}_Stack{i}_DryerM", x0 + W - 14, cy, ext_props._bounds(wa)[1][2] + 0.5, F, h=85.0)  # 같은 크기로 바로 위
			continue
		for z0, hgt, nm in ((0, 85, "Washer"), (86, 72, "Dryer")):
			box(f"{label}_Stack{i}_{nm}", xa, xa + 64, cy - 32, cy + 32, z0, z0 + hgt, white, F)
			box(f"{label}_Stack{i}_{nm}_Panel", xa - 0.6, xa, cy - 31, cy + 31, z0 + hgt - 14, z0 + hgt - 2, panel, F)
			box(f"{label}_Stack{i}_{nm}_Display", xa - 1.0, xa - 0.6, cy - 6, cy + 6, z0 + hgt - 11, z0 + hgt - 5, disp, F)
			dz = z0 + (hgt - 14) / 2
			for nm2, r, th, m in (("Ring", 23, 2.0, chrome), ("Glass", 18, 2.6, dark)):
				d = eas.spawn_actor_from_object(cyl, unreal.Vector(xa - th / 2, cy, dz), unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
				d.set_actor_scale3d(unreal.Vector(r / 50.0, r / 50.0, th / 100.0))
				d.static_mesh_component.set_material(0, m)
				d.set_actor_label(f"{label}_Stack{i}_{nm}_{nm2}")
				d.set_folder_path(F)
	# 접이식 탁자(빨래 개는 곳) + 바구니
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood") or white
	iron = _m(g, "M_F1_TableLeg", (0.25, 0.26, 0.27), 0.4, 0.8)
	ta, tb, tc, td = x0 + 220, x0 + 350, fy + 210, fy + 280
	box(f"{label}_FoldTable", ta, tb, tc, td, 82, 85, wood, F)
	for k, (lx, ly) in enumerate(((ta + 6, tc + 6), (tb - 6, tc + 6), (ta + 6, td - 6), (tb - 6, td - 6))):
		box(f"{label}_FoldTableLeg{k}", lx - 1.5, lx + 1.5, ly - 1.5, ly + 1.5, 0, 82, iron, F)
	bk = g["ext"]("sf_laundry_basket")
	if bk:
		g["put"](bk, ta + 40, (tc + td) / 2, 85, 15, f"{label}_TableBasket", h=30, folder=F)
	# 전기 함: 문이 열린 채 들어 있는 모델 → 닫고 벽 면에 붙임(처음엔 몸통이 벽 속, 문만 튀어나옴 — 사용자 12-02)
	pa = [a for a in eas.get_all_level_actors() if a.get_actor_label() == f"{label}_Panel"]
	if pa:
		ext_props.close_panel_door(pa, x0 + 10)
	# 세탁 카드 충전기는 뺌(사용자 12-02 "키오스크는 빼, 없어도 돼" — 상자 쌓은 모양이 무엇인지 안 보였음)
	# 분실물 상자(앞 동쪽 구석)
	parcel = _m(g, "M_F1_Parcel", (0.62, 0.47, 0.30), 0.9)
	bx, by = x0 + W - 80, fy + 20
	box(f"{label}_LostFound", bx, bx + 48, by, by + 36, 0, 34, parcel, F)
	box(f"{label}_LostFoundIn", bx + 2, bx + 46, by + 2, by + 34, 30, 34.4, _m(g, "M_F1_Cloth", (0.45, 0.30, 0.40), 0.95), F)
	# 세제 통(세제 선반 위) — 선반 실제 경계에서
	lo, hi = _bounds_of(f"{label}_Shelf")
	if lo is not None:
		cols = ((0.20, 0.45, 0.85), (0.95, 0.55, 0.20), (0.30, 0.70, 0.40), (0.90, 0.90, 0.92))
		for k in range(4):
			cx_, cy_ = (lo[0] + hi[0]) / 2, lo[1] + 30 + k * 45
			if ext_props.bottle(g, f"{label}_DetergentM{k}", k, cx_, cy_, hi[2] - 3.5, 180.0 + k * 25, F):  # 선반 윗면 = 경계 −3.5(위에 솟은 칸막이 살 — 경계 위에 두면 떴음, 사용자 12-02)
				continue
			_cyl(g, f"{label}_Detergent{k}", cx_, cy_, hi[2], hi[2] + 26, 7, _m(g, f"M_F1_Det{k}", cols[k], 0.4), F)
			_cyl(g, f"{label}_DetergentCap{k}", cx_, cy_, hi[2] + 26, hi[2] + 30, 2.8, _m(g, "M_F1_Cap", (0.95, 0.95, 0.95), 0.4), F)


# ---------------- 매대(곤돌라) — 직접 만듦 ----------------
def gondola(g, label, a0, a1, c, F, along="x", sides=(1, -1), h=150.0, depth=36.0, seed=0, endcaps=False, cats=None):
	"""편의점 매대: 받침 + 가운데 등판(타공판) + 판 4단(양면이면 양쪽) + 판 앞 가격표 띠 + 90 cm마다 기둥 + 상품.
	along = 긴 쪽 축("x"|"y") · a0..a1 = 긴 쪽 범위 · c = 등판 가운데(짧은 쪽 좌표) · sides = 상품을 놓는 쪽(+1 = 짧은 축 +쪽)
	실제 편의점 곤돌라: 모듈 90~120 cm · 가운데 매대 높이 135~150 · 벽 매대 180 · 한쪽 깊이 30~45 (사용자 12-02 "매대 두 줄, 실제 편의점처럼")
	cats = 받은 상품 모델 종류(ext_props._pool: snack·drink·cup·grocery) — 있으면 색 상자 대신 실제 상품을 앞 가장자리에 줄지어(사용자 12-02 "상품 묶음 포함해서 받아")"""
	box = g["box"]
	frame = _m(g, "M_F1_Gondola", (0.90, 0.90, 0.88), 0.45, 0.3)
	base = _m(g, "M_F1_GondolaBase", (0.30, 0.31, 0.32), 0.5, 0.3)
	peg = _m(g, "M_F1_Pegboard", (0.80, 0.81, 0.80), 0.6)
	tag = _m(g, "M_F1_PriceTag", (0.98, 0.85, 0.20), 0.5)
	pal = ((0.85, 0.20, 0.18), (0.95, 0.75, 0.15), (0.20, 0.45, 0.80), (0.95, 0.95, 0.92), (0.30, 0.65, 0.35), (0.90, 0.45, 0.65), (0.55, 0.35, 0.20), (0.15, 0.15, 0.18))
	mats = [_m(g, f"M_F1_Goods{k}", col, 0.55) for k, col in enumerate(pal)]
	rng = random.Random(seed)
	cyl = unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder")

	def b(nm, s0, s1, t0, t1, z0, z1, m):  # s = 긴 축, t = 짧은 축
		if along == "x":
			box(nm, s0, s1, t0, t1, z0, z1, m, F)
		else:
			box(nm, t0, t1, s0, s1, z0, z1, m, F)

	levels = [h * k for k in (0.12, 0.36, 0.60, 0.84)]
	t_lo = c - (depth if -1 in sides else 2.0)
	t_hi = c + (depth if 1 in sides else 2.0)
	b(f"{label}_Base", a0, a1, t_lo, t_hi, 0, 10, base)
	b(f"{label}_Back", a0, a1, c - 2, c + 2, 10, h, peg)
	b(f"{label}_Top", a0, a1, c - 3, c + 3, h, h + 3, frame)
	nmod = max(1, round((a1 - a0) / 90.0))
	for k in range(nmod + 1):
		s = a0 + (a1 - a0) * k / nmod
		b(f"{label}_Post{k}", s - 1.5, s + 1.5, c - 3, c + 3, 0, h + 3, frame)
	n = 0
	for sd in sides:
		t_in, t_out = (c + 2, c + depth) if sd > 0 else (c - depth, c - 2)
		for li, z in enumerate(levels):
			b(f"{label}_S{sd}_Shelf{li}", a0, a1, t_in, t_out, z - 1.5, z, frame)
			tf = t_out if sd > 0 else t_in  # 앞 가장자리
			b(f"{label}_S{sd}_Tag{li}", a0, a1, tf - 0.4 if sd > 0 else tf, tf if sd > 0 else tf + 0.4, z - 5, z - 0.5, tag)
			zmax = (levels[li + 1] - z - 6) if li + 1 < len(levels) else 26
			if cats and ext_props.have_goods(g):
				n = ext_props.shelf_goods(g, label, n, along, a0, a1, tf, sd, z, zmax, depth - 4, cats, rng, F)
				continue
			s = a0 + 3
			while s < a1 - 8:
				w = rng.uniform(6, 14)
				if s + w > a1 - 3:
					break
				hh = rng.uniform(8, max(9, zmax))
				m = mats[rng.randrange(len(mats))]
				dd = depth - 8
				t0 = t_in + 2 if sd > 0 else t_out - 2 - dd
				t1 = t0 + dd
				if rng.random() < 0.3:  # 병·캔(원기둥 줄)
					r = min(w / 2, 4.0)
					for q in range(int(dd // (2 * r + 1))):
						tc = t0 + r + q * (2 * r + 1)
						px, py = (s + r, tc) if along == "x" else (tc, s + r)
						a = eas.spawn_actor_from_object(cyl, unreal.Vector(px, py, z + hh / 2))
						a.set_actor_scale3d(unreal.Vector(r / 50.0, r / 50.0, hh / 100.0))
						a.static_mesh_component.set_material(0, m)
						a.set_actor_label(f"{label}_Goods{n}_{q}")
						a.set_folder_path(F)
					s += 2 * r + 1.0
				else:
					b(f"{label}_Goods{n}", s, s + w, t0, t1, z, z + hh, m)
					s += w + rng.uniform(0.5, 2.0)
				n += 1
	if endcaps:  # 끝 매대(엔드 — 행사·신상품): 짧은 3단, 앞 = 긴 축 바깥 · True = 양 끝, (0,) = a0 쪽만
		for e, (ea, eb) in enumerate(((a0 - 30, a0), (a1, a1 + 30))):
			if endcaps is not True and e not in endcaps:
				continue
			b(f"{label}_End{e}_Side", ea, eb, t_lo, t_hi, 0, 10, base)
			for li, z in enumerate(levels[:3]):
				b(f"{label}_End{e}_Shelf{li}", ea, eb, t_lo, t_hi, z - 1.5, z, frame)
				if cats and ext_props.have_goods(g):  # 끝 매대 = 봉지 과자(행사) · 앞 = 긴 축 바깥
					n = ext_props.shelf_goods(g, f"{label}_End{e}", n, "y" if along == "x" else "x", t_lo, t_hi, ea if e == 0 else eb,
						-1 if e == 0 else 1, z, (levels[li + 1] - z - 6), 26, ("snack",), rng, F)
					continue
				tq = t_lo + 3
				while tq < t_hi - 10:
					w = rng.uniform(8, 14)
					hh = rng.uniform(8, 20)
					b(f"{label}_End{e}_Goods{n}", ea + 4, eb - 4, tq, tq + w, z, z + hh, mats[rng.randrange(len(mats))])
					tq += w + 1.5
					n += 1
			b(f"{label}_End{e}_Sign", ea + (0 if e else 26), ea + (4 if e else 30), t_lo + 10, t_hi - 10, h - 25, h - 5, tag)
	return n


# ---------------- 매점 v4 ----------------
def shop_extras(g, x0, label, W):
	"""매점 v4(사용자 12-02 걸어 보기 "문이 너무 구석 · 음료 쇼케이스가 저렇게 있으면 안 열림", building-layout §29):
	문 = 복도 쪽 벽 가운데(build_dorm.DOOR_AT) → 문 동쪽 옆 계산대(앞벽과 나란히, 점원은 앞벽 쪽) + 앞 1 m 냉동고 ·
	서쪽 벽 = 음료장 6(유리문이 동쪽 — 앞 1 m는 비움) · 서쪽 반 = 양면 매대 두 줄(앞뒤 방향, 앞 끝 매대) ·
	동쪽 반 = 가운데 섬 매대 + 동쪽 벽 컵라면 매대 + 뒤 구석 온수기 · 앞벽 동쪽 = 도시락 냉장(열림) · 창가 바 · 장바구니 · 옛 배식구 · 셔터
	(자판기는 층 휴게실로 옮김 — kit_cells.lounge_extras)"""
	box, CW = g["box"], g["CW"]
	F = f"Kit/{label}"
	fy = CW / 2 + 18
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood") or g["plaster"]
	white = _m(g, "M_F1_Appliance", (0.88, 0.88, 0.86), 0.35)
	dark = _m(g, "M_F1_AppGlass", (0.06, 0.07, 0.08), 0.08)
	steel = _m(g, "M_F1_DoorSteel", (0.32, 0.33, 0.34), 0.35, 1.0)
	counter = _m(g, "M_F1_Counter", (0.80, 0.78, 0.72), 0.5)
	from kit_cells import DOORW, door_span
	da, db = door_span(x0, W, DOORW.get(label), label)
	# 계산대(문 동쪽 옆, 앞벽과 나란히 · 점원은 앞벽 쪽, 동쪽 끝으로 드나듦) — 뒤 진열대는 뺌(점원 자리가 47 cm라 너무 좁았음 — 사용자 12-03)
	ca, cb = db + 25, db + 205
	box(f"{label}_Counter", ca, cb, fy + 75, fy + 135, 0, 92, wood, F)
	box(f"{label}_CounterTop", ca - 3, cb + 3, fy + 72, fy + 138, 92, 96, counter, F)
	box(f"{label}_Register", ca + 40, ca + 76, fy + 83, fy + 115, 96, 112, _m(g, "M_F1_Register", (0.20, 0.21, 0.22), 0.4), F)
	box(f"{label}_RegisterScreen", ca + 44, ca + 72, fy + 82.4, fy + 83, 104, 111, _glow("M_F1_RegScreen", (0.40, 0.80, 1.0), 1.5), F)
	box(f"{label}_CardReader", ca + 90, ca + 102, fy + 105, fy + 125, 96, 100, dark, F)
	n = 0
	# 아이스크림 냉동고(계산대 앞 1 m)
	fa, fb = ca + 30, ca + 150
	icecols = ((0.95, 0.85, 0.55), (0.55, 0.80, 0.95), (0.95, 0.55, 0.65))
	rng = random.Random(610)
	fz, inner = ext_props.icefreezer(g, label, fa, fb, fy + 240, fy + 310, F)  # 받은 모델(유리 미닫이) — 7up 그림판·사람 모형 뺌
	if fz and inner:  # 아이스크림 = 안쪽 통 위쪽에 깔림(유리 밑 12 cm) + 그 밑 채움
		(ilo, ihi) = inner
		zt = ihi[2] - 12
		box(f"{label}_IceFill", ilo[0] + 2, ihi[0] - 2, ilo[1] + 2, ihi[1] - 2, zt - 20, zt, _m(g, "M_F1_IceFill", (0.85, 0.88, 0.92), 0.6), F)
		nx, ny = max(1, int((ihi[0] - ilo[0] - 4) // 15)), max(1, int((ihi[1] - ilo[1] - 4) // 21))
		for k in range(nx * ny):
			x, y = ilo[0] + 3 + (k % nx) * 15, ilo[1] + 3 + (k // nx) * 21
			box(f"{label}_IceCream{k}", x, x + 13, y, y + 18, zt, zt + rng.uniform(5, 9), _m(g, f"M_F1_Ice{k % 3}", icecols[k % 3], 0.5), F)
	elif not fz:
		box(f"{label}_Freezer", fa, fb, fy + 240, fy + 310, 0, 84, white, F)
		box(f"{label}_FreezerGlass", fa + 6, fb - 6, fy + 246, fy + 304, 84, 85, dark, F)
		for k in range(12):
			x, y = fa + 10 + (k % 6) * 17, fy + 254 + (k // 6) * 22
			box(f"{label}_IceCream{k}", x, x + 13, y, y + 18, 70, 70 + rng.uniform(6, 11), _m(g, f"M_F1_Ice{k % 3}", icecols[k % 3], 0.5), F)
	# 서쪽 반: 양면 매대 두 줄(앞뒤 방향) — 음료장(서쪽 벽, 앞면 x ≈ 93)과 1.07 m · 두 줄 사이 1.25 m · 문 쪽 줄 끝은 문틀(da)에서 30 cm
	# 앞 끝 매대(엔드) = 앞 통로 쪽 · 뒤 끝 = 창가 바 의자와 0.9 m
	n += gondola(g, f"{label}_RowA", fy + 170, fy + 360, x0 + 240, F, along="y", sides=(1, -1), h=145.0, depth=40.0, seed=21, endcaps=(0,), cats=("snack", "grocery"))
	n += gondola(g, f"{label}_RowB", fy + 170, fy + 360, da - 70, F, along="y", sides=(1, -1), h=145.0, depth=40.0, seed=22, endcaps=(0,), cats=("cup", "snack", "drink"))
	# 동쪽 반: 가운데 섬 매대(생필품·음료) + 동쪽 벽 컵라면 낮은 매대
	n += gondola(g, f"{label}_WallW", fy + 190, fy + 380, x0 + 1010, F, along="y", sides=(1, -1), h=150.0, depth=36.0, seed=23, cats=("grocery", "drink"))
	n += gondola(g, f"{label}_Noodle", fy + 150, fy + 400, x0 + W - 18, F, along="y", sides=(-1,), h=120.0, depth=34.0, seed=24, cats=("cup",))
	# 앞벽 동쪽: 도시락 냉장(열린 진열장) — 계산대 뒤 드나드는 틈 90 cm
	oc = _m(g, "M_F1_OpenCooler", (0.92, 0.93, 0.94), 0.35)
	ox0, ox1 = cb + 90, min(cb + 280, x0 + W - 16)
	# 열린 냉장 진열장 = 껍데기(등판·옆판·위 덮개·아래 받침) + 안쪽 빛 등판 + 칸 — 처음엔 통짜 상자라 칸·도시락이 몸통 속에 묻혔음(12-02 가까이 찍기)
	box(f"{label}_OpenCooler_Back", ox0, ox1, fy + 2, fy + 12, 0, 190, oc, F)
	box(f"{label}_OpenCooler_In", ox0 + 4, ox1 - 4, fy + 12, fy + 13, 20, 175, _glow("M_F1_CoolerLight", (0.90, 0.95, 1.0), 1.2), F)
	for k, (p0, p1) in enumerate(((ox0, ox0 + 4), (ox1 - 4, ox1))):
		box(f"{label}_OpenCooler_Side{k}", p0, p1, fy + 2, fy + 72, 0, 190, oc, F)
	box(f"{label}_OpenCooler_Top", ox0, ox1, fy + 2, fy + 75, 175, 190, oc, F)
	box(f"{label}_OpenCooler_Base", ox0, ox1, fy + 2, fy + 75, 0, 20, oc, F)
	dcols = [_m(g, f"M_F1_Dosirak{k}", c, 0.5) for k, c in enumerate(((0.95, 0.95, 0.90), (0.90, 0.55, 0.30), (0.40, 0.65, 0.35)))]
	for li, z in enumerate((30, 70, 110, 150)):
		box(f"{label}_OpenCooler_Shelf{li}", ox0 + 4, ox1 - 4, fy + 13, fy + 70, z - 2, z, oc, F)
		if li >= 2 and ext_props.fruitmilk(g, f"{label}_DosirakMilk{li}_", ox0 + 6, ox1 - 6, fy + 50, z, F):  # 위 두 칸 = 단지 우유(받은 모델)
			continue
		for k in range(int((ox1 - ox0 - 14) // 20)):
			x = ox0 + 10 + k * 20
			box(f"{label}_Dosirak{li}_{k}", x, x + 17, fy + 40, fy + 64, z, z + (5 if li < 2 else 12), dcols[(li + k) % 3], F)
	# 창가 먹는 자리(바 + 높은 의자 4) · 동쪽 뒤 구석 컵라면 온수기(컵라면 매대 옆)
	box(f"{label}_Bar", x0 + 300, x0 + 900, fy + 497, fy + 527, 101, 105, wood, F)
	for k, xb in enumerate((x0 + 320, x0 + 880)):
		box(f"{label}_BarLeg{k}", xb - 3, xb + 3, fy + 507, fy + 517, 0, 101, steel, F)
	for k in range(4):
		sx = x0 + 380 + k * 140
		_cyl(g, f"{label}_Stool{k}_Seat", sx, fy + 468, 72, 76, 17, wood, F)
		_cyl(g, f"{label}_Stool{k}_Post", sx, fy + 468, 0, 72, 2.5, steel, F)
		_cyl(g, f"{label}_Stool{k}_Base", sx, fy + 468, 0, 2, 14, steel, F)
	wd = [m for m in g["ext"]("sf_water_dispenser") if m.get_name() == "Object_4"]
	if wd:
		g["put"](wd, x0 + W - 40, fy + 470, 0, 90, f"{label}_HotWater", folder=F)  # 이 모델 앞 = +y → 90이면 −x(방 쪽)
	# 장바구니(문 안 서쪽, 앞벽에 붙여 쌓음)
	basket = _m(g, "M_F1_ShopBasket", (0.80, 0.12, 0.10), 0.5)
	for k in range(5):
		box(f"{label}_Basket{k}", da - 50, da - 6, fy + 4, fy + 34, k * 6, k * 6 + 20 if k == 4 else k * 6 + 6, basket, F)
	# 막힌 옛 배식구(앞벽 안쪽 서쪽 — 원래 식당 자리, §14)
	xa_, xb_ = x0 + 170, x0 + 300
	box(f"{label}_OldHatch_Frame", xa_, xb_, fy - 1, fy + 3, 85, 170, wood, F)
	box(f"{label}_OldHatch_Fill", xa_ + 6, xb_ - 6, fy + 1, fy + 3.2, 91, 164, _m(g, "M_F1_OldFill", (0.70, 0.67, 0.60), 0.95), F)
	box(f"{label}_OldHatch_Sill", xa_ - 6, xb_ + 6, fy, fy + 12, 82, 86, wood, F)
	# 셔터(복도 쪽 문 위 말린 통 + 양옆 가이드)
	box(f"{label}_Shutter_Box", da - 6, db + 6, CW / 2 - 18, CW / 2 - 0.5, 212, 236, steel, F)
	for k, (p0, p1) in enumerate(((da - 6, da - 1), (db + 1, db + 6))):
		box(f"{label}_Shutter_Guide{k}", p0, p1, CW / 2 - 6, CW / 2 - 0.5, 0, 212, steel, F)
	merge_group(label, [f"{label}_RowA", f"{label}_RowB"], "Rows", F)
	merge_group(label, [f"{label}_WallW", f"{label}_Noodle", f"{label}_BackRack"], "Walls", F)
	merge_group(label, [f"{label}_IceCream", f"{label}_IceFill", f"{label}_Dosirak", f"{label}_OpenCooler"], "Coolers", F)
	log(f"{label}: 매대 상품 {n}개")


# ---------------- 1층 휴게실 가운데 ----------------
def lounge_center(g, x0, label, W):
	"""1층 휴게·취사실 가운데(사용자 12-02 "중앙이 너무 텅 비어 있어", 참고: 학생 라운지 — 긴 공용 탁자 · 칸막이 책장 · 소파 러그 · 창가 바):
	TV 쉼터 러그 · 칸막이 책장(책·작은 화분) · 가운데 긴 공용 탁자(의자는 props.csv) · 창가 바 + 높은 의자 4"""
	box, CW = g["box"], g["CW"]
	F = f"Kit/{label}"
	fy = CW / 2 + 18
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood") or g["plaster"]
	steel = _m(g, "M_F1_TableLeg", (0.25, 0.26, 0.27), 0.4, 0.8)
	rug = _m(g, "M_F1_Rug", (0.42, 0.48, 0.52), 0.95)
	box(f"{label}_Rug", x0 + 100, x0 + 345, fy + 160, fy + 470, 0, 0.8, rug, F)  # 마주 보는 소파 둘 + 낮은 탁자 아래
	# 칸막이 책장(TV 쉼터 | 가운데): 30 깊이 · 300 길이 · 150 높이, 칸 4 × 3
	# 앞뒤를 줄임(300 → 200): 양 끝 통로에 화분·창가 바 의자가 있어 못 지나갔음(사용자 12-02) → 앞 통로 1.7 m · 뒤(창가 바 의자까지) 0.75 m 이상
	px0, px1, py0, py1, ph = x0 + 395, x0 + 425, fy + 170, fy + 370, 150.0
	box(f"{label}_Divider_Base", px0, px1, py0, py1, 0, 4, wood, F)
	box(f"{label}_Divider_Top", px0, px1, py0, py1, ph - 3, ph, wood, F)
	for k in range(5):
		y = py0 + (py1 - py0) * k / 4
		box(f"{label}_Divider_V{k}", px0, px1, y - 1.5, y + 1.5, 0, ph, wood, F)
	for r in range(1, 3):
		box(f"{label}_Divider_H{r}", px0, px1, py0, py1, ph * r / 3 - 1.5, ph * r / 3 + 1.5, wood, F)
	rng = random.Random(4242)
	bookcol = ((0.55, 0.20, 0.18), (0.20, 0.32, 0.50), (0.85, 0.78, 0.60), (0.25, 0.45, 0.30), (0.70, 0.55, 0.25))
	bm = [_m(g, f"M_F1_Book{k}", c, 0.7) for k, c in enumerate(bookcol)]
	plant = g["ext"]("potted_plant_01")
	nb = 0
	for col in range(4):
		for row in range(3):
			y0c = py0 + (py1 - py0) * col / 4 + 2
			y1c = py0 + (py1 - py0) * (col + 1) / 4 - 2
			z0c = ph * row / 3 + (1.5 if row else 4)
			if (col + row) % 3 == 1 and plant:  # 몇 칸엔 작은 화분
				g["put"](plant, (px0 + px1) / 2, (y0c + y1c) / 2, z0c, rng.uniform(0, 360), f"{label}_DividerPlant{col}{row}", h=28, folder=F)
				continue
			y = y0c + 2
			while y < y1c - 6 and rng.random() > 0.08:
				w = rng.uniform(2.5, 5)
				hh = rng.uniform(20, 32)
				box(f"{label}_Book{nb}", px0 + 4, px1 - 4, y, y + w, z0c, z0c + hh, bm[rng.randrange(len(bm))], F)
				y += w + 0.3
				nb += 1
	# 가운데 긴 공용 탁자(240 × 90) — 의자 6은 props.csv · 책장 쪽 의자와 1 m 띄움(처음 60 cm라 책장 옆으로 못 지나갔음, 사용자 12-02)
	ta, tb, tc, td = x0 + 510, x0 + 750, fy + 215, fy + 305
	box(f"{label}_CommonTable", ta, tb, tc, td, 72, 76, wood, F)
	for k, (lx, ly) in enumerate(((ta + 10, tc + 10), (tb - 10, tc + 10), (ta + 10, td - 10), (tb - 10, td - 10))):
		box(f"{label}_CommonTableLeg{k}", lx - 2.5, lx + 2.5, ly - 2.5, ly + 2.5, 0, 72, steel, F)
	# 창가 바 + 높은 의자 3 · 취사대 옆 둥근 식탁(의자 3은 props.csv)
	box(f"{label}_WindowBar", x0 + 450, x0 + 760, fy + 495, fy + 527, 101, 105, wood, F)  # 책장 뒤 끝 통로를 막지 않게 동쪽으로(처음 의자가 책장 끝 바로 뒤)
	for k, xb in enumerate((x0 + 470, x0 + 740)):
		box(f"{label}_WindowBarLeg{k}", xb - 3, xb + 3, fy + 505, fy + 515, 0, 101, steel, F)
	for k in range(3):
		sx = x0 + 520 + k * 90
		_cyl(g, f"{label}_HighStool{k}_Seat", sx, fy + 462, 72, 76, 17, wood, F)
		_cyl(g, f"{label}_HighStool{k}_Post", sx, fy + 462, 0, 72, 2.5, steel, F)
		_cyl(g, f"{label}_HighStool{k}_Base", sx, fy + 462, 0, 2, 15, steel, F)
	rx, ry = x0 + 850, fy + 470
	_cyl(g, f"{label}_RoundTable_Top", rx, ry, 72, 75, 42, wood, F)
	_cyl(g, f"{label}_RoundTable_Post", rx, ry, 2, 72, 4, steel, F)
	_cyl(g, f"{label}_RoundTable_Base", rx, ry, 0, 2, 24, steel, F)
	merge_group(label, [f"{label}_Divider", f"{label}_Book"], "Divider", F)
	log(f"{label}: 휴게실 가운데 · 책 {nb}권")


# ---------------- 휴게·취사실 ----------------
def kitchen_extras(g, x0, label, W):
	"""휴게·취사실(building-layout §29 배치도): 동쪽 벽 취사대(개수대 · 하이라이트 2구 · 위 장) + 그 위 전자레인지 · 앞벽 분리수거함 3.
	TV는 kit_cells.lounge_extras(서쪽 벽) · 소파·식탁·냉장고·정수기·게시판은 props.csv"""
	import kit_cells
	box, CW = g["box"], g["CW"]
	F = f"Kit/{label}"
	fy = CW / 2 + 18
	white = _m(g, "M_F1_Cabinet", (0.86, 0.85, 0.80), 0.5)
	steel = _m(g, "M_F1_Chrome", (0.75, 0.76, 0.78), 0.15, 1.0)
	dark = _m(g, "M_F1_AppGlass", (0.06, 0.07, 0.08), 0.08)
	xa, xb = x0 + W - 12 - 62, x0 + W - 12
	ya, yb = fy + 210, fy + 490  # 냉장고 문 앞 1.1 m 비움(처음 55 cm라 유리문이 취사대에 막혀 안 열렸음 — 사용자 12-02)
	box(f"{label}_Counter", xa, xb, ya, yb, 0, 86, white, F)
	box(f"{label}_CounterTop", xa - 2, xb, ya, yb, 86, 90, steel, F)
	for k in range(int((yb - ya) // 56)):
		y = ya + 56 * (k + 1)
		box(f"{label}_CounterSeam{k}", xa - 0.4, xa, y - 0.5, y + 0.5, 6, 84, dark, F)
	sy = ya + 50  # 개수대 + 수전
	box(f"{label}_Sink", xa + 8, xb - 8, sy - 30, sy + 30, 72, 90.2, dark, F)
	_cyl(g, f"{label}_Faucet", xb - 6, sy, 90, 118, 1.4, steel, F)
	box(f"{label}_FaucetSpout", xb - 26, xb - 5, sy - 1.2, sy + 1.2, 115, 118, steel, F)
	by = ya + 150  # 하이라이트 레인지 2구(실제 생활관 취사실: 인덕션보다 할로겐·하이라이트)
	box(f"{label}_Cooktop", xa + 6, xb - 6, by - 32, by + 32, 90, 91.5, _m(g, "M_F1_Cooktop", (0.04, 0.04, 0.05), 0.15), F)
	for k, dy in enumerate((-16, 16)):
		_cyl(g, f"{label}_Burner{k}", (xa + xb) / 2, by + dy, 91.5, 91.8, 9, _m(g, "M_F1_Burner", (0.25, 0.22, 0.20), 0.3), F)
	box(f"{label}_Upper", xb - 34, xb, ya, yb, 150, 215, white, F)
	for k in range(int((yb - ya) // 56)):
		y = ya + 56 * (k + 1)
		box(f"{label}_UpperSeam{k}", xb - 34.4, xb - 34, y - 0.5, y + 0.5, 152, 213, dark, F)
	# 전자레인지: 취사대 끝(앞 = −x, 방 쪽) — 만든 방향(+x)에서 180° 돌림
	my = ya + 245
	acts = kit_cells.microwave(g, label, xa + 10, my, 90.0, F)
	_rotate(acts, xa + 10 + 20, my, 180.0)
	# 분리수거함 3(앞벽, 파랑 = 플라스틱 · 초록 = 캔·병 · 노랑 = 종이)
	for k, (nm, c) in enumerate((("Plastic", (0.20, 0.40, 0.80)), ("Can", (0.25, 0.60, 0.35)), ("Paper", (0.90, 0.75, 0.20)))):
		bxa = x0 + 640 + k * 50
		box(f"{label}_Recycle{nm}", bxa, bxa + 44, fy + 8, fy + 53, 0, 70, _m(g, f"M_F1_Recycle{nm}", c, 0.5), F)
		box(f"{label}_Recycle{nm}_Lid", bxa - 1, bxa + 45, fy + 7, fy + 54, 70, 73, _m(g, "M_F1_RecycleLid", (0.85, 0.85, 0.85), 0.5), F)
	lounge_center(g, x0, label, W)
