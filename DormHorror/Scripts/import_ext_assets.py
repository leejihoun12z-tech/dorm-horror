"""외부 무료 에셋을 한 번에 가져온다(여러 번 돌려도 됨 — 있으면 건너뜀). 받는 법: docs/plan/hq-slice-assets.md
실행: UnrealEditor.exe DormHorror.uproject -ExecutePythonScript=<이 파일> -unattended
환경 변수(폴더, 없으면 그 종류는 건너뜀):
  DORM_EXT_MQ   Megascans 받은 폴더 — *_high.glb(모델) · *_4k.zip / *_2k.zip(표면·데칼 텍스처 묶음)
  DORM_EXT_PH   Poly Haven 모델 폴더 — <id>/<id>_2k.gltf
  DORM_EXT_SF   Sketchfab glb 폴더 — sf_<이름>.glb (CC-BY, docs/CREDITS.md에 표기)
                + sf_<이름>__retex_<파라미터>.png(우리 색으로 다시 칠한 텍스처, tools/look/ext_retex.py) → 그 재질에 끼움
결과:
  모델   → /Game/Ext/Models/<이름>/
  표면   → /Game/Ext/Surfaces/<이름>/  텍스처 + MI_<이름> (부모 M_ExtSurface: 월드 위치 투영, 한 장 = Tiling cm)
  데칼   → /Game/Ext/Decals/<이름>/    텍스처 + MI_<이름> (부모 M_ExtDecal)
  로그 [DormExt] 이름 크기(cm)
"""
import glob
import json
import os
import re
import tempfile
import zipfile

import unreal

EXT = "/Game/Ext"
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


def log(msg):
	unreal.log(f"[DormExt] {msg}")


def short(fn):
	s = os.path.splitext(os.path.basename(fn))[0]
	if s.startswith("sf_"):  # Sketchfab: 받을 때 붙인 이름 그대로
		return s
	s = re.sub(r"_(high|mid|low|raw|[0-9]k)$", "", s, flags=re.I)
	s = re.sub(r"_[a-z0-9]{7,10}$", "", s)
	for p in ("urban_japanese_school_", "urban_office_equipment_", "urban_modular_building_", "urban_building_"):
		if s.startswith(p):
			s = {"urban_office_equipment_": "office_", "urban_modular_building_": "bld_"}.get(p, "") + s[len(p):]
	return s


def import_files(files, dest, opts=None):
	tasks = []
	for f in files:
		t = unreal.AssetImportTask()
		t.filename = f
		t.destination_path = dest
		t.automated = True
		t.save = True
		t.replace_existing = True
		if opts:
			t.options = opts
		tasks.append(t)
	if tasks:
		at.import_asset_tasks(tasks)


def log_meshes(root):
	for path in eal.list_assets(root, recursive=True):
		a = eal.load_asset(path)
		if isinstance(a, unreal.StaticMesh):
			b = a.get_bounding_box()
			sz = b.max - b.min
			log(f"{path.split('.')[0]}  {sz.x:.0f} x {sz.y:.0f} x {sz.z:.0f}  min({b.min.x:.0f},{b.min.y:.0f},{b.min.z:.0f})")


# ---------- 모델 ----------
def import_models(files):
	todo = []
	for f in files:
		dest = f"{EXT}/Models/{short(f)}"
		if eal.does_directory_exist(dest) and eal.list_assets(dest):
			continue
		todo.append((f, dest))
	log(f"모델 {len(todo)}개 가져옴")
	for f, dest in todo:
		import_files([f], dest)


# ---------- 마스터 재질 ----------
DEFAULT_TEX = {
	unreal.MaterialSamplerType.SAMPLERTYPE_COLOR: "/Engine/EngineResources/DefaultTexture",
	unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL: "/Engine/EngineMaterials/DefaultNormal",
	# 회색조 칸 기본값은 회색조로 들어온 텍스처여야 함(WhiteSquareTexture는 컬러라 데칼 재질 컴파일이 실패했음, 11-30)
	unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE: "/Game/Ext/Surfaces/old_terrazzo_tiles/Old_Terrazzo_Tiles_tjnmefcfw_4K_Roughness",
}


def master(name):
	"""있으면 노드만 지우고 다시 짓는다(자산은 그대로라 MI 연결이 안 끊김)"""
	p = f"{EXT}/Masters/{name}"
	if eal.does_asset_exist(p):
		m = unreal.load_asset(p)
		mel.delete_all_material_expressions(m)
		return m
	return at.create_asset(name, f"{EXT}/Masters", unreal.Material, unreal.MaterialFactoryNew())


def tex_param(m, name, x, y, st, uv):
	s = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
	s.set_editor_property("parameter_name", name)
	s.set_editor_property("sampler_type", st)
	s.set_editor_property("texture", unreal.load_asset(DEFAULT_TEX[st]))
	if uv is not None:
		mel.connect_material_expressions(uv, "", s, "UVs")
	return s


def scalar(m, name, v, x, y):
	p = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
	p.set_editor_property("parameter_name", name)
	p.set_editor_property("default_value", v)
	return p


SURF_UV = r"""
float3 n = abs(normalize(N));
float3 w = WP / max(T, 1.0);
float2 uv = (n.z > 0.5) ? w.xy : ((n.x > n.y) ? float2(w.y, -w.z) : float2(w.x, -w.z));
return uv;
"""


def make_surface_master():
	m = master("M_ExtSurface")
	wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -1200, -100)
	nn = mel.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -1200, 50)
	tl = scalar(m, "Tiling", 200.0, -1200, 200)
	c = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -900, 0)
	c.set_editor_property("code", SURF_UV)
	c.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT2)
	ins = []
	for n in ("WP", "N", "T"):
		ci = unreal.CustomInput()
		ci.set_editor_property("input_name", n)
		ins.append(ci)
	c.set_editor_property("inputs", ins)
	mel.connect_material_expressions(wp, "", c, "WP")
	mel.connect_material_expressions(nn, "", c, "N")
	mel.connect_material_expressions(tl, "", c, "T")
	bc = tex_param(m, "BaseColorTex", -600, -300, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, c)
	nm = tex_param(m, "NormalTex", -600, -50, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, c)
	rg = tex_param(m, "RoughTex", -600, 200, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, c)
	ao = tex_param(m, "AOTex", -600, 450, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, c)
	tint = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -600, -500)
	tint.set_editor_property("parameter_name", "Tint")
	tint.set_editor_property("default_value", unreal.LinearColor(1, 1, 1, 1))
	mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, -350)
	mel.connect_material_expressions(bc, "RGB", mul, "A")
	mel.connect_material_expressions(tint, "", mul, "B")
	mel.connect_material_expressions(wp, "", c, "WP")  # 다시 지을 때 월드 위치 연결만 빠지는 일이 있어 한 번 더(11-30)
	mel.connect_material_expressions(nn, "", c, "N")
	mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
	mel.connect_material_property(rg, "R", unreal.MaterialProperty.MP_ROUGHNESS)
	mel.connect_material_property(ao, "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	return m


def make_decal_master():
	m = master("M_ExtDecal")
	m.set_editor_property("material_domain", unreal.MaterialDomain.MD_DEFERRED_DECAL)
	m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
	bc = tex_param(m, "BaseColorTex", -600, -300, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, None)
	nm = tex_param(m, "NormalTex", -600, -50, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, None)
	rg = tex_param(m, "RoughTex", -600, 200, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, None)
	op = tex_param(m, "OpacityTex", -600, 450, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, None)
	k = scalar(m, "Opacity", 1.0, -600, 700)
	mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 500)
	mel.connect_material_expressions(op, "R", mul, "A")
	mel.connect_material_expressions(k, "", mul, "B")
	mel.connect_material_property(bc, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
	mel.connect_material_property(nm, "RGB", unreal.MaterialProperty.MP_NORMAL)
	mel.connect_material_property(rg, "R", unreal.MaterialProperty.MP_ROUGHNESS)
	mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_OPACITY)
	mel.recompile_material(m)
	eal.save_loaded_asset(m)
	return m


# ---------- 표면·데칼 텍스처 묶음 ----------
MAPS = {"BaseColor": ("BaseColorTex", True), "Normal": ("NormalTex", False), "Roughness": ("RoughTex", False),
	"AO": ("AOTex", False), "Opacity": ("OpacityTex", False)}


def import_texset(zpath, kind, master):
	name = short(zpath)
	dest = f"{EXT}/{kind}/{name}"
	mi_path = f"{dest}/MI_{name}"
	if eal.does_asset_exist(mi_path):
		return
	tmp = tempfile.mkdtemp(prefix="dormext_")
	z = zipfile.ZipFile(zpath)
	want = {}
	for n in z.namelist():
		for key in MAPS:
			if re.search(rf"_{key}\.(jpg|png|exr)$", n):
				want[key] = n
	size_m = None
	js = [n for n in z.namelist() if n.endswith(".json")]
	if js:
		try:
			meta = json.loads(z.read(js[0]))
			for t in meta.get("meta", []):
				if t.get("key") == "scanArea":
					size_m = t.get("value")
		except Exception:  # noqa: BLE001
			pass
	files = [z.extract(n, tmp) for n in want.values()]
	import_files(files, dest)
	mi = at.create_asset(f"MI_{name}", dest, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
	mel.set_material_instance_parent(mi, master)
	for key, n in want.items():
		pname, srgb = MAPS[key]
		tex = unreal.load_asset(f"{dest}/{os.path.splitext(os.path.basename(n))[0]}")
		if tex is None:
			continue
		tex.set_editor_property("srgb", srgb)
		if key == "Normal":
			tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
			tex.set_editor_property("flip_green_channel", True)  # Megascans 원본 노멀은 OpenGL(Y+) → UE(DirectX)
		elif key in ("Roughness", "AO", "Opacity"):
			tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_GRAYSCALE)
		eal.save_loaded_asset(tex)
		mel.set_material_instance_texture_parameter_value(mi, pname, tex)
	if kind == "Surfaces" and size_m:
		m = re.findall(r"[\d.]+", str(size_m))
		if m:
			mel.set_material_instance_scalar_parameter_value(mi, "Tiling", float(m[0]) * 100.0)
	eal.save_loaded_asset(mi)
	log(f"{kind} {name} 지도 {sorted(want)} 크기 {size_m}")


def import_retex(folder):
	"""sf_<이름>__retex_<파라미터>.png(tools/look/ext_retex.py가 만든 우리 색 텍스처) → 그 모델 재질들의 <파라미터>에 끼움.
	glb를 다시 가져오면 재질이 새로 생기므로 같은 실행 안에서 glb 뒤에 돌림(PNG만 든 폴더를 줘도 됨)"""
	for f in sorted(glob.glob(os.path.join(folder, "sf_*__retex_*.png"))):
		name, param = os.path.splitext(os.path.basename(f))[0].split("__retex_")
		root = f"{EXT}/Models/{name}"
		if not eal.does_directory_exist(root):
			log(f"다시 칠하기 건너뜀(모델 없음) {name}")
			continue
		import_files([f], f"{root}/Retex")
		tex = unreal.load_asset(f"{root}/Retex/{os.path.splitext(os.path.basename(f))[0]}")
		n = 0
		for p in eal.list_assets(root, recursive=True):
			mi = unreal.load_asset(p.split(".")[0])
			if isinstance(mi, unreal.MaterialInstanceConstant) and any(str(t.parameter_info.name) == param for t in mi.texture_parameter_values):
				mel.set_material_instance_texture_parameter_value(mi, param, tex)
				eal.save_loaded_asset(mi)
				n += 1
		log(f"다시 칠하기 {name} {param} 재질 {n}개")


def main():
	mq = os.environ.get("DORM_EXT_MQ", "")
	ph = os.environ.get("DORM_EXT_PH", "")
	sf = os.environ.get("DORM_EXT_SF", "")  # Sketchfab glb 폴더
	if sf and os.path.isdir(sf):
		import_models(sorted(glob.glob(os.path.join(sf, "*.glb"))))
		import_retex(sf)
	if mq and os.path.isdir(mq):
		import_models(sorted(glob.glob(os.path.join(mq, "*.glb"))))
		sm, dm = make_surface_master(), make_decal_master()
		for z in sorted(glob.glob(os.path.join(mq, "*.zip"))):
			kind = "Decals" if any(k in z.lower() for k in ("leakage", "crack", "smear", "footprint", "stain", "graffiti")) else "Surfaces"
			try:
				import_texset(z, kind, dm if kind == "Decals" else sm)
			except Exception as e:  # noqa: BLE001
				log(f"실패 {z}: {e}")
	if ph and os.path.isdir(ph):
		import_models(sorted(glob.glob(os.path.join(ph, "*", "*.gltf"))))
	log_meshes(f"{EXT}/Models")
	eal.save_directory(EXT)
	log("끝")


main()
