"""룩 자산: 셀 셰이딩 후처리(PP_Toon) + 현실도 값(MPC_Dorm.Realism). 화풍 = S06 빛 + S31 셀 셰이딩 [확정, 사용자 11-29] (look-exploration §11·§12).
엔진 시험(dorm-engine-test/DormLookUnreal/Scripts/dorm_build.py)의 PP_Toon을 옮겨 와 색을 S06/S31에 맞춤.
실행(끝나면 편집기가 닫힘): UnrealEditor.exe DormHorror.uproject -ExecutePythonScript="<이 파일>"
그다음 build_dorm_blockout.py가 PPV에 PP_Toon을 건다.
"""
import unreal

G = "/Game/Look"
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


def log(msg):
	unreal.log(f"[DormLook] {msg}")


def cin(n):
	c = unreal.CustomInput()
	c.set_editor_property("input_name", n)
	return c


def node(m, cls, x, y):
	return mel.create_material_expression(m, cls, x, y)


# MPC 값: Realism(0 = 카툰, 1 = 원래 화면) · BandSoft(명암 단계 경계 부드러움, smoothstep 반폭) · ShaftStrength(창빛 줄기 밝기) [작업값]
MPC_SCALARS = {"Realism": 0.0, "BandSoft": 0.08, "ShaftStrength": 0.55}


def make_mpc():
	p = f"{G}/MPC_Dorm"
	if eal.does_asset_exist(p):
		mpc = unreal.load_asset(p)
	else:
		mpc = at.create_asset("MPC_Dorm", G, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew())
	have = {str(sp.get_editor_property("parameter_name")) for sp in mpc.get_editor_property("scalar_parameters")}
	params = list(mpc.get_editor_property("scalar_parameters"))
	for sp in params:  # 있는 값도 이 표의 기본값으로 맞춤(이 파일이 원본)
		n = str(sp.get_editor_property("parameter_name"))
		if n in MPC_SCALARS:
			sp.set_editor_property("default_value", MPC_SCALARS[n])
	for name, default in MPC_SCALARS.items():
		if name in have:
			continue
		sp = unreal.CollectionScalarParameter()
		sp.set_editor_property("parameter_name", name)
		sp.set_editor_property("default_value", default)
		params.append(sp)
	mpc.set_editor_property("scalar_parameters", params)
	eal.save_loaded_asset(mpc)
	return mpc


# 셀 셰이딩: 밝기를 3단으로 끊고(S31), 그림자는 푸른 보라(S06 애니 배경의 그늘), 밝은 곳은 살짝 따뜻하게.
# 외곽선: 깊이·법선이 크게 바뀌는 곳에 짙은 갈색 선. Realism(0~1)이 오르면 원래 화면(현실 쪽)으로.
TOON_PP = r"""
float3 S3 = Scene.rgb; float D1 = Depth.r; float3 B3 = Base.rgb; float3 N3 = Normal.rgb;
if (D1 > 500000) return S3;
float2 px = View.BufferSizeAndInvSize.zw;
float2 UVb = GetDefaultSceneTextureUV(Parameters, 14);
float3 base = max(B3, 0.03);
float3 lightv = S3 / base;
float l = dot(lightv, float3(0.3,0.59,0.11));
float t = saturate(l*0.6)*3.0;
float bs = clamp(BS, 0.0, 0.49);
float q = (floor(t) + smoothstep(0.5 - bs, 0.5 + bs, frac(t)))/3.0;  // 3단, 경계 부드러움 = BandSoft(빛 고리 얼룩 줄임)
float3 shade = lerp(float3(0.58,0.62,0.86), float3(1.04,1.0,0.94), q);
float3 toon = base * shade * (0.62 + 1.05*q);
toon += S3 * 0.12;
float d0 = D1; float e = 0; float en = 0;
float2 offs[4] = { float2(px.x,0), float2(-px.x,0), float2(0,px.y), float2(0,-px.y) };
for (int k=0;k<4;k++){
  float2 u = UVb + offs[k]*1.2;
  float dn = SceneTextureLookup(u, 1, false).r;
  e += abs(dn-d0)/max(d0,1);
  float3 nn = SceneTextureLookup(u, 8, false).rgb;
  en += 1 - saturate(dot(normalize(N3), normalize(nn)));
}
float edge = saturate(step(0.05, e) + step(0.30, en));
edge *= saturate(1.2 - D1/4000.0);
toon = lerp(toon, float3(0.20,0.13,0.11), edge*0.85);
return lerp(toon, S3, saturate(R));
"""


def make_toon_pp(mpc):
	p = f"{G}/PP_Toon"
	if eal.does_asset_exist(p):
		m = unreal.load_asset(p)
		mel.delete_all_material_expressions(m)
	else:
		m = at.create_asset("PP_Toon", G, unreal.Material, unreal.MaterialFactoryNew())
	m.set_editor_property("material_domain", unreal.MaterialDomain.MD_POST_PROCESS)
	m.set_editor_property("blendable_location", unreal.BlendableLocation.BL_SCENE_COLOR_BEFORE_DOF)
	ids = {"Scene": unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0, "Base": unreal.SceneTextureId.PPI_BASE_COLOR,
		"Depth": unreal.SceneTextureId.PPI_SCENE_DEPTH, "Normal": unreal.SceneTextureId.PPI_WORLD_NORMAL}
	c = node(m, unreal.MaterialExpressionCustom, -200, 0)
	c.set_editor_property("code", TOON_PP)
	c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
	c.set_editor_property("inputs", [cin(n) for n in ("Scene", "Base", "Depth", "Normal", "UV", "R", "BS")])
	y = -300
	for n, sid in ids.items():
		st = node(m, unreal.MaterialExpressionSceneTexture, -700, y)
		st.set_editor_property("scene_texture_id", sid)
		mel.connect_material_expressions(st, "Color", c, n)
		y += 150
	tc = node(m, unreal.MaterialExpressionScreenPosition, -700, 350)
	mel.connect_material_expressions(tc, "ViewportUV", c, "UV")
	r = node(m, unreal.MaterialExpressionCollectionParameter, -700, 500)
	r.set_editor_property("collection", mpc)
	r.set_editor_property("parameter_name", "Realism")
	mel.connect_material_expressions(r, "", c, "R")
	bs = node(m, unreal.MaterialExpressionCollectionParameter, -700, 650)
	bs.set_editor_property("collection", mpc)
	bs.set_editor_property("parameter_name", "BandSoft")
	mel.connect_material_expressions(bs, "", c, "BS")
	mel.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	return m


# 창빛 줄기 판(build_dorm_blockout.shaft): 판 가운데가 밝고 가장자리·끝으로 갈수록 흐려짐. 판을 옆에서 보면 사라지게.
# 더하기(additive)·DOF 뒤 반투명이라 PP_Toon(DOF 앞)의 명암 단계에 묻히지 않는다.
SHAFT_HLSL = r"""
float u = saturate(LP.y/100.0 + 0.5);
float v = saturate(LP.x/100.0 + 0.5);
float edge = pow(sin(3.14159*u), 2.0);
float along = smoothstep(0.0, 0.15, v) * pow(1.0 - v, 1.3);
float ndv = abs(dot(normalize(N), normalize(V)));
float face = smoothstep(0.08, 0.5, ndv);
return Col * Str * edge * along * face * saturate(DF);
"""


def make_shaft(mpc):
	p = f"{G}/M_LightShaft"
	if eal.does_asset_exist(p):
		m = unreal.load_asset(p)
		mel.delete_all_material_expressions(m)
	else:
		m = at.create_asset("M_LightShaft", G, unreal.Material, unreal.MaterialFactoryNew())
	m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_ADDITIVE)
	m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
	m.set_editor_property("two_sided", True)
	m.set_editor_property("translucency_pass", unreal.MaterialTranslucencyPass.MTP_AFTER_DOF)
	c = node(m, unreal.MaterialExpressionCustom, -200, 0)
	c.set_editor_property("code", SHAFT_HLSL)
	c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
	c.set_editor_property("inputs", [cin(n) for n in ("LP", "N", "V", "DF", "Col", "Str")])
	lp = node(m, unreal.MaterialExpressionLocalPosition, -700, -300)
	mel.connect_material_expressions(lp, "", c, "LP")
	nn = node(m, unreal.MaterialExpressionVertexNormalWS, -700, -150)
	mel.connect_material_expressions(nn, "", c, "N")
	cv = node(m, unreal.MaterialExpressionCameraVectorWS, -700, 0)
	mel.connect_material_expressions(cv, "", c, "V")
	df = node(m, unreal.MaterialExpressionDepthFade, -700, 150)
	df.set_editor_property("fade_distance_default", 40.0)
	mel.connect_material_expressions(df, "", c, "DF")
	col = node(m, unreal.MaterialExpressionConstant3Vector, -700, 300)
	col.set_editor_property("constant", unreal.LinearColor(1.0, 0.80, 0.55, 1.0))
	mel.connect_material_expressions(col, "", c, "Col")
	st = node(m, unreal.MaterialExpressionCollectionParameter, -700, 450)
	st.set_editor_property("collection", mpc)
	st.set_editor_property("parameter_name", "ShaftStrength")
	mel.connect_material_expressions(st, "", c, "Str")
	mel.connect_material_property(c, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)


def main():
	mpc = make_mpc()
	make_toon_pp(mpc)
	make_shaft(mpc)
	log("PP_Toon · M_LightShaft · MPC_Dorm 저장")


main()
