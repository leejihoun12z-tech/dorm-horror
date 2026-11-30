"""고퀄 한 칸(HQ_Slice)의 캐릭터 카드만 다시 놓기 — 맵 전체를 다시 짓지 않음 (2026-12-01 4면 카드).
실행(편집기 닫힌 상태): UnrealEditor.exe DormHorror.uproject -ExecutePythonScript=DormHorror/Scripts/dev/replace_cards.py -unattended
기존 DormPaperCard 액터(폴더 HQ/Cards)를 지우고 paper_cards.place_cards()로 CAST 표대로 다시 놓은 뒤 저장.
"""
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import paper_cards  # noqa: E402

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les.load_level("/Game/Maps/HQ_Slice")
gone = 0
for a in eas.get_all_level_actors():
	if a.get_class().get_name() == "DormPaperCard" or str(a.get_folder_path()) == "HQ/Cards":
		eas.destroy_actor(a)
		gone += 1
unreal.log(f"[DormCard] 지운 카드 {gone}")
paper_cards.place_cards()
les.save_current_level()
unreal.log("[DormCard] 저장 끝")
