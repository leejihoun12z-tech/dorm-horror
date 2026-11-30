"""벽에 붙는 물건을 실제 벽면에 붙인다(사용자 11-30 "옷걸이랑 보드 등등 허공에 떠 있는 문제 · 책상 같은 건 벽면에 붙어 있어야지").
좌표를 어림으로 잡아 벽 기둥·징두리·창틀 두께만큼 떠 있던 것들을, 짧은 선을 벽 쪽으로 쏴서 맞은 면까지 민다.
build_hq_slice.py가 맵 저장 직전에 부른다(모든 물건을 놓은 뒤). 책상·찬장은 위에 놓인 소품을 같이 옮김.
"""
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DIRS = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}

# (이름, 라벨 앞글자들, 방향 또는 None = 가장 가까운 벽, 위 소품 같이 옮김, 기둥 피하기)
# 기둥 피하기: 벽은 평면이 아님 — 기둥·징두리가 회벽보다 7~16 cm 튀어나옴. 기둥에 걸치면 기둥에만 닿고 회벽에서 뜸(사용자 11-30)
#   → 같은 높이로 벽을 따라 2 cm마다 쏴서 기둥 자리를 찾고, 물건 폭이 들어가는 회벽 칸으로 옆으로 옮긴 뒤 깊이를 맞춤
SPECS = [
	("201 게시판(메모·사진 같이)", ("Wall_Pinboard", "Memo_", "Photo_"), "+x", False, True),
	("201 거울", ("Wall_Mirror",), "-y", False, True),
	("201 벽 선반", ("Wall_Shelf_W", "Wall_Shelf_Basket"), "-x", False, True),
	("201 창 커튼", ("Curtain_",), "+y", False, False),
	("201 티셔츠 고리", ("G_Clothes_Hook",), "-y", False, True),
	("201 동쪽 책상", ("Desk_E",), "+x", True, False),
	("201 창가 책상", ("Desk",), "+y", True, False),
	("201 책장", ("Shelf",), "+x", True, False),
	("201 찬장", ("Cupboard",), "+x", True, False),
	("복도 벽시계", ("C_Clock",), "+y", False, True),
	("복도 공지문", ("C_Notice_",), "+y", False, True),
	("복도 공중전화", ("C_Payphone",), "+y", False, True),
	("복도 옷걸이 막대", ("C_Rack",), "+y", False, True),
	("세면실 드라이어", ("Wash_Dryer",), "+x", False, False),
	("세면실 비누", ("Wash_Soap",), "+x", False, False),
	("현관 벽시계", ("Entry_Clock",), "-x", False, False),
	("복도 분전함(모델)", ("C_ElecPanel",), "+y", False, True),  # 몸통+닫은 문(C_ElecPanel_Door) 같이
	("현관 신발장 1", ("Entry_ShoeLocker_0",), "-y", False, False),
	("현관 신발장 2", ("Entry_ShoeLocker_1",), "-y", False, False),
	# 발밑 야간등 — 하나씩(한 묶음으로 넣으면 복도·현관에 걸친 큰 덩어리로 보고 자리를 못 찾았음). 밤 빛(Night_FootLight_*)은 hq_lighting.follow_footlamps가 따라 옮김
	("복도 발밑등 1", ("FootLamp_0",), "+y", False, True),
	("복도 발밑등 2", ("FootLamp_1",), "+y", False, True),
	("현관 발밑등", ("FootLamp_2",), "+y", False, True),
]
# 벽 면(스캔할 때 맞아도 되는 것)
WALL_SURF = ("R_", "W_", "End_", "Wash_Tile", "Wash_Paint", "Wash_EastOut", "Wash_BackOut", "Entry_Wall", "Entry_Wain", "Entry_WestWall", "Entry_Corner")
# 벽에 거는 물건(서로 겹치지 않게 자리 계산에 넣음)
WALL_ITEMS = ("Wall_", "Memo_", "Photo_", "G_Clothes_Hook", "Decor_", "C_Clock", "C_Notice", "C_Payphone", "C_Rack", "C_ElecPanel", "Entry_ShoeLocker", "Wash_Dryer", "Wash_Mirror", "Entry_Clock", "FootLamp_")
# 벽·바닥·구조물(옆 물건 자리 계산에서 뺌)
STRUCT_LIKE = ("R_", "W_", "End_", "Ceil", "Floor", "Ground", "Roof", "Wash_Tile", "Wash_Paint", "Wash_Floor", "Wash_Ceil", "Entry_", "Door_", "C_Transom", "Sign_", "Card_", "Decor_Door", "Fluo", "Lamp_")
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


def _scan(world, d, front, a0, a1, z, ignore, step=2.0):
	"""벽 방향 d로, 벽을 따라 a0..a1을 step마다 쏴서 (a, 벽 좌표) 목록. front = 쏘기 시작하는 방 쪽 좌표"""
	dx, dy = d
	out = []
	a = a0
	while a <= a1:
		s = unreal.Vector(front, a, z) if dx else unreal.Vector(a, front, z)
		e = unreal.Vector(front + dx * 150, a, z) if dx else unreal.Vector(a, front + dy * 150, z)
		h = unreal.SystemLibrary.line_trace_single(world, s, e, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore, unreal.DrawDebugTrace.NONE, True)
		if h is not None and not h.to_tuple()[1]:
			p = h.to_tuple()[4]
			out.append((a, p.x if dx else p.y))
		a += step
	return out


def plaster_spans(world, d, front, a0, a1, zs, ignore, tol=1.5, near=None):
	"""회벽 칸들 [(시작, 끝)]과 회벽 좌표. 모든 높이 zs에서 회벽이어야 칸으로 봄.
	회벽 = near(물건 둘레, 없으면 전체) 안에서 가장 흔한 깊이. 처음엔 "가장 깊은 면"으로 잡았더니 문짝(회벽보다 24 cm 뒤)이
	회벽으로 잡혀 옷 고리가 문 구멍으로 185 cm 옮겨졌음 · 기둥(앞으로 튀어나옴)도 문 구멍(뒤로 빠짐)도 회벽이 아님"""
	dx, dy = d
	sgn = dx or dy
	free = None
	deeps = []
	for z in zs:
		sm = _scan(world, d, front, a0, a1, z, ignore)
		if not sm:
			return [], None
		loc = [w * sgn for a, w in sm if near is None or near[0] <= a <= near[1]] or [w * sgn for _, w in sm]
		hist = {}
		for v in loc:
			hist[round(v)] = hist.get(round(v), 0) + 1
		mode = max(hist.items(), key=lambda kv: (kv[1] + hist.get(kv[0] - 1, 0) + hist.get(kv[0] + 1, 0), kv[0]))[0]
		deeps.append(mode)
		ok = {round(a, 1) for a, w in sm if abs(w * sgn - mode) <= tol}
		free = ok if free is None else free & ok
	pts = sorted(free or [])
	spans = []
	for a in pts:
		if spans and a - spans[-1][1] <= 2.5:
			spans[-1][1] = a
		else:
			spans.append([a, a])
	return [tuple(sp) for sp in spans], sorted(deeps)[len(deeps) // 2] * sgn


def _scan_ignore():
	"""벽 스캔은 벽·구조물만 맞게(앞에 놓인 가구·소품에 막히지 않게)"""
	return [a for a in eas.get_all_level_actors() if not a.get_actor_label().startswith(WALL_SURF)]


def _avoid_posts(world, grp, d, ignore, margin=2.0, ignore_occ=()):
	"""grp를 벽을 따라 옮겨 기둥에 안 걸치게. 옮긴 거리(cm) 또는 None(맞는 칸 없음)"""
	lo, hi = _bounds(grp)
	dx, dy = d
	k = 1 if dx else 0  # 벽을 따라가는 축
	front = (lo[0] - 40 if dx > 0 else hi[0] + 40) if dx else (lo[1] - 40 if dy > 0 else hi[1] + 40)  # 기둥보다 앞에서(처음 5 cm는 기둥 안에서 쏴 기둥을 못 봄)
	ignore = _scan_ignore()
	c = (lo[k] + hi[k]) / 2
	w = hi[k] - lo[k]
	zs = [lo[2] + 2, (lo[2] + hi[2]) / 2, hi[2] - 2]
	# 찾는 범위 = 같은 공간 안(옆 벽까지) — 처음엔 ±220 cm를 그대로 봐서 거울이 옆 방 쪽(방 밖)으로 115 cm 옮겨졌음
	zc = (lo[2] + hi[2]) / 2
	lim = []
	for sgn2 in (-1, 1):
		s0 = unreal.Vector(front, c, zc) if dx else unreal.Vector(c, front, zc)
		e0 = unreal.Vector(front, c + sgn2 * 300, zc) if dx else unreal.Vector(c + sgn2 * 300, front, zc)
		h = unreal.SystemLibrary.line_trace_single(world, s0, e0, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore, unreal.DrawDebugTrace.NONE, True)
		if h is not None and not h.to_tuple()[1]:
			p = h.to_tuple()[4]
			lim.append(p.y if dx else p.x)
		else:
			lim.append(c + sgn2 * 220)
	spans, _ = plaster_spans(world, d, front, max(c - 220, lim[0] + 1), min(c + 220, lim[1] - 1), zs, ignore, near=(c - w / 2 - 40, c + w / 2 + 40))
	# 같은 벽에 이미 있는 다른 물건 자리도 뺌 — 기둥만 피하면 옆 물건과 겹침(옷걸이 막대가 공중전화와 22% 겹쳤음, audit)
	occ = []
	for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
		if a in grp or a in ignore_occ or not isinstance(a, unreal.StaticMeshActor) or not a.get_actor_label().startswith(WALL_ITEMS):
			continue  # 벽에 거는 물건끼리만 — 책상·스탠드 같은 바닥·책상 위 물건까지 넣으면 들어갈 칸이 없어져 엉뚱하게 옮겨졌음
		o, e = a.get_actor_bounds(False)
		lo2 = [o.x - e.x, o.y - e.y, o.z - e.z]
		hi2 = [o.x + e.x, o.y + e.y, o.z + e.z]
		kd = 0 if dx else 1
		near_wall = (hi2[kd] >= (hi[kd] if (dx or dy) > 0 else lo[kd]) - 40) if (dx or dy) > 0 else (lo2[kd] <= lo[kd] + 40)
		if near_wall and min(hi2[2], hi[2]) - max(lo2[2], lo[2]) > 4.0 and (hi2[k] - lo2[k]) < 150:  # 높이로 4 cm 넘게 겹칠 때만(위아래로 붙은 시간표·게시판은 괜찮음)
			occ.append((lo2[k], hi2[k]))
	cut = []
	for s0, s1 in spans:
		segs = [(s0, s1)]
		for o0, o1 in occ:
			nxt = []
			for a0, a1 in segs:
				if o1 <= a0 or o0 >= a1:
					nxt.append((a0, a1))
				else:
					if o0 > a0:
						nxt.append((a0, o0))
					if o1 < a1:
						nxt.append((o1, a1))
			segs = nxt
		cut += segs
	spans = cut
	best = None
	for s0, s1 in spans:
		if s1 - s0 < w + 2 * margin:
			continue
		lo_c, hi_c = s0 + margin + w / 2, s1 - margin - w / 2
		nc = min(max(c, lo_c), hi_c)
		if best is None or abs(nc - c) < abs(best):
			best = nc - c
	if best is not None and abs(best) > 60:  # 너무 멀리 가면 다른 자리(문 등)로 넘어감 — 그대로 두고 로그로 알림(공지문이 126 cm 옮겨질 뻔함)
		log(f"  옆으로 {best:.0f} cm는 너무 멀어 그대로 둠")
		return None
	return best


def _avoid_rails(world, grp, d, ignore, tol=1.5):
	"""물건 아랫부분이 징두리 턱(회벽보다 튀어나온 가로 띠)에 걸리면 턱 위로 올림. 올린 거리 또는 0"""
	lo, hi = _bounds(grp)
	dx, dy = d
	sgn = dx or dy
	k = 1 if dx else 0
	front = (lo[0] - 40 if dx > 0 else hi[0] + 40) if dx else (lo[1] - 40 if dy > 0 else hi[1] + 40)  # 기둥보다 앞에서(처음 5 cm는 기둥 안에서 쏴 기둥을 못 봄)
	ignore = _scan_ignore()
	worst = None
	for fl in (0.25, 0.5, 0.75):
		a = lo[k] + (hi[k] - lo[k]) * fl
		col = []
		z = lo[2] - 2
		while z <= hi[2] + 2:
			s0 = unreal.Vector(front, a, z) if dx else unreal.Vector(a, front, z)
			e0 = unreal.Vector(front + dx * 150, a, z) if dx else unreal.Vector(a, front + dy * 150, z)
			h = unreal.SystemLibrary.line_trace_single(world, s0, e0, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore, unreal.DrawDebugTrace.NONE, True)
			if h is not None and not h.to_tuple()[1]:
				p = h.to_tuple()[4]
				col.append((z, (p.x if dx else p.y) * sgn))
			z += 2.0
		if len(col) < 4:
			continue
		hist = {}
		for _, v in col:
			hist[round(v)] = hist.get(round(v), 0) + 1
		mode = max(hist.items(), key=lambda kv: (kv[1], kv[0]))[0]
		mid = (lo[2] + hi[2]) / 2
		bad = [z for z, v in col if v < mode - tol and z < mid]  # 아래 반쪽에서 회벽보다 튀어나온 것 = 턱
		if bad:
			worst = max(worst or -1e9, max(bad))
	if worst is None:
		return 0.0
	return max(0.0, worst + 2.0 - lo[2])


def snap_all():
	world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
	acts = eas.get_all_level_actors()
	movers = [a for a in acts if any(_match(a, sp[1]) for sp in SPECS)]
	for name, prefixes, dname, carry, posts in SPECS:
		grp = [a for a in acts if _match(a, prefixes)]
		if not grp:
			continue
		if carry:
			grp = grp + _on_top(grp, acts)
		ignore = list(set(grp) | set(movers)) + [a for a in acts if not isinstance(a, unreal.StaticMeshActor)]
		dirs = [DIRS[dname]] if dname else list(DIRS.values())
		if posts and dname:
			sh = _avoid_posts(world, grp, DIRS[dname], ignore, ignore_occ=[a for a in acts if a.get_actor_label().startswith(STRUCT_LIKE)])
			if sh is None:
				log(f"{name}: 기둥 사이에 들어갈 칸 없음")
			elif abs(sh) >= 0.5:
				dx, dy = DIRS[dname]
				v = unreal.Vector(0, sh, 0) if dx else unreal.Vector(sh, 0, 0)
				for a in grp:
					a.set_actor_location(a.get_actor_location() + v, False, False)
				log(f"{name}: 기둥 피해 옆으로 {sh:.0f} cm")
			up = _avoid_rails(world, grp, DIRS[dname], ignore)
			if 0.5 <= up <= 40:
				for a in grp:
					a.set_actor_location(a.get_actor_location() + unreal.Vector(0, 0, up), False, False)
				log(f"{name}: 징두리 턱 피해 위로 {up:.0f} cm")
		cand = [(dd, _wall_dist(world, grp, ignore, dd)) for dd in dirs]
		cand = [(dd, dist) for dd, dist in cand if dist is not None and dist <= 60]
		if not cand:
			log(f"{name}: 벽 못 찾음")
			continue
		(dx, dy), dist = min(cand, key=lambda c: c[1])
		lo_g, hi_g = _bounds(grp)
		thin = min(hi_g[i] - lo_g[i] for i in range(3)) < 2.0
		mv = dist - (1.0 if thin else 0.3)  # 얇은 판(공지문 등)은 1 cm 띄움(스캔 벽 요철)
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
		if (lb.startswith("Decor_") and not lb.startswith(("Decor_Door_", "Decor_Suitcase", "Decor_Basket", "Decor_UnderBed", "Decor_FloorBasket"))):
			key = lb.split("_Tape")[0].replace("_img", "")
			papers.setdefault(key, []).append(a)
	allpapers = [a for g in papers.values() for a in g]
	n = 0
	walls = ("R_", "W_", "End_", "Wash_Tile", "Wash_Paint", "Entry_Wall", "Entry_Wain", "Entry_WestWall")
	for key, grp in papers.items():
		ignore = [a for a in acts if not a.get_actor_label().startswith(walls)]
		cand = [(dd, _wall_dist(world, grp, ignore, dd)) for dd in DIRS.values()]
		cand = [(dd, dist) for dd, dist in cand if dist is not None and dist <= 25]
		if not cand:
			continue
		(dx, dy), dist = min(cand, key=lambda c: c[1])
		sh = _avoid_posts(world, grp, (dx, dy), ignore, ignore_occ=[a for a in acts if a.get_actor_label().startswith(STRUCT_LIKE)])
		if sh is not None and abs(sh) >= 0.5:
			v = unreal.Vector(0, sh, 0) if dx else unreal.Vector(sh, 0, 0)
			for a in grp:
				a.set_actor_location(a.get_actor_location() + v, False, False)
			log(f"종이 {key}: 기둥 피해 옆으로 {sh:.0f} cm")
		dist = _wall_dist(world, grp, ignore, (dx, dy))
		if dist is None:
			continue
		mv = dist - 1.0  # 스캔 회벽 요철 ±1 cm(0.25 cm면 종이가 군데군데 벽 속으로 잘려 들어감)
		if abs(mv) >= 0.3:
			for a in grp:
				a.set_actor_location(a.get_actor_location() + unreal.Vector(dx * mv, dy * mv, 0), False, False)
			n += 1
	log(f"종이·메모 {n}/{len(papers)}장 면에 붙임")



def snap_up(prefixes=("Lamp_0",)):
	"""천장 등(펜던트)이 천장에서 떨어져 떠 있지 않게 위로 붙임(audit: 31 cm 뜸)"""
	world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
	acts = eas.get_all_level_actors()
	for p in prefixes:
		grp = [a for a in acts if a.get_actor_label().startswith(p) and isinstance(a, unreal.StaticMeshActor)]
		if not grp:
			continue
		lo, hi = _bounds(grp)
		cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
		ign = grp + [a for a in acts if not isinstance(a, unreal.StaticMeshActor)]
		h = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(cx, cy, hi[2] - 1), unreal.Vector(cx, cy, hi[2] + 200), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ign, unreal.DrawDebugTrace.NONE, True)
		if h is None or h.to_tuple()[1]:
			continue
		mv = h.to_tuple()[4].z - hi[2] - 0.2
		if mv > 0.5:
			for a in grp:
				a.set_actor_location(a.get_actor_location() + unreal.Vector(0, 0, mv), False, False)
			log(f"{p}: 천장으로 {mv:.0f} cm")
