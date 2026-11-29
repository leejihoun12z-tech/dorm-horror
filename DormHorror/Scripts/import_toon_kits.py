"""카툰(로우폴리·평면색) 가구 키트 가져오기 — CC0 (사용자 11-30 "카툰 에셋 받기", ref-toon-styles §3)
환경 변수 DORM_TOON_DIR = 풀어 둔 폴더(kenney/*.glb, kaykit/*.gltf(+bin·png))
결과: /Game/Ext/Toon/Kenney/<이름> · /Game/Ext/Toon/KayKit/<이름>  (외부 에셋이라 git 제외 — Content/Ext/)
"""
import glob
import os

import unreal

eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
ROOT = os.environ.get("DORM_TOON_DIR", "")


def log(msg):
	unreal.log(f"[DormToon] {msg}")


def run(kit, pattern):
	files = sorted(glob.glob(os.path.join(ROOT, kit.lower(), pattern)))
	tasks = []
	for f in files:
		name = os.path.splitext(os.path.basename(f))[0]
		dest = f"/Game/Ext/Toon/{kit}/{name}"
		if eal.does_directory_exist(dest) and eal.list_assets(dest):
			continue
		t = unreal.AssetImportTask()
		t.filename = f
		t.destination_path = dest
		t.automated = True
		t.save = True
		t.replace_existing = True
		tasks.append(t)
	log(f"{kit}: {len(tasks)}개 가져옴")
	if tasks:
		at.import_asset_tasks(tasks)
	for p in eal.list_assets(f"/Game/Ext/Toon/{kit}", recursive=True):
		a = eal.load_asset(p)
		if isinstance(a, unreal.StaticMesh):
			b = a.get_bounding_box()
			s = b.max - b.min
			log(f"{kit} {p.split('/')[-2]} {a.get_name()} {s.x:.0f}x{s.y:.0f}x{s.z:.0f}")


def interiors_a():
	"""Interiors A(loafbrr, CC0): glb 하나에 모듈 375개, 텍스처는 따로 → 재질 8개에 Diffuse·Normal·ORM을 연결"""
	glb = os.path.join(ROOT, "interiorsa", "Interiors_A.glb")
	dest = "/Game/Ext/Toon/InteriorsA"
	if os.path.exists(glb) and not (eal.does_directory_exist(dest) and eal.list_assets(dest)):
		t = unreal.AssetImportTask()
		t.filename = glb
		t.destination_path = dest
		t.automated = True
		t.save = True
		t.replace_existing = True
		at.import_asset_tasks([t])
	texdir = os.path.join(ROOT, "interiorsa_tex")
	tdest = "/Game/Ext/Toon/InteriorsA_Tex"
	tasks = []
	for f in sorted(glob.glob(os.path.join(texdir, "*.png"))):
		name = os.path.splitext(os.path.basename(f))[0]
		if eal.does_asset_exist(f"{tdest}/{name}"):
			continue
		t = unreal.AssetImportTask()
		t.filename = f
		t.destination_path = tdest
		t.automated = True
		t.save = True
		t.replace_existing = True
		tasks.append(t)
	if tasks:
		at.import_asset_tasks(tasks)
	for p in eal.list_assets(tdest):
		tex = eal.load_asset(p)
		n = tex.get_name()
		if "Normal" in n:
			tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
			tex.set_editor_property("srgb", False)
			tex.set_editor_property("flip_green_channel", True)  # 블렌더(OpenGL) 노멀 → 언리얼
		elif "ORM" in n:
			tex.set_editor_property("srgb", False)
		eal.save_loaded_asset(tex)
	mel = unreal.MaterialEditingLibrary
	n_ok = 0
	for p in eal.list_assets(dest, recursive=True):
		mi = eal.load_asset(p)
		if not isinstance(mi, unreal.MaterialInstanceConstant):
			continue
		base = mi.get_name()
		for key in ("Surface_Floor_A", "Surface_Floor_B", "Surface_Ceiling_A", "Surface_Ceiling_B", "Surface_Wall_A", "MiscTrim", "Door"):
			if base.startswith(key) or base == key:
				for pname, suf in (("BaseColorTexture", "Diffuse_2K"), ("NormalTexture", "Normal_2K"), ("MetallicRoughnessTexture", "ORM_2K"), ("OcclusionTexture", "ORM_2K")):
					cands = [q for q in eal.list_assets(tdest) if q.split(".")[0].split("/")[-1].startswith(f"{key}_{suf}")]
					if cands:
						try:
							mel.set_material_instance_texture_parameter_value(mi, pname, eal.load_asset(cands[0]))
						except Exception as e:  # noqa: BLE001
							log(f"{base} {pname} 실패 {e}")
				eal.save_loaded_asset(mi)
				n_ok += 1
				break
	log(f"InteriorsA 재질 연결 {n_ok}개")
	for p in eal.list_assets(dest, recursive=True):
		a = eal.load_asset(p)
		if isinstance(a, unreal.StaticMesh) and not a.get_name().endswith("colonly") and any(a.get_name().startswith(k) for k in ("Wall_3m", "Wall_2m", "Wall_1m", "Wall_Bottom_", "Wall_Trim_", "Floor_3x3", "Floor_2x2", "FloorCeiling_3x3", "Door_A_", "Door_B_", "Door_E_")):
			b = a.get_bounding_box()
			s = b.max - b.min
			log(f"IA {a.get_name()} {s.x:.0f}x{s.y:.0f}x{s.z:.0f} min({b.min.x:.0f},{b.min.y:.0f},{b.min.z:.0f})")


if ROOT:
	run("Kenney", "*.glb")
	run("KayKit", "*.gltf")
	interiors_a()
	eal.save_directory("/Game/Ext/Toon")
	log("끝")
