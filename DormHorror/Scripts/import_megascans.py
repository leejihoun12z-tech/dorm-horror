"""Megascans GLB(고품질)를 /Game/Ext/Megascans/<이름>/ 으로 가져오고 메시 크기를 로그로 남긴다. 여러 번 돌려도 됨(있으면 건너뜀).
실행: UnrealEditor.exe DormHorror.uproject -ExecutePythonScript=<이 파일> -unattended
환경 변수 DORM_MQ_DIR = GLB 폴더 (Fab에서 받은 *_high.glb). 받는 법: docs/plan/hq-slice-assets.md
결과 로그 [DormMQ] 이름 크기(cm) — 고퀄 한 칸 배치(build_hq_slice.py)에서 이 크기를 씀.
"""
import os
import re

import unreal

SRC = os.environ.get("DORM_MQ_DIR", "")
DEST = "/Game/Ext/Megascans"
eal = unreal.EditorAssetLibrary


def log(msg):
	unreal.log(f"[DormMQ] {msg}")


def short(fn):
	# urban_japanese_school_wall_wooden_modular_01_whoccjd_high.glb → wall_wooden_modular_01
	s = fn[:-4]
	s = re.sub(r"_high$", "", s)
	s = re.sub(r"_[a-z0-9]{7,9}$", "", s)
	s = s.replace("urban_japanese_school_", "").replace("urban_building_", "bld_")
	return s


def main():
	if not SRC or not os.path.isdir(SRC):
		log(f"DORM_MQ_DIR 없음: {SRC}")
		return
	tasks = []
	for fn in sorted(os.listdir(SRC)):
		if not fn.endswith(".glb"):
			continue
		name = short(fn)
		dest = f"{DEST}/{name}"
		if eal.does_directory_exist(dest) and eal.list_assets(dest):
			continue
		t = unreal.AssetImportTask()
		t.filename = os.path.join(SRC, fn)
		t.destination_path = dest
		t.automated = True
		t.save = True
		t.replace_existing = True
		tasks.append(t)
	log(f"가져올 것 {len(tasks)}개")
	if tasks:
		unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
	for path in eal.list_assets(DEST, recursive=True):
		a = eal.load_asset(path)
		if isinstance(a, unreal.StaticMesh):
			b = a.get_bounding_box()
			sz = b.max - b.min
			log(f"{path.split('.')[0]}  {sz.x:.0f} x {sz.y:.0f} x {sz.z:.0f}  min({b.min.x:.0f},{b.min.y:.0f},{b.min.z:.0f})")
	eal.save_directory(DEST)


main()
