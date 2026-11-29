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
# 색 조합(사용자 11-30 "여자 기숙사 같은 색감이 아니야" → 바랜 파스텔 시안). DORM_HQ_PAL로 고름
# lower = 징두리, upper = 위 벽, trim = 기둥·창틀·문틀, door = 방문
PALETTES = {
	"green": {"lower": GREEN, "upper": CREAM, "trim": GREEN, "door": (0.27, 0.34, 0.32)},
	"rose": {"lower": (0.66, 0.44, 0.45), "upper": (0.92, 0.87, 0.82), "trim": (0.90, 0.88, 0.85), "door": (0.70, 0.52, 0.54)},
	"mint": {"lower": (0.48, 0.64, 0.57), "upper": (0.93, 0.84, 0.76), "trim": (0.92, 0.91, 0.88), "door": (0.52, 0.66, 0.60)},
	"lavender": {"lower": (0.58, 0.55, 0.70), "upper": (0.94, 0.90, 0.74), "trim": (0.92, 0.91, 0.88), "door": (0.62, 0.58, 0.72)},
}

REPAINT_CODE = """
float lum = dot(C, float3(0.3, 0.59, 0.11));
float pl = smoothstep(0.28, 0.48, lum);
float low = 1.0 - step(WZ, Z.z);  // Z = 월드 위치 전체(float3)
float3 dw = saturate(0.72 + lum * 1.1);
float3 dp = saturate(0.62 + lum * 0.42);
float3 r = C;
r = lerp(r, CL * dw, PL * low);
float up = 1.0 - low;
r = lerp(r, CU * dp, PU * up * pl);
r = lerp(r, CT * dp, PP * up * (1.0 - pl));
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
	z = _node(m, unreal.MaterialExpressionWorldPosition, -900, 0)  # 마스크 없이 통째로(마스크 기본값 탓에 x가 섞여 들어가 벽 전체가 "위"로 읽혔음)
	c = _custom(m, REPAINT_CODE, ("C", "Z", "WZ", "PL", "PU", "PP", "CL", "CU", "CT"), unreal.CustomMaterialOutputType.CMOT_FLOAT3, -400, -200)
	mel.connect_material_expressions(bc, "RGB", c, "C")
	mel.connect_material_expressions(z, "", c, "Z")
	for i, (pin, node) in enumerate((
			("WZ", _scalar(m, "WainZ", 103.0, -750, 150)),
			("PL", _scalar(m, "PaintLower", 0.0, -750, 230)),
			("PU", _scalar(m, "PaintUpper", 0.0, -750, 310)),
			("PP", _scalar(m, "PaintPosts", 0.0, -750, 390)),
			("CL", _vector(m, "ColLower", GREEN, -750, 470)),
			("CU", _vector(m, "ColUpper", CREAM, -750, 600)),
			("CT", _vector(m, "ColTrim", CREAM, -750, 730)))):
		mel.connect_material_expressions(node, "", c, pin)
	r = _scalar(m, "Rough", 0.75, -400, 100)
	ok = mel.connect_material_expressions(z, "", c, "Z")  # 다시 지을 때 월드 위치 연결만 빠지는 일이 있어 한 번 더
	log(f"덧칠 재질 Z 연결 {ok}")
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
	ok = mel.connect_material_expressions(wp, "", c, "WP")  # 위와 같은 이유로 한 번 더
	log(f"평면 재질 WP 연결 {ok}")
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


def repaint(actor, master, tag, pal, wain=103.0):
	"""모듈 액터(벽·창·문틀·걸이) 재질을 덧칠 판으로. 나무는 전부 칠함(사용자 11-30 "나무 섞인 게 어색해")"""
	comp = actor.static_mesh_component
	mesh = comp.static_mesh
	sname, tex = _src_textures(mesh)
	if "BaseColorTexture" not in tex:
		return
	inst = mi(f"MI_Repaint_{tag}_{sname[-24:]}", master, {"PaintLower": 1, "PaintUpper": 1, "PaintPosts": 1, "WainZ": wain},
		{"ColLower": pal["lower"], "ColUpper": pal["upper"], "ColTrim": pal["trim"]}, tex)
	comp.set_material(0, inst)


def renovate(level, g, pal_name="rose"):
	"""g = build_hq_slice 전역(place·box·mq·ext·make_color_mat·CW·CH·MOD)
	level 1 = 다 칠했지만 낡은 티(형광등·덧칠 자국·막은 문·바닥 땜질) · level 2 = 깔끔(LED 판, 자국 없음)
	(예전 1 = "복도는 나무 그대로"는 나무가 섞여 어색하다는 피드백으로 없앰)"""
	place, box, mq, make_color_mat = g["place"], g["box"], g["mq"], g["make_color_mat"]
	CW, CH = g["CW"], g["CH"]
	pal = PALETTES.get(pal_name, PALETTES["rose"])
	acts = eas.get_all_level_actors()
	by = lambda pre: [a for a in acts if a.get_actor_label().startswith(pre)]  # noqa: E731

	wall_mesh = mq("wall_wooden_modular_01")[0]
	_, t0 = _src_textures(wall_mesh)
	rep = make_repaint_master(t0["BaseColorTexture"], t0["NormalTexture"])
	flat = make_flat_master()
	tex_ceil = mi("MI_HQ_TexCeiling", flat, {"GX": 60, "GY": 60, "LW": 0.6, "Var": 0.05, "Rough": 0.9}, {"Col": (0.84, 0.82, 0.78), "Col2": (0.66, 0.64, 0.60)})
	led = mi("MI_HQ_LED", flat, {"GX": 1000, "GY": 1000, "LW": 0, "Var": 0, "Rough": 0.4}, {"Col": (0.95, 0.95, 0.95), "Col2": (0.95, 0.95, 0.95), "Emissive": (6.0, 6.0, 6.2)})
	floor_new = mi("MI_HQ_LightWoodVinyl", flat, {"GX": 18, "GY": 90, "LW": 0.25, "Var": 0.14, "Rough": 0.4}, {"Col": (0.78, 0.62, 0.45), "Col2": (0.62, 0.48, 0.33)})
	door_m = mi(f"MI_HQ_Door_{pal_name}", flat, {"GX": 1000, "GY": 1000, "LW": 0, "Var": 0, "Rough": 0.45}, {"Col": pal["door"], "Col2": pal["door"]})
	white = make_color_mat("M_HQ_Molding", (0.85, 0.85, 0.82), 0.5)
	black = make_color_mat("M_HQ_Black", (0.03, 0.03, 0.03), 0.4)
	up = pal["upper"]
	patch = mi(f"MI_HQ_Patch_{pal_name}", flat, {"GX": 1000, "GY": 1000, "LW": 0, "Var": 0, "Rough": 0.8}, {"Col": tuple(min(1.0, c * 0.9 + 0.08) for c in up), "Col2": up})
	terr_new = unreal.load_asset("/Game/Ext/Surfaces/terrazzo_floor/MI_terrazzo_floor")

	# --- 벽·창·문틀·벽 걸이·신발장: 나무를 전부 칠함 ---
	for a in acts:
		lb = a.get_actor_label()
		if not isinstance(a, unreal.StaticMeshActor):
			continue
		if lb.startswith(("R_West", "R_East", "R_Front_in", "R_Back_wall", "R_Back_win", "W_", "End_")):
			repaint(a, rep, f"{pal_name}_W", pal)
		elif lb.startswith(("C_Rack", "Sign_201", "C_Shelf")) or (lb == "Door_201" and "MatID_1" in a.static_mesh_component.static_mesh.get_name()):
			repaint(a, rep, f"{pal_name}_T", pal, wain=-10.0)  # 징두리 없음 → 어두운 나무 = 문틀 색
	eas.destroy_actors(by("D_Hand"))  # 옛 벽 손자국 데칼이 새 문에 찍혀 피처럼 보임
	# --- 천장: 나무 → 석고 천장판(복도·방) ---
	eas.destroy_actors(by("R_Ceil_") + by("Ceil_") + by("Lamp_"))
	box("R_Ceil_Tex", 400, 800, CW / 2, 720, CH - 2, CH + 2, tex_ceil)
	box("C_Ceil_Tex", -220, 1420, -CW / 2 - 20, CW / 2 + 20, CH - 2, CH + 2, tex_ceil)
	box("R_LED", 560, 640, 380, 460, CH - 4, CH - 2, led)
	# --- 방: 밝은 나무무늬 장판 · 칠한 방문 + 도어락 ---
	for a in by("Floor_Room"):
		a.static_mesh_component.set_material(0, floor_new)
	eas.destroy_actors([a for a in by("Door_201") if "MatID_2" in a.static_mesh_component.static_mesh.get_name()])
	box("Door_201_New", 402, 498, CW / 2 - 3, CW / 2 + 3, 1, 199, door_m)
	box("Door_201_Fixed", 502, 598, CW / 2 - 3, CW / 2 + 3, 1, 199, door_m)
	box("Door_201_Lock", 482, 490, CW / 2 - 6, CW / 2 - 3, 95, 113, black)
	box("Door_201_Handle", 470, 490, CW / 2 - 9, CW / 2 - 6, 98, 101, white)
	# --- 복도 덧댄 설비 ---
	box("C_Molding_H", 0, 1200, CW / 2 - 6, CW / 2 - 2, 282, 286, white)
	box("C_Molding_V", 640, 644, CW / 2 - 6, CW / 2 - 2, 120, 284, white)
	box("C_Switch_New", 634, 650, CW / 2 - 7, CW / 2 - 5, 108, 124, white)
	if level >= 2:
		eas.destroy_actors(by("Fluo_"))
		for i, x in enumerate((200, 600, 1000)):
			box(f"C_LED_{i}", x - 60, x + 60, -15, 15, CH - 4, CH - 2, led)
		log(f"리모델링 2(깔끔) · 색 {pal_name}")
		return
	# 1: 낡은 티 — 형광등은 천장판 밑으로 내림 · 노출 배관 · 덧칠 자국 · 막은 문 · 바닥 땜질
	for a in by("Fluo_"):
		l = a.get_actor_location()
		a.set_actor_location(unreal.Vector(l.x, l.y, CH - 3), False, False)
	box("C_Pipe", 0, 1200, -CW / 2 + 4, -CW / 2 + 10, 272, 278, make_color_mat("M_HQ_Pipe", (0.62, 0.62, 0.60), 0.5))
	box("C_PaintPatch1", 250, 320, CW / 2 - 3, CW / 2 - 2, 150, 195, patch)
	box("C_BlockedDoor", 860, 960, CW / 2 - 3, CW / 2 - 2, 106, 205, patch)
	if terr_new:
		box("C_FloorPatch", 430, 590, 10, 105, 0, 0.6, terr_new)
	log(f"리모델링 1(다 칠함, 낡은 티) · 색 {pal_name}")
