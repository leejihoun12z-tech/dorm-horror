"""벽에 붙는 물건을 실제 벽면에 붙인다(사용자 11-30 "옷걸이랑 보드 등등 허공에 떠 있는 문제 · 책상 같은 건 벽면에 붙어 있어야지").
좌표를 어림으로 잡아 벽 기둥·징두리·창틀 두께만큼 떠 있던 것들을, 짧은 선을 벽 쪽으로 쏴서 맞은 면까지 민다.
build_hq_slice.py가 맵 저장 직전에 부른다(모든 물건을 놓은 뒤). 책상·찬장은 위에 놓인 소품을 같이 옮김.
"""
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DIRS = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}

# (이름, 라벨 앞글자들, 방향 또는 None = 가장 가까운 벽, 위 소품 같이 옮김, 받침으로 맞아도 되는 라벨 앞글자)
SPECS = [
	("201 게시판", ("Wall_Pinboard",), "+x", False, ()),
	("201 거울", ("Wall_Mirror",), "-y", False, ()),
	("201 벽 선반", ("Wall_Shelf_W", "Wall_Shelf_Basket"), "-x", False, ()),
	("201 침대 위 전구·사진 줄", ("Bulb_", "Wire_", "BedPhoto_"), "-x", False, ()),
	("201 창 커튼", ("Curtain_",), "+y", False, ()),
	("201 티셔츠 고리", ("G_Clothes_Hook",), "-y", False, ()),
	("201 동쪽 책상", ("Desk_E",), "+x", True, ()),
	("201 창가 책상", ("Desk",), "+y", True, ()),
	("201 책장", ("Shelf",), "+x", True, ()),
	("201 찬장", ("Cupboard",), "+x", True, ()),
	("복도 벽시계", ("C_Clock",), "+y", False, ()),
	("복도 공중전화", ("C_Payphone",), "+y", False, ()),
	("복도 옷걸이 막대", ("C_Rack",), "+y", False, ()),
	("복도 비상구 표시", ("C_ExitSign",), "+x", False, ()),
	("세면실 드라이어", ("Wash_Dryer",), "+x", False, ()),
	("세면실 비누", ("Wash_Soap",), "+x", False, ()),
	("현관 벽시계", ("Entry_Clock",), "-x", False, ()),
]
EXACT = {"Desk", "Desk_E", "Shelf", "Cupboard"}  # 이름이 꼭 같아야 하는 받침 — 앞글자로 찾으면 Desk_E_Lamp까지 받침으로 잡혀 높이가 틀려 위 소품을 못 옮겼음


def log(msg):
	unreal.log(f"[DormSnap] {msg}")


def _bounds(acts):
	lo = [1e9, 1e9, 1e9]
	hi = [-1e9, -1e9, -1e9]
	for a in acts:
		o, e = a.get_actor_bounds(False)
		for k, (c, h) in enumerate(((o.x, e.x), (o.y, e.y), (o.z, e.z))):
			lo[k] = min(lo[k], c - h)
			hi[k] = max(hi[k], c + h)
	return lo, hi


def _match(a, prefixes):
	lb = a.get_actor_label()
	return any((lb == p) if p in EXACT else lb.startswith(p) for p in prefixes)


def _on_top(base, acts):
	"""받침(책상·찬장) 윗면 위에 놓인 물건들"""
	lo, hi = _bounds(base)
	out = []
	for a in acts:
		if a in base or not isinstance(a, unreal.StaticMeshActor):
			continue
		o, e = a.get_actor_bounds(False)
		if lo[0] - 2 <= o.x <= hi[0] + 2 and lo[1] - 2 <= o.y <= hi[1] + 2 and hi[2] - 4 <= o.z - e.z <= hi[2] + 40:
			out.append(a)
	return out


def _wall_dist(world, grp, ignore, d):
	"""grp 뒷면에서 d 방향 벽면까지 거리(여러 높이로 쏴서 가장 가까운 것). 없으면 None"""
	lo, hi = _bounds(grp)
	dx, dy = d
	k = 0 if dx else 1
	s = dx or dy
	back = hi[k] if s > 0 else lo[k]
	cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
	best = None
	for fz in (0.25, 0.5, 0.75):
		z = lo[2] + (hi[2] - lo[2]) * fz
		for fl in (0.3, 0.5, 0.7):  # 가로로도 세 군데(기둥 하나에만 맞지 않게 — 가장 가까운 면 = 실제로 닿는 면)
			px = cx if dx else lo[0] + (hi[0] - lo[0]) * fl
			py = cy if dy else lo[1] + (hi[1] - lo[1]) * fl
			start = unreal.Vector(px, py, z)
			end = unreal.Vector(px + dx * 120, py + dy * 120, z)
			h = unreal.SystemLibrary.line_trace_single(world, start, end, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore, unreal.DrawDebugTrace.NONE, True)
			if h is None:
				continue
			t = h.to_tuple()
			if t[1]:  # 시작점이 이미 다른 물체 안
				continue
			w = t[4].x if dx else t[4].y
			dist = (w - back) * s
			if dist > -5 and (best is None or dist < best):
				best = dist
	return best


def snap_all():
	world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
	acts = eas.get_all_level_actors()
	movers = [a for a in acts if any(_match(a, sp[1]) for sp in SPECS)]
	for name, prefixes, dname, carry, _ in SPECS:
		grp = [a for a in acts if _match(a, prefixes)]
		if not grp:
			continue
		if carry:
			grp = grp + _on_top(grp, acts)
		ignore = list(set(grp) | set(movers)) + [a for a in acts if not isinstance(a, unreal.StaticMeshActor)]
		dirs = [DIRS[dname]] if dname else list(DIRS.values())
		cand = [(dd, _wall_dist(world, grp, ignore, dd)) for dd in dirs]
		cand = [(dd, dist) for dd, dist in cand if dist is not None and dist <= 60]
		if not cand:
			log(f"{name}: 벽 못 찾음")
			continue
		(dx, dy), dist = min(cand, key=lambda c: c[1])
		mv = dist - 0.3
		if abs(mv) < 0.3:
			continue
		for a in grp:
			a.set_actor_location(a.get_actor_location() + unreal.Vector(dx * mv, dy * mv, 0), False, False)
		log(f"{name}: {mv:.1f} cm 벽 쪽으로 ({len(grp)}개)")
	# 메모·사진(게시판 위)·벽 종이(Decor_) — 각각 가장 가까운 면(게시판 또는 벽)에
	acts = eas.get_all_level_actors()
	papers = {}
	for a in acts:
		lb = a.get_actor_label()
		if lb.startswith(("Memo_", "Photo_")) or (lb.startswith("Decor_") and not lb.startswith(("Decor_Door_", "Decor_Suitcase", "Decor_Basket", "Decor_UnderBed", "Decor_FloorBasket"))):
			key = lb.split("_Tape")[0].replace("_img", "")
			papers.setdefault(key, []).append(a)
	allpapers = [a for g in papers.values() for a in g]
	n = 0
	for key, grp in papers.items():
		ignore = list(set(allpapers)) + [a for a in acts if not isinstance(a, unreal.StaticMeshActor)]
		cand = [(dd, _wall_dist(world, grp, ignore, dd)) for dd in DIRS.values()]
		cand = [(dd, dist) for dd, dist in cand if dist is not None and dist <= 25]
		if not cand:
			continue
		(dx, dy), dist = min(cand, key=lambda c: c[1])
		mv = dist - 0.25
		if abs(mv) >= 0.3:
			for a in grp:
				a.set_actor_location(a.get_actor_location() + unreal.Vector(dx * mv, dy * mv, 0), False, False)
			n += 1
	log(f"종이·메모 {n}/{len(papers)}장 면에 붙임")
