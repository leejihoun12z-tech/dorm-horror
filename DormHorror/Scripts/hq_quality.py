"""반실사 품질 올리기 (사용자 12-01 "반실사로 하는데 더 퀄리티 높이는 법" → "다 해봐 최대한 극한으로") — look §15-20
build_hq_slice.py가 분위기(hq_lighting) 뒤·저장 전에 부름(DORM_HQ_QUALITY=1, 기본). 부분만 끄기: DORM_HQ_Q_SKIP="bevel,light,macro,post"
1 bevel  상자(엔진 Cube)로 만든 벽·문틀·트림·가구판이 칼같이 각져 CG처럼 보임 → 같은 크기의 모서리 깎은 메시로 바꿈
         (Geometry Script: 상자 → 면 그룹 모서리 둥글게 → /Game/HQ/Bevel/SM_Bev_<가로x세로x높이>_r<반지름>, 같은 크기는 재사용)
         반지름 = 작은 변의 20% 안에서 벽·판 0.8 cm · 천·이불(HQ/Soft) 2.5 cm. 종이처럼 얇은 것(0.75 cm 미만)은 그대로
2 light  모든 빛에 접촉 그림자(물건이 바닥·벽에 붙어 보이게, 화면 공간 짧은 그림자)
3 macro  상자 벽·천장 재질(M_ExtSurface)이 한 장 반복이라 너무 고름 → 1~4 m 크기의 아주 옅은 밝기·광택 얼룩
         (tools/look/make_macro_noise.py → assets/textures/macro/T_HQ_MacroNoise.png, 월드 투영 MacroScale cm)
4 post   후처리 Lumen 품질 최고 쪽 + 반사 히트 라이팅(하드웨어 레이 트레이싱일 때 거울·유리·광택 바닥에 실제 빛) + 반투명 앞면 반사
ref: ref-stylized-realism §5-2(80.lv·기무라·Faucher) · 하드웨어 레이 트레이싱은 DefaultEngine.ini(SM6)
"""
import os

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
BEV = "/Game/HQ/Bevel"
QDIR = "/Game/Ext/HQ/Quality"
SURF = "/Game/Ext/Masters/M_ExtSurface"
CUBE_PATH = "/Engine/BasicShapes/Cube"

# [작업값]
BEVEL_R = 0.8         # 벽·판 모서리 반지름(cm)
BEVEL_R_SOFT = 2.5    # 천·이불·베개
BEVEL_SEG = 2         # 둥근 면 나눔(0 = 45° 한 면)
MACRO_SCALE = 320.0   # 얼룩 한 장 = 3.2 m
MACRO_COLOR = 0.045   # 밝기 ±4.5%
MACRO_ROUGH = 0.10    # 거칠기 ±0.10
CONTACT = 0.025       # 접촉 그림자 길이(화면 비율)


def log(msg):
	unreal.log(f"[DormQ] {msg}")


def _skip(part):
	return part in [s.strip() for s in os.environ.get("DORM_HQ_Q_SKIP", "").split(",")]


# ---------- 1 모서리 깎기 ----------
def _n(v):
	return f"{v:.1f}".replace(".", "p")


def _bevel_mesh(dx, dy, dz, r, seg):
	name = f"SM_Bev_{_n(dx)}x{_n(dy)}x{_n(dz)}_r{_n(r)}_s{seg}"
	path = f"{BEV}/{name}"
	if eal.does_asset_exist(path):
		return unreal.load_asset(path)
	m = unreal.DynamicMesh()
	po = unreal.GeometryScriptPrimitiveOptions()
	po.set_editor_property("polygroup_mode", unreal.GeometryScriptPrimitivePolygroupMode.PER_FACE)
	po.set_editor_property("uv_mode", unreal.GeometryScriptPrimitiveUVMode.SCALE_TO_FILL)  # 엔진 Cube처럼 면마다 0~1(종이 그림 재질 대비)
	unreal.GeometryScript_Primitives.append_box(m, po, unreal.Transform(), dx, dy, dz, 0, 0, 0, unreal.GeometryScriptPrimitiveOriginMode.CENTER)
	bo = unreal.GeometryScriptMeshBevelOptions()
	bo.set_editor_property("bevel_distance", r)
	bo.set_editor_property("infer_material_id", True)
	bo.set_editor_property("subdivisions", seg)
	bo.set_editor_property("round_weight", 1.0)
	unreal.GeometryScript_MeshModeling.apply_mesh_polygroup_bevel(m, bo)
	so = unreal.GeometryScriptSplitNormalsOptions()
	so.set_editor_property("opening_angle_deg", 50.0)  # 둥근 면은 매끈하게, 상자 면끼리(90°)는 나눔
	unreal.GeometryScript_Normals.compute_split_normals(m, so, unreal.GeometryScriptCalculateNormalsOptions())
	ao = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
	ao.set_editor_property("enable_recompute_tangents", True)
	ao.set_editor_property("enable_collision", False)
	res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(m, path, ao)
	sm = res[0] if isinstance(res, tuple) else res
	if sm is None:
		log(f"모서리 메시 못 만듦 {name}")
		return None
	co = unreal.GeometryScriptCollisionFromMeshOptions()
	co.set_editor_property("emit_transaction", False)
	co.set_editor_property("method", unreal.GeometryScriptCollisionGenerationMethod.ALIGNED_BOXES)  # 원래 Cube처럼 상자 충돌 하나
	unreal.GeometryScript_Collision.set_static_mesh_collision_from_mesh(m, sm, co)
	eal.save_loaded_asset(sm)
	return sm


def bevel_boxes():
	cube = unreal.load_asset(CUBE_PATH)
	n = made = kept = 0
	for a in eas.get_all_level_actors():
		if not isinstance(a, unreal.StaticMeshActor):
			continue
		c = a.static_mesh_component
		if c.static_mesh != cube:
			continue
		s = a.get_actor_scale3d()
		dx, dy, dz = abs(s.x) * 100.0, abs(s.y) * 100.0, abs(s.z) * 100.0
		thin = min(dx, dy, dz)
		lb = a.get_actor_label()
		if thin < 0.75 or lb.startswith("Court_Bed") or any(k in lb for k in ("_Goods", "_ShelfParcel", "_KeyHook", "_Key", "_MailSlot", "_MailTag")):  # 크기가 제각각이거나 작은 것 — 하나마다 새 메시가 생겨서 뺌(중정 풀 포기 · 매점 상품 · 택배, 12-02)
			kept += 1
			continue
		soft = "Soft" in str(a.get_folder_path())
		r = min(BEVEL_R_SOFT if soft else BEVEL_R, thin * 0.2)
		seg = 3 if soft else BEVEL_SEG
		mats = [c.get_material(i) for i in range(c.get_num_materials())]
		before = eal.does_asset_exist(f"{BEV}/SM_Bev_{_n(dx)}x{_n(dy)}x{_n(dz)}_r{_n(r)}_s{seg}")
		sm = _bevel_mesh(round(dx, 1), round(dy, 1), round(dz, 1), round(r, 1), seg)
		if sm is None:
			continue
		made += 0 if before else 1
		c.set_static_mesh(sm)
		a.set_actor_scale3d(unreal.Vector(1, 1, 1))
		for i, mt in enumerate(mats):
			if mt is not None:
				c.set_material(i, mt)
		n += 1
	log(f"모서리 깎기 {n}개(새 메시 {made}) · 얇아서 그대로 {kept}")


# ---------- 2 빛 ----------
def light_contact():
	n = 0
	for a in eas.get_all_level_actors():
		for lc in a.get_components_by_class(unreal.LightComponent):
			try:
				lc.set_editor_property("contact_shadow_length", CONTACT)
				lc.set_editor_property("contact_shadow_length_in_ws", False)
				n += 1
			except Exception as e:  # noqa: BLE001
				log(f"접촉 그림자 못 넣음 {a.get_actor_label()}: {e}")
	log(f"접촉 그림자 {n}개 빛")


# ---------- 3 재질 매크로 변화 ----------
SURF_UV = r"""
float3 n = abs(normalize(N));
float3 w = WP / max(T, 1.0);
float2 uv = (n.z > 0.5) ? w.xy : ((n.x > n.y) ? float2(w.y, -w.z) : float2(w.x, -w.z));
return uv;
"""


def _noise_tex():
	p = f"{QDIR}/T_HQ_MacroNoise"
	if eal.does_asset_exist(p):
		return unreal.load_asset(p)
	src = os.path.normpath(os.path.join(unreal.Paths.project_dir(), "..", "assets", "textures", "macro", "T_HQ_MacroNoise.png"))
	t = unreal.AssetImportTask()
	t.filename = src
	t.destination_path = QDIR
	t.automated = True
	t.save = False
	t.replace_existing = True
	at.import_asset_tasks([t])
	tex = unreal.load_asset(p)
	if tex is None:
		log(f"노이즈 못 가져옴 {src}")
		return None
	tex.set_editor_property("srgb", False)
	tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
	eal.save_loaded_asset(tex)
	return tex


def _scalar(m, name, v, x, y):
	p = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
	p.set_editor_property("parameter_name", name)
	p.set_editor_property("default_value", v)
	return p


def _uvnode(m, wp, nn, tl, x, y):
	c = mel.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
	c.set_editor_property("code", SURF_UV)
	c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT2)
	ins = []
	for nm in ("WP", "N", "T"):
		ci = unreal.CustomInput()
		ci.set_editor_property("input_name", nm)
		ins.append(ci)
	c.set_editor_property("inputs", ins)
	mel.connect_material_expressions(wp, "", c, "WP")
	mel.connect_material_expressions(nn, "", c, "N")
	mel.connect_material_expressions(tl, "", c, "T")
	return c


def _tex(m, name, st, default, uv, x, y):
	s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
	s.set_editor_property("parameter_name", name)
	s.set_editor_property("sampler_type", st)
	s.set_editor_property("texture", default)
	mel.connect_material_expressions(uv, "", s, "UVs")
	return s


def macro_surface():
	"""M_ExtSurface를 같은 자리에서 다시 지음(import_ext_assets.make_surface_master와 같은 입력 + 매크로 얼룩). MI 연결은 그대로"""
	noise = _noise_tex()
	m = unreal.load_asset(SURF)
	if noise is None or m is None:
		return
	mel.delete_all_material_expressions(m)
	wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1500, -100)
	nn = mel.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -1500, 50)
	tl = _scalar(m, "Tiling", 200.0, -1500, 200)
	ms = _scalar(m, "MacroScale", MACRO_SCALE, -1500, 700)
	uv = _uvnode(m, wp, nn, tl, -1200, 0)
	muv = _uvnode(m, wp, nn, ms, -1200, 700)
	CT = unreal.MaterialSamplerType
	bc = _tex(m, "BaseColorTex", CT.SAMPLERTYPE_COLOR, unreal.load_asset("/Engine/EngineResources/DefaultTexture"), uv, -900, -300)
	nm = _tex(m, "NormalTex", CT.SAMPLERTYPE_NORMAL, unreal.load_asset("/Engine/EngineMaterials/DefaultNormal"), uv, -900, -50)
	rg = _tex(m, "RoughTex", CT.SAMPLERTYPE_LINEAR_GRAYSCALE, unreal.load_asset("/Game/Ext/Surfaces/old_terrazzo_tiles/Old_Terrazzo_Tiles_tjnmefcfw_4K_Roughness"), uv, -900, 200)
	ao = _tex(m, "AOTex", CT.SAMPLERTYPE_LINEAR_GRAYSCALE, unreal.load_asset("/Game/Ext/Surfaces/old_terrazzo_tiles/Old_Terrazzo_Tiles_tjnmefcfw_4K_Roughness"), uv, -900, 450)
	mz = _tex(m, "MacroTex", CT.SAMPLERTYPE_MASKS, noise, muv, -900, 700)
	tint = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -900, -500)
	tint.set_editor_property("parameter_name", "Tint")
	tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
	mc = _scalar(m, "MacroColor", MACRO_COLOR, -900, 950)
	mr = _scalar(m, "MacroRough", MACRO_ROUGH, -900, 1050)
	# 밝기: BC × Tint × (1 + MacroColor × (2R − 1))
	code = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -500, -300)
	code.set_editor_property("code", "float k = 1.0 + MC * (2.0 * M.r - 1.0) + MC * 0.5 * (2.0 * M.b - 1.0);\nreturn BC * TT * k;")
	code.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
	ins = []
	for k in ("BC", "TT", "M", "MC"):
		ci = unreal.CustomInput()
		ci.set_editor_property("input_name", k)
		ins.append(ci)
	code.set_editor_property("inputs", ins)
	mel.connect_material_expressions(bc, "RGB", code, "BC")
	mel.connect_material_expressions(tint, "", code, "TT")
	mel.connect_material_expressions(mz, "RGB", code, "M")
	mel.connect_material_expressions(mc, "", code, "MC")
	# 거칠기: R + MacroRough × (2G − 1)
	rc = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -500, 200)
	rc.set_editor_property("code", "return saturate(R + MR * (2.0 * M.g - 1.0));")
	rc.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT1)
	ins = []
	for k in ("R", "M", "MR"):
		ci = unreal.CustomInput()
		ci.set_editor_property("input_name", k)
		ins.append(ci)
	rc.set_editor_property("inputs", ins)
	mel.connect_material_expressions(rg, "R", rc, "R")
	mel.connect_material_expressions(mz, "RGB", rc, "M")
	mel.connect_material_expressions(mr, "", rc, "MR")
	for u, t in ((uv, tl), (muv, ms)):  # 다시 지을 때 첫 입력(월드 위치) 연결만 빠지는 일이 있어 한 번 더(hq_renovate와 같은 이유 — 12-01 SM6에서 "missing input 1 (WP)")
		mel.connect_material_expressions(wp, "", u, "WP")
		mel.connect_material_expressions(nn, "", u, "N")
		mel.connect_material_expressions(t, "", u, "T")
	mel.connect_material_property(code, "", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
	mel.connect_material_property(rc, "", unreal.MaterialProperty.MP_ROUGHNESS)
	mel.connect_material_property(ao, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	log(f"벽·천장 재질 매크로 얼룩(밝기 ±{MACRO_COLOR * 100:.1f}% · 거칠기 ±{MACRO_ROUGH} · {MACRO_SCALE / 100:.1f} m)")


# ---------- 4 후처리 ----------
def _pset(s, name, value):
	try:
		s.set_editor_property(f"override_{name}", True)
		s.set_editor_property(name, value)
		return True
	except Exception as e:  # noqa: BLE001
		log(f"후처리 {name} 못 바꿈: {e}")
		return False


def post():
	n = 0
	for a in eas.get_all_level_actors():
		if not isinstance(a, unreal.PostProcessVolume) or "Toon" in a.get_actor_label():
			continue
		s = a.settings
		_pset(s, "lumen_scene_lighting_quality", 2.0)
		_pset(s, "lumen_scene_detail", 2.0)
		_pset(s, "lumen_scene_lighting_update_speed", 2.0)
		_pset(s, "lumen_final_gather_quality", 3.0)
		_pset(s, "lumen_final_gather_lighting_update_speed", 2.0)
		_pset(s, "lumen_reflection_quality", 2.0)
		_pset(s, "lumen_surface_cache_resolution", 1.0)
		_pset(s, "lumen_ray_lighting_mode", unreal.LumenRayLightingModeOverride.HIT_LIGHTING_FOR_REFLECTIONS)
		_pset(s, "lumen_front_layer_translucency_reflections", True)
		a.set_editor_property("settings", s)
		n += 1
	log(f"후처리 Lumen 품질 {n}개 볼륨")


def lumen_retune():
	"""SM5(엔진 기본)에선 Lumen이 아예 안 돌았음(GI를 꺼도 화면이 같았음, 12-01) → 그동안 없는 간접광을 메우던 값을 되돌림:
	보조광 3개(SR_Fill_Window·SR_Fill_Door·SR_Rim_Corridor) + 천장 반사 보조광 9개(SR_Bounce_*) 빼기 · 201호 낮 빛 ×3 되돌리기(hq_stylized SR_DAY)
	· 간접광 배 1.8/1.6 → 1.0 · 하늘빛 1.35 → 1.0"""
	n = k = 0
	for a in eas.get_all_level_actors():
		lb = a.get_actor_label()
		if isinstance(a, (unreal.PointLight, unreal.RectLight, unreal.SpotLight)) and not lb.startswith(("SR_", "Night_", "Lim_")):
			tags = [str(t) for t in a.tags]
			l = a.get_actor_location()
			if not any(t in ("Mood_Night", "Mood_Liminal") for t in tags):
				for (x0, x1, y0, y1), f in DAY_ZONES:
					if x0 < l.x < x1 and y0 < l.y < y1:
						c = a.light_component
						c.set_intensity(c.intensity * f)
						k += 1
						break
		if lb.startswith(("SR_Fill_", "SR_Rim_", "SR_Bounce_")):
			eas.destroy_actor(a)
			n += 1
		elif isinstance(a, unreal.PostProcessVolume) and "Toon" not in lb:
			s = a.settings
			if s.override_indirect_lighting_intensity:
				s.indirect_lighting_intensity = 1.0
				a.set_editor_property("settings", s)
		elif lb == "SkyLight":
			a.light_component.set_intensity(SKY)
	log(f"Lumen 맞춤: 보조광 {n}개 뺌 · 낮 빛 {k}개 구역별 배율 · 간접광 1.0 · 하늘빛 {SKY}")


SKY = 1.0
# 낮 빛 구역별 배율 — 게임 창 재기(look_shots + look_metrics, 12-01): Lumen이 돈 뒤 201호 ×3(hq_stylized SR_DAY)은 과함 → ×2.3이면 L* 48~50
#   세면실 66 → 낮춤 · 현관 47 → 조금 올림 [작업값]
DAY_ZONES = (
	((400.0, 800.0, 120.0, 720.0), 2.3 / 3.0),   # 201호(hq_stylized ROOM_201)
	((820.0, 1260.0, 120.0, 760.0), 0.75),       # 세면·샤워·화장실
	((-520.0, -20.0, -200.0, 200.0), 1.25),      # 현관
)


# ---------- 7 둘레 소품 (ZZZ식 "좁은 곳에 정보를 꽉" — 가운데는 비우고 벽 둘레만, ref-stylized-realism §5-5 ⑦) ----------
# (라벨, 모델 폴더, x, y, z, yaw, 목표 높이 cm) — 자리는 편집기에서 뽑은 실제 벽·물건 위치 기준(12-01)
PROPS = (  # (라벨, 모델 폴더, x, y, z, yaw, 목표 높이 cm, 벽에 붙이기 {축: (min|max, 벽면 좌표)}, 위에 올릴 받침 라벨)
	("Q_Broom", "wooden_broom", -488.0, -228.0, 0.0, 0.0, 125.0, {"x": ("min", -500.0), "y": ("min", -249.0)}, None),  # 현관문 옆 구석
	("Q_WashBasket", "wicker_basket_01", 842.0, 300.0, 0.0, 10.0, 32.0, {"x": ("min", 822.0)}, None),  # 세면실 서쪽 벽(타일 면 x≈820)
	("Q_WashToiletry", "sf_toiletry_pastel", 842.0, 300.0, 0.0, 0.0, 14.0, None, "Q_WashBasket"),
	("Q_WashLaundry", "sf_laundry_basket", 845.0, 420.0, 0.0, -20.0, 45.0, {"x": ("min", 822.0)}, None),
	("Q_CorrPlant", "potted_plant_02", 760.0, -92.0, 0.0, 30.0, 80.0, {"y": ("min", -118.0)}, None),  # 복도 남쪽 창가
)


# 택배 상자 — cardboard_box 모델은 납작하게 펼친 판이라(12-01 가까이 찍기) 깎은 상자 + 골판지 색 + 테이프로 만듦
# (라벨, x, y, 받침 라벨 또는 None, yaw, (가로, 세로, 높이) cm) — 뒷면은 현관 남쪽 벽(y −249)에 붙임
PARCELS = (
	("Q_Parcel_0", -110.0, -228.0, None, 4.0, (44.0, 34.0, 30.0)),    # 현관 게시판(택배 공지) 아래
	("Q_Parcel_1", -165.0, -232.0, None, -7.0, (30.0, 24.0, 20.0)),
	("Q_Parcel_2", -108.0, -230.0, "Q_Parcel_0", 14.0, (26.0, 20.0, 14.0)),
)


def parcels():
	import hq_finish
	card = hq_finish._mat("M_HQ_Cardboard", (0.47, 0.33, 0.20), 0.88)
	tape = hq_finish._mat("M_HQ_ParcelTape", (0.55, 0.45, 0.30), 0.35)
	label_mat = hq_finish._mat("M_HQ_ParcelLabel", (0.82, 0.82, 0.80), 0.6)
	top = {}
	for label, x, y, on, yaw, (w, d, h) in PARCELS:
		z0 = top.get(on, 0.0)
		sm = _bevel_mesh(w, d, h, 0.6, 2)
		a = eas.spawn_actor_from_object(sm, unreal.Vector(x, y, z0 + h / 2), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
		a.set_actor_label(label)
		a.set_folder_path("HQ/Quality")
		a.static_mesh_component.set_material(0, card)
		if on is None:  # 뒷면을 벽에
			lo, hi = _group_bounds([a])
			a.set_actor_location(a.get_actor_location() + unreal.Vector(0, -249.0 - lo[1], 0), False, False)
		c = a.get_actor_location()
		t = eas.spawn_actor_from_object(_bevel_mesh(6.0, d + 0.4, 0.3, 0.1, 0), unreal.Vector(c.x, c.y, c.z + h / 2 + 0.1), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
		t.set_actor_label(label + "_Tape")
		t.set_folder_path("HQ/Quality")
		t.static_mesh_component.set_material(0, tape)
		t.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
		lb = eas.spawn_actor_from_object(_bevel_mesh(10.0, 7.0, 0.2, 0.1, 0), unreal.Vector(c.x + 0.25 * w, c.y + 0.2 * d, c.z + h / 2 + 0.15), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw + 8))
		lb.set_actor_label(label + "_Label")
		lb.set_folder_path("HQ/Quality")
		lb.static_mesh_component.set_material(0, label_mat)
		lb.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
		top[label] = c.z + h / 2
	log(f"택배 상자 {len(PARCELS)}개")


def _group_bounds(acts):
	lo, hi = [1e9] * 3, [-1e9] * 3
	for a in acts:
		o, e = a.get_actor_bounds(False)
		for i, (c, h) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
			lo[i] = min(lo[i], c - h)
			hi[i] = max(hi[i], c + h)
	return lo, hi


def props(g):
	"""자리는 어림 → 놓은 뒤 실제 크기(경계)를 재서 뒷면을 벽면에 맞춤(처음엔 모델 바닥 크기를 몰라 벽 안으로 12~36 cm 들어갔음, 12-01 검사)"""
	if not g or "put" not in g:
		log("둘레 소품 건너뜀(짓기 스크립트 밖)")
		return
	for a in eas.get_all_level_actors():
		if a.get_actor_label().startswith("Q_"):
			eas.destroy_actor(a)
	placed = {}
	n = 0
	for label, folder, x, y, z, yaw, h, snap, on in PROPS:
		ms = g["ext"](folder)
		if not ms:
			continue
		if on and on in placed:  # 받침 위 가운데
			lo, hi = _group_bounds(placed[on])
			x, y, z = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2]
		acts = g["put"](ms, x, y, z, yaw, label, h=h, folder="HQ/Quality")
		if not acts:
			continue
		if snap:
			lo, hi = _group_bounds(acts)
			d = [0.0, 0.0, 0.0]
			for ax, (side, v) in snap.items():
				i = "xyz".index(ax)
				d[i] = (v - lo[i]) if side == "min" else (v - hi[i])
			for a in acts:
				a.set_actor_location(a.get_actor_location() + unreal.Vector(*d), False, False)
		placed[label] = acts
		n += 1
	parcels()
	log(f"둘레 소품 {n}개")


# ---------- 6 색 보정 LUT (tools/look/make_lut.py → assets/textures/lut/T_HQ_LUT_<N|A|B|C>.png) ----------
LUT_DAY = os.environ.get("DORM_HQ_LUT", "")   # 비교 뒤 고른 것(빈칸 = 안 씀) — 게임 창 비교는 look_shots lut=<이름>:<세기>
LUT_K = 1.0


def import_luts():
	src = os.path.normpath(os.path.join(unreal.Paths.project_dir(), "..", "assets", "textures", "lut"))
	n = 0
	for k in ("N", "A", "B", "C"):
		f = os.path.join(src, f"T_HQ_LUT_{k}.png")
		if not os.path.exists(f):
			continue
		t = unreal.AssetImportTask()
		t.filename = f
		t.destination_path = QDIR
		t.automated = True
		t.save = False
		t.replace_existing = True
		at.import_asset_tasks([t])
		tex = unreal.load_asset(f"{QDIR}/T_HQ_LUT_{k}")
		if tex is None:
			continue
		tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_COLOR_LOOKUP_TABLE)
		eal.save_loaded_asset(tex)
		n += 1
	if LUT_DAY:
		lut = unreal.load_asset(f"{QDIR}/T_HQ_LUT_{LUT_DAY}")
		for a in eas.get_all_level_actors():
			if isinstance(a, unreal.PostProcessVolume) and a.get_actor_label() == "PPV" and lut:
				s = a.settings
				_pset(s, "color_grading_lut", lut)
				_pset(s, "color_grading_intensity", LUT_K)
				a.set_editor_property("settings", s)
	log(f"색 보정 LUT {n}개 가져옴 · 낮 = {LUT_DAY or '안 씀'}")


def apply(g=None):
	for part, fn in (("props", lambda: props(g)), ("lumen", lumen_retune), ("bevel", bevel_boxes), ("light", light_contact), ("macro", macro_surface), ("post", post), ("detail", detail_prep), ("lut", import_luts)):
		if _skip(part):
			log(f"{part} 건너뜀")
			continue
		try:
			fn()
		except Exception as e:  # noqa: BLE001
			unreal.log_error(f"[DormQ] {part} 실패: {e}")


# ---------- 5 벽 디테일: 스위치·콘센트 (2단계 finish_hq_slice에서 — 충돌이 생긴 뒤 선을 쏴서 벽면에 붙임) ----------
# (이름, 종류, 쏘기 시작 x, y, z, 방향) — 방향 = 벽 쪽. 좌표는 문·벽 실제 위치(편집기에서 뽑음, 12-01): 201호 문 x 404~596 · 벽 y≈129 / 세면실 문 x 804~996
WALL_DETAILS = (
	("Det_Switch_201", "switch", 625.0, 260.0, 120.0, "-y"),   # 201호 안, 문 오른쪽
	("Det_Outlet_201E", "outlet", 700.0, 300.0, 32.0, "+x"),   # 201호 동쪽 벽 아래(책상 남쪽 — y 470은 가방에 맞았음)
	("Det_Outlet_201W", "outlet", 520.0, 560.0, 32.0, "-x"),   # 201호 서쪽 벽 아래
	("Det_Switch_Wash", "switch", 1035.0, 260.0, 120.0, "-y"),  # 세면실 안, 문 오른쪽
	("Det_Outlet_Corr", "outlet", 320.0, 0.0, 32.0, "+y"),     # 복도 북쪽 벽 아래
	("Det_Switch_Entry", "switch", -455.0, 120.0, 120.0, "+y"),  # 현관 북쪽 벽, 현관문 옆
)
GRIME_OPACITY = 0.0  # 손때 — 0.2로 넣어 보니 손바닥 모양이 또렷해 낮에 "유령 손자국"처럼 보여 끔(12-01, 밤 연출 후보로 남김) · — 낮 판에서 때 데칼(D_*)은 "밝은 원목 위 갈색 페인트 자국"이라 뺐음(hq_stylized) → 크림 회벽 스위치 둘레만 아주 옅게
DIRV = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}


def _box(label, center, dims, mat):
	sm = _bevel_mesh(round(dims[0], 1), round(dims[1], 1), round(dims[2], 1), round(min(0.3, min(dims) * 0.2), 1), 2)
	a = eas.spawn_actor_from_object(sm, unreal.Vector(*center))
	a.set_actor_label(label)
	a.set_folder_path("HQ/Detail")
	a.static_mesh_component.set_material(0, mat)
	return a


def _disc(label, center, dia, depth, d, mat):
	cyl = unreal.load_asset("/Engine/BasicShapes/Cylinder")
	rot = unreal.Rotator(roll=90.0, pitch=0.0, yaw=0.0) if d[1] else unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0)
	a = eas.spawn_actor_from_object(cyl, unreal.Vector(*center), rot)
	a.set_actor_scale3d(unreal.Vector(dia / 100.0, dia / 100.0, depth / 100.0))
	a.set_actor_label(label)
	a.set_folder_path("HQ/Detail")
	a.static_mesh_component.set_material(0, mat)
	a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
	return a


def _detail_dims():
	"""스위치·콘센트에 쓰는 깎은 판 크기(벽 방향 x/y 둘 다)"""
	out = []
	for W, H in ((7.0, 12.0), (7.0, 11.0)):
		out += [(0.9, W, H), (W, 0.9, H)]
	out += [(0.7, 2.6, 4.6), (2.6, 0.7, 4.6)]
	return out


def detail_prep():
	"""1단계에서 미리 만듦 — 2단계(맵 연 뒤)에서 새 메시 자산을 만들면 비동기 메시 빌드와 부딪쳐 편집기가 죽었음(StaticMeshBuild AsyncTask 확인, 12-01)"""
	import hq_finish
	hq_finish._mat("M_HQ_SwitchPlastic", (0.80, 0.78, 0.73), 0.42)
	hq_finish._mat("M_HQ_OutletHole", (0.03, 0.03, 0.03), 0.7)
	for d in _detail_dims():
		_bevel_mesh(round(d[0], 1), round(d[1], 1), round(d[2], 1), round(min(0.3, min(d) * 0.2), 1), 2)
	src = unreal.load_asset("/Game/Ext/Decals/hand_smear/MI_hand_smear")
	if src is not None:
		p = f"{QDIR}/MI_Q_HandSmear"
		mi = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset("MI_Q_HandSmear", QDIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
		mel.set_material_instance_parent(mi, src)
		mel.set_material_instance_scalar_parameter_value(mi, "Opacity", GRIME_OPACITY)
		eal.save_loaded_asset(mi)
	log("스위치·콘센트 메시·재질 준비")


def _trace(world, x, y, z, d):
	h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z), unreal.Vector(x + d[0] * 250, y + d[1] * 250, z),
		unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
	t = h.to_tuple() if h is not None else None
	return t if t and t[0] and not t[1] else None


def _flat_spot(world, x, y, z, d):
	"""벽은 평면이 아님(기둥·징두리 7~16 cm) — 판 폭(±5 cm)·높이(±7 cm) 다섯 점 깊이가 0.4 cm 안으로 같은 자리를 옆으로 5 cm씩 찾음(최대 60 cm)"""
	for off in [0] + [s * k for k in range(5, 65, 5) for s in (1, -1)]:
		ox, oy = (0.0, off) if d[0] else (off, 0.0)
		pts = []
		for a, b in ((0, 0), (-5, 0), (5, 0), (0, -7), (0, 7)):
			sx, sy = (x + ox, y + oy + a) if d[0] else (x + ox + a, y + oy)
			t = _trace(world, sx, sy, z + b, d)
			if t is None:
				break
			pts.append((t, t[4].x if d[0] else t[4].y))
		if len(pts) == 5 and max(v for _, v in pts) - min(v for _, v in pts) < 0.4:
			t0 = pts[0][0]
			if t0[9] is not None and t0[9].get_actor_label().startswith(("G_", "Decor_", "Desk", "Bunk", "Card_", "Shelf", "Cupboard")):
				continue  # 가구·소품에 맞음
			return t0
	return None


def wall_details():
	world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
	for a in eas.get_all_level_actors():
		if a.get_actor_label().startswith("Det_"):
			eas.destroy_actor(a)
	plastic = unreal.load_asset("/Game/Ext/HQ/M_HQ_SwitchPlastic")
	dark = unreal.load_asset("/Game/Ext/HQ/M_HQ_OutletHole")
	if plastic is None or dark is None:
		log("스위치 재질 없음 — 1단계(build_hq_slice)부터 다시")
		return
	n = 0
	for label, kind, x, y, z, dn in WALL_DETAILS:
		d = DIRV[dn]
		t = _flat_spot(world, x, y, z, d)
		if t is None:
			log(f"평평한 벽 못 찾음 {label}")
			continue
		p = t[4]
		hit = t[9].get_actor_label() if t[9] else "?"
		T = 0.9  # 판 두께
		W, H = (7.0, 12.0) if kind == "switch" else (7.0, 11.0)
		dims = (T, W, H) if d[0] else (W, T, H)
		c = (p.x - d[0] * T / 2, p.y - d[1] * T / 2, z)
		_box(label, c, dims, plastic)
		if kind == "switch":
			grime = unreal.load_asset(f"{QDIR}/MI_Q_HandSmear") if GRIME_OPACITY > 0 else None
			if grime is not None:
				yaw = {(1, 0): 0.0, (-1, 0): 180.0, (0, 1): 90.0, (0, -1): -90.0}[d]
				dc = eas.spawn_actor_from_class(unreal.DecalActor, unreal.Vector(p.x, p.y, z - 2.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
				dc.set_actor_label(label + "_Grime")
				dc.set_folder_path("HQ/Detail")
				dc.decal.set_decal_material(grime)
				dc.decal.set_editor_property("decal_size", unreal.Vector(4.0, 10.0, 14.0))
			rd = (0.7, 2.6, 4.6) if d[0] else (2.6, 0.7, 4.6)
			_box(label + "_Rocker", (p.x - d[0] * (T + 0.3), p.y - d[1] * (T + 0.3), z + 0.4), rd, plastic)
		else:
			fc = (p.x - d[0] * (T + 0.05), p.y - d[1] * (T + 0.05), z)
			_disc(label + "_Face", fc, 4.4, 0.3, d, plastic)
			for k in (-1, 1):  # 구멍 두 개(가로)
				ox, oy = (0.0, k * 0.95) if d[0] else (k * 0.95, 0.0)
				_disc(label + f"_Pin{k}", (fc[0] - d[0] * 0.2 + ox, fc[1] - d[1] * 0.2 + oy, z), 0.55, 0.12, d, dark)
		n += 1
		log(f"{label} → {hit} ({p.x:.0f}, {p.y:.0f}, {z:.0f})")
	log(f"스위치·콘센트 {n}개")
