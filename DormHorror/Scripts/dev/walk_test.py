"""확인용: 고퀄 한 칸(HQ_Slice)을 플레이하며 문·턱을 실제로 걸어서 지나가지는지 시험(사람 조작 없음).
실행: UnrealEditor.exe DormHorror.uproject -ExecCmds="py <이 파일>"
로그 [DormWalk] 경로마다 출발 → 도착 위치와 통과 여부. 걷기 = 앞으로 입력을 몇 초 넣음(실제 이동·충돌 그대로)
"""
import builtins

import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

# (이름, 출발 x, y, 바라보는 yaw, 걷는 초, 통과 조건)
ROUTES = [
	("201호 문", 550, 10, 90.0, 4.0, lambda l: l.y > 180),  # 문은 오른쪽 반(x 500..593)이 열림
	("세면실 문", 950, 10, 90.0, 4.0, lambda l: l.y > 200),
	("현관 턱 넘어 바깥쪽", 60, 0, 180.0, 6.0, lambda l: l.x < -360),
	("현관에서 복도로 돌아옴", -420, 0, 0.0, 6.0, lambda l: l.x > 100),
]
# 다른 맵·경로: DORM_WALK_LEVEL · DORM_WALK_ROUTES="이름:x,y,z,yaw,초,조건;…"(조건 = x>n · y<n · z>n …, 칸 키트 계단 12-01)
import os  # noqa: E402
LEVEL = os.environ.get("DORM_WALK_LEVEL", "/Game/Maps/HQ_Slice")
START_Z = {}
if os.environ.get("DORM_WALK_ROUTES"):
	ROUTES = []
	for chunk in [c for c in os.environ["DORM_WALK_ROUTES"].split(";") if c]:
		nm, _, rest = chunk.partition(":")
		x, y, z, yaw, secs, cond = rest.split(",")
		ax, op, val = cond[0], cond[1], float(cond[2:])
		ok = (lambda ax, op, val: (lambda l: (getattr(l, ax) > val) if op == ">" else (getattr(l, ax) < val)))(ax, op, val)
		ROUTES.append((nm, float(x), float(y), float(yaw), float(secs), ok))
		START_Z[nm] = float(z)
st = {"i": 0, "t": 0.0, "phase": "boot", "wait": 0.0}
builtins._dorm_walk = st


def log(msg):
	unreal.log(f"[DormWalk] {msg}")


def pawn():
	w = ues.get_game_world()
	return unreal.GameplayStatics.get_player_pawn(w, 0) if w else None


def tick(dt):
	p = pawn()
	if p is None:
		st["wait"] += dt
		if st["wait"] > 90:
			log("플레이가 안 시작됨")
			unreal.SystemLibrary.quit_editor()
		return
	st["t"] += dt
	if st["phase"] == "boot":
		if st["t"] > 2.0:
			st["phase"], st["t"] = "place", 0.0
		return
	if st["i"] >= len(ROUTES):
		if st["t"] > 0.5:
			log("끝")
			unreal.SystemLibrary.quit_editor()
		return
	name, x, y, yaw, secs, ok = ROUTES[st["i"]]
	if st["phase"] == "place":
		p.set_actor_location(unreal.Vector(x, y, START_Z.get(name, 100.0)), False, True)
		p.get_controller().set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
		st["phase"], st["t"] = "walk", 0.0
		return
	fwd = unreal.MathLibrary.get_forward_vector(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
	p.add_movement_input(fwd, 1.0, True)
	if st["t"] >= secs:
		l = p.get_actor_location()
		log(f"{name}: ({x}, {y}) → ({l.x:.0f}, {l.y:.0f}, {l.z:.0f}) {'통과' if ok(l) else '막힘'}")
		if not ok(l):  # 막혔으면 앞에 무엇이 있는지(플레이어 캡슐 크기로)
			cap = p.get_component_by_class(unreal.CapsuleComponent)
			r, hh = cap.get_scaled_capsule_radius(), cap.get_scaled_capsule_half_height()
			h = unreal.SystemLibrary.capsule_trace_single_by_profile(ues.get_game_world(), l, l + fwd * 60.0, r, hh, "Pawn", True, [p], unreal.DrawDebugTrace.NONE, True)
			if h is not None:
				t = h.to_tuple()
				a = [v for v in t if isinstance(v, unreal.Actor)]
				c = [v for v in t if isinstance(v, unreal.PrimitiveComponent)]
				log(f"  앞에 {a[0].get_actor_label() if a else None} / {a[0].get_class().get_name() if a else None} / {c[0].get_name() if c else None} · 캡슐 r{r:.0f} h{hh:.0f}")
			else:
				log(f"  앞에 아무것도 없음 · 캡슐 r{r:.0f} h{hh:.0f}")
		st["i"] += 1
		st["phase"], st["t"] = "place", 0.0


les.load_level(LEVEL)
builtins._dorm_walk_handle = unreal.register_slate_post_tick_callback(tick)
les.editor_request_begin_play()
