"""배경 5단계 — 건물 바깥(bg-roadmap 5: "창이 많아 바깥이 안 보이는 데가 없음 · 지금 모래 사막이 가장 큰 흠" → 어느 창에서 봐도 어색한 데 없음).
ㅁ자 별관 둘레를 캠퍼스 한 귀퉁이로: 건물 둘레 보도 · 현관 길 · 캠퍼스 길(남·동) · 가로수 · 맞은편 기숙사 동(남) · 옛 학교 건물(북, 스피어홀) ·
다른 동(동) · 소나무 숲(서) · 먼 언덕 · 밤 가로등. 고퀄 한 칸(build_hq_slice)에서 쓴 자산 그대로(bld_* 정면 모듈·스피어홀·Cicitoon 식물·벚나무).
좌표 = 최종(ㅁ자 자리) UE 좌표: 건물 평면 = X rx..rx+out, Y ry−out..ry(남쪽 바깥벽 = Y ry, 현관 = X rx+entry_x). 평면 북 = UE −Y.
땅 재질 = 마른 잔디(사용자 11-30 "마른 잔디로" — 바꾸지 않음, 길·나무·건물로 사막 느낌을 깸). 계절 = [결정 대기].
"""
import math
import random

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary


def log(msg):
	unreal.log(f"[DormOut] {msg}")


# 계절 = 여름 [사용자 12-02 "여름으로"] — 바꾸려면 DORM_SEASON(지금은 summer만, 그 밖 = 원래 자산 색: 마른 잔디·가을 잎·앙상한 벚나무)
import os  # noqa: E402
SEASON = os.environ.get("DORM_SEASON", "summer")
LEAF = {"MI_TreeLeaf_02": ((0.13, 0.27, 0.06), (0.05, 0.12, 0.02)), "MI_TreeLeaf_04": ((0.18, 0.33, 0.08), (0.06, 0.14, 0.03))}


def _mi(name, parent, vecs=None, scalars=None):
	"""재질 인스턴스(원본 자산은 건드리지 않음) — /Game/Ext/HQ/<name>"""
	mel = unreal.MaterialEditingLibrary
	path = f"/Game/Ext/HQ/{name}"
	if eal.does_asset_exist(path):
		mi = unreal.load_asset(path)
	else:
		mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/Ext/HQ", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
	mi.set_editor_property("parent", parent)
	for k, v in (vecs or {}).items():
		mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v, 1.0))
	for k, v in (scalars or {}).items():
		mel.set_material_instance_scalar_parameter_value(mi, k, v)
	mel.update_material_instance(mi)
	eal.save_loaded_asset(mi)
	return mi


def summer_grass():
	"""여름 잔디 = 마른 잔디 재질(M_HQ_GrassDry)에서 값만: 채도 거의 그대로 · 풀빛 곱(옅은 곳 섞음)"""
	base = unreal.load_asset("/Game/Ext/HQ/M_HQ_GrassDry")
	if not base:
		return None
	return _mi("MI_Out_GrassSummer", base, {"DryTint": (0.98, 1.00, 0.70), "MoistTint": (0.86, 1.04, 0.66)}, {"DryAmount": 0.30})  # 처음(채도 0.12·초록 1.08)은 중정이 인조 잔디처럼 쨍했음


def apply_season(actors):
	"""여름: 나무(SM_Tree) 잎 = 짙은 초록(잎 재질 자리만 덮어씀) · 땅(Ground) = 여름 잔디. 돌려 주는 값 = 바꾼 수"""
	if SEASON != "summer":
		return 0
	leaf = {}
	for nm, (bc, ss) in LEAF.items():
		par = unreal.load_asset(f"/Game/JapaneseStyleRoom/Materials/Tree/{nm}")
		if par:
			leaf[nm] = _mi(f"MI_Out_{nm}_Summer", par, {"Base Color": bc, "Subsurface Color": ss})
	grass = summer_grass()
	n = 0
	for a in actors:
		if not isinstance(a, unreal.StaticMeshActor):
			continue
		c = a.static_mesh_component
		if a.get_actor_label() == "Ground" and grass:
			c.set_material(0, grass)
			n += 1
			continue
		sm = c.static_mesh
		if not sm or not sm.get_name().startswith("SM_Tree_"):
			continue
		for i in range(c.get_num_materials()):
			m = c.get_material(i)
			if m and m.get_name() in leaf:
				c.set_material(i, leaf[m.get_name()])
				n += 1
	return n


def build(g, rx, ry, out, entry_x, zg=-12.0):
	box, place, ext = g["box"], g["place"], g["ext"]
	F = "Kit/Outside"
	col = g["make_color_mat"]
	concrete = col("M_Out_Concrete", (0.58, 0.57, 0.54), 0.85)
	asphalt = col("M_Out_Asphalt", (0.16, 0.16, 0.17), 0.9)
	curb = col("M_Out_Curb", (0.66, 0.65, 0.62), 0.8)
	brick = col("M_Out_Brick", (0.52, 0.30, 0.24), 0.9)
	body = col("M_Out_BldBody", (0.70, 0.66, 0.58), 0.9)
	roofm = col("M_Out_Roof", (0.30, 0.31, 0.32), 0.8)
	hill = col("M_Out_Hill", (0.20, 0.27, 0.16), 1.0)
	hill2 = col("M_Out_HillFar", (0.30, 0.36, 0.34), 1.0)
	iron = col("M_Out_Iron", (0.14, 0.15, 0.15), 0.5)
	z0, z1 = zg, zg + 2.0
	x0, x1, y0, y1 = rx, rx + out, ry - out, ry   # 건물 평면(바깥벽)
	n = 0

	# ---- 땅 위 길: 건물 둘레 보도(1.5 m) · 현관 길(벽돌) · 남쪽 캠퍼스 길 + 인도 · 동쪽 길 ----
	w = 150.0
	for k, (a0, a1, b0, b1) in enumerate(((x0 - w, x1 + w, y1, y1 + w), (x0 - w, x1 + w, y0 - w, y0), (x0 - w, x0, y0, y1), (x1, x1 + w, y0, y1))):
		box(f"Out_Walk{k}", a0, a1, b0, b1, z0, z1, concrete, F)
	ex = rx + entry_x
	road_y0, road_y1 = y1 + 1800.0, y1 + 2500.0
	box("Out_EntryPath", ex - 130, ex + 130, y1 + w, road_y0 - 250, z0, z1 + 0.5, brick, F)
	box("Out_RoadS", x0 - 9000, x1 + 9000, road_y0, road_y1, z0, z0 + 1.0, asphalt, F)
	box("Out_SidewalkS", x0 - 9000, x1 + 9000, road_y0 - 250, road_y0, z0, z1 + 12, concrete, F)  # 인도(턱 12 cm)
	box("Out_CurbS", x0 - 9000, x1 + 9000, road_y0 - 12, road_y0, z0, z1 + 14, curb, F)
	road_x0, road_x1 = x1 + 1600.0, x1 + 2300.0
	box("Out_RoadE", road_x0, road_x1, y0 - 9000, road_y0, z0, z0 + 1.0, asphalt, F)
	box("Out_SidewalkE", road_x0 - 250, road_x0, y0 - 9000, road_y0 - 250, z0, z1 + 12, concrete, F)

	# ---- 맞은편 기숙사 동(남, 길 건너): 정면 모듈(고퀄 한 칸 북쪽 건물과 같은 bld_window_02, 앞면 −Y) + 뒤 몸통 + 지붕 ----
	def facade(tag, xs, y, yaw, floors=3, entrance_at=None):
		nonlocal n
		fnd = ext("bld_foundation_set")[:1]
		trim = ext("bld_trim_set_01")[:1]
		for i, (px, py) in enumerate(xs):
			if fnd:
				place(fnd, px, py, zg, yaw, f"Out_{tag}_Fnd{i}", folder=F)
			for fl in range(floors):
				key = "bld_entrance_main" if (fl == 0 and i == entrance_at) else "bld_window_02"
				place(ext(key)[:2], px, py, zg + 150 + 429 * fl, yaw, f"Out_{tag}_{key}_{i}_{fl}", folder=F)
			if trim:
				place(trim, px, py, zg + 150 + 429 * floors, yaw, f"Out_{tag}_Trim{i}", folder=F)
			n += 1
	ys = y1 + 3400.0
	cnt = int((out + 1600) // 200)
	facade("DormS", [(x0 - 800 + 200 * i, ys) for i in range(cnt)], ys, 0, entrance_at=cnt // 2)
	H = 150 + 429 * 3 + 40
	box("Out_DormS_Body", x0 - 800, x0 - 800 + 200 * cnt, ys + 40, ys + 1300, zg, zg + H, body, F)
	box("Out_DormS_Roof", x0 - 830, x0 - 770 + 200 * cnt, ys - 30, ys + 1330, zg + H, zg + H + 30, roofm, F)

	# ---- 다른 동(동쪽 길 건너, 앞면 −X = yaw −90) ----
	xe = road_x1 + 1500.0
	cnt_e = int((out + 800) // 200)
	facade("BldE", [(xe, y0 - 400 + 200 * i) for i in range(cnt_e)], xe, -90)
	box("Out_BldE_Body", xe + 40, xe + 1400, y0 - 400, y0 - 400 + 200 * cnt_e, zg, zg + H, body, F)
	box("Out_BldE_Roof", xe - 30, xe + 1430, y0 - 430, y0 - 370 + 200 * cnt_e, zg + H, zg + H + 30, roofm, F)

	# ---- 북쪽: 옛 학교 건물(스피어홀, 1911 수피아여학교 — Sketchfab CC-BY) + 벚나무 ----
	sh = ext("sf_speer_hall")
	if sh:
		place(sh, (x0 + x1) / 2, y0 - 3600, zg, 0, "Out_SpeerHall", folder=F)
	tree = "/Game/Megaplant_Library/Tree_Yoshino_Cherry/Tree_Yoshino_Cherry_01/Tree_Yoshino_Cherry_01_A"
	if SEASON == "summer":  # 여름: 벚나무 모델(앙상한 가지)은 잎 색을 못 바꿔 초록 활엽수로
		t2 = unreal.load_asset("/Game/JapaneseStyleRoom/Meshs/Plant/SM_Tree_02")
		if t2:
			for i, (x, y) in enumerate(((x0 + 300, y0 - 1500), (x1 - 500, y0 - 1800), (x0 - 1200, y1 + 900), (x1 + 900, y1 + 1100))):
				place(t2, x, y, zg, 55.0 * i, f"Out_Cherry_{i}", scale=(1.2, 1.2, 1.2), folder=F)
	elif eal.does_asset_exist(tree):
		for i, (x, y) in enumerate(((x0 + 300, y0 - 1500), (x1 - 500, y0 - 1800), (x0 - 1200, y1 + 900), (x1 + 900, y1 + 1100))):
			a = eas.spawn_actor_from_object(unreal.load_asset(tree), unreal.Vector(x, y, zg), unreal.Rotator(roll=0.0, pitch=0.0, yaw=55.0 * i))
			a.set_actor_label(f"Out_Cherry_{i}")
			a.set_folder_path(F)

	# ---- 식물: 가로수(남쪽 인도) · 서쪽 소나무 숲 · 건물 둘레 덤불 · 돌 (Cicitoon, Fab Standard) ----
	plant = lambda p: unreal.load_asset(f"/Game/JapaneseStyleRoom/Meshs/{p}") if eal.does_asset_exist(f"/Game/JapaneseStyleRoom/Meshs/{p}") else None  # noqa: E731
	rng = random.Random(512)
	trees = [m for m in (plant("Plant/SM_Tree_01"), plant("Plant/SM_Tree_02")) if m]
	pines = [m for m in (plant("Plant/SM_Ryokan_JapaneseBlackPine_01"), plant("Plant/SM_Ryokan_JapaneseBlackPine_02"), plant("Plant/SM_Ryokan_Pine_TreeTall_01")) if m]
	bushes = [m for m in (plant("Plant/SM_Japanese_Bush_01"), plant("Plant/SM_Ryokan_Bush_02")) if m]
	stones = [m for m in (plant("Rocks/SM_Ryokan_GroundStone_02"), plant("Rocks/SM_Ryokan_GroundStone_03"), plant("Rocks/SM_Ryokan_GroundStone_05")) if m]
	k = 0
	if trees:
		x = x0 - 6000
		while x < x1 + 6000:  # 가로수: 인도 안쪽(건물 쪽) 8 m 간격
			if abs(x - ex) > 400:
				place(rng.choice(trees), x, road_y0 - 450, zg, rng.uniform(0, 360), f"Out_StreetTree{k}", scale=(1.0, 1.0, 1.0), folder=F)
				k += 1
			x += 800
		y = y0 - 5000
		while y < road_y0 - 600:  # 동쪽 길 가로수
			place(rng.choice(trees), road_x0 - 450, y, zg, rng.uniform(0, 360), f"Out_StreetTree{k}", folder=F)
			k += 1
			y += 900
	if pines:
		for i in range(40):  # 서쪽 소나무 숲(건물에서 15~60 m)
			px = x0 - rng.uniform(1500, 6000)
			py = rng.uniform(y0 - 4000, y1 + 1200)
			sc = rng.uniform(0.8, 1.3)
			place(rng.choice(pines), px, py, zg, rng.uniform(0, 360), f"Out_Pine{i}", scale=(sc, sc, sc), folder=F)
		for i in range(14):  # 북쪽 언저리
			px = rng.uniform(x0 - 3000, x1 + 1200)
			py = y0 - rng.uniform(5200, 8000)
			sc = rng.uniform(0.9, 1.4)
			place(rng.choice(pines), px, py, zg, rng.uniform(0, 360), f"Out_PineN{i}", scale=(sc, sc, sc), folder=F)
	if bushes:
		b = 0
		for side in range(4):  # 둘레 보도 바깥 덤불(현관 앞은 비움)
			for i in range(7):
				t = (i + 0.5) / 7
				if side == 0:
					px, py = x0 + out * t, y1 + w + 90
					if abs(px - ex) < 400:
						continue
				elif side == 1:
					px, py = x0 + out * t, y0 - w - 90
				elif side == 2:
					px, py = x0 - w - 90, y0 + out * t
				else:
					px, py = x1 + w + 90, y0 + out * t
				sc = rng.uniform(0.7, 1.2)
				place(rng.choice(bushes), px, py, zg, rng.uniform(0, 360), f"Out_Bush{b}", scale=(sc, sc, sc), folder=F)
				b += 1
	if stones:
		for i in range(10):
			place(rng.choice(stones), x0 - rng.uniform(800, 3000), rng.uniform(y0, y1), zg, rng.uniform(0, 360), f"Out_Stone{i}", folder=F)

	# ---- 먼 언덕(납작한 공, 안개로 흐려짐) ----
	sph = unreal.load_asset("/Engine/BasicShapes/Sphere.Sphere")
	cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
	for i, (ang, dist, sx, sy, sz, m) in enumerate(((200, 45000, 900, 500, 90, hill), (240, 60000, 1300, 700, 150, hill2), (290, 52000, 1100, 600, 120, hill),
			(330, 70000, 1600, 800, 190, hill2), (20, 65000, 1400, 700, 160, hill2), (60, 48000, 1000, 550, 100, hill), (120, 75000, 1800, 900, 210, hill2),
			(160, 55000, 1200, 650, 130, hill))):
		a = eas.spawn_actor_from_object(sph, unreal.Vector(cx + math.cos(math.radians(ang)) * dist, cy + math.sin(math.radians(ang)) * dist, zg - sz * 20),
			unreal.Rotator(roll=0.0, pitch=0.0, yaw=ang + 90))
		a.set_actor_scale3d(unreal.Vector(sx, sy, sz))
		a.static_mesh_component.set_material(0, m)
		a.static_mesh_component.set_cast_shadow(False)
		a.static_mesh_component.set_collision_profile_name("NoCollision")
		a.set_actor_label(f"Out_Hill{i}")
		a.set_folder_path(F)

	# ---- 가로등(남쪽 인도) — 밤에만 불(태그 Mood_Night), 낮엔 기둥만 ----
	import hq_lighting as L
	head = col("M_Out_LampHead", (0.85, 0.85, 0.80), 0.4)
	cyl = unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder")
	x = x0 - 2400
	i = 0
	while x < x1 + 2400:
		a = eas.spawn_actor_from_object(cyl, unreal.Vector(x, road_y0 - 120, zg + 230))
		a.set_actor_scale3d(unreal.Vector(0.12, 0.12, 4.6))
		a.static_mesh_component.set_material(0, iron)
		a.set_actor_label(f"Out_LampPole{i}")
		a.set_folder_path(F)
		box(f"Out_LampHead{i}", x - 30, x + 30, road_y0 - 140, road_y0 - 100, zg + 452, zg + 462, head, F)
		L._point(f"Night_StreetLamp{i}", (x, road_y0 - 120, zg + 440), 60.0, (1.0, 0.82, 0.55), 1600.0, shadows=False, src=10.0)
		x += 1600
		i += 1
	nseason = apply_season(eas.get_all_level_actors())
	log(f"바깥: 맞은편 정면 모듈 {n}칸 · 가로수 {k} · 가로등 {i} · 계절 {SEASON}({nseason}곳)")
