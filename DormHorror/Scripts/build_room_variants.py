"""방 뼈대 비교 — 같은 크기 방(4 x 6 m, 천장 3 m)을 에셋 묶음만 바꿔 셋 짓는다 (사용자 11-30 "아예 다른 에셋 틀로 방을 새로 2~3개, 디테일은 다 말고").
맵: /Game/Maps/Room_Variants. 소품은 침대·책상·수납·커튼·이불·러그 정도만.

  A  80~90년대 한국 콘크리트 기숙사: 벗겨진 페인트 벽(아래 녹색 칠, 위 회벽) · 인조석 · 페인트 천장 · 철제 가구 · 형광등
  B  요즘 대학 기숙사(밝은 신축): 흰 페인트 벽 · 밝은 나무무늬 장판 · 석고 천장판 + LED · 흰 일체형 가구(위 침대 + 아래 책상)
  C  카툰 틀: 우리 무늬 재질(M_DormSurface) + 우리 툰 키트(Kit/Toon 창·문·라디에이터·등) + Cicitoon 단순 가구

실행: UnrealEditor.exe DormHorror.uproject -ExecutePythonScript=DormHorror/Scripts/build_room_variants.py -unattended
찍기: DORM_SHOT_LEVEL=/Game/Maps/Room_Variants + shoot_level.py
"""
import os
import sys

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
if HERE not in sys.path:
	sys.path.insert(0, HERE)
import hq_renovate as R  # noqa: E402  (재질 도우미: mi·flat 마스터·tint)

MAP = "/Game/Maps/Room_Variants"
EXT = "/Game/Ext"
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
W, D, H, T = 400.0, 600.0, 300.0, 15.0  # 방 폭·깊이·높이·벽 두께(cm)
GAP = 1000.0  # 방 사이 간격(x)


def log(msg):
	unreal.log(f"[DormRV] {msg}")


def ext(folder):
	out = []
	for p in eal.list_assets(f"{EXT}/Models/{folder}", recursive=True):
		a = eal.load_asset(p)
		if isinstance(a, unreal.StaticMesh):
			out.append(a)
	out.sort(key=lambda m: m.get_name())
	return out


def asset(path):
	return unreal.load_asset(path) if eal.does_asset_exist(path) else None


def place(meshes, x, y, z, yaw, label, s=1.0, folder="RV"):
	acts = []
	for m in meshes if isinstance(meshes, list) else [meshes]:
		if m is None:
			continue
		a = eas.spawn_actor_from_object(m, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
		a.set_actor_scale3d(unreal.Vector(s, s, s))
		a.set_actor_label(label)
		a.set_folder_path(folder)
		acts.append(a)
	return acts


def put(meshes, x, y, z=0.0, yaw=0.0, label="", s=1.0, h=None, w=None, folder="RV"):
	"""묶음의 바닥 가운데를 (x, y, z)에. h = 목표 높이, w = 목표 폭(x·y 중 큰 쪽)으로 배율 자동"""
	acts = place(meshes, x, y, z, yaw, label, s, folder)
	if not acts:
		return acts

	def bb():
		lo = [1e9] * 3
		hi = [-1e9] * 3
		for a in acts:
			o, e = a.get_actor_bounds(False)
			for i, (c, hh) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
				lo[i] = min(lo[i], c - hh)
				hi[i] = max(hi[i], c + hh)
		return lo, hi
	if h or w:
		lo, hi = bb()
		cur = (hi[2] - lo[2]) if h else max(hi[0] - lo[0], hi[1] - lo[1])
		k = (h or w) / cur if cur > 0.01 else 1.0
		for a in acts:
			a.set_actor_scale3d(unreal.Vector(s * k, s * k, s * k))
	lo, hi = bb()
	d = unreal.Vector(x - (lo[0] + hi[0]) / 2, y - (lo[1] + hi[1]) / 2, z - lo[2])
	for a in acts:
		a.set_actor_location(a.get_actor_location() + d, False, False)
	return acts


def box(label, x0, x1, y0, y1, z0, z1, mat, folder="RV"):
	a = eas.spawn_actor_from_object(CUBE, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
	a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
	if mat:
		a.static_mesh_component.set_material(0, mat)
	a.set_actor_label(label)
	a.set_folder_path(folder)
	return a


def color(name, rgb, rough=0.8):
	p = f"{EXT}/HQ/{name}"
	if eal.does_asset_exist(p):
		return unreal.load_asset(p)
	m = at.create_asset(name, f"{EXT}/HQ", unreal.Material, unreal.MaterialFactoryNew())
	c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
	c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
	r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
	r.set_editor_property("r", rough)
	mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	return m


def surf(name, tint=None, tiling=None):
	"""Megascans 표면 MI(월드 투영). tint·tiling을 바꾸려면 자식 MI를 만듦"""
	base = asset(f"{EXT}/Surfaces/{name}/MI_{name}")
	if not base or (tint is None and tiling is None):
		return base
	tag = name + ("_t" + "".join(f"{int(c * 100):02d}" for c in tint) if tint else "") + (f"_s{int(tiling)}" if tiling else "")
	return R.mi(f"MI_RV_{tag}", base, {"Tiling": tiling} if tiling else None, {"Tint": tint} if tint else None)


# ---------- 방 껍데기 ----------
def shell(tag, ox, m_low, m_up, m_floor, m_ceil, wain=110.0, frame=None, door_mat=None, sill=90.0, top=250.0):
	"""방 하나: 바닥·천장·벽(문·창 구멍) — 앞벽 y=0(문, x 40..140), 뒷벽 y=D(창, x 100..300)"""
	x0, x1 = ox, ox + W
	box(f"{tag}_Floor", x0 - T, x1 + T, -T, D + T, -10, 0, m_floor)
	box(f"{tag}_Ceil", x0 - T, x1 + T, -T, D + T, H, H + 10, m_ceil)

	def wall(lbl, ax0, ax1, ay0, ay1, z0, z1):
		if z1 <= z0:
			return
		zl = min(max(wain, z0), z1)
		if m_low is not m_up and zl > z0:
			box(f"{lbl}_lo", ax0, ax1, ay0, ay1, z0, zl, m_low)
		if zl < z1 or m_low is m_up:
			box(f"{lbl}_up", ax0, ax1, ay0, ay1, zl if m_low is not m_up else z0, z1, m_up)
	# 옆벽
	wall(f"{tag}_W", x0 - T, x0, -T, D + T, 0, H)
	wall(f"{tag}_E", x1, x1 + T, -T, D + T, 0, H)
	# 앞벽(문 구멍 x0+40..x0+140, 높이 210)
	wall(f"{tag}_F1", x0, x0 + 40, -T, 0, 0, H)
	wall(f"{tag}_F2", x0 + 140, x1, -T, 0, 0, H)
	wall(f"{tag}_F3", x0 + 40, x0 + 140, -T, 0, 210, H)
	# 뒷벽(창 구멍 x0+100..x0+300, z sill..top)
	wall(f"{tag}_B1", x0, x0 + 100, D, D + T, 0, H)
	wall(f"{tag}_B2", x0 + 300, x1, D, D + T, 0, H)
	wall(f"{tag}_B3", x0 + 100, x0 + 300, D, D + T, 0, sill)
	wall(f"{tag}_B4", x0 + 100, x0 + 300, D, D + T, top, H)
	if frame:  # 창틀(사각 테 + 가운데 세로살)
		box(f"{tag}_WinSill", x0 + 96, x0 + 304, D - 6, D + T, sill - 4, sill, frame)
		box(f"{tag}_WinTop", x0 + 96, x0 + 304, D + 4, D + 10, top, top + 4, frame)
		box(f"{tag}_WinL", x0 + 96, x0 + 100, D + 4, D + 10, sill, top, frame)
		box(f"{tag}_WinR", x0 + 300, x0 + 304, D + 4, D + 10, sill, top, frame)
		box(f"{tag}_WinMid", x0 + 198, x0 + 202, D + 4, D + 10, sill, top, frame)
	if door_mat:  # 닫힌 문
		box(f"{tag}_Door", x0 + 40, x0 + 140, -T + 4, -4, 0, 210, door_mat)
	return x0, x1


def ceiling_light(tag, x, y, rect=True, k=1.0):
	if rect:
		rl = eas.spawn_actor_from_class(unreal.RectLight, unreal.Vector(x, y, H - 8), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0))
		c = rl.rect_light_component
		c.set_intensity(16.0 * k)
		c.set_editor_property("source_width", 110.0)
		c.set_editor_property("source_height", 25.0)
		c.set_editor_property("barn_door_angle", 80.0)
		c.set_light_color(unreal.LinearColor(0.96, 0.97, 1.0, 1.0))
	else:
		rl = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, H - 40))
		c = rl.point_light_component
		c.set_intensity(9.0 * k)
		c.set_light_color(unreal.LinearColor(1.0, 0.9, 0.76, 1.0))
	c.set_attenuation_radius(900.0)
	rl.set_actor_label(f"{tag}_Light")
	rl.set_folder_path("RV/Light")


def bunk_set():
	dorm = ext("sf_dormitory_assets")
	return [m for m in dorm if m.get_name() in {f"Object_{n}" for n in (6, 8, 10, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38)}]


def soft_bits(tag, ox, curtain_tint, blanket_acts=None, rug_cols=None):
	"""공통 천: 창 묶은 커튼(면 천 표면 색) · 러그"""
	fab = asset(f"{EXT}/Surfaces/fabric_clothes_cotton_plain_weave_white/MI_fabric_clothes_cotton_plain_weave_white")
	wc = [m for m in ext("sf_window_curtains") if m.get_name().startswith("Curtain_")]
	if fab and len(wc) >= 2:
		mi = R.mi(f"MI_RV_Curtain_{tag}", fab, None, {"Tint": curtain_tint})
		for m, x, nm in ((wc[0], ox + 112, "L"), (wc[1], ox + 288, "R")):
			for a in put([m], x, D - 12, 86, -90, f"{tag}_Curtain_{nm}", h=172):
				a.static_mesh_component.set_material(0, mi)
	box(f"{tag}_Rod", ox + 80, ox + 320, D - 10, D - 7, 258, 261, color("M_RV_Rod", (0.7, 0.7, 0.68), 0.4))
	if rug_cols:
		flat = R.make_flat_master()
		rug = R.mi(f"MI_RV_Rug_{tag}", flat, {"GX": 1000, "GY": 14, "LW": 4.5, "Var": 0.0, "Rough": 0.95}, {"Col": rug_cols[0], "Col2": rug_cols[1]})
		box(f"{tag}_Rug", ox + 140, ox + 270, 250, 340, 0, 1.0, rug)


# ---------- A: 80~90년대 콘크리트 ----------
def room_a(ox):
	tag = "A"
	low = surf("flaked_paint_wall", tint=(0.62, 0.86, 0.72))          # 아래: 녹색 기름칠(벗겨짐)
	up = surf("moldy_plaster_wall", tint=(1.35, 1.30, 1.18))          # 위: 회벽(처음엔 누렇고 어두워 밝힘)
	flo = surf("terrazzo_tiles")
	cei = surf("flaked_paint_ceiling")
	metal = color("M_RV_MetalGreen", (0.30, 0.38, 0.34), 0.5)
	shell(tag, ox, low, up, flo, cei, wain=115, frame=metal, door_mat=metal)
	box(f"{tag}_WainRail", ox, ox + W, 2, 4, 113, 117, metal)  # 징두리 경계 띠(벽 따라 한 면만 — 앞쪽은 생략)
	# 가구: 철제 2층 침대 · 철제 책상·의자 · 철제 사물함 · 형광등
	put(bunk_set(), ox + 60, 320, 0, 90, f"{tag}_Bunk")
	put(ext("metal_office_desk"), ox + 345, 470, 0, -90, f"{tag}_Desk", w=110)
	put(ext("office_chair_mixed_old_03"), ox + 290, 470, 0, 90, f"{tag}_Chair")
	put(ext("office_cabinet_metal_old_01"), ox + 360, 110, 0, -90, f"{tag}_Locker", h=180)
	fl = [m for m in ext("fluorescent_ceiling_lamp") if "vgyidebaw" in m.get_path_name()] or ext("fluorescent_ceiling_lamp")[:1]
	for a in put(fl, ox + 200, 300, H - 12, 90, f"{tag}_Fluo"):
		a.static_mesh_component.set_cast_shadow(False)
	ceiling_light(tag, ox + 200, 300, rect=True)
	soft_bits(tag, ox, (0.92, 0.70, 0.66), rug_cols=((0.66, 0.60, 0.50), (0.62, 0.36, 0.38)))


# ---------- B: 요즘 대학 기숙사 ----------
def room_b(ox):
	tag = "B"
	flat = R.make_flat_master()
	paint = R.mi("MI_RV_PaintWhite", flat, {"GX": 1000, "GY": 1000, "LW": 0, "Var": 0, "Rough": 0.85}, {"Col": (0.80, 0.78, 0.74), "Col2": (0.80, 0.78, 0.74)})
	flo = asset(f"{EXT}/HQ/MI_HQ_LightWoodVinyl")
	cei = asset(f"{EXT}/HQ/MI_HQ_TexCeiling")
	white = color("M_RV_PVC", (0.86, 0.86, 0.84), 0.4)
	door = color("M_RV_DoorWood", (0.70, 0.55, 0.40), 0.6)
	shell(tag, ox, paint, paint, flo, cei, frame=white, door_mat=door)
	for y0, y1, x0, x1 in ((2, 3.5, ox, ox + W), (D - 3.5, D - 2, ox, ox + W)):  # 걸레받이
		box(f"{tag}_Base", x0, x1, y0, y1, 0, 8, white)
	box(f"{tag}_BaseW", ox + 2, ox + 3.5, 0, D, 0, 8, white)
	box(f"{tag}_BaseE", ox + W - 3.5, ox + W - 2, 0, D, 0, 8, white)
	# 가구: 흰 일체형(위 침대 + 아래 책상, 4인용 세트를 방에 맞춤)
	sysu = ext("sf_sysu_dorm_furniture")
	if sysu:
		put(sysu, ox + 200, 340, 0, 0, f"{tag}_LoftSet", w=330)
	led = asset(f"{EXT}/HQ/MI_HQ_LED")
	box(f"{tag}_LED", ox + 170, ox + 230, 270, 330, H - 3, H - 1, led)
	ceiling_light(tag, ox + 200, 300, rect=True, k=1.1)
	soft_bits(tag, ox, (0.70, 0.80, 0.92), rug_cols=((0.82, 0.78, 0.70), (0.55, 0.66, 0.80)))


# ---------- C: 카툰 틀(우리 키트) ----------
def room_c(ox):
	tag = "C"
	wall = asset("/Game/Blockout/MI_Block_wall")
	flo = asset("/Game/Blockout/MI_Block_floor")
	cei = asset("/Game/Blockout/MI_Block_ceil")
	frame = asset("/Game/Blockout/MI_Block_frame")
	shell(tag, ox, wall, wall, flo, cei, frame=None, door_mat=None)
	kit = "/Game/Kit/Toon"
	win = asset(f"{kit}/SM_Window")
	if win:
		put([win], ox + 200, D + T / 2, 88, 90, f"{tag}_Window", w=206)  # 키트 창은 y축으로 만들어져 90도 돌림
	df, dl = asset(f"{kit}/SM_DoorFrame"), asset(f"{kit}/SM_DoorLeaf")
	if df:
		put([df], ox + 90, -T / 2, 0, 0, f"{tag}_DoorFrame", w=112)
	if dl:
		put([dl], ox + 90, -T / 2, 0, 0, f"{tag}_DoorLeaf", h=208)
	rad = asset(f"{kit}/SM_Radiator")
	if rad:
		put([rad], ox + 200, D - 14, 10, 0, f"{tag}_Radiator", w=110)
	lamp = asset(f"{kit}/SM_Lamp")
	if lamp:
		put([lamp], ox + 200, 300, H - 20, 0, f"{tag}_Lamp", w=60)
	# 가구: Cicitoon 단순 책상·책장 + 2층 침대(같은 것) — 카툰 가구가 따로 없어 침대는 공용
	put(bunk_set(), ox + 60, 320, 0, 90, f"{tag}_Bunk")
	# (Cicitoon 책장은 벽걸이 선반이라 바닥에 세우면 계단처럼 떠 보여 뺌 · 책상도 낮은 상이라 가구 팩으로)
	fur = "/Game/JapaneseFurniture_Modern/Assets"
	if asset(f"{fur}/Tables/SM_Table_01"):
		put([asset(f"{fur}/Tables/SM_Table_01")], ox + 340, 470, 0, 90, f"{tag}_Desk")
	if asset(f"{fur}/Cupboards/SM_Cupboard_01_Narrow"):
		put([asset(f"{fur}/Cupboards/SM_Cupboard_01_Narrow")], ox + 380, 130, 0, -90, f"{tag}_Cupboard")
	ceiling_light(tag, ox + 200, 300, rect=False, k=1.0)
	soft_bits(tag, ox, (0.95, 0.74, 0.70), rug_cols=((0.86, 0.80, 0.66), (0.80, 0.55, 0.50)))


# ---------- D: 카툰 가구 방(CC0 Kenney·KayKit) ----------
def toon(kit, name):
	"""/Game/Ext/Toon/<kit>/<name> 의 메시들(한 모델이 여러 조각이면 다 같이)"""
	out = []
	for p in eal.list_assets(f"{EXT}/Toon/{kit}/{name}", recursive=True):
		a = eal.load_asset(p)
		if isinstance(a, unreal.StaticMesh):
			out.append(a)
	return out


def room_d(ox):
	"""평면색 벽(아래 민트·위 크림) + 판자 바닥 + 우리 툰 키트 창·문 + Kenney·KayKit 카툰 가구(사용자 11-30 "카툰 에셋 받기")"""
	tag = "D"
	flat = R.make_flat_master()
	low = R.mi("MI_RV_D_Low", flat, {"GX": 12, "GY": 12, "LW": 0, "Var": 0, "Rough": 0.8}, {"Col": (0.52, 0.70, 0.62), "Col2": (0.52, 0.70, 0.62)})
	up = R.mi("MI_RV_D_Up", flat, {"GX": 1000, "GY": 1000, "LW": 0, "Var": 0, "Rough": 0.9}, {"Col": (0.90, 0.86, 0.76), "Col2": (0.90, 0.86, 0.76)})
	flo = R.mi("MI_RV_D_Floor", flat, {"GX": 20, "GY": 120, "LW": 0.6, "Var": 0.10, "Rough": 0.6}, {"Col": (0.70, 0.52, 0.36), "Col2": (0.50, 0.36, 0.24)})
	cei = R.mi("MI_RV_D_Ceil", flat, {"GX": 1000, "GY": 1000, "LW": 0, "Var": 0, "Rough": 0.9}, {"Col": (0.94, 0.92, 0.88), "Col2": (0.94, 0.92, 0.88)})
	trim = color("M_RV_D_Trim", (0.95, 0.94, 0.90), 0.6)
	shell(tag, ox, low, up, flo, cei, wain=105)
	for y0, y1 in ((1, 4), (D - 4, D - 1)):
		box(f"{tag}_Rail", ox, ox + W, y0, y1, 103, 108, trim)
	box(f"{tag}_RailW", ox + 1, ox + 4, 0, D, 103, 108, trim)
	box(f"{tag}_RailE", ox + W - 4, ox + W - 1, 0, D, 103, 108, trim)
	kit = "/Game/Kit/Toon"
	if asset(f"{kit}/SM_Window"):
		put([asset(f"{kit}/SM_Window")], ox + 200, D + T / 2, 88, 90, f"{tag}_Window", w=206)
	if asset(f"{kit}/SM_DoorFrame"):
		put([asset(f"{kit}/SM_DoorFrame")], ox + 90, -T / 2, 0, 0, f"{tag}_DoorFrame", w=112)
	if asset(f"{kit}/SM_Radiator"):
		put([asset(f"{kit}/SM_Radiator")], ox + 200, D - 14, 10, 0, f"{tag}_Radiator", w=110)
	toon_furniture(tag, ox)
	# 커튼: 우리 물결 커튼(평면 천 색) — 카툰 가구와 결을 맞춤
	import hq_soft
	cur = color("M_RV_D_Curtain", (0.80, 0.52, 0.55), 0.92)
	box(f"{tag}_Rod", ox + 80, ox + 320, D - 10, D - 7, 258, 261, trim)
	hq_soft.pleats(f"{tag}_CurL", (ox + 82, D - 12), (ox + 128, D - 12), 95, 256, cur, n=6, depth=6)
	hq_soft.pleats(f"{tag}_CurR", (ox + 272, D - 12), (ox + 318, D - 12), 95, 256, cur, n=6, depth=6)
	ceiling_light(tag, ox + 200, 300, rect=False, k=1.0)


def toon_furniture(tag, ox, wall_x=3):
	"""카툰 가구 한 벌 — Kenney는 약 2배, KayKit은 약 0.65배가 실제 크기"""
	put(toon("Kenney", "bedBunk"), ox + 62, 330, 0, 0, f"{tag}_Bunk", h=175)  # Kenney 침대는 이미 y로 길어서 돌리지 않음
	put(toon("Kenney", "bear"), ox + 62, 265, 48, 180, f"{tag}_Bear", h=30)
	put(toon("Kenney", "desk"), ox + 355, 460, 0, -90, f"{tag}_Desk", h=76)
	put(toon("Kenney", "chairDesk"), ox + 300, 460, 0, 90, f"{tag}_Chair", h=90)
	put(toon("Kenney", "lampSquareTable"), ox + 370, 500, 76, 0, f"{tag}_Lamp", h=45)
	put(toon("KayKit", "cactus_small_A"), ox + 368, 420, 76, 0, f"{tag}_Cactus", h=18)
	put(toon("Kenney", "bookcaseClosedWide"), ox + 375, 150, 0, -90, f"{tag}_Bookcase", h=165)
	put(toon("Kenney", "coatRackStanding"), ox + 365, 40, 0, 0, f"{tag}_CoatRack", h=165)
	put(toon("Kenney", "plant"), ox + 330, 570, 0, 0, f"{tag}_Plant", h=80)
	put(toon("KayKit", "rug_rectangle_stripes_A"), ox + 205, 300, 0, 0, f"{tag}_Rug", w=170)
	put(toon("KayKit", "pillow_A"), ox + 205, 330, 1, 20, f"{tag}_Pillow", h=13)
	for i, (nm, y, z) in enumerate((("pictureframe_small_A", 250, 190), ("pictureframe_medium", 330, 200), ("pictureframe_small_C", 410, 185))):
		put(toon("KayKit", nm), ox + wall_x, y, z, -90, f"{tag}_Frame_{i}", h=40 if "medium" in nm else 28)  # 앞면이 방을 보게


# ---------- E: 카툰 한 벌(Interiors A 벽·바닥·문 + 카툰 가구) ----------
def ia(name):
	m = asset(f"{EXT}/Toon/InteriorsA/Interiors_A/StaticMeshes/{name}") or None
	if m is None:
		for p in eal.list_assets(f"{EXT}/Toon/InteriorsA", recursive=True):
			if p.split(".")[0].split("/")[-1] == name:
				m = eal.load_asset(p)
				break
	return [m] if m else []


def room_e(ox):
	"""뼈대도 카툰(CC0 Interiors A: 벽 1·3m·창 벽·문 벽·걸레받이·바닥 판) + D와 같은 카툰 가구"""
	tag = "E"
	# 바닥: 2 x 2 m 판 6장(윗면 z 0)
	for i in range(2):
		for j in range(3):
			put(ia("Floor_2x2"), ox + 100 + 200 * i, 100 + 200 * j, -20, 0, f"{tag}_Floor_{i}{j}")
	# 벽(가운데 선 기준, 두께 20): 앞 = 1m + 문 벽 3m · 뒤 = 창 벽 3m + 1m · 옆 = 3m x 2
	put(ia("Wall_1m"), ox + 50, 0, 0, 0, f"{tag}_WF1")
	put(ia("Wall_3m_Door_A"), ox + 250, 0, 0, 0, f"{tag}_WFDoor")
	put(ia("Wall_3m_Window_A"), ox + 150, D, 0, 0, f"{tag}_WBWin")
	put(ia("Wall_1m"), ox + 350, D, 0, 0, f"{tag}_WB1")
	for k, y in enumerate((150, 450)):
		put(ia("Wall_3m"), ox, y, 0, 90, f"{tag}_WW{k}")
		put(ia("Wall_3m"), ox + W, y, 0, 90, f"{tag}_WE{k}")
		put(ia("Wall_Bottom_3m"), ox + 15, y, 0, 90, f"{tag}_BaseW{k}")
		put(ia("Wall_Bottom_3m"), ox + W - 15, y, 0, 90, f"{tag}_BaseE{k}")
	# 문(문 벽 구멍 가운데 가정)
	put(ia("Door_B_Frame") + ia("Door_B_Door") + ia("Door_B_Handle"), ox + 250, 0, 0, 0, f"{tag}_Door")
	# 천장: 평면(크림)
	flat = R.make_flat_master()
	cei = R.mi("MI_RV_D_Ceil", flat, {"GX": 1000, "GY": 1000, "LW": 0, "Var": 0, "Rough": 0.9}, {"Col": (0.94, 0.92, 0.88), "Col2": (0.94, 0.92, 0.88)})
	box(f"{tag}_Ceil", ox - 20, ox + W + 20, -20, D + 20, H, H + 10, cei)
	toon_furniture(tag, ox, wall_x=13)
	ceiling_light(tag, ox + 200, 300, rect=False, k=1.0)


def world():
	sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000), unreal.Rotator(roll=0.0, pitch=-32.0, yaw=-105.0))  # 창(+y) 쪽에서 들어오게
	sun.set_actor_label("Sun")
	sc = sun.light_component
	sc.set_intensity(10.0)
	sc.set_light_color(unreal.LinearColor(1.0, 0.86, 0.70, 1.0))
	sc.set_editor_property("atmosphere_sun_light", True)
	eas.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0)).set_actor_label("SkyAtmosphere")
	skl = eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 1000))
	skl.set_actor_label("SkyLight")
	slc = skl.light_component
	slc.set_mobility(unreal.ComponentMobility.MOVABLE)
	slc.set_editor_property("real_time_capture", True)
	eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0)).set_actor_label("Fog")
	grass = asset(f"{EXT}/HQ/M_HQ_GrassDry")
	box("Ground", -2000, 4500, -1500, 3000, -60, -12, grass)
	ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
	ppv.set_actor_label("PPV")
	ppv.set_editor_property("unbound", True)
	s = ppv.settings
	s.set_editor_property("override_auto_exposure_bias", True)
	s.set_editor_property("auto_exposure_bias", -0.3)
	ppv.set_editor_property("settings", s)
	tv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
	tv.set_actor_label("PPV_Toon")
	tv.set_editor_property("unbound", True)
	s = tv.settings
	wb = unreal.WeightedBlendables()
	wb.set_editor_property("array", [unreal.WeightedBlendable(weight=1.0, object=unreal.load_asset("/Game/Look/PP_Toon"))])
	s.set_editor_property("weighted_blendables", wb)
	tv.set_editor_property("settings", s)
	ps = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(200, 60, 100))
	ps.set_actor_label("PlayerStart")


def main():
	if eal.does_asset_exist(MAP):
		les.load_level(MAP)
		eas.destroy_actors(eas.get_all_level_actors())
	else:
		les.new_level(MAP)
	world()
	for i, fn in enumerate((room_a, room_b, room_c, room_d, room_e)):
		try:
			fn(GAP * i)
		except Exception as e:  # noqa: BLE001
			log(f"방 {i} 실패: {e}")
	les.save_current_level()
	log(f"레벨 저장 {MAP}: 액터 {len(eas.get_all_level_actors())}개")


main()
