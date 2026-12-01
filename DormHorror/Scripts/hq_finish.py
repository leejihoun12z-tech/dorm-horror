"""재질 다듬기(사용자 12-01 걸어 보기: 재질이 어색한 것 + "벽이랑 천장이 너무 그냥 하얀색이라 퀄리티가 떨어져 보여") — look §15-19
build_hq_slice.py에서 카드 놓은 뒤·분위기(hq_lighting) 전에 부름(DORM_HQ_FINISH=1, 기본).
- 회벽·천장: 깨끗한 칠한 회벽 텍스처(tools/look/make_plaster.py, Megascans Moldy Plaster의 고운 결만) + 색(Tint)
  · 벽 = 아이보리 Lab(87, 1, 7) — 스캔 벽 모듈은 tools/look/plaster_tone.py로 같은 색을 텍스처에 입힘 · 천장 = 따뜻한 흰색 Lab(92, 0.5, 4)
- 고른 것: 1 벽거울(새까맘 → 부드러운 거울) · 3 검정 서류가방(뺌) · 6 분전함 · 7 미닫이문 유리(흰 판 → 반투명 젖빛) · 9 세면실 칸막이 · 10 샤워 커튼(금속판처럼 → 천) · 12 현관 우편함
- 현관과 복도 창 모듈이 만나는 모서리: 스캔 기둥의 들쭉날쭉한 옆선 사이로 흰 벽이 보임 → 곧은 나무 덧댐
환경 변수: DORM_HQ_PLASTER_DIR = make_plaster.py 출력 폴더(T_HQ_Plaster_*.png)
"""
import os

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
DEST = "/Game/Ext/HQ/Plaster"
HQ = "/Game/Ext/HQ"
SURF = "/Game/Ext/Masters/M_ExtSurface"
COOLER_YAW = 0.0  # 정수기 앞면(꼭지)이 복도 쪽(+y)으로 — 90은 서쪽을 봤음(게임 창 가까이 찍기)

# 색 = 선형 Tint(텍스처 바탕 평균 0.925로 나눔) [작업값] — sRGB는 주석
TINTS = {
	"MI_HQ_PlasterIvory": ((0.819, 0.748, 0.658), 150.0),  # 벽 아이보리 sRGB(226,217,205)
	"MI_HQ_CeilWarm": ((0.911, 0.867, 0.809), 220.0),      # 천장 sRGB(236,231,224)
	"MI_HQ_PanelPaint": ((0.648, 0.610, 0.539), 40.0),     # 분전함 베이지 회색 sRGB(203,198,187)
	"MI_HQ_MailPaint": ((0.578, 0.624, 0.599), 40.0),      # 우편함 연회녹 sRGB(193,200,196)
	"MI_HQ_StallHPL": ((0.607, 0.528, 0.450), 30.0),       # 칸막이 따뜻한 베이지 sRGB(197,186,173)
	"MI_HQ_LockerPaint": ((0.42, 0.44, 0.45), 40.0),       # 신발장 옆판·칸막이(모델의 무늬 없는 남색 판) 회색 칠
}


def log(msg):
	unreal.log(f"[DormFinish] {msg}")


def _import_tex(src, name, normal=False, linear=False):
	task = unreal.AssetImportTask()
	task.set_editor_property("filename", src)
	task.set_editor_property("destination_path", DEST)
	task.set_editor_property("destination_name", name)
	task.set_editor_property("automated", True)
	task.set_editor_property("replace_existing", True)
	task.set_editor_property("save", False)
	at.import_asset_tasks([task])
	t = unreal.load_asset(f"{DEST}/{name}")
	if t:
		if normal:
			t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
			t.set_editor_property("srgb", False)
		elif linear:
			t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_GRAYSCALE)
			t.set_editor_property("srgb", False)
		eal.save_loaded_asset(t)
	return t


def _mi(name, tint, tiling, tex):
	p = f"{HQ}/{name}"
	mi = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name, HQ, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
	mel.set_material_instance_parent(mi, unreal.load_asset(SURF))
	mel.set_material_instance_texture_parameter_value(mi, "BaseColorTex", tex["bc"])
	mel.set_material_instance_texture_parameter_value(mi, "NormalTex", tex["nm"])
	mel.set_material_instance_texture_parameter_value(mi, "RoughTex", tex["rg"])
	mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(*tint, 1.0))
	mel.set_material_instance_scalar_parameter_value(mi, "Tiling", tiling)
	eal.save_loaded_asset(mi)
	return mi


_MADE = {}  # 이번 짓기에서 이미 만든 재질 — 같은 이름을 두 번 부르면 앞에서 놓은 물건의 재질이 지워져 격자 무늬가 됐음(1·2층 맵: 1층 TV·계단, 12-02)


def _mat(name, rgb, rough, metallic=0.0, opacity=None, two_sided=False):
	if name in _MADE:
		return _MADE[name]
	p = f"{HQ}/{name}"
	if eal.does_asset_exist(p):  # 짓기마다 한 번은 새로(값을 바꾸면 반영되게)
		eal.delete_asset(p)
	m = at.create_asset(name, HQ, unreal.Material, unreal.MaterialFactoryNew())
	c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
	c.set_editor_property("constant", unreal.LinearColor(*rgb, 1.0))
	mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
	for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 150), (metallic, unreal.MaterialProperty.MP_METALLIC, 300)):
		k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, y)
		k.set_editor_property("r", val)
		mel.connect_material_property(k, "", prop)
	if opacity is not None:
		m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
		m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE)
		o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
		o.set_editor_property("r", opacity)
		mel.connect_material_property(o, "", unreal.MaterialProperty.MP_OPACITY)
	if two_sided:
		m.set_editor_property("two_sided", True)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	_MADE[name] = m
	return m


def _two_sided(m):
	"""재질을 양면으로(가져온 모델의 뒤집힌 면 대비). 인스턴스면 기본 속성 덮어쓰기, 재질이면 직접"""
	if m is None:
		return 0
	try:
		if isinstance(m, unreal.MaterialInstanceConstant):
			o = m.get_editor_property("base_property_overrides")
			o.set_editor_property("override_two_sided", True)
			o.set_editor_property("two_sided", True)
			m.set_editor_property("base_property_overrides", o)
			mel.update_material_instance(m)
		elif isinstance(m, unreal.Material):
			m.set_editor_property("two_sided", True)
			mel.recompile_material(m)
		else:
			return 0
		eal.save_loaded_asset(m)
		return 1
	except Exception as e:  # noqa: BLE001
		log(f"양면 못 바꿈 {m.get_name()}: {e}")
		return 0


def _opaque(m):
	"""반투명으로 들어온 인스턴스 재질을 불투명으로(기본 속성 덮어쓰기)"""
	o = m.get_editor_property("base_property_overrides")
	o.set_editor_property("override_blend_mode", True)
	o.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
	m.set_editor_property("base_property_overrides", o)
	mel.update_material_instance(m)
	eal.save_loaded_asset(m)


def _set_all(a, mat):
	for c in a.get_components_by_class(unreal.StaticMeshComponent):
		for i in range(c.get_num_materials()):
			c.set_material(i, mat)


def _uses(a, mat_name):
	for c in a.get_components_by_class(unreal.StaticMeshComponent):
		for i in range(c.get_num_materials()):
			m = c.get_material(i)
			if m and m.get_name() == mat_name:
				return True
	return False


def finish(g, materials_only=False):
	"""materials_only = 재질 바꾸기만(칸 키트 시험 맵처럼 고퀄 한 칸 좌표의 모델·덧댐이 없는 맵, 12-01)"""
	d = os.environ.get("DORM_HQ_PLASTER_DIR", "")
	tex = {}
	if d and os.path.isdir(d):
		tex = {
			"bc": _import_tex(os.path.join(d, "T_HQ_Plaster_BaseColor.png"), "T_HQ_Plaster_BaseColor"),
			"nm": _import_tex(os.path.join(d, "T_HQ_Plaster_Normal.png"), "T_HQ_Plaster_Normal", normal=True),
			"rg": _import_tex(os.path.join(d, "T_HQ_Plaster_Roughness.png"), "T_HQ_Plaster_Roughness", linear=True),
		}
	else:
		log("DORM_HQ_PLASTER_DIR 없음 — 회벽 텍스처 없이 색만 못 바꿈(나머지는 계속)")
	mi = {k: _mi(k, t, tl, tex) for k, (t, tl) in TINTS.items()} if tex else {}
	frost = _mat("M_HQ_FrostGlass", (0.80, 0.86, 0.88), 0.3, opacity=0.55)
	# 거울: 1차 금속 거울(0.12)도 새까맘 — Lumen 반사가 화면 밖(카메라 뒤 방)을 못 찾아 검정이 됨 → 금속 아닌 은은한 회청색 유리처럼(반사는 살짝만)
	mirror = _mat("M_HQ_MirrorSoft", (0.62, 0.67, 0.70), 0.08)
	curtain = _mat("M_HQ_ShowerCurtain3", (0.86, 0.93, 0.92), 0.95, two_sided=True)
	n = {}

	def bump(k):
		n[k] = n.get(k, 0) + 1

	for a in eas.get_all_level_actors():
		lb = a.get_actor_label()
		if lb.startswith("G_SchoolBag"):  # 3 검정 가죽 서류가방(회사원 가방 같아 기숙사와 안 맞음)
			a.destroy_actor()
			bump("서류가방 뺌")
			continue
		if not isinstance(a, unreal.StaticMeshActor):
			continue
		if lb == "Wall_Mirror":  # 1 거울면(MI_Mirror)이 새까맘 → 부드러운 금속 거울
			for c in a.get_components_by_class(unreal.StaticMeshComponent):
				for i in range(c.get_num_materials()):
					m = c.get_material(i)
					if m and m.get_name() == "MI_Mirror":
						c.set_material(i, mirror)
						bump("거울")
		elif lb.startswith("Door_") and "_Glass" in lb:  # 7 미닫이문 유리
			_set_all(a, frost)
			bump("문 유리")
		elif lb.startswith("Shower_Curtain"):  # 10 샤워 커튼
			_set_all(a, curtain)
			bump("샤워 커튼")
		elif not mi:
			continue
		elif lb.startswith("Stall_") and not lb.startswith(("Stall_Leg", "Stall_Top", "Stall_Toilet")):  # 9 칸막이
			_set_all(a, mi["MI_HQ_StallHPL"])
			bump("칸막이")
		elif lb.endswith("_Ceil"):  # 천장(현관·세면실)
			_set_all(a, mi["MI_HQ_CeilWarm"])
			bump("천장")
		elif _uses(a, "M_HQ_Plaster") or _uses(a, "M_HQ_WetPaint"):  # 상자 회벽(현관·세면실 칠·문 위 덩어리)
			_set_all(a, mi["MI_HQ_PlasterIvory"])
			bump("회벽")
	if materials_only:
		log(" · ".join(f"{k} {v}" for k, v in n.items()) + " (재질만)")
		return
	# 분전함·우편함: 재질을 바꿔도 "그냥 네모 상자"(사용자 12-01) → 실제 모델(Sketchfab CC-BY, docs/CREDITS.md)
	models(g, bump)
	# 2차(사용자 12-01 걸어 보기: "겹치는 거 하나랑 나머지는 폴리곤 덩어리 같은 느낌, 재질도 없고")
	second(g, bump, mi)
	# 현관–복도 모서리 덧댐(스캔 창 모듈 기둥의 들쭉날쭉한 옆선 가림)
	box = g["box"]
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood")
	if wood:
		for lb, y0, y1 in (("N", 113.0, 127.0), ("S", -127.0, -113.0)):
			box(f"Entry_Trim_{lb}", -3.0, 11.0, y0, y1, 0.0, g["CH"], wood, folder="HQ/Entrance")
		bump("모서리 덧댐")
	log(" · ".join(f"{k} {v}" for k, v in n.items()))


def models(g, bump):
	"""상자 분전함·우편함을 실제 모델로(사용자 12-01 고름: A 분전함 efimknife · K 애니 학교 신발장 FProSensei)"""
	ext, place = g["ext"], g["place"]
	panel = ext("sf_electrical_panel_a")
	locker = ext("sf_anime_shoe_locker")
	if panel:
		for a in eas.get_all_level_actors():
			if a.get_actor_label().startswith("C_ElecPanel"):
				a.destroy_actor()
		# 모델: 몸통 Object_7(x -17..18, y -5..4 = 앞면 +y), 문 Object_5는 경첩(x -17, y 4)에서 90도 열린 채
		# → 11-30엔 "문이 열려 벽에서 튀어나와 보임"으로 뺐음 → 이번엔 문만 경첩 축으로 -90도 돌려 닫음
		# 복도 북쪽 벽(면 y≈119.5)에 앞면이 -y로: 전체 yaw 180, 뒷면(y -5)이 벽에 닿게 P.y = 114.5 (벽 붙이기가 마저 맞춤)
		px, py, pz = 320.0, 114.5, 161.0
		for m in panel:
			if m.get_name() == "Object_5":  # 문: 국소 원점 (-21, -13)로 옮기고 yaw -90 → 세계에선 P + (21, 13), yaw 90
				place(m, px + 21.0, py + 13.0, pz, 90.0, "C_ElecPanel_Door")
			else:
				place(m, px, py, pz, 180.0, "C_ElecPanel")
		bump("분전함 모델")
	cooler = ext("sf_water_cooler_d")
	if cooler:
		for a in eas.get_all_level_actors():
			if a.get_actor_label().startswith(("C_WaterDisp", "C_WaterBottle", "C_WaterNeck", "C_WaterCap")):
				a.destroy_actor()
		# 물통이 직접 만든 원기둥이라 "폴리곤 덩어리"(사용자 12-01) → 물통 달린 정수기 통째(dmytronikonov, 물통은 ASA21 모델 — 둘 다 CC-BY)
		# 원래 10배 단위(몸통 447·물통 위 600) → 0.24배 = 몸통 약 107 cm · 물통 위 약 144 cm. 자리 = 옛 정수기(복도 남쪽 끝)
		acts = place(cooler, 1140.0, -65.0, 0.0, COOLER_YAW, "C_WaterCooler", scale=(0.24, 0.24, 0.24))
		# 모델 일부 면이 뒤집혀 있어 한쪽에서 보면 겉면 없이 뚫려 보임(사용자 12-01 사진) → 재질을 양면으로
		n2 = 0
		for a in acts:
			for c in a.get_components_by_class(unreal.StaticMeshComponent):
				for i in range(c.get_num_materials()):
					m = c.get_material(i)
					n2 += _two_sided(m)
					if m and m.get_name() == "M_cooler":  # 몸통이 glb에서 반투명(BLEND)으로 들어와 옆판 너머 벽이 비쳤음(사용자 12-01) → 불투명. 물통만 반투명
						_opaque(m)
						bump("정수기 몸통 불투명")
		bump("정수기 모델")
		bump(f"정수기 양면 재질 {n2}")
	if locker:
		for a in eas.get_all_level_actors():
			if a.get_actor_label().startswith("Mail_"):
				a.destroy_actor()
		# 모델 203 × 50 × 199 cm(뒷면 y -1, 바닥 z -2, 앞면 +y) → 0.515배(약 105 × 26 × 103) 두 개를 옛 우편함 자리(x -440..-230, z 95..199)에
		k = 0.515
		for i, x in enumerate((-387.75, -282.25)):
			place(locker, x, -250.0 + 1.0 * k, 95.0 + 2.0 * k, 0.0, f"Entry_ShoeLocker_{i}", scale=(k, k, k), folder="HQ/Entrance")
		bump("신발장 모델 2")


def second(g, bump, mi):
	"""걸어 보기 2차: 겹침 1 + 덩어리 5
	- 세면실 문 안쪽: 스캔 벽 모듈의 회벽 가장자리가 들쭉날쭉 문기둥 옆으로 삐져나옴(현관 모서리와 같은 원인) → 문 양옆 안쪽에 곧은 나무 덧댐
	- 신발장 옆판·칸막이 = 모델의 무늬 없는 남색 → 결 있는 회색 칠
	- 복도 공지문 3장 = 내용 없는 색종이 → 평범한 생활 공지(세탁실·점호 소등·택배, tools/look/make_room_paper.py)
	- 현관 신발장 칸 이름표 = 흰 상자 → 방 번호(201~216호, 한 방 두 칸)
	- 미닫이문 손잡이 = 회색 막대 상자 → 둥근 오목 손잡이(금속 테 + 어두운 안쪽)
	- 바닥 멀티탭(파란 줄무늬 + 줄, 무엇인지 알 수 없음) → 뺌"""
	box = g["box"]
	wood = unreal.load_asset("/Game/JapaneseFurniture_Modern/Materials/Wood/MI_Wood")
	CW, CH = g["CW"], g["CH"]
	if wood:
		for lb, x0, x1 in (("L", 787.0, 801.0), ("R", 999.0, 1013.0)):
			box(f"Wash_DoorTrim_{lb}", x0, x1, CW / 2 + 12.0, CW / 2 + 30.0, 0.0, 214.0, wood, folder="HQ/Wash")
		bump("세면실 문 덧댐")
	# 세면실 안쪽 북쪽 벽 = 복도 벽 모듈 뒷면 그대로라, 모듈 속 젖빛 창살 유리판(C_Transom_1000) 가장자리가 들쭉날쭉한 틈으로 흰 판처럼 보였음
	# (덧댐만으로는 안 가려짐 — 게임 창 가까이 찍기·액터 위치로 확인) → 세면실 쪽에 회벽 판(징두리 위 100 cm부터)
	if mi:
		box("Wash_NorthIn", 1000.0, 1200.0, CW / 2 + 11.0, CW / 2 + 20.0, 100.0, CH - 2.0, mi["MI_HQ_PlasterIvory"], folder="HQ/Wash")  # 1차 1.5 cm 판은 모듈 면과 7 cm 떠 있었음(자동 검사 FLOAT) → 벽 속까지 두껍게
		bump("세면실 북벽 판")
	import hq_decor
	master = hq_decor._paper_master()
	paper_dir = os.path.normpath(os.path.join(unreal.Paths.project_dir(), "..", "assets", "textures", "room_paper"))
	cache = {}

	def paper(name):
		if name not in cache:
			png = os.path.join(paper_dir, f"{name}.png")
			cache[name] = hq_decor._paper_mi(name, png, master)[0] if os.path.exists(png) else None
		return cache[name]

	notices = {"C_Notice_0": "notice_laundry", "C_Notice_1": "notice_lights", "C_Notice_2": "notice_parcel"}
	handle = _mat("M_HQ_HandleMetal", (0.72, 0.70, 0.66), 0.35, metallic=1.0)
	hole = _mat("M_HQ_HandleHole", (0.08, 0.08, 0.09), 0.6)
	cyl = unreal.load_asset("/Engine/BasicShapes/Cylinder")
	for a in eas.get_all_level_actors():
		lb = a.get_actor_label()
		if lb.startswith("G_Powerstrip"):
			a.destroy_actor()
			bump("멀티탭 뺌")
			continue
		if not isinstance(a, unreal.StaticMeshActor):
			continue
		if lb in notices and paper(notices[lb]):
			_set_all(a, paper(notices[lb]))
			bump("공지문")
		elif lb.startswith("Shoe_Tag_"):
			_, _, r_, c_ = lb.split("_")
			room = 201 + (int(r_) * 8 + int(c_)) // 2
			m = paper(f"shoetag_{room}")
			if m:
				_set_all(a, m)
				bump("신발장 이름표")
		elif lb.startswith("Entry_ShoeLocker") and mi:
			for c in a.get_components_by_class(unreal.StaticMeshComponent):
				for i in range(c.get_num_materials()):
					m = c.get_material(i)
					if m and "Material_021" in m.get_name():
						c.set_material(i, mi["MI_HQ_LockerPaint"])
						bump("신발장 옆판")
		elif lb.startswith("Door_") and "_Handle" in lb and cyl:
			o, e = a.get_actor_bounds(False)
			a.destroy_actor()
			yf = o.y - e.y  # 복도 쪽 면
			for nm, d, depth, mat, dy in (("Ring", 5.0, 0.5, handle, 0.25), ("Hole", 3.6, 0.6, hole, 0.2)):
				h = eas.spawn_actor_from_object(cyl, unreal.Vector(o.x, yf - dy, o.z), unreal.Rotator(roll=90.0, pitch=0.0, yaw=0.0))
				h.set_actor_scale3d(unreal.Vector(d / 100.0, d / 100.0, depth / 100.0))
				h.static_mesh_component.set_material(0, mat)
				h.set_actor_label(f"{lb}_{nm}")
				h.set_folder_path("HQ")
			bump("손잡이")

