# 고퀄 한 칸 시험 — 외부 에셋 목록·받는 법 (2026-11-29) [작업값]

> 사용자 요청: "지금 배경 자체 퀄리티가 낮아서 뭘 바꿔도 잘 못 느끼겠어" → "에셋 사서 채워" → "무료만 먼저" → "다 받아".
> 목적: 바탕(형태·소품·재질·창밖·빛)을 채운 화면에서 화풍 손잡이(셀 ↔ 리얼)를 비교하려는 것. 결과는 look-exploration §15.

## 1. 규칙

- **외부 에셋은 git에 넣지 않아요.** 재배포가 안 되고 용량이 커요(약 2.4GB). `.gitignore`에 아래 폴더를 넣었어요.
  - `Content/JapaneseFurniture_Modern/`
  - `Content/JapaneseStyleRoom/`
  - `Content/Ext/`
- **다른 PC에서는 아래 순서로 다시 받아요.** 받아야 `HQ_Slice` 맵이 제대로 열려요.
- **AI 사용 허용 여부**(art-bible §5)
  - Megascans·Cicitoon·Poly Haven은 **허용**이에요. 이 화면은 ComfyUI 시안에 넣어도 돼요.
  - 가구 팩(Nimikko)은 **불가(NoAI)**예요. 가구가 보이는 화면은 ComfyUI에 넣지 않아요.

## 2. 목록

| 에셋 | 출처·라이선스 | AI | 크기 | 들어간 곳 |
|---|---|---|---|---|
| Urban Japanese School 컬렉션 23개 (Quixel Megascans) | Fab 무료, Personal(Standard License) | 허용 | GLB 고품질 795MB | `/Game/Ext/Megascans/<이름>` |
| Modern Japanese Furniture Pack (Nimikko) | Fab 무료, Personal | **불가** | 194MB | `/Game/JapaneseFurniture_Modern` |
| Cicitoon Japanese-style Room V1.0 (MrCici) | Fab 무료, Personal. UE 5.4~5.5용인데 5.5판을 5.8 프로젝트에 넣음 | 허용 | 1.4GB | `/Game/JapaneseStyleRoom` (고퀄 툰 기준 참고용) |
| old_wood_floor 2k (Poly Haven) | CC0 | 제한 없음 | 9MB | `/Game/Ext/PolyHaven` |
| kloofendal_48d_partly_cloudy_puresky 2k HDRI (Poly Haven) | CC0 | 제한 없음 | 5MB | 아직 안 씀(창밖 하늘 후보) |

- Personal 라이선스는 연 매출·투자 10만 달러 이하인 개인·작은 팀용이에요. 넘으면 Professional로 바꿔야 해요.
- Megascans의 피아노는 GLB가 없어서 뺐어요.

## 3. 받는 법

1. **Fab 라이브러리에 추가**: fab.com에서 로그인하고 위 항목마다 "Add to My Library"를 눌러요. 처음 한 번은 EULA에 동의해야 해요.
2. **가구 팩·Cicitoon**: Epic 런처 → 언리얼 엔진 → 라이브러리 → 팹 라이브러리 → "프로젝트에 추가" → DormHorror를 골라요.
   - 런처가 프로젝트를 못 찾으면 `문서\Unreal Projects\DormHorror`에 접합(junction)을 만들어요. 이번에 만든 것이에요.
   - Cicitoon은 "모든 프로젝트 표시"를 켜고 버전을 **5.5**로 골라요.
3. **Megascans**: 각 항목의 Download에서 converted files의 `*_high.glb`를 받아 한 폴더에 모아요.
   - 그다음 `DORM_MQ_DIR=<폴더>`를 정하고 `Scripts/import_megascans.py`를 실행해요.
4. **Poly Haven**: `api.polyhaven.com/files/old_wood_floor`에서 2k jpg 세 장(diff, nor_dx, arm)을 받아 폴더에 넣어요.
   - 그 폴더를 `DORM_PH_DIR`로 정하고 `Scripts/build_hq_slice.py`를 실행해요.
5. 프로젝트에 **PCG 플러그인**을 켰어요(Cicitoon이 씀).

## 4. Megascans 크기 (가져온 뒤 로그, cm)

| 이름 | 크기 (가로 × 깊이 × 높이) | 비고 |
|---|---|---|
| wall_wooden_modular_01 / 02 | 204 × 17 × 320 | 징두리 + 회벽 벽 모듈. **층 높이 320과 같아요** |
| window_wood_modular | 202 × 60 × 320 | 창 달린 벽 모듈 |
| door_wooden_old_02 | 문틀 200 × 15 × 201 + 미닫이 문짝 2장 | |
| door_wooden_old_01 | 100 × 5 × 175 | |
| ceiling_wooden_old_01 | 201 × 400 / 201 × 200 × 9 | 천장 판 |
| window_wood_weathered | 틀 203 × 15 × 200 + 창짝 2장 | |
| 소품 | 칠판 370 × 94, 선반 174 × 88, 책장 169 × 93 / 76 × 91, 책상 132 / 84 / 92 / 60, 의자 44 × 89, 난로 50 × 67, 걸이 182 × 11, 표지판 19 × 49, 계단 255 × 22 | |
