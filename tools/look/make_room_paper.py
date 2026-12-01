"""201호 벽에 붙일 종이류 그림을 직접 그린다(다른 사람 그림·상표 없음). 방 꾸미기 밀도(look §15-15).
python -I tools/look/make_room_paper.py <출력 폴더>   (기본 assets/textures/room_paper)
만드는 것: 포스터 3(봄 축제·사진 동아리 전시·식물) · 생활관 생활 수칙(평범한 기숙사 규칙 — 공포 수칙 아님) · 주간 시간표 ·
          문 이름표 2(이름 없이 그림만 — 기숙생 이름은 아직 안 정함) · 폴라로이드 3(색 풍경 낙서)
          + 복도 공지문 3(세탁실·소등·택배 — 평범한 생활 공지, 사용자 12-01 "내용 없는 색종이") · 현관 신발장 이름표(201~216호)
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

F = "C:/Windows/Fonts/malgun.ttf"
FB = "C:/Windows/Fonts/malgunbd.ttf"
random.seed(201)


def font(size, bold=False):
	return ImageFont.truetype(FB if bold else F, size)


def paper(w, h, col=(250, 247, 240)):
	im = Image.new("RGB", (w, h), col)
	px = im.load()
	for _ in range(w * h // 40):  # 종이 결(아주 옅은 점)
		x, y = random.randrange(w), random.randrange(h)
		c = px[x, y]
		d = random.randint(-6, 3)
		px[x, y] = (c[0] + d, c[1] + d, c[2] + d)
	return im


def poster_fest(path):
	w, h = 600, 850
	im = Image.new("RGB", (w, h))
	d = ImageDraw.Draw(im)
	for y in range(h):  # 복숭아 → 라벤더
		t = y / h
		d.line([(0, y), (w, y)], fill=(int(250 - 40 * t), int(205 - 20 * t), int(190 + 40 * t)))
	for _ in range(14):  # 꽃잎 원
		r = random.randint(30, 110)
		x, y = random.randint(-40, w + 40), random.randint(80, h - 200)
		d.ellipse([x - r, y - r, x + r, y + r], fill=(255, random.randint(215, 240), random.randint(220, 240)))
	d.text((48, 520), "봄 축제", font=font(120, True), fill=(120, 70, 110))
	d.text((52, 670), "5.21 — 5.23 · 대운동장", font=font(38), fill=(110, 80, 120))
	d.text((52, 725), "공연 · 먹거리 장터 · 플리마켓", font=font(30), fill=(130, 100, 135))
	d.rectangle([0, h - 40, w, h], fill=(120, 70, 110))
	im.save(path)


def poster_photo(path):
	w, h = 600, 850
	im = paper(w, h, (238, 236, 230))
	d = ImageDraw.Draw(im)
	d.text((44, 40), "사진 동아리", font=font(44), fill=(60, 60, 64))
	d.text((40, 95), "정기 전시", font=font(110, True), fill=(30, 30, 34))
	cols = [(176, 196, 214), (214, 190, 170), (180, 204, 180), (220, 200, 210)]
	for i in range(4):
		x0, y0 = 44 + (i % 2) * 262, 270 + (i // 2) * 250
		d.rectangle([x0, y0, x0 + 246, y0 + 226], fill=(250, 250, 248))
		d.rectangle([x0 + 10, y0 + 10, x0 + 236, y0 + 186], fill=cols[i])
		d.ellipse([x0 + 150, y0 + 30, x0 + 200, y0 + 80], fill=(250, 240, 220))  # 해
		d.polygon([(x0 + 10, y0 + 186), (x0 + 90, y0 + 110), (x0 + 160, y0 + 186)], fill=tuple(int(c * 0.75) for c in cols[i]))
	d.text((44, 780), "학생회관 2층 갤러리 · 입장 무료", font=font(30), fill=(70, 70, 74))
	im.save(path)


def poster_plant(path):
	w, h = 600, 850
	im = paper(w, h, (232, 238, 226))
	d = ImageDraw.Draw(im)
	cx = w // 2
	d.line([(cx, 760), (cx, 220)], fill=(70, 110, 80), width=8)
	for i in range(9):
		y = 700 - i * 55
		s = 1 if i % 2 else -1
		ln = 150 - i * 9
		for k in range(14):  # 잎 = 각도 바꾼 타원 여러 겹
			a = math.radians(-35 * s + k * 0.2)
			ex, ey = cx + s * ln * 0.55, y - 20
			d.ellipse([ex - ln * 0.5, ey - 22, ex + ln * 0.5, ey + 22], fill=(90 + i * 6, 140 + i * 4, 100))
		d.line([(cx, y), (cx + s * ln, y - 40)], fill=(60, 95, 70), width=4)
	d.text((40, 40), "Botanical", font=font(84, True), fill=(50, 80, 60))
	d.text((44, 140), "식물 일러스트 엽서 — No.07", font=font(30), fill=(70, 100, 80))
	im.save(path)


def rules(path):
	w, h = 600, 850
	im = paper(w, h)
	d = ImageDraw.Draw(im)
	d.text((60, 50), "생활관 생활 수칙", font=font(56, True), fill=(30, 30, 30))
	d.line([(60, 130), (540, 130)], fill=(40, 40, 40), width=3)
	lines = [
		"1. 외출·외박은 사감실 서명부에 적습니다.",
		"2. 소등(24시) 뒤 복도에서는 조용히 합니다.",
		"3. 다른 방 출입은 서로 허락을 받습니다.",
		"4. 방 안 취사 금지 (전기 주전자 제외).",
		"5. 공용 샤워실은 23시까지 씁니다.",
		"6. 쓰레기는 분리해서 1층에 버립니다.",
		"7. 고장·수리는 사감실 창구에 말합니다.",
	]
	for i, t in enumerate(lines):
		d.text((50, 165 + i * 72), t, font=font(25), fill=(40, 40, 40))  # 30이면 오른쪽이 잘림
	d.ellipse([400, 690, 530, 820], outline=(200, 50, 50), width=6)  # 도장
	d.text((424, 728), "사감실", font=font(32, True), fill=(200, 50, 50))
	im.save(path)


def timetable(path):
	w, h = 800, 560
	im = paper(w, h)
	d = ImageDraw.Draw(im)
	days = "월화수목금"
	d.text((24, 14), "2학기 시간표 ♡", font=font(40, True), fill=(90, 60, 90))
	x0, y0, cw, rh = 90, 80, 140, 75
	for i, dd in enumerate(days):
		d.text((x0 + i * cw + 55, y0 - 2), dd, font=font(30, True), fill=(60, 60, 60))
	for r in range(6):
		d.text((30, y0 + 40 + r * rh + 18), str(r + 1), font=font(26), fill=(90, 90, 90))
		d.line([(x0, y0 + 40 + r * rh), (x0 + 5 * cw, y0 + 40 + r * rh)], fill=(190, 190, 190), width=2)
	cols = [(244, 196, 200), (196, 222, 240), (206, 236, 210), (250, 230, 170), (226, 206, 244)]
	names = ["교양영어", "생물학", "미술사", "통계", "글쓰기", "체육", "심리학"]
	used = set()
	for _ in range(16):
		c, r = random.randrange(5), random.randrange(5)
		ln = random.choice((1, 1, 2)) if r < 4 else 1
		if (c, r) in used or (ln == 2 and (c, r + 1) in used):  # 칸 겹침 막기
			continue
		used |= {(c, r + k) for k in range(ln)}
		x, y = x0 + c * cw + 6, y0 + 44 + r * rh
		d.rounded_rectangle([x, y, x + cw - 12, y + rh * ln - 8], radius=10, fill=random.choice(cols))
		d.text((x + 10, y + 16), random.choice(names), font=font(24), fill=(60, 60, 70))
	im.save(path)


def name_tag(path, col, doodle, room=201):
	w, h = 400, 180
	im = Image.new("RGB", (w, h), col)
	d = ImageDraw.Draw(im)
	d.rounded_rectangle([8, 8, w - 8, h - 8], radius=24, outline=(255, 255, 255), width=6)
	d.text((30, 40), str(room), font=font(80, True), fill=(255, 255, 255))
	if doodle == "flower":
		for k in range(5):
			a = math.radians(k * 72 - 90)
			cx, cy = 300 + 26 * math.cos(a), 92 + 26 * math.sin(a)
			d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(255, 220, 235))
		d.ellipse([285, 77, 315, 107], fill=(255, 210, 120))
	elif doodle == "moon":
		d.ellipse([255, 45, 345, 135], fill=(255, 236, 160))
		d.ellipse([280, 35, 360, 115], fill=col)
	elif doodle == "star":
		pts = [(300 + 50 * math.cos(math.radians(a)) * (1 if k % 2 == 0 else 0.45), 90 + 50 * math.sin(math.radians(a)) * (1 if k % 2 == 0 else 0.45)) for k, a in enumerate(range(-90, 270, 36))]
		d.polygon(pts, fill=(255, 236, 150))
	else:
		d.ellipse([255, 55, 305, 105], fill=(255, 150, 170))
		d.ellipse([295, 55, 345, 105], fill=(255, 150, 170))
		d.polygon([(258, 92), (342, 92), (300, 140)], fill=(255, 150, 170))
	im.save(path)


def plate(path, text, sub):
	"""문 위 표찰(옛 일본 학교 "一年" 명패 대신)"""
	w, h = 480, 200
	im = Image.new("RGB", (w, h), (238, 234, 224))
	d = ImageDraw.Draw(im)
	d.rectangle([6, 6, w - 7, h - 7], outline=(120, 96, 70), width=8)
	d.text((40, 24 if len(text) <= 3 else 34), text, font=font(110 if len(text) <= 3 else 92, True), fill=(60, 52, 46))  # 네 글자(비상계단)는 테두리에 닿아 줄임
	d.text((44, 148), sub, font=font(28), fill=(110, 100, 90))
	im.save(path)


def poster_concert(path):
	"""밴드 동아리 공연(밤색 바탕·노란 글씨)"""
	w, h = 600, 850
	im = Image.new("RGB", (w, h), (52, 40, 70))
	d = ImageDraw.Draw(im)
	for k in range(9):  # 무대 조명 빛줄기
		x = 60 + k * 62
		d.polygon([(x, 0), (x + 30, 0), (300 + (x - 300) * 0.2, 520), (300 + (x - 300) * 0.2 - 8, 520)], fill=(90 + k * 8, 70, 120))
	d.ellipse([200, 330, 400, 530], fill=(250, 210, 90))
	d.text((48, 560), "밴드 동아리", font=font(46), fill=(250, 230, 160))
	d.text((44, 615), "가을 정기 공연", font=font(78, True), fill=(255, 214, 90))
	d.text((50, 740), "10.14 (금) 19:00 · 학생회관 소강당", font=font(30), fill=(230, 220, 240))
	im.save(path)


def poster_movie(path):
	"""생활관 영화의 밤(남색·필름 띠)"""
	w, h = 600, 850
	im = Image.new("RGB", (w, h), (34, 52, 88))
	d = ImageDraw.Draw(im)
	for y in (60, 700):
		d.rectangle([0, y, w, y + 70], fill=(20, 22, 30))
		for x in range(14, w, 52):
			d.rectangle([x, y + 14, x + 30, y + 56], fill=(230, 230, 220))
	d.text((48, 190), "생활관", font=font(54), fill=(230, 236, 250))
	d.text((44, 255), "영화의 밤", font=font(120, True), fill=(255, 245, 210))
	d.text((52, 430), "매달 마지막 금요일 21:00", font=font(36), fill=(210, 220, 240))
	d.text((52, 485), "1층 휴게실 · 간식 있음", font=font(36), fill=(210, 220, 240))
	d.ellipse([400, 540, 540, 680], outline=(255, 220, 120), width=8)
	im.save(path)


def poster_study(path):
	"""스터디 모집(손글씨 느낌 메모지)"""
	w, h = 600, 850
	im = paper(w, h, (246, 242, 210))
	d = ImageDraw.Draw(im)
	for y in range(160, h - 40, 56):
		d.line([(40, y), (w - 40, y)], fill=(200, 210, 230), width=2)
	d.text((44, 40), "토익 스터디", font=font(80, True), fill=(40, 60, 120))
	d.text((48, 180), "같이 할 사람 2명 구해요!", font=font(38), fill=(50, 50, 60))
	d.text((48, 292), "· 화·목 저녁 8시", font=font(34), fill=(50, 50, 60))
	d.text((48, 348), "· 2층 휴게실", font=font(34), fill=(50, 50, 60))
	d.text((48, 404), "· 연락: 방 앞 쪽지함", font=font(34), fill=(50, 50, 60))
	for k in range(6):  # 떼어 가는 연락 띠
		x = 40 + k * 88
		d.rectangle([x, h - 150, x + 80, h - 30], outline=(120, 120, 130), width=2)
		d.text((x + 14, h - 120), "쪽지함", font=font(18), fill=(70, 70, 80))
	im.save(path)


def polaroid(path, sky, ground):
	w, h = 300, 360
	im = Image.new("RGB", (w, h), (250, 250, 246))
	d = ImageDraw.Draw(im)
	d.rectangle([18, 18, w - 18, 282], fill=sky)
	d.ellipse([190, 40, 240, 90], fill=(255, 240, 200))
	d.polygon([(18, 282), (18, 200), (120, 150), (220, 210), (w - 18, 180), (w - 18, 282)], fill=ground)
	im = im.filter(ImageFilter.GaussianBlur(0.6))
	ImageDraw.Draw(im).text((30, 300), random.choice(("우리 ♡", "MT!", "바다 ~")), font=font(30), fill=(80, 80, 90))
	im.save(path)


def notice(path, col, title, lines, foot):
	"""복도 공지문(A4) — 색 종이 + 제목 + 줄글 + 사감실 도장. 평범한 생활 공지(공포 수칙 아님)"""
	w, h = 600, 850
	im = paper(w, h, col)
	d = ImageDraw.Draw(im)
	d.rectangle([30, 30, w - 30, 150], outline=(60, 60, 60), width=3)
	d.text((60, 55), title, font=font(50, True), fill=(30, 30, 30))
	for i, t in enumerate(lines):
		d.text((55, 200 + i * 66), t, font=font(27), fill=(45, 45, 45))
	d.text((55, h - 120), foot, font=font(24), fill=(70, 70, 70))
	d.ellipse([430, h - 170, 550, h - 50], outline=(200, 50, 50), width=6)
	d.text((452, h - 128), "사감실", font=font(28, True), fill=(200, 50, 50))
	im.save(path)


def shoe_tag(path, room):
	"""현관 신발장 칸 이름표(14 × 5 cm) — 방 번호 손글씨 느낌"""
	w, h = 280, 100
	im = paper(w, h, (252, 250, 244))
	d = ImageDraw.Draw(im)
	d.rectangle([4, 4, w - 5, h - 5], outline=(120, 120, 120), width=3)
	d.text((70, 14), f"{room}호", font=font(56, True), fill=(40, 40, 60))
	im.save(path)


def main():
	out = sys.argv[1] if len(sys.argv) > 1 else "assets/textures/room_paper"
	os.makedirs(out, exist_ok=True)
	poster_fest(os.path.join(out, "poster_fest.png"))
	poster_photo(os.path.join(out, "poster_photo.png"))
	poster_plant(os.path.join(out, "poster_plant.png"))
	rules(os.path.join(out, "rules_sheet.png"))
	timetable(os.path.join(out, "timetable.png"))
	name_tag(os.path.join(out, "nametag_a.png"), (240, 170, 180), "heart")
	name_tag(os.path.join(out, "nametag_b.png"), (160, 200, 220), "star")
	plate(os.path.join(out, "plate_201.png"), "201", "2층 · 2인실")
	plate(os.path.join(out, "plate_wash.png"), "세면실", "샤워 · 화장실 · 23시까지")
	for i, (s, g) in enumerate((((170, 205, 235), (120, 170, 120)), ((240, 190, 170), (90, 120, 160)), ((200, 220, 240), (230, 210, 160)))):
		polaroid(os.path.join(out, f"polaroid_{i}.png"), s, g)
	notice(os.path.join(out, "notice_laundry.png"), (250, 248, 242), "세탁실 이용 안내",
		["· 이용 시간: 07:00 ~ 23:00", "· 세탁이 끝나면 바로 꺼내 주세요.", "· 건조대는 방으로 가져가지 않습니다.", "· 고장 난 세탁기는 사감실에 알려 주세요."], "생활관 운영실")
	notice(os.path.join(out, "notice_lights.png"), (250, 240, 170), "점호·소등 안내",
		["· 점호: 매일 22:30 (각 방 앞)", "· 소등: 24:00", "· 소등 뒤에는 복도 불을 켜지 않습니다.", "· 외박은 하루 전까지 신청합니다."], "사감실")
	notice(os.path.join(out, "notice_parcel.png"), (248, 214, 218), "택배 보관 안내",
		["· 택배는 1층 사감실 앞 선반에 둡니다.", "· 3일 안에 찾아가 주세요.", "· 냉장 식품은 따로 말해 주세요.", "· 이름·방 번호를 꼭 적어 주세요."], "생활관 운영실")
	for n in range(201, 217):
		shoe_tag(os.path.join(out, f"shoetag_{n}.png"), n)
	# 칸 키트(방마다 다른 벽 꾸밈, building-layout §25 v5): 포스터 3 더 · 폴라로이드 3 더 · 방 번호판·이름표 201~216
	poster_concert(os.path.join(out, "poster_concert.png"))
	poster_movie(os.path.join(out, "poster_movie.png"))
	poster_study(os.path.join(out, "poster_study.png"))
	for i, (s_, g_) in enumerate((((250, 210, 200), (140, 180, 140)), ((180, 200, 230), (240, 230, 200)), ((230, 220, 250), (170, 150, 200))), start=3):
		polaroid(os.path.join(out, f"polaroid_{i}.png"), s_, g_)
	plate(os.path.join(out, "plate_toilet.png"), "화장실", "세면 · 칸 4")
	plate(os.path.join(out, "plate_shower.png"), "샤워실", "06:00 ~ 24:00")
	plate(os.path.join(out, "plate_lounge.png"), "휴게실", "05:00 ~ 24:00")  # 2층 전체(12-02) — 잠긴 칸 명패
	plate(os.path.join(out, "plate_storage.png"), "창고", "관계자 외 출입 금지")
	plate(os.path.join(out, "plate_exit.png"), "비상계단", "평소 잠김")
	plate(os.path.join(out, "plate_closet.png"), "청소실", "청소 도구")
	for f, t, sub in (("plate_office", "사감실", "사감 · 08:00 ~ 22:00"), ("plate_shop", "매점", "08:00 ~ 22:00"), ("plate_laundry", "세탁실", "06:00 ~ 24:00"),
			("plate_kitchen", "휴게실", "취사 · 05:00 ~ 24:00"), ("plate_toilet_m", "남자", "사감 · 방문객"), ("plate_toilet_w", "여자", "화장실"),
			("plate_basement", "지하", "출입 금지"), ("plate_old", "제7호", "1979")):  # 1층(12-02)
		plate(os.path.join(out, f + ".png"), t, sub)
	cols = ((240, 170, 180), (160, 200, 220), (190, 210, 160), (230, 190, 140), (200, 180, 230), (150, 200, 190))
	doodles = ("heart", "star", "flower", "moon")
	rng = random.Random(216)
	for n in range(201, 217):
		plate(os.path.join(out, f"roomplate_{n}.png"), str(n), "2층 생활관")
		for k in range(2):
			name_tag(os.path.join(out, f"nametag_{n}_{k}.png"), rng.choice(cols), rng.choice(doodles), n)
	print("ok", sorted(os.listdir(out)))


if __name__ == "__main__":
	main()
