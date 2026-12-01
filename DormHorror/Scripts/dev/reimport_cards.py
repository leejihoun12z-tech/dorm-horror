"""카드 그림만 다시 들여오기 — 맵은 안 건드림 (2026-12-02, 팔척 치맛단 얼룩 고친 카드).
assets/characters/cards/card_<이름>_*.png 를 /Game/Characters/Cards 에 덮어써 들여옴(같은 이름 = 맵의 카드가 그대로 새 그림을 씀).
켜진 편집기 출력 로그(Cmd)에서:  py "<이 파일 전체 경로>" hachi
이름을 여럿 주면 여럿 · 안 주면 hachi.
"""
import glob
import os
import sys

import unreal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import paper_cards  # noqa: E402

keys = sys.argv[1:] or ["hachi"]
card_dir = os.path.normpath(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "..", "assets", "characters", "cards"))
n = 0
for k in keys:
	for png in sorted(glob.glob(os.path.join(card_dir, f"card_{k}_*.png"))):
		paper_cards.import_card(png)
		n += 1
unreal.log(f"[DormCard] 다시 들여옴 {n}장 ({', '.join(keys)})")
