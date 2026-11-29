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


if ROOT:
	run("Kenney", "*.glb")
	run("KayKit", "*.gltf")
	eal.save_directory("/Game/Ext/Toon")
	log("끝")
