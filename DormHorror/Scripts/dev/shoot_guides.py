"""룩 탐색용 구도 가이드: 회색 상자(Dorm_Blockout)를 플레이하며 보기마다 ① 화면(HighResShot) ② 깊이(카메라에서 광선을 쏴서 잰 거리)를 저장하고 편집기를 닫는다.
실행: UnrealEditor.exe DormHorror.uproject -ExecCmds="py <이 파일>"
결과: Saved/Screenshots/WindowsEditor/guide_<보기>.png · Saved/LookGuides/<보기>_depth.bin(float32, 가로 GW × 세로 GH, cm, 못 맞으면 -1)
→ tools/look/make_ue_guides.py 가 ComfyUI용 <보기>_depth.png · <보기>_lines.png 로 바꿈
"""
import array
import builtins
import math
import os

import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

R, CW, Y = 5.5, 2.4, 10.2
A, B, OUT = R + CW, R + CW + Y, Y + 2 * (R + CW)
X0 = OUT - R
FH = 320.0
M0 = R + CW / 2
GW, GH = 280, 158  # 깊이 격자 (16:9 근사)
SHOT = (1344, 756)  # ComfyUI 가이드 크기와 같게
OUT_DIR = os.path.join(unreal.Paths.project_saved_dir(), "LookGuides")


def log(msg):
	unreal.log(f"[DormGuide] {msg}")


def world():
	return ues.get_game_world()


def pawn():
	return unreal.GameplayStatics.get_player_pawn(world(), 0)


def look_at(x, y, floor, tx, ty, pitch=0.0):
	p = pawn()
	p.set_actor_location(unreal.Vector(x * 100, -y * 100, (floor - 1) * FH + 100.0), False, True)
	yaw = math.degrees(math.atan2(-(ty - y), tx - x))
	p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))


def shot(name):
	unreal.SystemLibrary.execute_console_command(world(), f"HighResShot {SHOT[0]}x{SHOT[1]} filename=guide_{name}")


def depth(name):
	cam = pawn().get_component_by_class(unreal.CameraComponent)
	o = cam.get_world_location()
	rot = cam.get_world_rotation()
	fwd, right, up = rot.get_forward_vector(), rot.get_right_vector(), rot.get_up_vector()
	th = math.tan(math.radians(cam.field_of_view) / 2)
	tv = th * GH / GW
	buf = array.array("f")
	hits = 0
	for j in range(GH):
		v = (2 * (j + 0.5) / GH - 1) * tv
		for i in range(GW):
			u = (2 * (i + 0.5) / GW - 1) * th
			d = fwd + right * u - up * v
			end = o + d * 4000.0
			r = unreal.SystemLibrary.line_trace_single(world(), o, end, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False,
				[pawn()], unreal.DrawDebugTrace.NONE, True)
			hit = r[0] if isinstance(r, tuple) else r
			ok = r[1] if isinstance(r, tuple) and len(r) > 1 and isinstance(r[1], bool) else None
			dist = -1.0
			try:
				t = hit.to_tuple()
				if i == GW // 2 and j == GH // 2:
					log(f"가운데 광선: {t}")
				vecs = [x for x in t if isinstance(x, unreal.Vector)]
				bools = [x for x in t if isinstance(x, bool)]
				if bools and bools[0]:  # bBlockingHit
					p = vecs[0]  # Location
					# 화면 평면 기준 깊이(광선 길이가 아니라 앞 방향 거리)
					dist = (p - o).dot(fwd)
					hits += 1
			except Exception as e:  # noqa: BLE001
				if i == 0 and j == 0:
					log(f"광선 결과 읽기 실패: {e} {type(r)}")
			buf.append(dist)
	os.makedirs(OUT_DIR, exist_ok=True)
	with open(os.path.join(OUT_DIR, f"{name}_depth.bin"), "wb") as f:
		buf.tofile(f)
	log(f"{name}: 깊이 {GW}x{GH}, 맞음 {hits}/{GW * GH}, 카메라 FOV {cam.field_of_view:.0f}")


VIEWS = [
	("corridor_ue", lambda: look_at(M0, M0, 2, B, M0, -3)),
	("room_ue", lambda: look_at(A + 6.3, 5.0, 2, A + 6.3, 0.0, -10)),
	("lounge_ue", lambda: look_at(X0 + 0.8, A + 0.6, 1, OUT - 1.0, B - 1.0, -10)),
]
STEPS = []
for name, fn in VIEWS:
	STEPS += [(0.5, fn), (1.5, lambda n=name: shot(n)), (1.0, lambda n=name: depth(n))]
STEPS.append((1.0, lambda: unreal.SystemLibrary.quit_editor()))

st = {"t": 0.0, "i": 0, "started": False, "wait": 0.0}
builtins._dorm_guide = st


def tick(dt):
	if world() is None or pawn() is None:
		st["wait"] += dt
		if st["wait"] > 90:
			log("플레이가 안 시작됨")
			unreal.SystemLibrary.quit_editor()
		return
	if not st["started"]:
		st["started"] = True
		st["t"] = -3.0
		log("플레이 시작")
	st["t"] += dt
	while st["i"] < len(STEPS) and st["t"] >= STEPS[st["i"]][0]:
		st["t"] -= STEPS[st["i"]][0]
		try:
			STEPS[st["i"]][1]()
		except Exception as e:  # noqa: BLE001
			log(f"단계 {st['i']} 실패: {e}")
		st["i"] += 1


les.load_level("/Game/Maps/Dorm_Blockout")
builtins._dorm_guide_handle = unreal.register_slate_post_tick_callback(tick)
les.editor_request_begin_play()
