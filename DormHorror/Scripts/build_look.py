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


# MPC 값: Realism(0 = 카툰, 1 = 원래 화면) · BandSoft(명암 단계 경계 부드러움, smoothstep 반폭) · ShaftStrength(창빛 줄기 밝기)
# · LineDark(외곽선 = 그 자리 색 × 이 값, 기존 갈색보다 어두운 쪽) · LineNormal(법선 차이 기준 — 높을수록 텍스처 요철엔 선이 안 생김) [작업값]
MPC_SCALARS = {"Realism": 0.5,  # 0.5 = 중간(사용자 11-30 "중간으로", look §15-4)
	 "BandSoft": 0.08, "ShaftStrength": 0.55, "LineDark": 0.35, "LineNormal": 0.55}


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
float edge = saturate(step(0.05, e) + step(LN, en));
edge *= saturate(1.2 - D1/4000.0);
float3 lineC = min(toon * LD * float3(1.15, 0.95, 0.85), float3(0.20,0.13,0.11));  // 늘 바탕보다 어둡게(어두운 나무 위에서 밝은 줄로 뜨던 것 고침)
toon = lerp(toon, lineC, edge*0.85);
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
	c.set_editor_property("inputs", [cin(n) for n in ("Scene", "Base", "Depth", "Normal", "UV", "R", "BS", "LD", "LN")])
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
	for i, (pn, inn) in enumerate((("LineDark", "LD"), ("LineNormal", "LN"))):
		q = node(m, unreal.MaterialExpressionCollectionParameter, -700, 800 + 150 * i)
		q.set_editor_property("collection", mpc)
		q.set_editor_property("parameter_name", pn)
		mel.connect_material_expressions(q, "", c, inn)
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


# ---- 건물 표면 재질 M_DormSurface (재질 1차, look-exploration §14) [작업값] ----
# UV 대신 월드 위치로 무늬를 그림(회색 상자는 늘린 상자라 UV가 늘어남). "큰 그라데이션 + 큰 디테일만" 규칙(ref-anime-interiors §3-2).
# Pattern: 1 = 바닥(자리 따라 복도·1층 인조석 / 방 나무 마루 / 화장실 타일 / 중정 콘크리트) · 2 = 안쪽 벽(아래 나무 징두리 + 걸레받이 + 위 칠) · 3 = 바깥 벽(옅은 얼룩만)
# 평면 숫자(build_dorm_blockout.py와 같게): R 5.5 · CW 2.4 · OUT 26 · 층 높이 320cm
PLAN = dict(R=5.5, A=7.9, B=18.1, OUT=26.0, FH=320.0)
SURF_HLSL = r"""
float3 wp = WP; float3 n = normalize(NRM);
float x = wp.x/100.0; float y = -wp.y/100.0;
float fl = floor((wp.z + 2.0)/FH);
float zl = wp.z - fl*FH;
float3 col = C1.rgb; float rough = 0.9;
float big = 0.5 + 0.25*sin(x*0.83 + sin(y*0.61)*1.7) + 0.25*sin(y*1.13 + 1.7 + sin(x*0.47));
if (Pat < 1.5 && Pat > 0.5 && n.z > 0.5) {
  bool court = (x > A && x < B && y > A && y < B);
  bool ring = (x > R && x < OUT-R && y > R && y < OUT-R) && !court;
  bool wet = (x < A && y < R) || (x < R && y < A);  // 남서 모서리 ㄱ자(화장실·샤워실)
  if (court) {
    col = float3(0.62,0.62,0.58) * (0.94 + 0.10*big); rough = 0.95;
  } else if (wet) {  // 화장실·샤워실: 20cm 타일
    float2 t = float2(x, y)*100.0/20.0; float2 ft = abs(frac(t) - 0.5);
    float g = max(ft.x, ft.y); float aa = max(fwidth(t.x), fwidth(t.y))*1.5;
    float grout = smoothstep(0.47 - aa, 0.47, g);
    col = lerp(float3(0.80,0.86,0.88), float3(0.56,0.60,0.62), grout); rough = lerp(0.25, 0.8, grout);
  } else if (ring || fl < 0.5) {  // 복도·1층: 인조석(테라조) + 황동 줄눈 120cm
    float2 c = float2(x, y)*100.0/3.0; float2 ci = floor(c);
    float h = frac(sin(dot(ci, float2(12.9898,78.233)))*43758.5453);
    float h2 = frac(sin(dot(ci, float2(39.346,11.135)))*24634.6345);
    float2 cen = 0.5 + (float2(h, h2) - 0.5)*0.4; float dch = length(frac(c) - cen);
    float chip = (h > 0.45) ? (1.0 - smoothstep(0.26, 0.34, dch)) : 0.0;
    float3 base = float3(0.73,0.69,0.62) * (0.95 + 0.08*big);
    float3 chipc = (h2 < 0.4) ? float3(0.62,0.60,0.57) : ((h2 < 0.75) ? float3(0.86,0.76,0.62) : float3(0.68,0.72,0.68));
    col = lerp(base, chipc, chip*0.35);
    float2 s = float2(x, y)*100.0/120.0; float2 fs = abs(frac(s) - 0.5);
    float aa = max(fwidth(s.x), fwidth(s.y))*1.5;
    float strip = smoothstep(0.4975 - aa, 0.4975, max(fs.x, fs.y));
    col = lerp(col, float3(0.58,0.50,0.38), strip*0.7); rough = lerp(0.16, 0.35, strip);
  } else {  // 방: 나무 마루 (판 14cm, 길이 120cm, 북남 방향)
    float u = x*100.0/14.0; float bi = floor(u);
    float hb = frac(sin(bi*91.17)*43758.5453);
    float vv = y*100.0/120.0 + hb; float bj = floor(vv);
    float hc = frac(sin(dot(float2(bi, bj), float2(12.9898,78.233)))*43758.5453);
    float fu = abs(frac(u) - 0.5); float fv = abs(frac(vv) - 0.5);
    float aa = fwidth(u)*1.5; float aav = fwidth(vv)*1.5;
    float seam = max(smoothstep(0.47 - aa, 0.47, fu), smoothstep(0.495 - aav, 0.495, fv));
    float grain = 1.0 + 0.035*sin(frac(u)*18.0 + sin(vv*9.0 + hc*6.0)*1.5);
    col = float3(0.64,0.44,0.27) * (0.94 + 0.09*hc) * grain * (0.95 + 0.08*big);
    col = lerp(col, col*0.78, seam); rough = 0.45;
  }
} else if (abs(n.z) < 0.5 && ((Pat > 1.5 && Pat < 2.5) || (Pat > 2.5 && fl < 3.5
    && x > 0.0 && x < OUT && y > 0.0 && y < OUT && !(x > A && x < B && y > A && y < B)))) {
  // 안쪽 벽 + 푸른 벽(바깥벽·중정 벽)의 건물 안쪽 면(위 칠은 C1 그대로): 걸레받이 10 · 나무 징두리 ~95 · 손잡이 띠 95~100 · 위 칠
  float along = (abs(n.x) > abs(n.y)) ? -wp.y : wp.x;
  if (zl < 10.0) { col = float3(0.34,0.22,0.14); rough = 0.6; }
  else if (zl < 95.0) {
    float u = along/12.0; float fu = abs(frac(u) - 0.5); float aa = fwidth(u)*1.5;
    float seam = smoothstep(0.46 - aa, 0.46, fu);
    float hb = frac(sin(floor(u)*91.17)*43758.5453);
    col = float3(0.62,0.42,0.25) * (0.92 + 0.12*hb) * (0.96 + 0.06*big);
    col = lerp(col, col*0.70, seam); rough = 0.55;
  }
  else if (zl < 100.0) { col = float3(0.74,0.54,0.34); rough = 0.45; }
  else if (zl < 101.2) { col = float3(0.40,0.27,0.17); }
  else { col = C1.rgb * lerp(0.95, 1.03, saturate((zl - 100.0)/160.0)) * (0.97 + 0.05*big); rough = 0.9; }
} else if (Pat > 2.5) {
  col = C1.rgb * (0.95 + 0.08*big);
}
"""


def make_surface():
	p = f"{G}/M_DormSurface"
	if eal.does_asset_exist(p):
		m = unreal.load_asset(p)
		mel.delete_all_material_expressions(m)
	else:
		m = at.create_asset("M_DormSurface", G, unreal.Material, unreal.MaterialFactoryNew())
	consts = "".join(f"const float {k} = {v};\n" for k, v in PLAN.items())
	wp = node(m, unreal.MaterialExpressionWorldPosition, -900, -200)
	nn = node(m, unreal.MaterialExpressionVertexNormalWS, -900, -50)
	cp = node(m, unreal.MaterialExpressionVectorParameter, -900, 100)
	cp.set_editor_property("parameter_name", "Color")
	cp.set_editor_property("default_value", unreal.LinearColor(0.8, 0.8, 0.8, 1.0))
	pp = node(m, unreal.MaterialExpressionScalarParameter, -900, 250)
	pp.set_editor_property("parameter_name", "Pattern")
	for i, (ret, otype, prop) in enumerate((("col", unreal.CustomMaterialOutputType.CMOT_FLOAT3, unreal.MaterialProperty.MP_BASE_COLOR),
			("rough", unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.MaterialProperty.MP_ROUGHNESS))):
		c = node(m, unreal.MaterialExpressionCustom, -300, -100 + 250 * i)
		c.set_editor_property("code", consts + SURF_HLSL + f"return {ret};")
		c.set_editor_property("output_type", otype)
		c.set_editor_property("inputs", [cin(n) for n in ("WP", "NRM", "C1", "Pat")])
		mel.connect_material_expressions(wp, "", c, "WP")
		mel.connect_material_expressions(nn, "", c, "NRM")
		mel.connect_material_expressions(cp, "", c, "C1")
		mel.connect_material_expressions(pp, "", c, "Pat")
		mel.connect_material_property(c, "", prop)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)


def main():
	mpc = make_mpc()
	make_surface()
	make_toon_pp(mpc)
	make_shaft(mpc)
	log("PP_Toon · M_LightShaft · M_DormSurface · MPC_Dorm 저장")


main()
