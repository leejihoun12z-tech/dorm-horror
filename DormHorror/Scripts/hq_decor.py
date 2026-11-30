"""고퀄 한 칸(HQ_Slice) 201호 꾸미기 밀도 (사용자 11-30 "다음 작업" → 방 꾸미기 밀도, ref-stylized-realism §5-5 ⑦).
원칙: 둘레(벽·선반 위·침대 밑)만 촘촘히, 가운데(카드가 서는 곳)는 비움. 사는 사람이 읽히는 종이류(포스터·시간표·폴라로이드·수칙·이름표).
그림 = 저장소 assets/textures/room_paper/*.png (tools/look/make_room_paper.py가 직접 그림 — 다른 사람 그림·상표 없음).
build_hq_slice.py가 DORM_HQ_DECOR=1(기본)일 때 부른다. 자리·크기는 전부 [작업값].
"""
import os
import random

import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
PLANE = unreal.load_asset("/Engine/BasicShapes/Plane")
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
DEST = "/Game/Ext/HQ/Paper"
F = "HQ/Decor"

# 벽 안쪽 면(방 201: 서 x 401 · 동 x 799 · 뒤 y 719 · 앞 y 147) — 면에서 0.4 cm 띄움
# (그림 이름, 붙는 면, 가로 위치, 높이 가운데, 폭 cm, 기울기 도)
WALL = (
	("poster_fest", "E", 628, 178, 40, -2.0),   # 처음 545는 기둥, 580은 동쪽 벽으로 옮긴 찬장(y 520..590)과 겹침
	("poster_photo", "E", 688, 172, 34, 1.5),
	("timetable", "E", 380, 205, 46, 0.0),
	("poster_plant", "B", 705, 178, 38, 1.0),
	("polaroid_0", "B", 628, 196, 10, -6.0),
	("polaroid_1", "B", 642, 178, 10, 4.0),
	("polaroid_2", "B", 630, 160, 10, -2.0),
	("rules_sheet", "E", 255, 172, 21, 0.0),   # 처음 앞벽(640)은 걸린 티셔츠에 가려짐(사용자 11-30)
)
# 문 옆 벽(복도 쪽 면 y≈119 · -y를 봄): 이름표 2(문짝에 붙이면 문을 열 때 따로 놂 → 문 오른쪽 벽) · 방 번호판 · 세면실 표찰
# 이름표는 닫혀 있는 문짝(x 415..500, 복도 쪽 면 y≈120)에 — 문 옆 벽은 나무 창틀에 걸쳐 보였고,
# 열린 짝(오른쪽, 벽 속으로 밀림) 자리에 붙였더니 입구에 떠 보였음(사용자 11-30)
DOOR_TAGS = (("nametag_a", 432, 150, 14), ("nametag_b", 470, 150, 14), ("plate_201", 500, 228, 30), ("plate_wash", 900, 228, 34))
TAG_Y = 122.6  # 직접 만든 미닫이문(sliding_door)의 앞 짝 복도 쪽 면(y 123)
TAPE = (0.95, 0.78, 0.80)


def log(msg):
	unreal.log(f"[DormDecor] {msg}")


def _paper_master():
	p = f"{DEST}/M_HQ_PaperTex"
	if eal.does_asset_exist(p):
		return unreal.load_asset(p)
	m = at.create_asset("M_HQ_PaperTex", DEST, unreal.Material, unreal.MaterialFactoryNew())
	m.set_editor_property("two_sided", True)
	t = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, 0)
	t.set_editor_property("parameter_name", "Tex")
	t.set_editor_property("texture", unreal.load_asset("/Engine/EngineResources/DefaultTexture"))
	r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 250)
	r.set_editor_property("r", 0.85)
	mel.connect_material_property(t, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	return m


def _paper_mi(name, png, master):
	t = unreal.AssetImportTask()
	t.filename = png
	t.destination_path = DEST
	t.automated = True
	t.save = True
	t.replace_existing = True
	at.import_asset_tasks([t])
	tex = unreal.load_asset(f"{DEST}/{name}")
	if tex is None:
		return None, None
	p = f"{DEST}/MI_{name}"
	mi = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(f"MI_{name}", DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
	mel.set_material_instance_parent(mi, master)
	mel.set_material_instance_texture_parameter_value(mi, "Tex", tex)
	eal.save_loaded_asset(mi)
	return mi, tex.blueprint_get_size_y() / max(1, tex.blueprint_get_size_x())


# 면 → (yaw, 면 좌표) · 엔진 Plane을 roll 90으로 세우면 앞면이 +Y를 봄(yaw 90 → -X).
# 처음엔 -Y로 잘못 잡아 뒤 벽·문 그림이 좌우로 뒤집혀 보였음(뒷면이 보임)
FACES = {"E": (90.0, ("x", 799 - 0.4)), "W": (-90.0, ("x", 401 + 0.4)), "B": (180.0, ("y", 719 - 0.4)), "F": (0.0, ("y", 147 + 0.4)), "Door": (180.0, ("y", 119.0))}


def _stick(label, mi, face, u, z, w, h, tilt):
	yaw, (axis, c) = FACES[face]
	loc = unreal.Vector(c, u, z) if axis == "x" else unreal.Vector(u, c, z)
	a = eas.spawn_actor_from_object(PLANE, loc, unreal.Rotator(roll=90.0 + tilt, pitch=0.0, yaw=yaw))
	a.set_actor_scale3d(unreal.Vector(w / 100.0, h / 100.0, 1.0))
	a.static_mesh_component.set_material(0, mi)
	a.static_mesh_component.set_cast_shadow(False)
	a.set_actor_label(label)
	a.set_folder_path(F)
	return a


def _tape(label, face, u, z, mat):
	"""마스킹 테이프 조각(포스터 위 모서리)"""
	yaw, (axis, c) = FACES[face]
	off = -0.3 if face in ("E", "B") else 0.3
	loc = unreal.Vector(c + off, u, z) if axis == "x" else unreal.Vector(u, c + off, z)
	a = eas.spawn_actor_from_object(CUBE, loc, unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw + random.uniform(-25, 25)))
	a.set_actor_scale3d(unreal.Vector(0.07, 0.003, 0.025) if axis == "y" else unreal.Vector(0.003, 0.07, 0.025))
	a.static_mesh_component.set_material(0, mat)
	a.static_mesh_component.set_cast_shadow(False)
	a.set_actor_label(label)
	a.set_folder_path(F)


def decorate(g):
	random.seed(201)
	put, ext, color, top_z = g["put"], g["ext"], g["make_color_mat"], g["top_z"]
	src = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", "assets", "textures", "room_paper"))
	if not os.path.isdir(src):
		log(f"종이 그림 폴더 없음: {src}")
		return
	master = _paper_master()
	tape = color("M_HQ_Tape", TAPE, 0.8)
	n = 0
	for name, face, u, z, w, tilt in WALL:
		mi, ratio = _paper_mi(name, os.path.join(src, f"{name}.png"), master)
		if mi is None:
			continue
		h = w * ratio
		_stick(f"Decor_{name}", mi, face, u, z, w, h, tilt)
		if name.startswith("poster") or name == "timetable":
			for k, du in enumerate((-w / 2 + 3, w / 2 - 3)):
				_tape(f"Decor_{name}_Tape{k}", face, u + du, z + h / 2 - 1, tape)
		n += 1
	for name, u, z, w in DOOR_TAGS:
		mi, ratio = _paper_mi(name, os.path.join(src, f"{name}.png"), master)
		if mi:
			a = _stick(f"Decor_Door_{name}", mi, "Door", u, z, w, w * ratio, 0.0)
			if name.startswith("nametag"):
				l = a.get_actor_location()
				a.set_actor_location(unreal.Vector(l.x, TAG_Y, l.z), False, False)
			n += 1

	# 선반 위·침대 밑
	acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
	cup = acts.get("Cupboard")
	if cup:
		tz = top_z([cup])
		cl = cup.get_actor_location()  # 찬장 자리 기준(동쪽 벽으로 옮김, 사용자 11-30)
		suit = ext("vintage")
		if suit:
			put(suit, cl.x - 4, cl.y - 6, tz, 0, "Decor_Suitcase", h=18, folder=F)
		basket = ext("wicker_basket_01")
		if basket:
			put(basket, cl.x - 6, cl.y + 16, tz, 10, "Decor_Basket", h=14, folder=F)
	box = ext("cardboard_box")
	if box:
		for i, (x, y) in enumerate(((462, 300),)):  # 하나만 — 두 번째(468,395)는 협탁과 16 cm 겹침(audit)  # 아래층 침대 밑 수납 상자
			put(box, x, y, 0, 90 + 6 * i, f"Decor_UnderBed_{i}", h=20, folder=F)
	bin2 = ext("wicker_basket_02")
	if bin2:
		put(bin2, 452, 692, 0, 0, "Decor_FloorBasket", h=26, folder=F)  # 찬장을 동쪽 벽으로 옮긴 자리 대신 창 아래
	log(f"종이 {n}장 · 선반 위·침대 밑 소품")
