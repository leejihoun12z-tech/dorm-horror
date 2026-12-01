"""칸 키트 시험 맵(Kit_Test) 2단계 — 벽 꾸미기(선을 쏴서 붙임) · 저장 · 배치 검사 (고퀄 한 칸 finish_hq_slice와 같은 이유: 스캔 모델 충돌이 맵을 연 뒤 몇 초 지나야 생김)
실행(build_kit_test.py 다음에): UnrealEditor.exe <uproject> -ExecCmds="py DormHorror/Scripts/finish_kit_test.py" -unattended
결과: 로그 [DormKitDecor] · [DormAudit] + Saved/audit_Kit_Test.json
"""
import builtins
import os
import sys

import unreal

here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
for p in (here, os.path.join(here, "dev")):
	if p not in sys.path:
		sys.path.insert(0, p)
os.environ["DORM_AUDIT_LEVEL"] = "/Game/Maps/Kit_Test"

import audit_level  # noqa: E402
import kit_cells  # noqa: E402
import kit_decor  # noqa: E402

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
MAP = "/Game/Maps/Kit_Test"
CW = 240.0
st = {"t": 0.0, "phase": 0, "wait": 0.0}


def collision_ready():
	"""첫 방 동쪽 벽(스캔 모델)에 선이 맞으면 준비됨 — 높이 250(170은 책상 스탠드에 맞았음)"""
	world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
	label, x0, W, kind = kit_cells.test_cells()[0]
	h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x0 + W / 2, CW / 2 + 250, 250), unreal.Vector(x0 + W + 60, CW / 2 + 250, 250),
		unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
	t = h.to_tuple() if h is not None else None
	hit = t[9].get_actor_label() if (t and t[9] is not None) else None
	if st["wait"] in (1.0, 10.0, 30.0):
		unreal.log(f"[DormKitDecor] 충돌 확인 선: {hit} {t[4] if t else ''}")
	return bool(hit and hit.startswith(("R_", "W_")))


def tick(dt):
	st["t"] += dt
	if st["phase"] == 0:
		if st["t"] < 1.0:
			return
		st["t"] = 0.0
		st["wait"] += 1.0
		if collision_ready():
			unreal.log(f"[DormKitDecor] 충돌 준비됨({st['wait']:.0f}초)")
			st["phase"] = 1
		elif st["wait"] > 120:
			unreal.log("[DormKitDecor] 충돌이 2분 안에 준비 안 됨 — 붙이기 안 함")
			unreal.SystemLibrary.quit_editor()
	elif st["phase"] == 1:
		st["phase"] = 2
		try:
			kit_decor.decorate(kit_cells.test_cells(), CW, kit_cells.D)
			les.save_current_level()
			unreal.log("[DormKitDecor] 2단계 저장")
		except Exception as e:  # noqa: BLE001
			unreal.log_error(f"[DormKitDecor] 2단계 실패: {e}")
			unreal.SystemLibrary.quit_editor()
		st["t"] = 0.0
	elif st["phase"] == 2 and st["t"] > 1.0:
		st["phase"] = 3
		try:
			audit_level.run()
		except Exception as e:  # noqa: BLE001
			unreal.log_error(f"[DormAudit] 검사 실패: {e}")
		unreal.SystemLibrary.quit_editor()


if getattr(builtins, "_dorm_kit_finish", None) is None:
	les.load_level(MAP)
	builtins._dorm_kit_finish = unreal.register_slate_post_tick_callback(tick)
