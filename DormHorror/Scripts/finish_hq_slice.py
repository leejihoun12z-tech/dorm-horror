"""고퀄 한 칸(HQ_Slice) 2단계 — 벽 붙이기 · 전구 줄 · 저장 · 배치 검사 (look §15-16).
실행(build_hq_slice.py 다음에 꼭): UnrealEditor.exe <uproject> -ExecCmds="py DormHorror/Scripts/finish_hq_slice.py" -unattended
왜 따로: 스캔 모델(벽·가구, Nanite)은 모양 충돌이 맵을 연 뒤 몇 초 지나야 만들어짐. 짓기 스크립트 안에서 바로 쏜 선은
벽을 통과해 벽 붙이기·기둥 찾기·검사가 다 틀렸음(사용자 11-30 원인 분석). 그래서 맵을 열고 기다린 뒤에 함.
결과: 로그 [DormSnap] · [DormHQ] · [DormAudit] + Saved/audit_HQ_Slice.json
"""
import builtins
import os
import sys

import unreal

here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
for p in (here, os.path.join(here, "dev")):
	if p not in sys.path:
		sys.path.insert(0, p)

import audit_level  # noqa: E402
import hq_lighting  # noqa: E402
import hq_quality  # noqa: E402
import hq_soft  # noqa: E402
import wall_snap  # noqa: E402

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
MAP = "/Game/Maps/HQ_Slice"
st = {"t": 0.0, "phase": 0, "wait": 0.0}


def collision_ready():
	"""201호 동쪽 벽(스캔 모델)에 선이 맞으면 준비됨 — 정해진 몇 초만 기다리면 무거울 때 모자람(처음엔 4초로는 안 맞아 잘못 옮겨졌음)"""
	world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
	acts = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if not a.get_actor_label().startswith("R_East")]
	h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(700, 300, 230), unreal.Vector(860, 300, 230), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, acts, unreal.DrawDebugTrace.NONE, True)
	return h is not None and h.to_tuple()[9] is not None and h.to_tuple()[9].get_actor_label().startswith("R_East")


def tick(dt):
	st["t"] += dt
	if st["phase"] == 0:
		if st["t"] < 1.0:
			return
		st["t"] = 0.0
		st["wait"] += 1.0
		if collision_ready():
			unreal.log(f"[DormHQ] 충돌 준비됨({st['wait']:.0f}초)")
			st["phase"] = 1
		elif st["wait"] > 120:
			unreal.log("[DormHQ] 충돌이 2분 안에 준비 안 됨 — 붙이기 안 함")
			unreal.SystemLibrary.quit_editor()
	elif st["phase"] == 1:
		st["phase"] = 2
		try:
			wall_snap.snap_all()
			wall_snap.snap_up()
			hq_soft.relayout_string_lights()
			hq_lighting.follow_footlamps()
			if os.environ.get("DORM_HQ_QUALITY", "1") == "1":
				hq_quality.wall_details()  # 스위치·콘센트(look §15-20)
			les.save_current_level()
			unreal.log("[DormHQ] 2단계 저장(벽 붙이기)")
		except Exception as e:  # noqa: BLE001  오류가 나도 편집기가 멈춰 있지 않게(검사 오류로 편집기가 안 닫힌 적 있음)
			unreal.log_error(f"[DormHQ] 2단계 실패: {e}")
			unreal.SystemLibrary.quit_editor()
		st["t"] = 0.0
	elif st["phase"] == 2 and st["t"] > 1.0:
		st["phase"] = 3
		try:
			audit_level.run()
		except Exception as e:  # noqa: BLE001
			unreal.log_error(f"[DormAudit] 검사 실패: {e}")
		unreal.SystemLibrary.quit_editor()


if getattr(builtins, "_dorm_finish_handle", None) is None:  # 같은 콘솔 명령이 두 번 돌아도 한 번만
	les.load_level(MAP)
	builtins._dorm_finish_handle = unreal.register_slate_post_tick_callback(tick)
