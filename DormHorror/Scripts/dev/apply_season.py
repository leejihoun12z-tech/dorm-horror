"""이미 지은 맵에 계절만 입힘(다시 짓지 않음) — 고퀄 한 칸(HQ_Slice)처럼 다른 채팅도 손보는 맵용. 계절 = outside.SEASON(여름 [사용자 12-02]).
여름: 땅(Ground) = 여름 잔디 · 나무(SM_Tree) 잎 = 짙은 초록 · 벚나무(앙상한 가지, 잎 색을 못 바꿈) → 같은 자리에 초록 활엽수.
실행(Git Bash면 MSYS_NO_PATHCONV=1): DORM_SEASON_MAPS="/Game/Maps/HQ_Slice" UnrealEditor.exe <uproject> -ExecutePythonScript=DormHorror/Scripts/dev/apply_season.py -unattended
"""
import os
import sys

import unreal

here = os.path.join(unreal.Paths.project_dir(), "Scripts")
if here not in sys.path:
	sys.path.insert(0, here)
import outside  # noqa: E402

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
for mp in [m for m in os.environ.get("DORM_SEASON_MAPS", "/Game/Maps/HQ_Slice").split(",") if m]:
	if not unreal.EditorAssetLibrary.does_asset_exist(mp):  # Git Bash가 경로를 바꾸면(MSYS_NO_PATHCONV 없이) 지금 열린 시작 맵에 입혀 저장했음(12-02) → 건너뜀
		unreal.log(f"[DormSeason] 맵 없음: {mp}")
		continue
	les.load_level(mp)
	swapped = 0
	if outside.SEASON == "summer":
		t2 = unreal.load_asset("/Game/JapaneseStyleRoom/Meshs/Plant/SM_Tree_02")
		for a in eas.get_all_level_actors():
			if isinstance(a, unreal.SkeletalMeshActor) and "Cherry" in a.get_actor_label():  # 고퀄 한 칸 Cherry_* · 바깥 Out_Cherry_*
				l, r, lb, f = a.get_actor_location(), a.get_actor_rotation(), a.get_actor_label(), a.get_folder_path()
				eas.destroy_actor(a)
				if t2:
					b = eas.spawn_actor_from_object(t2, l, r)
					b.set_actor_scale3d(unreal.Vector(1.2, 1.2, 1.2))
					b.set_actor_label(lb)
					b.set_folder_path(f)
					swapped += 1
	n = outside.apply_season(eas.get_all_level_actors())
	les.save_current_level()
	unreal.log(f"[DormSeason] {mp}: {outside.SEASON} · 바꾼 곳 {n} · 벚나무 → 활엽수 {swapped}")
