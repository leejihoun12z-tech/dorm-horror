"""종이인형 카드(캐릭터 빌보드) — 임시 세팅 (사용자 11-30 "뽑아둔 캐릭터 일러스트 임시로 빌보드 세팅", tech-plan §5-5-5).
build_hq_slice.py가 DORM_HQ_CARDS=1(기본)일 때 부른다. 카드 PNG = 저장소 assets/characters/cards/card_*.png
(만드는 법: tools/dev/make_cast_cards.py).

카드 = 엔진 Plane 한 장을 세운 것 + 재질 M_PaperCard:
  - 늘 나를 봄: 세로축으로만 카메라를 향해 돎(World Position Offset, 액터 회전과 무관) — 편집기 화면·찍기에서도 동작
  - 바탕 = 그림 알파로 오려냄(Masked) · 빛·그림자는 3D 맵 조명을 받음 + 그림이 너무 죽지 않게 은은한 자체 밝기(Glow)
  - 앞모습 한 장만(뒷모습·카드 뒤집기·콩콩 걷기는 나중, §5-5-5 표)
값은 전부 [작업값].
"""
import os

import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DEST = "/Game/Characters/Cards"
PLANE = "/Engine/BasicShapes/Plane"

# 라벨, 카드 이름, x, y, 키(cm, 칼선 포함) — HQ_Slice 좌표(방 201: x 400..800 · y 120..720, 복도: y -120..120)
CAST = (
	("Card_Potoo", "potoo", 500, 520, 160.0),       # 쏙독새 — 방, 창가 쪽
	("Card_Backmouth", "backmouth", 690, 520, 158.0),  # 뒤통수 입 — 방, 동쪽 책상 앞
	("Card_Hachi", "hachi", 470, -30, 195.0),       # 팔척 — 복도, 201호 문 앞 · 사람 키 약 185(모자·칼선 포함 195), 사용자 11-30 "180~190 정도로"
	("Card_Angler", "angler", 830, 35, 162.0),      # 초롱아귀 — 복도
)

FACE_CODE = """
float3 d = WP - OP;
float3 r0 = normalize(float3(RX.x, RX.y, 0.0) + float3(1e-5, 0.0, 0.0));
float h = dot(d, r0);
float3 tc = CP - OP; tc.z = 0.0;
tc = normalize(tc + float3(1e-4, 0.0, 0.0));
float3 r = normalize(cross(float3(0.0, 0.0, 1.0), tc)) * Flip;
return OP + r * h + float3(0.0, 0.0, d.z) - WP;
"""

NORMAL_CODE = """
float3 tc = CP - OP; tc.z = 0.0;
return normalize(tc + float3(1e-4, 0.0, 0.0));
"""


def log(msg):
	unreal.log(f"[DormCard] {msg}")


def _node(m, cls, x, y):
	return mel.create_material_expression(m, cls, x, y)


def _custom(m, code, ins, x, y):
	c = _node(m, unreal.MaterialExpressionCustom, x, y)
	c.set_editor_property("code", code)
	c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
	lst = []
	for n in ins:
		ci = unreal.CustomInput()
		ci.set_editor_property("input_name", n)
		lst.append(ci)
	c.set_editor_property("inputs", lst)
	return c


def make_material(sample_tex):
	p = f"{DEST}/M_PaperCard"
	if eal.does_asset_exist(p):
		m = unreal.load_asset(p)
		mel.delete_all_material_expressions(m)
	else:
		m = at.create_asset("M_PaperCard", DEST, unreal.Material, unreal.MaterialFactoryNew())
	m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
	m.set_editor_property("two_sided", True)
	m.set_editor_property("tangent_space_normal", False)
	m.set_editor_property("opacity_mask_clip_value", 0.5)

	tex = _node(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, -300)
	tex.set_editor_property("parameter_name", "Card")
	tex.set_editor_property("texture", sample_tex)
	glow = _node(m, unreal.MaterialExpressionScalarParameter, -700, -100)
	glow.set_editor_property("parameter_name", "Glow")
	glow.set_editor_property("default_value", 0.18)
	mul = _node(m, unreal.MaterialExpressionMultiply, -400, -150)
	mel.connect_material_expressions(tex, "RGB", mul, "A")
	mel.connect_material_expressions(glow, "", mul, "B")
	rough = _node(m, unreal.MaterialExpressionConstant, -400, -40)
	rough.set_editor_property("r", 0.9)
	spec = _node(m, unreal.MaterialExpressionConstant, -400, 20)
	spec.set_editor_property("r", 0.2)

	wp = _node(m, unreal.MaterialExpressionWorldPosition, -900, 200)
	try:
		wp.set_editor_property("world_position_shader_offset", unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
	except Exception as e:  # noqa: BLE001
		log(f"월드 위치 오프셋 설정 못 함: {e}")
	op = _node(m, unreal.MaterialExpressionObjectPositionWS, -900, 300)
	cp = _node(m, unreal.MaterialExpressionCameraPositionWS, -900, 400)
	axis = _node(m, unreal.MaterialExpressionConstant3Vector, -1100, 500)
	axis.set_editor_property("constant", unreal.LinearColor(1, 0, 0, 0))
	tr = _node(m, unreal.MaterialExpressionTransform, -900, 500)
	tr.set_editor_property("transform_source_type", unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL)
	tr.set_editor_property("transform_type", unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
	mel.connect_material_expressions(axis, "", tr, "")
	flip = _node(m, unreal.MaterialExpressionScalarParameter, -900, 600)
	flip.set_editor_property("parameter_name", "Flip")
	flip.set_editor_property("default_value", -1.0)  # +1이면 그림 좌우가 뒤집혀 보였음(팔척 가방 위치로 확인)

	face = _custom(m, FACE_CODE, ("WP", "OP", "CP", "RX", "Flip"), -500, 300)
	nrm = _custom(m, NORMAL_CODE, ("CP", "OP"), -500, 550)

	def wire():
		for src, pin in ((wp, "WP"), (op, "OP"), (cp, "CP"), (tr, "RX"), (flip, "Flip")):
			mel.connect_material_expressions(src, "", face, pin)
		for src, pin in ((cp, "CP"), (op, "OP")):
			mel.connect_material_expressions(src, "", nrm, pin)
	wire()
	wire()  # 다시 지을 때 위치 입력이 빠지는 일이 있어 한 번 더(look §15-9 함정)
	mel.connect_material_property(tex, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(tex, "A", unreal.MaterialProperty.MP_OPACITY_MASK)
	mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
	mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
	mel.connect_material_property(spec, "", unreal.MaterialProperty.MP_SPECULAR)
	mel.connect_material_property(face, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
	mel.connect_material_property(nrm, "", unreal.MaterialProperty.MP_NORMAL)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	return m


def import_card(png):
	name = os.path.splitext(os.path.basename(png))[0]
	t = unreal.AssetImportTask()
	t.filename = png
	t.destination_path = DEST
	t.automated = True
	t.save = True
	t.replace_existing = True
	at.import_asset_tasks([t])
	tex = unreal.load_asset(f"{DEST}/{name}")
	if tex:
		tex.set_editor_property("srgb", True)
		tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_CHARACTER)
		eal.save_loaded_asset(tex)
	return tex


def place_cards(card_dir=None):
	card_dir = card_dir or os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", "assets", "characters", "cards"))
	if not os.path.isdir(card_dir):
		log(f"카드 폴더 없음: {card_dir}")
		return
	texs = {}
	for label, key, *_ in CAST:
		png = os.path.join(card_dir, f"card_{key}.png")
		if os.path.exists(png):
			texs[key] = import_card(png)
	if not texs:
		log("카드 그림 없음")
		return
	mat = make_material(next(iter(texs.values())))
	plane = unreal.load_asset(PLANE)
	for label, key, x, y, h in CAST:
		tex = texs.get(key)
		if tex is None:
			continue
		mi_path = f"{DEST}/MI_Card_{key}"
		mi = unreal.load_asset(mi_path) if eal.does_asset_exist(mi_path) else at.create_asset(f"MI_Card_{key}", DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
		mel.set_material_instance_parent(mi, mat)
		mel.set_material_instance_texture_parameter_value(mi, "Card", tex)
		eal.save_loaded_asset(mi)
		w = h * tex.blueprint_get_size_x() / max(1, tex.blueprint_get_size_y())
		a = eas.spawn_actor_from_object(plane, unreal.Vector(x, y, h / 2.0), unreal.Rotator(roll=90.0, pitch=0.0, yaw=0.0))
		a.set_actor_label(label)
		a.set_folder_path("HQ/Cards")
		a.set_actor_scale3d(unreal.Vector(w / 100.0, h / 100.0, 1.0))
		c = a.static_mesh_component
		c.set_material(0, mi)
		c.set_editor_property("bounds_scale", 3.0)  # 카메라 쪽으로 돌아도 잘리지 않게
		log(f"{label} {key} 키 {h:.0f} 폭 {w:.0f} @ ({x}, {y})")
