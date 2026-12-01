"""이미 지은 맵에 형광관만 덧붙임(다시 짓지 않음) — 고퀄 한 칸(HQ_Slice)은 다른 채팅이 카드·대화를 직접 손본 맵이라 통째로 다시 지으면 그 작업이 섞일 수 있어서.
틀(fluorescent_ceiling_lamp 메시)마다 hq_lighting.fluo_tubes(낮·리미널 = 빛나는 관 · 밤 = 꺼진 관). 이미 관이 있으면 건너뜀.
실행(Git Bash면 MSYS_NO_PATHCONV=1): UnrealEditor.exe <uproject> -ExecutePythonScript=DormHorror/Scripts/dev/add_fluo_tubes.py -unattended  (DORM_TUBE_MAPS="/Game/Maps/HQ_Slice,…")
"""
import os
import sys

import unreal

here = os.path.join(unreal.Paths.project_dir(), "Scripts")
if here not in sys.path:
	sys.path.insert(0, here)
import hq_lighting as L  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
MAPS = [m for m in os.environ.get("DORM_TUBE_MAPS", "/Game/Maps/HQ_Slice,/Game/Maps/Kit_Test,/Game/Maps/Floor2").split(",") if m]

for mp in MAPS:
	if not unreal.EditorAssetLibrary.does_asset_exist(mp):
		unreal.log(f"[DormTube] 없음 {mp}")
		continue
	les.load_level(mp)
	acts = eas.get_all_level_actors()
	have = {a.get_actor_label().split("_Tube")[0] for a in acts if "_Tube" in a.get_actor_label()}
	n = 0
	for a in acts:
		if not isinstance(a, unreal.StaticMeshActor):
			continue
		sm = a.static_mesh_component.static_mesh
		if not sm or "fluorescent_ceiling_lamp" not in sm.get_name():
			continue
		lb = a.get_actor_label()
		if lb in have:
			continue
		for t in L.fluo_tubes([a], lb, str(a.get_folder_path())):
			if L._has(t, L.NIGHT) and not L._has(t, L.DAY):
				L._hide_in_editor(t)
		n += 1
	les.save_current_level()
	unreal.log(f"[DormTube] {mp}: 틀 {n}개에 관 넣음")
