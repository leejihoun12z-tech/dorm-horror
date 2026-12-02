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

## 5. 2차로 받은 것 (2026-11-29, 사용자: "1순위 받아") — free-assets §5 공간별 1순위

| 무엇 | 출처 | 들어간 곳 |
|---|---|---|
| 표면 10종: Terrazzo Tiles · **Old Terrazzo Tiles** · Terrazzo Floor ×2 · Moldy Plaster Wall · Flaked Paint Wall ×2 · Flaked Paint Ceiling · Damaged Ceiling · Shiny Worn Shower Tiles · Clean White Tiles (4K) | Megascans (Fab, 무료·AI 허용) | `/Game/Ext/Surfaces/<이름>/MI_<이름>` (부모 `M_ExtSurface` = 월드 위치 투영, Tiling = 스캔 크기) |
| 데칼 7종: Leakage ×3 · Wall Crack · Hand Smear · Mud Footprint (2K) | Megascans | `/Game/Ext/Decals/<이름>/MI_<이름>` (부모 `M_ExtDecal`) |
| Fluorescent Ceiling Lamp ×2 · **Urban Office Equipment 24개**(사감실용) · **Urban Modular Building 19개**(창밖 건물) | Megascans (GLB high) | `/Game/Ext/Models/<이름>` |
| metal_office_desk · security_camera_01 · wall_clock · mounted_fluorescent_lights · steel_frame_shelves_01(크기 이상 — 0.1배 필요) · drawer_cabinet | Poly Haven (CC0) | 같음 |
| Megaplants: Yoshino Cherry (UE 전용, 런처) | Quixel Megaplants | `/Game/Megaplant_Library` — **잎·꽃 없이 가지만 보임**(Megaplants 잎 인스턴스 설정 필요, 확인 필요) |
| KCISA Korean Traditional Pattern Decal (UE 5.6판, 런처) | 한국문화정보원 | `/Game/KTP_Decal` |
| (보류) Open HDRI | 16K EXR 1.5GB라 이번엔 안 받음 | — |
| **Sketchfab CC-BY 13개**: 기숙사 가구·2층 침대·中深宿舍 일체형 가구·샤워실·욕실·세탁기·현관(신발장)·소화기·분전반·정수기·비상구 표시·음료 냉장고·**스피어홀(1911 수피아여학교)** | Sketchfab (CC BY 4.0, NoAI 없음 확인) | `/Game/Ext/Models/sf_<이름>` — 크레딧 `docs/CREDITS.md`. 단위가 제각각(2층 침대 1/10, 비상구 표시 ×80, 소화기 ×4)이라 놓을 때 배율 맞춤 |

- **가져오기**: `Scripts/import_ext_assets.py`(`DORM_EXT_MQ`=Megascans 폴더, `DORM_EXT_PH`=Poly Haven 폴더). 모델·표면·데칼을 한 번에 가져오고, 표면·데칼은 재질 인스턴스까지 만들어요.
- **Fab 받기 요령(스크립트화 가능)**: 로그인한 브라우저에서 `/i/listings/<id>/add-to-library`(offerId = 개인 라이선스) → `/asset-formats` → `/download-info`로 서명 링크를 받아요. **링크는 몇 분 안에 끝나요.** 그래서 15~20개씩 받자마자 바로 내려받아요.
- **Sketchfab 받기**: 로그인한 브라우저에서 `/i/models/<uid>/download` → glb(텍스처 2K 이하) 서명 링크. **링크는 약 5분 안에 끝나고 빨리 부르면 429**라서 3개씩 받자마자 바로 내려받아요. 가져오기 `DORM_EXT_SF=<폴더>`.
- 프로젝트 안 외부 폴더(git 제외): `JapaneseFurniture_Modern/` `JapaneseStyleRoom/` `Ext/` `KTP_Decal/` `Megaplant_Library/`

- 2026-11-30: HQ_Slice가 **Cicitoon 팩의 잔디 텍스처·식물·돌**도 써요(`/Game/JapaneseStyleRoom`). 없으면 땅은 단색으로 돌아가고 식물은 빠져요.

## 6. 3차로 받은 것 (2026-11-30, 사용자: "1순위 받아") — 여학생 생활 소품 (free-assets §6)
- Sketchfab CC BY 23개 → `/Game/Ext/Models/sf_<이름>` · Poly Haven 22개(glTF가 없는 decorative_book_set_01은 뺌) · Megascans 12개(`_mid.glb`, 같은 이름 book 두 개는 `book2`로 바꿔 가져옴).
- 가져오기: `DORM_EXT_SF`·`DORM_EXT_PH`·`DORM_EXT_MQ`를 새 폴더로 주고 `import_ext_assets.py`. 이름 줄이기 규칙 때문에 Poly Haven `stationery_supplies` → `stationery`, `vintage_suitcase` → `vintage`, `binder_notebook` → `binder`로 들어가요.
- Fab 받기: `/i/listings/<id>`(offerId) → `add-to-library` → `asset-formats`의 `converted-files`에서 `_mid.glb` → `download-info`. Sketchfab: 로그인한 창에서 `/i/models/<uid>/download` → glb(텍스처 2K 이하) 서명 링크를 4개씩 받아 바로 curl(429면 기다렸다 다시).

## 7. 4차로 받은 것 (2026-12-02, 사용자: "추천 5개 받기") — 1층 가전·소품 (model-wishlist-20261202)
- Sketchfab CC BY 4개(glb): 자판기 `sf_vending`(텍스처 2K, 11.6 MB) · 전자레인지 `sf_microwave`(1K, 1.7 MB) · 드럼 세탁기 `sf_washer`(4K, 27.9 MB) · 택배 상자 묶음 `sf_boxes`(1K, 2.8 MB). Poly Haven CC0 3개(glTF 1k, 각 약 1.3 MB): `bleach_bottle` · `multi_cleaner_bottle` · `plastic_bottle_gallon`. 크레딧 `docs/CREDITS.md`.
- 가져오기: `DORM_EXT_SF=<sf glb 폴더> DORM_EXT_PH=<Poly Haven 폴더> import_ext_assets.py`. 놓기는 `Scripts/ext_props.py`(없으면 예전 직접 만든 물건).
- Sketchfab 받기 요령(12-02): 서명 링크가 도구 출력에서 가려져서, 로그인한 Chrome 페이지가 `/i/archives/…` 응답(JSON, 진짜 링크)을 `sf_<이름>.json`으로 내려받게 하고 → 그 JSON의 `url`을 바로 curl. 빨리 부르면 "Too many requests"(1분쯤 기다림) · Chrome "여러 파일 다운로드"는 사용자가 허용.
- 조각별 확인(Dev_Lineup): 세탁기·전자레인지 재질이 통째로 반투명(BLEND) → 불투명 + 양면 · 전자레인지 문이 열린 채 → 닫음 · 자판기 콘크리트 받침판·위 간판 뺌 · 세탁기는 약 2.1배 크기 → 높이로 맞춤.

## 8. 5차로 받은 것 (2026-12-02, 사용자: "무료 모델 먼저 찾기" → "키오스크는 빼, 상품 묶음 포함해서 받아")
- Sketchfab CC BY 8개(glb, 합쳐 약 20 MB): 통돌이 `sf_topwasher`(0.2 MB) · 유리 뚜껑 냉동고 `sf_icefreezer`(1.5 MB, 텍스처 256) · 스탠드 정수기 `sf_purifier`(2K, 3.1 MB) · 봉지 과자 `sf_snackbags`(1K, 1.5 MB) · 우유·주스 팩 `sf_drinkcartons`(0.4 MB) · 단지 우유 `sf_fruitmilk`(0.1 MB) · 흰 컵라면 `sf_cupnoodle`(0.1 MB) · 상품 묶음 `sf_storegoods`(1K, 13.3 MB). 찾은 방법 = Sketchfab 공개 검색 API(받기 가능 · CC0/CC-BY만) → 썸네일 한 장에 모아 고름. 크레딧 `docs/CREDITS.md`.
- **다시 칠하기**: `python -I tools/look/ext_retex.py <sf glb 폴더>` → `sf_<이름>__retex_<파라미터>.png`(glb 안 텍스처 일부를 우리 색으로, git 제외 폴더에만) → `import_ext_assets.py`가 같은 실행에서 그 재질에 끼움(PNG만 든 폴더를 `DORM_EXT_SF`로 줘도 됨). 지금 규칙 = 정수기 파란 대리석 무늬 → 은회색.
- 조각별 확인(Dev_Lineup): 냉동고 옆면 7up 그림판(Object_37)·같이 든 사람 모형(Object_38·41~47) 뺌 · 유리 뚜껑만 반투명(원래 그럼) · 정수기·상품 묶음은 100배 단위 · 앞 방향은 `Scripts/ext_props.py` 맨 위 표.
