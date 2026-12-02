"""1·2층 맵(Dorm12) 2단계 — 벽 꾸미기·가구 벽 붙이기(선을 쏨, 짓는 곳에서) → 날개를 ㅁ자 자리로 돌려 옮김 → 저장 → 배치 검사.
실행(build_dorm.py 다음에): UnrealEditor.exe <uproject> -ExecCmds="py DormHorror/Scripts/finish_dorm.py" -unattended
결과: 로그 [DormKitDecor] · [DormDorm] · [DormAudit] + Saved/audit_Floor2.json
"""
import builtins
import os
import sys

import unreal

here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(unreal.Paths.project_dir(), "Scripts")
for p in (here, os.path.join(here, "dev")):
	if p not in sys.path:
		sys.path.insert(0, p)
os.environ["DORM_FLOOR2_LIB"] = "1"
os.environ["DORM_DORM_LIB"] = "1"  # build_dorm을 숫자만 읽음(짓기 안 함)
import build_dorm as F2  # noqa: E402

os.environ["DORM_AUDIT_LEVEL"] = F2.MAP
os.environ["DORM_AUDIT_AREA"] = f"{F2.RX - 50},{F2.RX + F2.OUT + 50},{F2.RY - F2.OUT - 50},{F2.RY + 50}"

import audit_level  # noqa: E402
import kit_cells  # noqa: E402
import kit_decor  # noqa: E402

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CW = 240.0
st = {"t": 0.0, "phase": 0, "wait": 0.0}


def log(msg):
	unreal.log(f"[DormDorm] {msg}")


def collision_ready():
	"""첫 방(남 날개 202호) 안에서 동쪽 벽(스캔 모델)에 선이 맞으면 준비됨"""
	world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
	label, x0, W, kind = [c for c in F2.cells_stage() if c[3] in ("single", "double")][0]
	h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x0 + W / 2, CW / 2 + 250, 250), unreal.Vector(x0 + W + 60, CW / 2 + 250, 250),
		unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
	t = h.to_tuple() if h is not None else None
	hit = t[9].get_actor_label() if (t and t[9] is not None) else None
	if st["wait"] in (1.0, 10.0, 30.0):
		log(f"충돌 확인 선: {hit}")
	return bool(hit and hit.startswith(("R_", "W_")))


def place_wings():
	"""짓는 곳의 날개 네 개를 ㅁ자 자리로: 위치는 건물 가운데를 축으로 돌리고, yaw를 더함(90° 단위라 기울인 판도 그대로)"""
	n = [0] * len(F2.WINGS)
	for a in eas.get_all_level_actors():
		l = a.get_actor_location()
		k = F2.wing_of(l.x, l.y)
		if k is None:
			continue
		x, y, yaw, dz = F2.to_final(k, l.x, l.y)
		r = a.get_actor_rotation()
		a.set_actor_location(unreal.Vector(x, y, l.z + dz), False, False)
		if yaw:
			a.set_actor_rotation(unreal.Rotator(roll=r.roll, pitch=r.pitch, yaw=r.yaw + yaw), False)
		n[k] += 1
	log("날개 옮김: " + " · ".join(f"{f}{w} {c}" for (f, w), c in zip(F2.WINGS, n)))


def tick(dt):
	st["t"] += dt
	if st["phase"] == 0:
		if st["t"] < 1.0:
			return
		st["t"] = 0.0
		st["wait"] += 1.0
		if collision_ready():
			log(f"충돌 준비됨({st['wait']:.0f}초)")
			st["phase"] = 1
		elif st["wait"] > 150:
			log("충돌이 준비 안 됨 — 멈춤")
			unreal.SystemLibrary.quit_editor()
	elif st["phase"] == 1:
		st["phase"] = 2
		try:
			for lb, x0, W, kind in F2.cells_stage():
				kit_cells.WOVR[lb] = W
			kit_cells.DOORW.update(F2.DOOR_W)
			kit_cells.DOOR_AT.update(F2.DOOR_AT)
			kit_decor.PLATES.update(F2.PLATES)
			kit_decor.decorate(F2.cells_stage(), CW, kit_cells.D)
			place_wings()
			import perf_pass  # 빛 반경 상한·나나이트(사용자 12-03 "렉") — 마지막에
			perf_pass.run()
			les.save_current_level()
			log("2단계 저장")
		except Exception as e:  # noqa: BLE001
			import traceback
			unreal.log_error(f"[DormDorm] 2단계 실패: {e}\n{traceback.format_exc()}")
			unreal.SystemLibrary.quit_editor()
		st["t"] = 0.0
	elif st["phase"] == 2 and st["t"] > 2.0:
		st["phase"] = 3
		try:
			audit_level.run()
		except Exception as e:  # noqa: BLE001
			unreal.log_error(f"[DormAudit] 검사 실패: {e}")
		unreal.SystemLibrary.quit_editor()


if getattr(builtins, "_dorm_dorm_finish", None) is None:
	les.load_level(F2.MAP)
	builtins._dorm_dorm_finish = unreal.register_slate_post_tick_callback(tick)
