"""맵 배치 자동 검사 — 사용자가 찍어 주기 전에 잡기(사용자 11-30 "원인 제대로 확인하고 분석해", look §15-16).
실행: UnrealEditor.exe <uproject> -ExecCmds="py <이 파일>" -unattended  (-ExecutePythonScript는 안 됨: 충돌이 생기기 전에 쏴서 다 통과함)
환경 변수: DORM_AUDIT_LEVEL(기본 /Game/Maps/HQ_Slice) · DORM_AUDIT_OUT(결과 JSON, 기본 Saved/audit_<맵>.json)

물건(라벨이 같은 조각 묶음 = 한 물건)마다:
  FLOAT  아래로 받침이 1.5 cm보다 멀고, 옆 벽·위 천장에도 안 닿음 = 허공에 뜸
  SUNK   바닥(아래로 쏜 선이 처음 맞는 면)보다 2 cm 넘게 아래로 들어감
  OVERLAP 다른 물건과 상자(AABB)가 작은 쪽 부피의 20% 넘게 겹치고, 높이로도 3 cm 넘게 겹침(위에 올려놓은 것 제외)
  WALL   물건 상자가 벽·기둥 안으로 3 cm 넘게 들어감(벽 쪽으로 쏜 선이 물건 안에서 시작해 벽을 맞음)
결과마다 가까이 찍을 카메라 자리(view)를 같이 적음 → dev/shoot_level.py DORM_SHOT_VIEWS로 찍어 눈으로 확인.
구조물(벽·바닥·천장·창밖·빛)은 검사하지 않음.
"""
import json
import os

import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
LEVEL = os.environ.get("DORM_AUDIT_LEVEL", "/Game/Maps/HQ_Slice")
# 검사 구역(x0,x1,y0,y1) — 고퀄 한 칸 기본 · 칸 키트 시험 맵(x 5000~) · 다른 맵은 DORM_AUDIT_AREA="x0,x1,y0,y1"
AREA = tuple(float(v) for v in os.environ["DORM_AUDIT_AREA"].split(",")) if os.environ.get("DORM_AUDIT_AREA") else 	((4700.0, 7200.0, -260.0, 740.0) if LEVEL.endswith("Kit_Test") else (-520.0, 1220.0, -260.0, 740.0))
OUT = os.environ.get("DORM_AUDIT_OUT", os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), f"audit_{LEVEL.split('/')[-1]}.json"))
STRUCT = ("W_", "R_", "End_", "Ceil_", "Floor", "Ground", "Roof", "Far_", "Out_", "Wash_Tile", "Wash_Paint", "Wash_Floor", "Wash_Ceil",
	"Wash_BackOut", "Wash_EastOut", "Wash_Window", "Entry_Floor", "Entry_Wall", "Entry_Wain", "Entry_Corner", "Entry_WestWall", "Entry_WestTop",
	"Entry_Ceil", "Entry_Roof", "Entry_Under", "Entry_Step", "Entry_Glass", "Entry_DoorFrame", "C_Transom", "Door_", "Sign_", "Stall_", "Shower_Wall",
	"Shower_Curb", "Shower_Rail", "Shoe_", "Mail_", "Board_", "Card_", "Fluo", "Wash_Fluo", "Entry_Fluo", "Decor_Door", "SM_SkySphere",
	"Elev_", "Stair_", "StairCap_", "Lounge_", "Roof_")  # 칸 키트 구조물(계단·엘리베이터·휴게 들보, 12-01)


def log(msg):
	unreal.log(f"[DormAudit] {msg}")


def bounds(acts):
	lo = [1e9, 1e9, 1e9]
	hi = [-1e9, -1e9, -1e9]
	for a in acts:
		o, e = a.get_actor_bounds(False)
		for k, (c, h) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
			lo[k] = min(lo[k], c - h)
			hi[k] = max(hi[k], c + h)
	return lo, hi


def trace(world, s, e, ignore):
	h = unreal.SystemLibrary.line_trace_single(world, s, e, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore, unreal.DrawDebugTrace.NONE, True)
	if h is None:
		return None
	t = h.to_tuple()
	return {"d": t[3], "p": t[4], "init": t[1], "actor": t[9].get_actor_label() if t[9] else ""}


def view_of(cx, cy, cz, size):
	"""가까이 찍을 카메라 자리: 물건이 있는 공간의 가운데 쪽에서(처음엔 "가장 트인 방향"으로 잡아 벽 속·가구 뒤에서 찍힘)"""
	import math
	if cx < 0:
		zc = (-250.0, 0.0)
	elif cy < 135:  # 복도 북쪽 벽(회벽 y≈126)에 붙은 것도 복도 쪽에서
		zc = (cx, 0.0 if abs(cy) > 40 else cy)
	elif cx > 805:
		zc = (1000.0, 420.0)
	else:
		zc = (600.0, 420.0)
	ddx, ddy = zc[0] - cx, zc[1] - cy
	if math.hypot(ddx, ddy) < 30:
		ddx, ddy = 1.0, 0.0
	ln = math.hypot(ddx, ddy)
	dist = min(ln, max(70.0, max(size) * 1.5 + 40))
	vx, vy = cx + ddx / ln * dist, cy + ddy / ln * dist
	vz = min(200.0, max(70.0, cz + 15))
	return vx, vy, vz, math.degrees(math.atan2(cy - vy, cx - vx)), math.degrees(math.atan2(cz - vz, dist))


def run():
	"""맵이 이미 열려 있고 충돌이 준비된 뒤 부를 것(finish_hq_slice.py 또는 아래 대기)"""
	world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
	acts = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.StaticMeshActor)]
	groups = {}
	for a in acts:
		lb = a.get_actor_label()
		if lb.startswith(STRUCT) or a.static_mesh_component.static_mesh is None:
			continue
		if not a.static_mesh_component.is_visible():
			continue
		groups.setdefault(lb, []).append(a)
	B = {k: bounds(v) for k, v in groups.items()}
	# 검사 범위: 건물 안(바깥 원경 제외)
	inside = {k for k, (lo, hi) in B.items() if AREA[0] < (lo[0] + hi[0]) / 2 < AREA[1] and AREA[2] < (lo[1] + hi[1]) / 2 < AREA[3]}
	import re
	fam = lambda k: re.sub(r"(_img|_Tape\d+)$", "", re.sub(r"_\d+(_\d+)?$", "", k))  # noqa: E731  같은 묶음(커튼 조각·전구·메모)
	res = []
	for k in sorted(inside):
		g = groups[k]
		lo, hi = B[k]
		cx, cy, cz = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2
		size = [hi[i] - lo[i] for i in range(3)]
		issues = []
		# 받침: 구조물(선) + 다른 물건 상자 윗면(가구는 충돌이 없어 선이 통과함)
		down = []
		for fx, fy in ((0.5, 0.5), (0.25, 0.25), (0.75, 0.75), (0.25, 0.75), (0.75, 0.25)):
			px, py = lo[0] + size[0] * fx, lo[1] + size[1] * fy
			r = trace(world, unreal.Vector(px, py, lo[2] + 1.0), unreal.Vector(px, py, lo[2] - 300), g)
			sup = r["p"].z if r and not r["init"] else -999
			for k2, (lo2, hi2) in B.items():
				if fam(k2) == fam(k) or not (lo2[0] <= px <= hi2[0] and lo2[1] <= py <= hi2[1]):
					continue
				if hi2[2] <= lo[2] + 2.0 and hi2[2] > sup:
					sup = hi2[2]
			down.append(lo[2] - sup)
		gap = min(down) if down else 999
		for k2, (lo2, hi2) in B.items():
			if fam(k2) != fam(k) and all(lo2[i] - 1 <= lo[i] and hi[i] <= hi2[i] + 1 for i in range(3)):
				gap = min(gap, 0.0)  # 다른 물건 안에 든 것(침대 틀 안 매트리스·바구니 안 물건)
				break
		# 옆 벽: 뒷면 3×3 점에서 벽 쪽으로 — 가장 가까운(닿는) 거리와 가장 먼(뜬) 거리
		best_side = None
		contact = []
		struct_ign = [a for a in acts if not a.get_actor_label().startswith(STRUCT) or a in g]  # 옆은 벽·구조물만(이웃 가구에 맞으면 "벽 안"으로 잘못 나옴)
		for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
			k0 = 0 if dx else 1
			sgn = dx or dy
			back = hi[k0] if sgn > 0 else lo[k0]
			ds = []
			for fl in (0.2, 0.5, 0.8):
				for fz in (0.2, 0.5, 0.8):
					px = cx if dx else lo[0] + size[0] * fl
					py = cy if dy else lo[1] + size[1] * fl
					pz = lo[2] + size[2] * fz
					r = trace(world, unreal.Vector(px, py, pz), unreal.Vector(px + dx * 60, py + dy * 60, pz), struct_ign)
					if r and not r["init"]:
						ds.append(((r["p"].x if dx else r["p"].y) - back) * sgn)
					r2 = trace(world, unreal.Vector(px, py, pz), unreal.Vector(px + dx * 60, py + dy * 60, pz), g)
					if r2 and not r2["init"]:
						contact.append(((r2["p"].x if dx else r2["p"].y) - back) * sgn)
			if len(ds) >= 5 and (best_side is None or min(ds) < best_side[0]):
				best_side = (min(ds), max(ds), r["actor"] if r else "", (dx, dy))
		up = trace(world, unreal.Vector(cx, cy, hi[2] - 1), unreal.Vector(cx, cy, hi[2] + 300), g)
		ugap = (up["p"].z - hi[2]) if up and not up["init"] else 999
		smin = best_side[0] if best_side else 999
		if k.startswith(("Wire_", "BedPhoto_")):  # 줄 장식 조각은 기둥을 지나가도 됨
			best_side = None if best_side and best_side[0] >= -3 else best_side
		cmin = min(contact) if contact else 999
		if gap > 2.5 and min(smin, cmin) > 2.5 and ugap > 2.5:
			issues.append(f"FLOAT 아래 {gap:.0f} · 옆 {min(smin, cmin):.0f} · 위 {ugap:.0f} cm")
		elif gap > 2.5 and smin <= 2.5 and best_side and best_side[1] > 4.0 and ugap > 2.5:
			issues.append(f"BRIDGE 벽 일부(기둥·징두리)에만 닿고 최대 {best_side[1]:.0f} cm 뜸")
		if gap < -2.0 and lo[2] < -2.0:
			issues.append(f"SUNK {-gap:.0f} cm")
		thin_item = min(size) < 2.0
		if smin < (-0.3 if thin_item else -3.0):  # 종이·얇은 판은 조금만 들어가도 잘려 보임(사용자 12-01 회색 조각)
			issues.append(f"WALL 벽 안으로 {-smin:.1f} cm")
		# 기둥에 걸침: 벽에 붙은 물건(옆 2.5 cm 안)의 폭 안에 기둥(회벽보다 튀어나온 곳)이 있는지 — 방 안쪽 40 cm에서 벽을 따라 쏴서
		if best_side and best_side[0] <= 2.5 and gap > 2.5 and not k.startswith(("Wire_", "BedPhoto_", "Bulb_", "Curtain")):
			import wall_snap
			ddx, ddy = best_side[3]
			ka = 1 if ddx else 0
			front = (lo[0] - 40 if ddx > 0 else hi[0] + 40) if ddx else (lo[1] - 40 if ddy > 0 else hi[1] + 40)
			spans, _ = wall_snap.plaster_spans(world, (ddx, ddy), front, lo[ka] - 30, hi[ka] + 30, ((lo[2] + hi[2]) / 2,), wall_snap._scan_ignore(), near=(lo[ka] - 30, hi[ka] + 30))
			if spans and not any(s0 - 1 <= lo[ka] and hi[ka] <= s1 + 1 for s0, s1 in spans):
				issues.append("POST 기둥(또는 튀어나온 벽)에 걸쳐 붙음")
		for k2 in sorted(inside):
			if k2 <= k or fam(k2) == fam(k):
				continue
			lo2, hi2 = B[k2]
			ov = [min(hi[i], hi2[i]) - max(lo[i], lo2[i]) for i in range(3)]
			if min(ov) <= 0 or ov[2] <= 3.0:
				continue
			vol = ov[0] * ov[1] * ov[2]
			v1 = max(1.0, size[0] * size[1] * size[2])
			v2 = max(1.0, (hi2[0] - lo2[0]) * (hi2[1] - lo2[1]) * (hi2[2] - lo2[2]))
			r = vol / min(v1, v2)
			thin = min(size) < 2.0 or min(hi2[i] - lo2[i] for i in range(3)) < 2.0  # 판·종이가 받침 위에 붙은 것
			depth = min(ov[0], ov[1])  # 옆으로 파고든 깊이
			small, big = ((lo, hi), (lo2, hi2)) if v1 <= v2 else ((lo2, hi2), (lo, hi))
			contained = all(big[0][i] - 1 <= small[0][i] and small[1][i] <= big[1][i] + 1 for i in range(3))
			resting = contained and small[0][2] > big[0][2] + 15  # 큰 것 안 높은 곳에 얹힘(침대 위 베개·바구니 속 물건)
			# 처음엔 "20~90%만, 90% 넘게 안에 든 건 면제" → 침대 틀 안의 협탁·책상 위 드라이어·찬장에 파고든 바구니를 놓쳤음(사용자 11-30)
			if not thin and not resting and depth > 3.0 and r > 0.05:
				issues.append(f"OVERLAP {k2} ({r * 100:.0f}% · {depth:.0f} cm)")
		if not issues:
			continue
		vx, vy, vz, yaw, pitch = view_of(cx, cy, cz, size)
		res.append({"label": k, "issues": issues, "center": [cx, cy, cz], "size": size, "view": [round(vx), round(vy), round(vz), round(yaw), round(pitch)]})
		log(f"{k}: {' | '.join(issues)}")
	watch = []
	for k in [x for x in os.environ.get("DORM_AUDIT_WATCH", "").split(",") if x]:
		if k in B:
			lo, hi = B[k]
			size = [hi[i] - lo[i] for i in range(3)]
			v = view_of((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2, size)
			watch.append({"label": k, "view": [round(x) for x in v]})
	json.dump({"level": LEVEL, "groups": len(inside), "flagged": res, "watch": watch}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
	log(f"검사 {len(inside)}개 · 걸림 {len(res)}개 → {OUT}")


if __name__ == "__main__":
	# -ExecCmds="py <이 파일>"로 직접: 맵을 열고 4초 기다린 뒤(스캔 모델 충돌이 그때 생김) 검사하고 닫음
	import builtins
	import sys
	_here = os.path.dirname(os.path.abspath(__file__))
	for _p in (_here, os.path.dirname(_here)):  # wall_snap(상위 Scripts)을 찾게 — 처음엔 없어서 오류로 편집기가 멈춤
		if _p not in sys.path:
			sys.path.insert(0, _p)
	les.load_level(LEVEL)
	_st = {"t": 0.0, "done": False}

	def _tick(dt):
		_st["t"] += dt
		if not _st["done"] and _st["t"] > 4.0:
			_st["done"] = True
			try:
				run()
			except Exception as e:  # noqa: BLE001  오류가 나도 편집기를 닫음
				unreal.log_error(f"[DormAudit] 검사 실패: {e}")
			unreal.SystemLibrary.quit_editor()
	builtins._dorm_audit_handle = unreal.register_slate_post_tick_callback(_tick)
