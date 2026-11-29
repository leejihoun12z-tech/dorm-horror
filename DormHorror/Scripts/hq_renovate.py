"""고퀄 한 칸(HQ_Slice) — "낡은 건물인데 군데군데만 고친" 정도 손잡이 (사용자 11-30, look-exploration §15-8).
build_hq_slice.py가 DORM_HQ_RENO=1|2일 때 부른다(0 = 고치기 전, 지금 모습).

  1 반쯤 고침: 복도는 옛것(+ 덧댄 전선 몰딩·새 스위치·덧칠 자국·바닥 땜질), 방만 새로(벽 덧칠·석고 천장판·LED·장판·철문)
  2 많이 고침: 복도 벽도 덧칠·천장판·LED 판, 방 바닥 데코타일·하얀 새 창. 남는 옛것 = 인조석 바닥·복도 창틀

벽·창·문 모듈은 재질이 한 칸(나무 징두리 + 회벽이 한 장 텍스처)이라, 다시 칠하기 재질(M_HQ_Repaint)이
밝기로 회벽/나무를 가르고 높이(WainZ)로 징두리를 갈라 칠 색을 입힌다. 원래 질감은 밝기로 남겨 덧칠한 느낌을 낸다.
"""
import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
HQ = "/Game/Ext/HQ"

# 칠 색 [작업값]: 징두리 = 옛 학교 녹색, 위 = 크림
GREEN = (0.24, 0.38, 0.30)
CREAM = (0.86, 0.83, 0.74)

REPAINT_CODE = """
float lum = dot(C, float3(0.3, 0.59, 0.11));
float pl = smoothstep(0.28, 0.48, lum);
float low = 1.0 - step(WZ, Z);
float3 dw = saturate(0.72 + lum * 1.1);
float3 dp = saturate(0.62 + lum * 0.42);
float3 r = C;
r = lerp(r, CL * dw, PL * low);
float up = 1.0 - low;
r = lerp(r, CU * dp, PU * up * pl);
r = lerp(r, CL * dw, PP * up * (1.0 - pl));
return r;
"""

FLAT_CODE = """
float2 g = float2(GX, GY);
float2 c = floor(WP.xy / g);
float2 f = frac(WP.xy / g) * g;
float ln = saturate(step(f.x, LW) + step(f.y, LW));
float h = frac(sin(dot(c, float2(12.9898, 78.233))) * 43758.5453);
float3 base = Col * (1.0 + (h - 0.5) * Var);
return lerp(base, Col2, ln);
"""


def log(msg):
	unreal.log(f"[DormHQ] {msg}")


def _fresh_material(name):
	p = f"{HQ}/{name}"
	if eal.does_asset_exist(p):
		m = unreal.load_asset(p)
		mel.delete_all_material_expressions(m)
		return m
	return at.create_asset(name, HQ, unreal.Material, unreal.MaterialFactoryNew())


def _node(m, cls, x, y):
	return mel.create_material_expression(m, cls, x, y)


def _scalar(m, name, v, x, y):
	n = _node(m, unreal.MaterialExpressionScalarParameter, x, y)
	n.set_editor_property("parameter_name", name)
	n.set_editor_property("default_value", v)
	return n


def _vector(m, name, rgb, x, y):
	n = _node(m, unreal.MaterialExpressionVectorParameter, x, y)
	n.set_editor_property("parameter_name", name)
	n.set_editor_property("default_value", unreal.LinearColor(*rgb, 1.0))
	return n


def _custom(m, code, inputs, out_type, x, y):
	c = _node(m, unreal.MaterialExpressionCustom, x, y)
	c.set_editor_property("code", code)
	c.set_editor_property("output_type", out_type)
	ins = []
	for n in inputs:
		ci = unreal.CustomInput()
		ci.set_editor_property("input_name", n)
		ins.append(ci)
	c.set_editor_property("inputs", ins)
	return c


def make_repaint_master(sample_bc, sample_n):
	m = _fresh_material("M_HQ_Repaint")
	bc = _node(m, unreal.MaterialExpressionTextureSampleParameter2D, -900, -300)
	bc.set_editor_property("parameter_name", "BaseColorTexture")
	bc.set_editor_property("texture", sample_bc)
	bc.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
	nm = _node(m, unreal.MaterialExpressionTextureSampleParameter2D, -900, 200)
	nm.set_editor_property("parameter_name", "NormalTexture")
	nm.set_editor_property("texture", sample_n)
	nm.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
	wp = _node(m, unreal.MaterialExpressionWorldPosition, -900, 0)
	z = _node(m, unreal.MaterialExpressionComponentMask, -750, 0)
	z.set_editor_property("b", True)
	mel.connect_material_expressions(wp, "", z, "")
	c = _custom(m, REPAINT_CODE, ("C", "Z", "WZ", "PL", "PU", "PP", "CL", "CU"), unreal.CustomMaterialOutputType.CMOT_FLOAT3, -400, -200)
	mel.connect_material_expressions(bc, "RGB", c, "C")
	mel.connect_material_expressions(z, "", c, "Z")
	for i, (pin, node) in enumerate((
			("WZ", _scalar(m, "WainZ", 103.0, -750, 150)),
			("PL", _scalar(m, "PaintLower", 0.0, -750, 230)),
			("PU", _scalar(m, "PaintUpper", 0.0, -750, 310)),
			("PP", _scalar(m, "PaintPosts", 0.0, -750, 390)),
			("CL", _vector(m, "ColLower", GREEN, -750, 470)),
			("CU", _vector(m, "ColUpper", CREAM, -750, 600)))):
		mel.connect_material_expressions(node, "", c, pin)
	r = _scalar(m, "Rough", 0.75, -400, 100)
	mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
	mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	return m


def make_flat_master():
	m = _fresh_material("M_HQ_Flat")
	wp = _node(m, unreal.MaterialExpressionWorldPosition, -900, 0)
	ins = ("WP", "GX", "GY", "LW", "Var", "Col", "Col2")
	c = _custom(m, FLAT_CODE, ins, unreal.CustomMaterialOutputType.CMOT_FLOAT3, -400, 0)
	mel.connect_material_expressions(wp, "", c, "WP")
	for pin, node in (("GX", _scalar(m, "GX", 60.0, -750, 100)), ("GY", _scalar(m, "GY", 60.0, -750, 180)),
			("LW", _scalar(m, "LW", 0.5, -750, 260)), ("Var", _scalar(m, "Var", 0.05, -750, 340)),
			("Col", _vector(m, "Col", (0.8, 0.8, 0.78), -750, 420)), ("Col2", _vector(m, "Col2", (0.6, 0.6, 0.58), -750, 550))):
		mel.connect_material_expressions(node, "", c, pin)
	mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(_scalar(m, "Rough", 0.8, -400, 200), "", unreal.MaterialProperty.MP_ROUGHNESS)
	e = _vector(m, "Emissive", (0, 0, 0), -400, 300)
	mel.connect_material_property(e, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	return m


def mi(name, parent, scalars=None, vectors=None, textures=None):
	p = f"{HQ}/{name}"
	inst = unreal.load_asset(p) if eal.does_asset_exist(p) else at.create_asset(name, HQ, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
	mel.set_material_instance_parent(inst, parent)
	for k, v in (scalars or {}).items():
		mel.set_material_instance_scalar_parameter_value(inst, k, float(v))
	for k, v in (vectors or {}).items():
		mel.set_material_instance_vector_parameter_value(inst, k, unreal.LinearColor(*v, 1.0))
	for k, v in (textures or {}).items():
		mel.set_material_instance_texture_parameter_value(inst, k, v)
	eal.save_loaded_asset(inst)
	return inst


def _src_textures(mesh):
	src = mesh.static_materials[0].material_interface
	out = {}
	for t in src.texture_parameter_values:
		n = str(t.parameter_info.name)
		if n in ("BaseColorTexture", "NormalTexture") and t.parameter_value:
			out[n] = t.parameter_value
	return src.get_name(), out


def repaint(actor, master, tag, pl, pu, pp):
	"""모듈 액터(벽·창) 재질을 덧칠 판으로 바꿈"""
	comp = actor.static_mesh_component
	mesh = comp.static_mesh
	sname, tex = _src_textures(mesh)
	if "BaseColorTexture" not in tex:
		return
	inst = mi(f"MI_Repaint_{tag}_{sname[-24:]}", master, {"PaintLower": pl, "PaintUpper": pu, "PaintPosts": pp}, None, tex)
	comp.set_material(0, inst)


def renovate(level, g):
	"""g = build_hq_slice 전역(place·box·mq·ext·make_color_mat·CW·CH·MOD)"""
	place, box, mq, make_color_mat = g["place"], g["box"], g["mq"], g["make_color_mat"]
	CW, CH = g["CW"], g["CH"]
	acts = eas.get_all_level_actors()
	by = lambda pre: [a for a in acts if a.get_actor_label().startswith(pre)]  # noqa: E731

	wall_mesh = mq("wall_wooden_modular_01")[0]
	_, t0 = _src_textures(wall_mesh)
	rep = make_repaint_master(t0["BaseColorTexture"], t0["NormalTexture"])
	flat = make_flat_master()
	tex_ceil = mi("MI_HQ_TexCeiling", flat, {"GX": 60, "GY": 60, "LW": 0.6, "Var": 0.05, "Rough": 0.9}, {"Col": (0.80, 0.79, 0.74), "Col2": (0.60, 0.59, 0.55)})
	led = mi("MI_HQ_LED", flat, {"GX": 1000, "GY": 1000, "LW": 0, "Var": 0, "Rough": 0.4}, {"Col": (0.95, 0.95, 0.95), "Col2": (0.95, 0.95, 0.95), "Emissive": (6.0, 6.0, 6.2)})
	floor_new = (mi("MI_HQ_Jangpan", flat, {"GX": 180, "GY": 1200, "LW": 0.4, "Var": 0.04, "Rough": 0.35}, {"Col": (0.70, 0.52, 0.26), "Col2": (0.52, 0.38, 0.18)})
		if level == 1 else
		mi("MI_HQ_Decotile", flat, {"GX": 45, "GY": 45, "LW": 0.3, "Var": 0.10, "Rough": 0.55}, {"Col": (0.56, 0.53, 0.48), "Col2": (0.40, 0.38, 0.35)}))
	steel = make_color_mat("M_HQ_SteelDoor2", (0.27, 0.34, 0.32), 0.45)
	white = make_color_mat("M_HQ_Molding", (0.85, 0.85, 0.82), 0.5)
	black = make_color_mat("M_HQ_Black", (0.03, 0.03, 0.03), 0.4)
	patch = make_color_mat("M_HQ_PaintPatch", (0.90, 0.88, 0.80), 0.8)
	terr_new = unreal.load_asset("/Game/Ext/Surfaces/terrazzo_floor/MI_terrazzo_floor")

	room_walls = [a for a in acts if a.get_actor_label().startswith(("R_West", "R_East", "R_Front_in", "R_Back_wall"))]
	room_win = by("R_Back_win")
	corr_walls = [a for a in acts if a.get_actor_label().startswith(("W_", "End_wall"))]
	corr_wins = by("End_window")

	# --- 방(두 단계 공통): 벽 덧칠 · 천장판 · LED 판 · 새 바닥 · 철문 ---
	for a in room_walls:
		repaint(a, rep, "Room", 1.0, 1.0, 1.0)
	if level >= 2:
		for a in room_win:
			repaint(a, rep, "RoomWinPVC", 1.0, 1.0, 1.0)
			# 창 둘레 나무(밝기 낮은 곳)를 흰색으로 = 새 PVC 창틀
			inst = a.static_mesh_component.get_material(0)
			mel.set_material_instance_vector_parameter_value(inst, "ColLower", unreal.LinearColor(0.88, 0.88, 0.86, 1))
	eas.destroy_actors(by("D_Hand"))  # 옛 벽 손자국 데칼이 새 철문에 찍혀 피처럼 보임 → 고친 판에선 뺌
	eas.destroy_actors(by("R_Ceil_") + by("Lamp_"))
	box("R_Ceil_Tex", 400, 800, CW / 2, 720, CH - 2, CH + 2, tex_ceil)
	box("R_LED", 560, 640, 380, 460, CH - 4, CH - 2, led)
	for a in by("Floor_Room"):
		a.static_mesh_component.set_material(0, floor_new)
	door = by("Door_201")
	eas.destroy_actors([a for a in door if "MatID_2" in a.static_mesh_component.static_mesh.get_name()])
	box("Door_201_Steel", 402, 498, CW / 2 - 3, CW / 2 + 3, 1, 199, steel)
	box("Door_201_Fixed", 502, 598, CW / 2 - 3, CW / 2 + 3, 1, 199, steel)
	box("Door_201_Lock", 482, 490, CW / 2 - 6, CW / 2 - 3, 95, 113, black)
	box("Door_201_Handle", 470, 490, CW / 2 - 9, CW / 2 - 6, 98, 101, white)

	# --- 복도: 덧댄 설비(두 단계 공통) ---
	box("C_Molding_H", 0, 1200, CW / 2 - 6, CW / 2 - 2, 286, 290, white)       # 천장 밑 전선 몰딩
	box("C_Molding_V", 640, 644, CW / 2 - 6, CW / 2 - 2, 120, 288, white)      # 스위치로 내려오는 몰딩
	box("C_Switch_New", 634, 650, CW / 2 - 7, CW / 2 - 5, 108, 124, white)     # 새 스위치
	box("C_Pipe", 0, 1200, -CW / 2 + 4, -CW / 2 + 10, 276, 282, make_color_mat("M_HQ_Pipe", (0.62, 0.62, 0.60), 0.5))  # 노출 배관
	if terr_new:
		box("C_FloorPatch", 430, 590, 10, 105, 0, 0.6, terr_new)              # 문 앞 바닥 땜질(새 인조석)

	if level == 1:
		# 섞인 흔적: 떼어 낸 게시물 자리 덧칠, 막은 문 자국
		box("C_PaintPatch1", 250, 320, CW / 2 - 3, CW / 2 - 2, 150, 195, patch)
		box("C_BlockedDoor", 860, 960, CW / 2 - 3, CW / 2 - 2, 103, 205, patch)
		log("리모델링 단계 1")
		return

	# --- 2: 복도 벽 덧칠(창틀 나무는 남김) · 천장판 · LED 판 ---
	for a in corr_walls:
		repaint(a, rep, "Corr", 1.0, 1.0, 1.0)
	for a in corr_wins:
		repaint(a, rep, "CorrWin", 1.0, 1.0, 0.0)
	for a in by("W_window"):
		repaint(a, rep, "CorrWin", 1.0, 1.0, 0.0)
	eas.destroy_actors(by("Ceil_") + by("Fluo_"))
	box("C_Ceil_Tex", -220, 1420, -CW / 2 - 20, CW / 2 + 20, CH - 2, CH + 2, tex_ceil)
	for i, x in enumerate((200, 600, 1000)):
		box(f"C_LED_{i}", x - 60, x + 60, -15, 15, CH - 4, CH - 2, led)
	log(f"리모델링 단계 {level}")
