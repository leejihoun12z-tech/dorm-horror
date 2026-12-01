"""고퀄 한 칸 시험 맵 /Game/Maps/HQ_Slice — 복도 12m(모듈 6개) + 방 하나(4×6m)를 받은 에셋으로 채운다. 여러 번 돌려도 됨.
실행: UnrealEditor.exe DormHorror.uproject -ExecutePythonScript=<이 파일> -unattended
필요: import_megascans.py 결과(/Game/Ext/Megascans) · Fab 가구 팩(/Game/JapaneseFurniture_Modern) ·
      DORM_PH_DIR = Poly Haven old_wood_floor 2k jpg 폴더(CC0). 받는 법 docs/plan/hq-slice-assets.md
좌표: 복도는 +X 방향, 가운데 y=0, 폭 240(남 = -Y = 중정 쪽 창, 북 = +Y = 방 쪽). 방 = x 400..800, y 120..720. 천장 300.
목적: 화풍 손잡이(셀 ↔ 리얼)를 '바탕이 채워진' 화면에서 비교 (look-exploration §15).
"""
import os

import unreal

MAP = "/Game/Maps/HQ_Slice"
EXT = "/Game/Ext"
MQ = f"{EXT}/Megascans"
FUR = "/Game/JapaneseFurniture_Modern/Assets"
PH_DIR = os.environ.get("DORM_PH_DIR", "")
CW, CH, MOD = 240.0, 300.0, 200.0  # 복도 폭, 천장 높이, 모듈 폭(cm)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")


def log(msg):
	unreal.log(f"[DormHQ] {msg}")


def mq(key):
	"""Megascans 폴더 이름(key)의 메시들 — 이름순"""
	out = []
	for p in eal.list_assets(f"{MQ}/{key}", recursive=True):
		a = eal.load_asset(p)
		if isinstance(a, (unreal.StaticMesh, unreal.SkeletalMesh)):  # 관절 있는 모델(곰 인형 등)도
			out.append(a)
	out.sort(key=lambda m: m.get_name())
	if not out:
		log(f"없음: {key}")
	return out


def ext(folder):
	"""/Game/Ext/Models/<folder> 의 메시들(이름순). 유리 등 여러 조각이면 다 같이 놓음"""
	out = []
	for p in eal.list_assets(f"{EXT}/Models/{folder}", recursive=True):
		a = eal.load_asset(p)
		if isinstance(a, unreal.StaticMesh):
			out.append(a)
	out.sort(key=lambda m: m.get_name())
	if not out:
		log(f"없음: Ext/Models/{folder}")
	return out


def ext_mi(rel):
	name = rel.split("/")[-1]
	p = f"{EXT}/{rel}/MI_{name}"
	return unreal.load_asset(p) if eal.does_asset_exist(p) else None


def decal(label, rel, x, y, z, rot, size, opacity=1.0):
	mi = ext_mi(rel)
	if mi is None:
		log(f"데칼 없음: {rel}")
		return None
	a = eas.spawn_actor_from_class(unreal.DecalActor, unreal.Vector(x, y, z), rot)
	a.set_actor_label(label)
	a.set_folder_path("HQ/Decal")
	c = a.decal
	c.set_decal_material(mi)
	c.set_editor_property("decal_size", unreal.Vector(*size))
	return a


def place(meshes, x, y, z=0.0, yaw=0.0, label="", scale=(1, 1, 1), folder="HQ"):
	acts = []
	for m in meshes if isinstance(meshes, list) else [meshes]:
		a = eas.spawn_actor_from_object(m, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
		a.set_actor_scale3d(unreal.Vector(*scale))
		a.set_actor_label(label or m.get_name())
		a.set_folder_path(folder)
		acts.append(a)
	return acts


def top_z(acts):
	"""놓은 액터들의 맨 윗면 높이(cm) — 그 위에 소품을 올릴 때"""
	z = 0.0
	for a in acts:
		o, e = a.get_actor_bounds(False)
		z = max(z, o.z + e.z)
	return z


def rest_on(acts, z):
	"""놓은 액터 묶음의 아랫면을 높이 z에 맞춤(피벗이 가운데인 소품도 뜨거나 묻히지 않게)"""
	if not acts:
		return acts
	low = min(a.get_actor_bounds(False)[0].z - a.get_actor_bounds(False)[1].z for a in acts)
	for a in acts:
		l = a.get_actor_location()
		a.set_actor_location(unreal.Vector(l.x, l.y, l.z + (z - low)), False, False)
	return acts


def put(meshes, x, y, z=0.0, yaw=0.0, label="", s=1.0, skip=(), folder="HQ/Girl", h=None):
	"""외부 모델용: 피벗이 엉뚱해도 묶음의 바닥 가운데를 (x, y, z)에 맞춤. s = 단위 맞추는 배율, h = 목표 높이(cm, 주면 s 대신 자동),
	skip = 빼낼 조각 이름(바닥판 등). 조각들이 같은 자리에 놓이므로 배율을 같이 바꿔도 모양이 안 흐트러짐"""
	ms = [m for m in meshes if not any(k in m.get_name().lower() for k in skip)]
	acts = place(ms, x, y, z, yaw, label, scale=(s, s, s), folder=folder)
	if not acts:
		return acts
	if h:
		zs = [(a.get_actor_bounds(False)[0].z, a.get_actor_bounds(False)[1].z) for a in acts]
		cur = max(o + e for o, e in zs) - min(o - e for o, e in zs)
		k = h / cur if cur > 0.01 else 1.0
		for a in acts:
			a.set_actor_scale3d(unreal.Vector(s * k, s * k, s * k))
	lo = [1e9, 1e9, 1e9]
	hi = [-1e9, -1e9, -1e9]
	for a in acts:
		o, e = a.get_actor_bounds(False)
		for i, (c, h) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
			lo[i] = min(lo[i], c - h)
			hi[i] = max(hi[i], c + h)
	d = unreal.Vector(x - (lo[0] + hi[0]) / 2, y - (lo[1] + hi[1]) / 2, z - lo[2])
	for a in acts:
		a.set_actor_location(a.get_actor_location() + d, False, False)
	return acts


def _group_bounds(grp):
	lo = [1e9, 1e9, 1e9]
	hi = [-1e9, -1e9, -1e9]
	for a in grp:
		o, e = a.get_actor_bounds(False)
		for k, (c, h) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
			lo[k] = min(lo[k], c - h)
			hi[k] = max(hi[k], c + h)
	return lo, hi


def arrange_on_desk(layout, desk_label):
	"""책상 윗면 범위 안의 비율 자리(fx, fy)로 소품 묶음 가운데를 옮김(높이는 그대로)"""
	acts = eas.get_all_level_actors()
	desk = [a for a in acts if a.get_actor_label() == desk_label]
	if not desk:
		return
	dlo, dhi = _group_bounds(desk)
	for lb, (fx, fy) in layout.items():
		grp = [a for a in acts if a.get_actor_label() == lb]
		if not grp:
			continue
		glo, ghi = _group_bounds(grp)
		tx = dlo[0] + (dhi[0] - dlo[0]) * fx
		ty = dlo[1] + (dhi[1] - dlo[1]) * fy
		d = unreal.Vector(tx - (glo[0] + ghi[0]) / 2, ty - (glo[1] + ghi[1]) / 2, 0)
		for a in grp:
			a.set_actor_location(a.get_actor_location() + d, False, False)
	log(f"책상 위 정리 {desk_label}: x {dlo[0]:.0f}..{dhi[0]:.0f} y {dlo[1]:.0f}..{dhi[1]:.0f}")


def cup_bounds(acts):
	return _group_bounds(acts)


def keep_on_desk(labels, desk_label, margin=4.0):
	"""책상 위 소품이 책상 밖 허공에 뜨지 않게, 묶음 바닥 범위를 책상 윗면 범위 안으로 밀어 넣음(사용자 11-30 컵·스탠드가 떠 있음)"""
	acts = eas.get_all_level_actors()
	desk = [a for a in acts if a.get_actor_label() == desk_label]
	if not desk:
		return
	lo = [1e9, 1e9]
	hi = [-1e9, -1e9]
	for a in desk:
		o, e = a.get_actor_bounds(False)
		lo = [min(lo[0], o.x - e.x), min(lo[1], o.y - e.y)]
		hi = [max(hi[0], o.x + e.x), max(hi[1], o.y + e.y)]
	for lb in labels:
		grp = [a for a in acts if a.get_actor_label() == lb]
		if not grp:
			continue
		glo = [1e9, 1e9]
		ghi = [-1e9, -1e9]
		for a in grp:
			o, e = a.get_actor_bounds(False)
			glo = [min(glo[0], o.x - e.x), min(glo[1], o.y - e.y)]
			ghi = [max(ghi[0], o.x + e.x), max(ghi[1], o.y + e.y)]
		d = []
		for k in range(2):
			if ghi[k] - glo[k] > hi[k] - lo[k] - 2 * margin:
				d.append(((lo[k] + hi[k]) - (glo[k] + ghi[k])) / 2)
			elif glo[k] < lo[k] + margin:
				d.append(lo[k] + margin - glo[k])
			elif ghi[k] > hi[k] - margin:
				d.append(hi[k] - margin - ghi[k])
			else:
				d.append(0.0)
		if abs(d[0]) > 0.1 or abs(d[1]) > 0.1:
			for a in grp:
				a.set_actor_location(a.get_actor_location() + unreal.Vector(d[0], d[1], 0), False, False)
			log(f"책상 위로 옮김 {lb} ({d[0]:.0f}, {d[1]:.0f})")


def girl_props(desk_top, side_top):
	"""여학생 생활 소품(사용자 11-30 "1순위 받아", free-assets §6). Sketchfab은 단위가 제각각이라 배율 s로 실제 크기에 맞춤.
	방: x 400..800, y 120..720 · 2층 침대 서쪽(x 405..517, y 226..434, 아래층 매트리스 윗면 ≈ 48, 위층 ≈ 148)"""
	# 침대: 곰 인형·오리 인형·접은 수건·모자, 침대 옆 털 슬리퍼·옷 더미
	# 곰 인형(sf_teddy_bears)은 관절 모델(스켈레탈)이라 몸통이 안 놓이고 리본만 남음 → 보류, 대신 쿠션
	# 지그재그 쿠션(G_Pillow)은 뺌: 줄인 모양이 덩어리처럼 어색함(사용자 12-01) · 침대에 원래 베개가 있음
	put(ext("sf_duck_plush"), 470, 300, 148, 80, "G_Duck", s=0.2)
	put(ext("folded_towel"), 465, 405, 48, 90, "G_Towel_Bed")
	put(ext("urban_camping_gear_hat_fabric_worn_01"), 465, 400, 148, 30, "G_Hat")
	put(ext("sf_fuzzy_slippers"), 545, 300, 0, 75, "G_Slippers")
	put(ext("sf_pile_of_clothes"), 575, 470, 0, 20, "G_Clothes", s=0.08)
	# 창가 책상(니미코, 윗면 70): 탁상 거울·화장품·빗·드라이어
	put(ext("sf_table_mirror"), 585, 665, 70, 180, "G_Mirror", s=1.6)
	# 화장품(sf_makeup)은 뺌: 떠 있는 막대 두 개가 콤팩트 본체 조각(Black) 안에 같이 들어 있어 조각을 빼도 안 없어짐(사용자 12-01, 조각별로 따로 찍어 확인)
	#   → 세숫대야에 쓰는 파스텔 화장품 병 묶음(깨끗한 모델)을 책상 위에
	put(ext("sf_toiletry_pastel"), 560, 628, 70, 200, "G_Makeup", s=0.6)
	put(ext("sf_comb_brush"), 617, 618, 70, 35, "G_Comb", s=0.001)
	dry = put(ext("sf_hair_dryer"), 552, 662, 70, 150, "G_Dryer", s=0.11)
	for a in dry:  # 손잡이로 세워 두면 책상 모서리에 위태롭게 서 있음(사용자 12-01) → 옆으로 눕힘
		a.set_actor_rotation(unreal.Rotator(roll=90.0, pitch=0.0, yaw=150.0), False)
	if dry:
		rest_on(dry, 70)
	# 동쪽 책상: 노트북·탁상 달력·연필꽂이·노트·커피 컵, 바닥에 멀티탭·배낭·가방
	put(ext("sf_laptop"), 742, 368, desk_top, 90, "G_Laptop", s=0.011)  # 화면이 벽 쪽 · 자판이 의자 쪽(처음 -90은 반대, 사용자 11-30)
	put(ext("sf_desk_calendar"), 775, 336, desk_top, 70, "G_Calendar", s=2.5)  # 앞면이 의자 쪽
	# 연필·펜: Poly Haven stationery는 조각들이 높이별로 쌓인 진열 배치라 그대로 놓으면 펜이 허공에 층층이 뜸(사용자 11-30)
	#   → 연필꽂이만 놓고 펜·연필은 꽂이 안에 세워 꽂음 · 지우개는 책상 위
	st_parts = {m.get_name(): m for m in ext("stationery")}
	cup = [m for k, m in st_parts.items() if k.endswith("pencilcup")]
	if cup:
		ca = put(cup, 772, 405, desk_top, 0, "G_Pens")
		lo_c, hi_c = (lambda b: b)(cup_bounds(ca))
		cx, cy = (lo_c[0] + hi_c[0]) / 2, (lo_c[1] + hi_c[1]) / 2
		for i, k in enumerate(sorted(k for k in st_parts if k.endswith(("pen_blue", "pen_red", "pen_fancy", "pencil_new_a", "pencil_used")))):
			off = ((i % 3) - 1) * 1.6, ((i // 3) - 0.5) * 1.6
			a = eas.spawn_actor_from_object(st_parts[k], unreal.Vector(cx + off[0], cy + off[1], lo_c[2] + 1.0), unreal.Rotator(roll=0.0, pitch=84.0 - 3 * i, yaw=30.0 * i))
			a.set_actor_label("G_Pens")
			a.set_folder_path("HQ/Girl")
			o, e = a.get_actor_bounds(False)
			# 피벗이 펜 가운데가 아니라 돌리면 꽂이 밖으로 휘어 나감(사용자 12-01) → 상자 가운데를 꽂이 가운데로
			a.set_actor_location(a.get_actor_location() + unreal.Vector(cx + off[0] - o.x, cy + off[1] - o.y, lo_c[2] + 1.0 - (o.z - e.z)), False, False)
	er = [m for k, m in st_parts.items() if k.endswith("eraser")]
	if er:
		put(er, 752, 395, desk_top, 20, "G_Eraser")
	put(ext("office_notebook_leather_old_01"), 735, 412, desk_top, 70, "G_Notebook")
	put(ext("travel_coffee_cup"), 760, 392, desk_top, 0, "G_Cup")
	put(ext("sf_powerstrip"), 785, 318, 0, 90, "G_Powerstrip", s=0.6, skip=("ground",))  # 처음 책상 밑(서랍 속)에 박힘 → 북쪽은 빨래 바구니와 겹침(audit) → 책상 남쪽 바닥
	put(ext("sf_grey_backpack"), 700, 455, 0, 200, "G_Backpack", s=0.75)
	put(ext("sf_school_bag"), 787, 290, 0, 90, "G_SchoolBag")
	# 협탁: 자명종·사진 액자 · 바닥: 탁상 선풍기
	put(ext("alarm_clock_01"), 450, 452, side_top, 80, "G_Alarm")
	put(ext("standing_picture_frame_01"), 432, 488, side_top, 75, "G_Photo")
	# 탁상 선풍기(G_Fan)는 뺌: 머리 없이 흰 받침만 보임(사용자 11-30)
	# 빨래: 건조대(문 옆 동쪽 벽)+수건, 빨래 바구니, 옷걸이 스탠드
	# 빨래 건조대·수건은 뺌: 처음 자리는 옷걸이 스탠드·코트를 관통했고, 옮긴 자리는 201호 입구를 막음(사용자 11-30 · walk_test)
	put(ext("sf_laundry_basket"), 762, 470, 0, 30, "G_Laundry", s=0.0023)  # 처음 y 495는 찬장(y 520~)과 겹침(사용자 11-30)
	put(ext("wooden_standing_coat_hanger"), 775, 170, 0, 0, "G_CoatHanger")
	# 세숫대야 + 세면용품(목욕 바구니 대신), 창가 화분, 책장 위 책
	basin = put(ext("sf_wash_basin"), 482, 590, 0, 0, "G_Basin", s=1.2)
	put(ext("sf_toiletry_pastel"), 482, 590, (top_z(basin) - 10) if basin else 5, 0, "G_Toiletry", s=0.6)
	put(ext("potted_plant_02"), 706, 693, 0, 0, "G_Plant")
	put(ext("book_encyclopedia_set_01"), 772, 660, 107, -90, "G_Books", s=0.9)
	# 복도: 공중전화(벽, 앞면 확인 필요)·장화·쓰레기봉투
	# 책상 위 자리 나누기(fx 0 = 방 쪽 → 1 = 벽 쪽, fy 0 = 남 → 1 = 북). 허공 소품을 밀어 넣기만 했더니 서로 겹침(사용자 11-30)
	arrange_on_desk({"Desk_E_Lamp": (0.80, 0.14), "G_Notebook": (0.30, 0.86), "G_Pens": (0.82, 0.66), "G_Cup": (0.82, 0.48),
		"G_Laptop": (0.40, 0.46), "G_Calendar": (0.84, 0.88), "G_Eraser": (0.55, 0.70)}, "Desk_E")
	keep_on_desk(("G_Laptop", "G_Calendar", "G_Pens", "G_Notebook", "G_Cup", "Desk_E_Lamp", "G_Eraser"), "Desk_E")
	put(ext("korean_public_payphone_01"), 55, CW / 2 - 16, 105, 180, "C_Payphone", folder="HQ")  # 처음 x 120은 옷걸이 막대가 관통
	put(ext("rubber_boots"), 345, CW / 2 - 18, 0, 90, "C_Boots", skip=("dirt",), folder="HQ")
	put(ext("trashbag"), 1160, 40, 0, 30, "C_Trashbag", folder="HQ")


def box(label, x0, x1, y0, y1, z0, z1, mat, folder="HQ"):
	a = eas.spawn_actor_from_object(CUBE, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
	a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100))
	a.static_mesh_component.set_material(0, mat)
	a.set_actor_label(label)
	a.set_folder_path(folder)
	return a


# ---------- 재질 ----------
def import_tex(fn, srgb):
	dest = f"{EXT}/PolyHaven"
	name = os.path.splitext(fn)[0]
	if eal.does_asset_exist(f"{dest}/{name}"):
		return unreal.load_asset(f"{dest}/{name}")
	t = unreal.AssetImportTask()
	t.filename = os.path.join(PH_DIR, fn)
	t.destination_path = dest
	t.automated = True
	t.save = True
	at.import_asset_tasks([t])
	tex = unreal.load_asset(f"{dest}/{name}")
	tex.set_editor_property("srgb", srgb)
	if "nor" in fn:
		tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
	if "arm" in fn:
		tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
	eal.save_loaded_asset(tex)
	return tex


def make_floor_mat():
	p = f"{EXT}/HQ/M_HQ_OldWoodFloor"
	if eal.does_asset_exist(p):
		return unreal.load_asset(p)
	diff = import_tex("old_wood_floor_diff_2k.jpg", True)
	nor = import_tex("old_wood_floor_nor_dx_2k.jpg", False)
	arm = import_tex("old_wood_floor_arm_2k.jpg", False)
	m = at.create_asset("M_HQ_OldWoodFloor", f"{EXT}/HQ", unreal.Material, unreal.MaterialFactoryNew())
	wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -900, 0)
	mask = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, -750, 0)
	mask.set_editor_property("r", True)
	mask.set_editor_property("g", True)
	mask.set_editor_property("b", False)
	mel.connect_material_expressions(wp, "", mask, "")
	div = mel.create_material_expression(m, unreal.MaterialExpressionDivide, -600, 0)
	div.set_editor_property("const_b", 200.0)  # 텍스처 한 장 = 2m
	mel.connect_material_expressions(mask, "", div, "A")
	samples = []
	for i, (tex, st) in enumerate(((diff, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),
			(nor, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL), (arm, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS))):
		s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -400, -200 + 220 * i)
		s.set_editor_property("texture", tex)
		s.set_editor_property("sampler_type", st)
		mel.connect_material_expressions(div, "", s, "UVs")
		samples.append(s)
	mel.connect_material_property(samples[0], "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(samples[1], "RGB", unreal.MaterialProperty.MP_NORMAL)
	mel.connect_material_property(samples[2], "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
	mel.connect_material_property(samples[2], "G", unreal.MaterialProperty.MP_ROUGHNESS)
	mel.connect_material_property(samples[2], "B", unreal.MaterialProperty.MP_METALLIC)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	return m


def make_grass_mat():
	"""바깥 땅 = 마른 잔디(사용자 11-30 "마른 잔디로"). Cicitoon 잔디 땅 텍스처(Fab Standard, AI 허용)를
	월드 투영 + 채도 빼기(Desaturation) + 마른 풀빛 곱하기. 큰 무늬로 덜 마른 곳을 조금 섞어 단조로움을 깸. 없으면 None"""
	land = "/Game/JapaneseStyleRoom/Texture/Land/T_Ryokan_LandscapeGrass_01_"
	if not eal.does_asset_exist(land + "basecolor"):
		log("잔디 텍스처 없음 → 단색 땅")
		return None
	path = f"{EXT}/HQ/M_HQ_GrassDry"
	if eal.does_asset_exist(path):
		m = unreal.load_asset(path)
		mel.delete_all_material_expressions(m)
	else:
		m = at.create_asset("M_HQ_GrassDry", f"{EXT}/HQ", unreal.Material, unreal.MaterialFactoryNew())

	def node(cls, x, y):
		return mel.create_material_expression(m, cls, x, y)

	wp = node(unreal.MaterialExpressionWorldPosition, -1300, 0)
	mask = node(unreal.MaterialExpressionComponentMask, -1150, 0)
	mask.set_editor_property("r", True)
	mask.set_editor_property("g", True)
	mask.set_editor_property("b", False)
	mel.connect_material_expressions(wp, "", mask, "")
	uv = node(unreal.MaterialExpressionDivide, -1000, 0)
	uv.set_editor_property("const_b", 350.0)  # 한 장 = 3.5m
	mel.connect_material_expressions(mask, "", uv, "A")
	uv_big = node(unreal.MaterialExpressionDivide, -1000, 300)
	uv_big.set_editor_property("const_b", 4200.0)  # 큰 얼룩용
	mel.connect_material_expressions(mask, "", uv_big, "A")

	def tex(suf, st, x, y, src):
		t = node(unreal.MaterialExpressionTextureSample, x, y)
		t.set_editor_property("texture", unreal.load_asset(land + suf))
		t.set_editor_property("sampler_type", st)
		mel.connect_material_expressions(src, "", t, "UVs")
		return t

	bc = tex("basecolor", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -800, -300, uv)
	big = tex("basecolor", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, -800, 300, uv_big)
	nm = tex("normal", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, -800, 0, uv)
	rg = tex("roughness", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, -800, 600, uv)  # 이 텍스처는 Masks 형식(회색조로 두면 컴파일 실패 → 기본 회색 재질)
	des = node(unreal.MaterialExpressionDesaturation, -550, -300)
	mel.connect_material_expressions(bc, "RGB", des, "")
	amt = node(unreal.MaterialExpressionScalarParameter, -550, -450)
	amt.set_editor_property("parameter_name", "DryAmount")
	amt.set_editor_property("default_value", 0.8)
	mix = node(unreal.MaterialExpressionLinearInterpolate, -350, -350)
	mel.connect_material_expressions(bc, "RGB", mix, "A")
	mel.connect_material_expressions(des, "", mix, "B")
	mel.connect_material_expressions(amt, "", mix, "Alpha")
	dry = node(unreal.MaterialExpressionVectorParameter, -350, -550)
	dry.set_editor_property("parameter_name", "DryTint")
	dry.set_editor_property("default_value", unreal.LinearColor(1.90, 1.45, 0.85, 1.0))  # 마른 풀(누런 갈색). 채도 뺀 잔디가 어두워(약 0.18) 1보다 크게 곱함
	moist = node(unreal.MaterialExpressionVectorParameter, -350, -700)
	moist.set_editor_property("parameter_name", "MoistTint")
	moist.set_editor_property("default_value", unreal.LinearColor(1.35, 1.45, 0.85, 1.0))  # 덜 마른 곳(옅은 풀빛)
	gch = node(unreal.MaterialExpressionComponentMask, -550, 300)
	gch.set_editor_property("g", True)
	mel.connect_material_expressions(big, "RGB", gch, "")
	patch = node(unreal.MaterialExpressionLinearInterpolate, -150, -600)
	mel.connect_material_expressions(dry, "", patch, "A")
	mel.connect_material_expressions(moist, "", patch, "B")
	mel.connect_material_expressions(gch, "", patch, "Alpha")
	mul = node(unreal.MaterialExpressionMultiply, 0, -350)
	mel.connect_material_expressions(mix, "", mul, "A")
	mel.connect_material_expressions(patch, "", mul, "B")
	mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
	mel.connect_material_property(rg, "R", unreal.MaterialProperty.MP_ROUGHNESS)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	log("마른 잔디 재질 M_HQ_GrassDry")
	return m


def make_color_mat(name, rgb, rough):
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


# ---------- 건물 ----------
def sliding_door(label, x0, x1, folder="HQ"):
	"""깨끗한 미닫이문(직접 만듦): 나무 문틀 + 두 짝(아래 나무 · 위 젖빛 유리 · 손잡이), 오른쪽 짝을 왼쪽 짝 뒤로 밀어 엶.
	스캔 문(door_wooden_old_02)은 위 들보가 찢어진 듯 너덜거리고, 벽 속으로 민 짝이 옆 창살 사이로 비쳤음(사용자 11-30).
	복도 벽 면 y = CW/2(120), 벽 두께 약 18. 문틀·문짝은 충돌 있음(열린 쪽으로 지나감)"""
	nim = "/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood"
	wood = unreal.load_asset(nim) if eal.does_asset_exist(nim) else make_color_mat("M_HQ_LightWood", (0.62, 0.48, 0.32), 0.6)
	glass = make_color_mat("M_HQ_DoorGlass", (0.86, 0.89, 0.90), 0.25)
	dark = make_color_mat("M_HQ_DoorHandle", (0.12, 0.12, 0.13), 0.35)
	y0, y1 = CW / 2 - 1, CW / 2 + 19
	acts = [box(f"{label}_PostL", x0, x0 + 7, y0, y1, 0, 208, wood, folder),
		box(f"{label}_PostR", x1 - 7, x1, y0, y1, 0, 208, wood, folder),
		box(f"{label}_Head", x0, x1, y0, y1, 200, 208, wood, folder),
		box(f"{label}_Sill", x0, x1, y0, y1, 0, 0.8, wood, folder)]
	w = (x1 - x0 - 14) / 2 + 2
	for i, py in enumerate((CW / 2 + 3, CW / 2 + 8)):  # 0 = 앞(복도 쪽, 닫힌 짝) · 1 = 뒤로 민 짝
		px = x0 + 7
		acts.append(box(f"{label}_Panel{i}", px, px + w, py, py + 3.5, 1, 199, wood, folder))
		acts.append(box(f"{label}_Glass{i}", px + 9, px + w - 9, py - 0.2, py + 3.7, 100, 186, glass, folder))
		acts.append(box(f"{label}_Handle{i}", px + w - 13, px + w - 9, py - 0.5, py, 92, 112, dark, folder))
	return acts


def open_sliding(acts):
	"""미닫이 문(door_wooden_old_02) 한 짝을 다른 짝 앞으로 밀어 열고, 문틀·문짝 충돌을 끔.
	처음엔 닫혀 있고 문틀 충돌이 입구까지 막아 방에 못 들어갔음(사용자 11-30 "방에 어떻게 들어가")"""
	for a in acts:
		c = a.static_mesh_component
		if "TIER1_001_MatID_2" in c.static_mesh.get_name():
			l = a.get_actor_location()
			a.set_actor_location(unreal.Vector(l.x + 86, l.y - 3, l.z), False, False)
		c.set_collision_profile_name("NoCollision")  # set_collision_enabled만으로는 저장 뒤 프로필(BlockAll)로 돌아가 문턱에서 막혔음
		c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
	return acts


def wall_run(kind_at, x0, y, yaw, n):
	"""+X로 n개 모듈. yaw 0 = 앞면 +Y, yaw 180 = 앞면 -Y(원점이 오른쪽 끝)."""
	for i in range(n):
		k = kind_at(i)
		if k is None:
			continue
		x = x0 + MOD * i + (MOD if yaw == 180 else 0)
		place(mq(k), x, y, 0, yaw, f"W_{k}_{i}")


def build(floor_mat, plaster):
	# 바닥(복도 + 방, 두께 10) · 바깥 땅
	terr = ext_mi("Surfaces/old_terrazzo_tiles") or floor_mat
	box("Floor_Corridor", -220, 1420, -150, CW / 2, -10, 0, terr)
	box("Floor_Room", -220, 1420, CW / 2, 760, -10, 0, floor_mat)
	box("Ground", -3000, 4000, -3000, 4000, -60, -12, make_grass_mat() or make_color_mat("M_HQ_Ground", (0.16, 0.18, 0.12), 0.95))
	# 복도 남쪽(중정 쪽) = 창·벽 번갈아, 앞면 +Y
	wall_run(lambda i: "window_wood_modular" if i % 2 == 0 else "wall_wooden_modular_01", 0, -CW / 2, 0, 6)
	# 복도 북쪽(방 쪽) = 벽, 앞면 -Y. 모듈 2(x 400..600) = 미닫이 문
	wall_run(lambda i: None if i == 2 else "wall_wooden_modular_02", 0, CW / 2, 180, 6)
	sliding_door("Door_201", 400, 600)
	# 문 위 덩어리: 벽 복도 쪽 면(y≈119)에 맞춤 — 처음(±8)은 복도로 7 cm 튀어나왔음(사용자 걸어 보기 11-30)
	box("Door_201_Lintel", 400, 600, CW / 2 - 0.5, CW / 2 + 16, 208, CH + 20, plaster)
	# 복도 북쪽 벽 모듈의 빈 창살(유리 없음) 뒤에 젖빛 유리 — 벽 두께 안이라 막힌 곳에선 안 보임(사용자 11-30)
	transom = make_color_mat("M_HQ_TransomGlass", (0.84, 0.88, 0.89), 0.2)
	for x0, x1 in ((0, 400), (600, 800), (1000, 1200)):
		box(f"C_Transom_{x0}", x0 + 2, x1 - 2, CW / 2 + 8.5, CW / 2 + 9.5, 102, 238, transom)
	# 옛 "一年" 일본 학교 명패(sign_wooden_old)는 뺌 → 방 번호판은 hq_decor가 붙임
	# 복도 끝(동·서) = 창 모듈, 옆 틈은 벽 모듈로 겹쳐 막음
	for x, yaw in ((0, -90), (1200, 90)):
		sgn = 1 if yaw == -90 else -1
		for k, y in (("window_wood_modular", 100 * sgn), ("wall_wooden_modular_02", 300 * sgn), ("wall_wooden_modular_02", -100 * sgn)):
			place(mq(k), x, y, 0, yaw, f"End_{k}")
	# 천장(복도) — 판 201x400, 0..201 x · 0..400 y
	for i in range(7):
		place(mq("ceiling_wooden_old_01")[:1], -100 + MOD * i, -200, CH + 8, 0, f"Ceil_{i}")
	# 방 201: x 400..800, y 120..720
	place(mq("wall_wooden_modular_02"), 600, CW / 2 + 18, 0, 0, "R_Front_in")  # 문 옆 안쪽 면
	for k in range(3):
		place(mq("wall_wooden_modular_01"), 400, CW / 2 + MOD * (k + 1), 0, -90, f"R_West_{k}")
		place(mq("wall_wooden_modular_01"), 800, CW / 2 + MOD * k, 0, 90, f"R_East_{k}")
	place(mq("window_wood_modular"), 600, 720, 0, 180, "R_Back_win")
	place(mq("wall_wooden_modular_01"), 800, 720, 0, 180, "R_Back_wall")
	for i in range(2):
		for j in range(2):
			place(mq("ceiling_wooden_old_01")[:1], 400 + MOD * i, 120 + 400 * j, CH + 8, 0, f"R_Ceil_{i}{j}")
	# 바깥 덮개(빛 새는 것 막기) — 지붕 판
	box("Roof", -220, 1420, -400, 760, CH + 20, CH + 40, plaster)


def furnish():
	f = lambda p: unreal.load_asset(f"{FUR}/{p}")  # noqa: E731
	# 방: 기숙사 일체형 가구(위 침대 + 아래 책상, Sketchfab CC-BY GinZeH, 3.6 x 5.0m) — 없으면 가구 팩 침대
	sysu = ext("sf_sysu_dorm_furniture") if os.environ.get("DORM_HQ_SYSU") == "1" else []  # 텍스처 없는 흰 모델·4인용이라 기본은 끔(배치 참고용)
	if sysu:
		place(sysu, 420, 700, 0, 0, "Dorm_LoftBeds")
	else:
		# 2층 침대(Sketchfab CC-BY Evan Petrov, 텍스처 있음): 서쪽 벽에 세로로. 조각들이 자기 원점 기준(-6,-107)에 모여 있어 yaw 90이면 월드 +107,-6만큼 밀림
		dorm = ext("sf_dormitory_assets")
		bunk = [m for m in dorm if m.get_name() in {f"Object_{n}" for n in (6, 8, 10, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38)}]
		if bunk:
			place(bunk, 461 - 107, 330 + 6, 0, 90, "Bunk_W")
			side = [m for m in dorm if m.get_name() == "Object_12"]  # 협탁(원점 기준 -108,211)
			if side:
				place(side, 440 + 108, 470 - 211, 0, 0, "Bunk_Side")
			desk_e = place(mq("desk_wooden_worn_02"), 745, 380, 0, 90, "Desk_E")
			place(mq("chair_wooden_old_02"), 690, 390, 0, -80, "Chair_E")
			# 위층 매트리스·이불·베개 = 아래층 것을 그대로 100cm 위에(위층 틀 아랫면 ≈ 124)
			upper = [m for m in dorm if m.get_name() in ("Object_6", "Object_8", "Object_10")]
			place(upper, 461 - 107, 330 + 6, 100, 90, "Bunk_W_Upper")
			# 생활 소품: 책상 위(서류 더미·스탠드), 협탁 위 티슈, 벽 게시판·선반·거울, 바닥 바구니·베개
			top = top_z(desk_e)
			# 서류 더미(Desk_E_Papers)는 뺌: 책상(59×92)이 작아 노트북·달력과 겹침(사용자 11-30)
			rest_on(place(ext("office_lamp_metal_old"), 770, 430, top, 200, "Desk_E_Lamp"), top)
			place(ext("office_pinboard_felt_stained"), 797, 380, 130, 90, "Wall_Pinboard")
			side_a = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "Bunk_Side"]
			# 벽 선반·상자: 처음 y 520은 벽 기둥을 관통(사용자 11-30) → 기둥 사이
			shelf_w = place(f("Shelves/SM_Wallshelf_90"), 406, 574, 150, 90, "Wall_Shelf_W")
			rest_on(place(f("SmallStorage/SM_Basket_02"), 412, 574, 162, 90, "Wall_Shelf_Basket"), top_z(shelf_w))
			place(f("Props/SM_Mirror_Wall"), 720, 152, 150, 0, "Wall_Mirror")  # yaw 180은 거울 면이 벽을 봐서 뒤판만 보였음(사용자 11-30 사진·audit 가까이 찍기)  # 방 앞벽 안쪽 면(R_Front_in y≈138+8) 바로 앞
			place(f("Props/SM_UmbrellaStand"), 625, 170, 0, 0, "Umbrella")
			girl_props(top_z(desk_e), top_z(side_a) if side_a else 71)
		else:
			place(f("Bed/SM_Bed_01_100_Single"), 420, 300, 0, 0, "Bed_A")
			place(f("Bed/SM_Mattress_100"), 420, 300, 26, 0, "Mat_A")
			place(f("Bed/SM_Bed_01_100_Single"), 780, 300, 0, 180, "Bed_B")
			place(f("Bed/SM_Mattress_100"), 780, 300, 26, 180, "Mat_B")
		place(f("Tables/SM_Table_01"), 600, 640, 0, 0, "Desk")
		place(f("Cupboards/SM_Cupboard_01_Narrow"), 782, 556, 0, -90, "Cupboard")  # 처음 창 앞(430,680)이라 창 커튼과 겹침(사용자 11-30) → 동쪽 벽
		place(f("Shelves/SM_Bookshelf_03_Low"), 770, 660, 0, -90, "Shelf")
	place(f("Props/SM_Dustbin_01"), 600, 690, 0, 0, "Bin")
	place(f("Cushion/SM_FloorCushion_01"), 600, 560, 0, 0, "Cushion")
	place(f("Light/SM_Tablelamp_01"), 640, 650, 72, 0, "Lamp")
	arrange_on_desk({"G_Mirror": (0.50, 0.78), "Lamp": (0.12, 0.72), "G_Makeup": (0.30, 0.30), "G_Comb": (0.62, 0.28), "G_Dryer": (0.88, 0.62)}, "Desk")
	keep_on_desk(("G_Mirror", "Lamp", "G_Makeup", "G_Comb", "G_Dryer"), "Desk")
	# 복도: 신발장 대신 낡은 선반 · 난로 · 의자 · 칠판(게시판 대용)
	# 자리 [작업값] — 사용자 걸어 보기(11-30)로 옮김: 장은 세면실 문 앞을 막아 서쪽으로, 난로는 정수기에 붙어 창 밑으로
	place(mq("shelf_wooden_old"), 110, CW / 2 - 25, 0, 180, "C_Shelf")
	# 난로(C_Stove)는 뺌: 리모델링한 기숙사에 옛 교실 난로가 어색함(사용자 11-30)
	place(mq("chair_wooden_old_02"), 300, -CW / 2 + 35, 0, 20, "C_Chair")
	# 칠판(C_Board)은 뺌: 교실 물건이고, 세면실 문 옆으로 옮겼더니 문틀과 겹침(사용자 11-30)
	# 복도 옷걸이 막대(C_Rack)는 뺌: 공중전화 관통 → 기둥 가로지름 → 공중전화·분전함 사이 회벽 칸에 안 들어감(사용자 11-30 · audit)
	# 2차(무료 1순위): 설비·데칼·창밖 (look-exploration §15-2)
	cam = ext("security_camera_01")
	if cam:
		place(cam, 1160, -CW / 2 + 12, CH - 30, 150, "C_CCTV")
	clock = ext("wall_clock")
	if clock:
		place(clock, 760, CW / 2 - 4, 235, 180, "C_Clock")
	R = unreal.Rotator
	decal("D_Leak_Win1", "Decals/leakage", 200, -CW / 2 + 4, 70, R(roll=0.0, pitch=0.0, yaw=-90.0), (20, 90, 110))
	decal("D_Leak_End", "Decals/leakage", 1196, 60, 240, R(roll=0.0, pitch=0.0, yaw=180.0), (20, 70, 90))
	decal("D_Crack", "Decals/wall_crack", 700, -CW / 2 + 4, 230, R(roll=0.0, pitch=0.0, yaw=-90.0), (15, 40, 40))  # 칠판 피해 남쪽 벽 회벽
	decal("D_Foot1", "Decals/mud_footprint", 760, -25, 0, R(roll=0.0, pitch=-90.0, yaw=0.0), (15, 40, 80))
	decal("D_Foot2", "Decals/mud_footprint", 1020, 10, 0, R(roll=0.0, pitch=-90.0, yaw=8.0), (15, 40, 80))
	decal("D_Hand", "Decals/hand_smear", 470, CW / 2 - 6, 125, R(roll=0.0, pitch=0.0, yaw=90.0), (10, 25, 25))
	# 방 창 건너편(북쪽): 기숙사 다른 동 정면. 모듈 앞면이 -Y라 yaw 0이면 방을 봄
	# (예전엔 남쪽 y -1600에 세웠는데 뒷면이 보여 안 그려졌고, 스피어홀도 가렸음)
	BY, BZ = 1750.0, -12.0
	fnd = ext("bld_foundation_set")[:1]
	trim = ext("bld_trim_set_01")[:1]
	for i in range(9):
		x = -300 + 200 * i
		if fnd:
			place(fnd, x, BY, BZ, 0, f"Far_Fnd_{i}", folder="HQ/Outside")
		for fl in range(3):
			key = "bld_entrance_main" if (fl == 0 and i == 4) else "bld_window_02"
			place(ext(key)[:2], x, BY, BZ + 150 + 429 * fl, 0, f"Far_{key}_{i}_{fl}", folder="HQ/Outside")
		if trim:
			place(trim, x, BY, BZ + 150 + 429 * 3, 0, f"Far_Trim_{i}", folder="HQ/Outside")
	# 바깥 식물·돌(Cicitoon, Fab Standard): 중정 = 소나무·덤불·돌, 북쪽 = 나무 몇 그루
	plant = lambda n: unreal.load_asset(f"/Game/JapaneseStyleRoom/Meshs/{n}")  # noqa: E731
	if eal.does_asset_exist("/Game/JapaneseStyleRoom/Meshs/Plant/SM_Ryokan_JapaneseBlackPine_01"):
		for i, (n, x, y, yaw, sc) in enumerate((
				("Plant/SM_Ryokan_JapaneseBlackPine_01", 420, -1250, 30, 1.0),
				("Plant/SM_Ryokan_JapaneseBlackPine_02", 1250, -1500, 160, 0.9),
				("Plant/SM_Ryokan_Pine_TreeTall_01", -350, -1700, 0, 1.0),
				("Plant/SM_Ryokan_Bush_02", 650, -480, 0, 0.6),
				("Plant/SM_Japanese_Bush_01", 120, -330, 40, 1.2),
				("Plant/SM_Japanese_Bush_01", 300, -360, 200, 1.0),
				("Plant/SM_Japanese_Bush_01", 980, -340, 90, 1.3),
				("Rocks/SM_Ryokan_GroundStone_02", 700, -700, 20, 1.0),
				("Rocks/SM_Ryokan_GroundStone_03", 760, -790, 70, 1.0),
				("Plant/SM_Tree_01", -350, 1150, 0, 1.0),
				("Plant/SM_Tree_02", 1500, 1250, 120, 0.9),
				("Plant/SM_Japanese_Bush_01", 600, 900, 0, 1.4),
				("Plant/SM_Ryokan_Bush_02", 400, 1500, 60, 0.5))):
			m = plant(n)
			if m:
				place(m, x, y, -12, yaw, f"Out_{n.split('/')[-1]}_{i}", scale=(sc, sc, sc), folder="HQ/Outside")
	# Sketchfab(CC-BY) 복도 설비 — 단위가 제각각이라 배율을 맞춤
	fe = ext("sf_fire_extinguisher")
	if fe:
		place(fe, 1110, CW / 2 - 18, 25, 180, "C_Extinguisher", scale=(0.25, 0.25, 0.25))
	# 분전함: Sketchfab 모델은 문이 열린 채라 벽에서 튀어나와 보임(사용자 11-30) → 닫힌 철 상자를 직접
	pm = make_color_mat("M_HQ_PanelMetal", (0.70, 0.71, 0.70), 0.45)
	ps = make_color_mat("M_HQ_Drain", (0.08, 0.08, 0.09), 0.5)
	pw = make_color_mat("M_HQ_Warn", (0.95, 0.78, 0.15), 0.6)
	y1 = CW / 2 - 0.5
	box("C_ElecPanel", 300, 340, y1 - 11, y1, 135, 187, pm)
	box("C_ElecPanel_Seam", 300.5, 339.5, y1 - 11.3, y1 - 11, 138.5, 139, ps)
	box("C_ElecPanel_Lock", 333, 336, y1 - 12, y1 - 11, 158, 166, ps)
	box("C_ElecPanel_Warn", 316, 324, y1 - 11.4, y1 - 11, 170, 178, pw)
	wd = [m for m in ext("sf_water_dispenser") if m.get_name() == "Object_4"]  # 본체만 — 물통 모델은 바닥의 검은 예비 물통까지 한 덩어리(사용자 11-30)
	if wd:
		place(wd, 1140, -CW / 2 + 55, 0, 90, "C_WaterDisp")
		cyl = unreal.load_asset("/Engine/BasicShapes/Cylinder")
		water = make_color_mat("M_HQ_WaterBottle", (0.55, 0.72, 0.86), 0.12)
		cap = make_color_mat("M_HQ_BottleCap", (0.2, 0.35, 0.7), 0.4)
		for lb, z, d, hh, m in (("C_WaterBottle", 113, 27, 40, water), ("C_WaterNeck", 105, 10, 9, water), ("C_WaterCap", 152, 9, 4, cap)):
			a = eas.spawn_actor_from_object(cyl, unreal.Vector(1140, -CW / 2 + 55, z + hh / 2))
			a.set_actor_scale3d(unreal.Vector(d / 100, d / 100, hh / 100))
			a.static_mesh_component.set_material(0, m)
			a.set_actor_label(lb)
			a.set_folder_path("HQ")
	es = ext("sf_exit_sign")
	if es:
		place(es, 1196, 0, 80, 90, "C_ExitSign", scale=(0.012, 0.012, 0.012))
	# 창밖 원경: 1911년 광주 수피아여학교 '스피어홀'(Sketchfab CC-BY, 광주 문화예술 인문스토리 플랫폼)
	sh = ext("sf_speer_hall")
	if sh:
		place(sh, 600, -2700, -12, 0, "Far_SpeerHall", folder="HQ/Outside")
	tree = "/Game/Megaplant_Library/Tree_Yoshino_Cherry/Tree_Yoshino_Cherry_01/Tree_Yoshino_Cherry_01_A"
	if eal.does_asset_exist(tree):
		for i, (x, y) in enumerate(((150, -800), (850, -950))):
			a = eas.spawn_actor_from_object(unreal.load_asset(tree), unreal.Vector(x, y, -12), unreal.Rotator(roll=0.0, pitch=0.0, yaw=40.0 * i))
			a.set_actor_label(f"Cherry_{i}")
			a.set_folder_path("HQ/Outside")


def world():
	sun = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000), unreal.Rotator(roll=0.0, pitch=-32.0, yaw=75.0))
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
	slc.set_intensity(1.0)
	eas.spawn_actor_from_class(unreal.VolumetricCloud, unreal.Vector(0, 0, 0)).set_actor_label("Clouds")
	fog = eas.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
	fog.set_actor_label("Fog")
	fog.component.set_fog_density(0.03)
	# 복도·방 천장 등 = 가구 팩 천장등 + 사각 조명(아래로)
	fl = ext("fluorescent_ceiling_lamp")
	fl = [m for m in fl if "vgyidebaw" in m.get_path_name()] or fl[:1]
	for i, x in enumerate((200, 600, 1000)):
		fx = place(fl, x, 0, CH + 5, 0, f"Fluo_{i}", folder="HQ/Light")
		for a in fx:
			a.static_mesh_component.set_cast_shadow(False)
		import hq_lighting
		hq_lighting.fluo_tubes(fx, f"Fluo_{i}", "HQ/Light")
		rl = eas.spawn_actor_from_class(unreal.RectLight, unreal.Vector(x, 0, CH - 18), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0))
		rl.set_actor_label(f"FluoLight_{i}")
		rl.set_folder_path("HQ/Light")
		c = rl.rect_light_component
		c.set_intensity(14.0)
		c.set_light_color(unreal.LinearColor(0.95, 0.97, 1.0, 1.0))
		c.set_editor_property("source_width", 115.0)
		c.set_editor_property("source_height", 18.0)
		c.set_editor_property("barn_door_angle", 80.0)
		c.set_attenuation_radius(900.0)
	lamp = unreal.load_asset(f"{FUR}/Light/SM_CeilingLight_01")
	for i, (x, y) in enumerate(((600, 420),)):
		for a in place(lamp, x, y, CH - 25, 0, f"Lamp_{i}", folder="HQ/Light"):
			a.static_mesh_component.set_cast_shadow(False)  # 등갓 무늬 그림자 끔
		pl = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, CH - 45))
		pl.set_actor_label(f"LampLight_{i}")
		pl.set_folder_path("HQ/Light")
		c = pl.point_light_component
		c.set_intensity(8.0)
		c.set_light_color(unreal.LinearColor(1.0, 0.90, 0.76, 1.0))
		c.set_editor_property("source_radius", 12.0)
		c.set_attenuation_radius(800.0)
	# 후처리: PPV(노출·흐림) + PPV_Toon(PP_Toon, 비교 때 무게를 바꿈)
	ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
	ppv.set_actor_label("PPV")
	ppv.set_editor_property("unbound", True)
	s = ppv.settings
	s.set_editor_property("override_auto_exposure_bias", True)
	s.set_editor_property("auto_exposure_bias", -0.3)
	s.set_editor_property("override_motion_blur_amount", True)
	s.set_editor_property("motion_blur_amount", 0.0)
	ppv.set_editor_property("settings", s)
	tv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
	tv.set_actor_label("PPV_Toon")
	tv.set_editor_property("unbound", True)
	tv.set_editor_property("blend_weight", 1.0)
	s = tv.settings
	wb = unreal.WeightedBlendables()
	wb.set_editor_property("array", [unreal.WeightedBlendable(weight=1.0, object=unreal.load_asset("/Game/Look/PP_Toon"))])
	s.set_editor_property("weighted_blendables", wb)
	tv.set_editor_property("settings", s)
	ps = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(80, -30, 100), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
	ps.set_actor_label("PlayerStart")
	for a in (sun, skl, fog, ppv, tv, ps):
		a.set_folder_path("HQ/World")


def main():
	floor_mat = make_floor_mat()
	plaster = make_color_mat("M_HQ_Plaster", (0.80, 0.77, 0.70), 0.9)
	if eal.does_asset_exist(MAP):
		les.load_level(MAP)
		eas.destroy_actors(eas.get_all_level_actors())
	else:
		les.new_level(MAP)
	world()
	build(floor_mat, plaster)
	furnish()
	reno = int(os.environ.get("DORM_HQ_RENO", "0"))  # 0 = 고치기 전 · 1 = 다 칠함+낡은 티 · 2 = 깔끔 (look §15-8·15-9)
	if reno:
		import sys
		here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
		if here not in sys.path:
			sys.path.insert(0, here)
		import hq_renovate
		hq_renovate.renovate(reno, globals(), os.environ.get("DORM_HQ_PAL", "rose"))  # 색: rose|mint|lavender|green
	if os.environ.get("DORM_HQ_SOFT", "1") == "1":  # 천·소품으로 따뜻한 색(look §15-10). 0 = 끔
		import sys
		here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
		if here not in sys.path:
			sys.path.insert(0, here)
		import hq_soft
		hq_soft.soften(globals())
	if os.environ.get("DORM_HQ_DECOR", "1") == "1":  # 201호 꾸미기 밀도: 포스터·시간표·폴라로이드·수칙·이름표·선반 위(hq_decor.py, look §15-15)
		import sys
		here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
		if here not in sys.path:
			sys.path.insert(0, here)
		import hq_decor
		hq_decor.decorate(globals())
	if os.environ.get("DORM_HQ_SPACES", "1") == "1":  # 공간 늘리기: 세면·샤워·화장실 + 현관 홀(hq_spaces.py, look §15-14)
		import sys
		here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
		if here not in sys.path:
			sys.path.insert(0, here)
		import hq_spaces
		hq_spaces.build(globals())
	sr = os.environ.get("DORM_HQ_SR", "0")
	if sr in ("1", "2"):  # 반실사 시험(look §15-12): 1 = 배경 셀 끔 + 빛·안개·색 연출 · 2 = 1 + 깨끗한 바닥·때 뺀 벽(§15-13)
		import sys
		here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
		if here not in sys.path:
			sys.path.insert(0, here)
		import hq_stylized
		hq_stylized.stylize()
		if sr == "2":
			hq_stylized.clean_surfaces()
	if os.environ.get("DORM_HQ_CARDS", "1") == "1":  # 캐릭터 카드(종이인형 빌보드) 임시 세팅(tech-plan §5-5-5)
		import sys
		here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
		if here not in sys.path:
			sys.path.insert(0, here)
		import paper_cards
		paper_cards.place_cards()
	import sys
	here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
	if here not in sys.path:
		sys.path.insert(0, here)
	if os.environ.get("DORM_HQ_FINISH", "1") == "1":  # 재질 다듬기: 회벽·천장 결·색 + 어색한 재질(hq_finish.py, look §15-19)
		import hq_finish
		hq_finish.finish(globals())
	if os.environ.get("DORM_HQ_MOODS", "1") == "1":  # 분위기 세 벌(낮·밤·리미널) — 플레이 중 C++가 태그로 고름(hq_lighting.py, look §15-18)
		import hq_lighting
		import hq_spaces
		g = globals()
		g["_special_mat_for_mood"] = hq_spaces._special_mat
		hq_lighting.build(g)
	if os.environ.get("DORM_HQ_QUALITY", "1") == "1":  # 반실사 품질 올리기: 모서리 깎기·접촉 그림자·벽 얼룩·Lumen 품질(hq_quality.py, look §15-20)
		import hq_quality
		hq_quality.apply(globals())
	# 벽 붙이기·검사는 여기서 하지 않음: 막 놓은 스캔 모델은 모양 충돌이 몇 초 뒤에야 만들어져서, 바로 쏜 선이 벽을 통과함
	# (look §15-16 원인 7) → 2단계 Scripts/finish_hq_slice.py(-ExecCmds, 몇 초 기다린 뒤 붙이기·저장·검사)
	les.save_current_level()
	log(f"레벨 저장 {MAP}: 액터 {len(eas.get_all_level_actors())}개")


main()
